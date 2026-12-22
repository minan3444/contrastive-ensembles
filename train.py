"""Eğitim. Beş model: 3 uzman, genel, kontrol (karışık konulu, uzman boyutunda).
Hepsi aynı baz modelden, aynı ayarlarla (config.yaml). Checkpoint seçimi YALNIZ validation ile.
Aday kümesi: adım 0 (eğitimsiz), düzenli değerlendirme adımları ve SON adım.
Test kümesi bu dosyada hiçbir zaman okunmaz.

Tanı (kuralı config.yaml `diagnostic` bölümünde, denemeden önce yazıldı):
  python train.py diag <aday_adi>        # teknoloji uzmanı verisi ile aday ayar
  python train.py decide                 # kabul kuralını uygular, results/diag_karar.json yazar
  python train.py confirm <aday_adi>     # kazananı yemek uzmanında doğrula
  python train.py decide                 # doğrulamayı da değerlendirir
Tam eğitim:
  python train.py expert_teknoloji | expert_yemek_beslenme | expert_cografya_seyahat | general | control
  python train.py smoke                  # yalnız kodun çalıştığını denemek için (CPU, minik)
"""
import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd
import torch
from transformers import TrainerCallback

from evaluate import build_pool, load_config, load_distractors, load_model


def model_names(cfg):
    return [f"expert_{t}" for t in cfg["data"]["topics"]] + ["general", "control"]


def apply_subset(cfg, tr, subset):
    """Zorluğa göre alt küme / aşırı örnekleme (marj: küçük = zor). tr 'margin' sütununu içerir."""
    mode = subset["mode"]
    if mode == "hardest_n":
        frac = subset["n"] / cfg["data"]["n_train"]
        parts = []
        for _, g in tr.groupby("topic", sort=True):
            k = int(math.ceil(frac * len(g)))
            parts.append(g.sort_values(["margin", "_rid"]).head(k))
        return pd.concat(parts).sort_values("_rid")
    if mode == "oversample":
        hard = tr[tr.margin < 0]
        return pd.concat([tr] + [hard] * (subset["factor"] - 1)).sort_values("_rid", kind="stable")
    raise SystemExit(f"bilinmeyen alt küme kipi: {mode}")


def train_rows(cfg, name, hardneg=False, subset=None):
    tr = pd.read_parquet(f"{cfg['paths']['processed_dir']}/train.parquet")  # yalnız train
    if hardneg:   # orijinal negatifi minelenmiş zor negatifle değiştir (aynı satır sırası, yalnız train)
        hn = pd.read_parquet(f"{cfg['paths']['processed_dir']}/{cfg['hardneg']['out_file']}")
        assert len(hn) == len(tr) and (hn.query_text.values == tr.query_text.values).all() and (hn.pos_text.values == tr.pos_text.values).all()
        tr = tr.copy(); tr["neg_text"] = hn.hn_text.values
    tr = tr.copy(); tr["_rid"] = np.arange(len(tr))
    if subset:    # zorluk (yalnız train, eğitimsiz baz model); satır hizası doğrulanır
        dif = pd.read_parquet(f"{cfg['paths']['processed_dir']}/{cfg['hardex']['difficulty_file']}")
        assert len(dif) == len(tr) and (dif.query_text.values == tr.query_text.values).all()
        tr["margin"] = dif.margin.values
    if name.startswith("expert_"):
        rows = tr[tr.topic == name[len("expert_"):]]
    elif name == "general":
        rows = tr
    elif name == "control":
        c = cfg["train"]["control"]
        pick = np.random.RandomState(c["seed"]).permutation(len(tr))[: c["n_queries"]]
        rows = tr.iloc[np.sort(pick)]
    else:
        raise SystemExit(f"bilinmeyen model/veri: {name}")
    if subset:
        rows = apply_subset(cfg, rows, subset)
    return rows.reset_index(drop=True)


def to_dataset(rows, loss_name):
    from datasets import Dataset
    if loss_name == "contrastive":   # her sorudan 2 ikili: (soru, pozitif, 1) ve (soru, negatif, 0)
        return Dataset.from_dict({
            "sentence1": list(rows.query_text) * 2,
            "sentence2": list(rows.pos_text) + list(rows.neg_text),
            "label": [1.0] * len(rows) + [0.0] * len(rows)})
    if loss_name == "mnrl":          # üçlü: (soru, pozitif, negatif)
        return Dataset.from_dict({"anchor": list(rows.query_text), "positive": list(rows.pos_text),
                                  "negative": list(rows.neg_text)})
    raise SystemExit(f"bilinmeyen loss: {loss_name}")


def val_pool(cfg, topic=None, smoke=False):
    val = pd.read_parquet(f"{cfg['paths']['processed_dir']}/val.parquet")  # yalnız val
    rows = val if topic is None else val[val.topic == topic].reset_index(drop=True)
    if smoke:
        rows = rows.head(30).reset_index(drop=True)
        passages, pos_idx = build_pool(rows)
    else:
        dist, _ = load_distractors(cfg, "val")
        passages, pos_idx = build_pool(val, dist)          # havuz: TÜM val soruları + çeldiriciler
    return rows, passages, pos_idx


def make_evaluator(cfg, name, topic, smoke=False):
    from sentence_transformers.evaluation import InformationRetrievalEvaluator
    rows, passages, _ = val_pool(cfg, topic, smoke)
    corpus = {f"p{i}": p for i, p in enumerate(passages)}
    inv = {p: f"p{i}" for i, p in enumerate(passages)}
    queries = {f"q{i}": q for i, q in enumerate(rows.query_text)}
    rel = {f"q{i}": {inv[p]} for i, p in enumerate(rows.pos_text)}
    k = cfg["eval"]["k"]
    return InformationRetrievalEvaluator(
        queries, corpus, rel, name=name, ndcg_at_k=[k], mrr_at_k=[k], accuracy_at_k=[k], precision_recall_at_k=[k],
        query_prompt=cfg["model"]["query_prompt"], batch_size=cfg["eval"]["batch_size"], show_progress_bar=False)


def pair_cosines(cfg, model, topic=None, smoke=False):
    """Val sorularında pozitif ve negatif pasajla kosinüs benzerliği dağılımı."""
    val = pd.read_parquet(f"{cfg['paths']['processed_dir']}/val.parquet")
    if topic:
        val = val[val.topic == topic]
    if smoke:
        val = val.head(30)
    kw = dict(batch_size=cfg["eval"]["batch_size"], normalize_embeddings=True, convert_to_numpy=True)
    q = model.encode(val.query_text.tolist(), prompt=cfg["model"]["query_prompt"], **kw)
    cp = (q * model.encode(val.pos_text.tolist(), **kw)).sum(1)
    st = lambda a: {"ort": float(a.mean()), "std": float(a.std()), "p5": float(np.percentile(a, 5)),
                    "medyan": float(np.median(a)), "p95": float(np.percentile(a, 95))}
    if "neg_text" not in val:      # Deney 2: val'de negatif sütunu yok, yalnız pozitif kosinüs
        return {"pozitif_cos": st(cp), "negatif_cos": {"ort": float("nan")}, "negatif_cos>1-margin": float("nan"),
                "poz>neg dogruluk": float("nan")}
    cn = (q * model.encode(val.neg_text.tolist(), **kw)).sum(1)
    return {"pozitif_cos": st(cp), "negatif_cos": st(cn),
            "negatif_cos>1-margin": float((cn > 1 - cfg["train"]["margin"]).mean()),
            "poz>neg dogruluk": float((cp > cn).mean())}


class BestTracker(TrainerCallback):
    """Her değerlendirmede (ve ZORLA son adımda) validation nDCG@10'u kaydeder, en iyiyi diske yazar.
    Adım 0 (eğitimsiz model) ilk aday olarak elle eklenir. Eşitlikte önceki aday korunur."""

    def __init__(self, model, key, best_dir, state_path):
        self.model, self.key, self.best_dir, self.state_path = model, key, best_dir, state_path
        self.history, self.best, self.best_step = [], -1.0, None
        if os.path.exists(state_path):  # kaldığı yerden devam
            d = json.load(open(state_path, encoding="utf-8"))
            self.history, self.best, self.best_step = d["history"], d["best"], d["best_step"]

    def record(self, step, metrics, eligible=True):
        s = float(metrics[self.key])
        self.history.append({"adim": int(step), **{k: float(v) for k, v in metrics.items() if isinstance(v, (int, float))}})
        if eligible and s > self.best + 1e-12:
            self.best, self.best_step = s, int(step)
            self.model.save(self.best_dir)
        os.makedirs(os.path.dirname(self.state_path), exist_ok=True)
        json.dump({"history": self.history, "best": self.best, "best_step": self.best_step},
                  open(self.state_path, "w", encoding="utf-8"), ensure_ascii=False)

    def on_step_end(self, args, state, control, **kw):
        if state.global_step >= state.max_steps:
            control.should_evaluate = True   # son adım da aday
        return control

    def on_evaluate(self, args, state, control, metrics=None, **kw):
        self.record(state.global_step, metrics)


def run(cfg, name, data_name, topic, loss_name, lr, mode="full", hardneg=False, subset=None):
    """mode: full | diag | smoke. Sonuç results/train_<name>.json."""
    from sentence_transformers import SentenceTransformer, SentenceTransformerTrainer, SentenceTransformerTrainingArguments
    from sentence_transformers.losses import ContrastiveLoss, MultipleNegativesRankingLoss, SiameseDistanceMetric

    tc = cfg["train"]
    smoke = mode == "smoke"
    seed = cfg["seed"]
    if cfg.get("experiment") == "d3":
        # Deney 3: her model 3 tohumla eğitilir (config compare_d3.train_d3.seeds). Tohum ortam değişkeninden (TRAIN_SEED); ad, klasör,
        # değerlendirici ve sonuç dosyası tohum soneki alır (örn. expert_uroloji_s42). Kontrol modelinin soru örneklemesi de tohumla değişir.
        seed = int(os.environ["TRAIN_SEED"])
        assert seed in cfg["compare_d3"]["train_d3"]["seeds"], f"tohum ön kayıtlı değil: {seed}"
        cfg["train"]["control"]["seed"] = seed
        name = f"{name}_s{seed}"
    torch.manual_seed(seed); np.random.seed(seed)
    rows = train_rows(cfg, data_name, hardneg, subset)
    n_unique = int(rows.query_text.nunique())
    assert smoke or n_unique >= 2000 or data_name == "control" and n_unique >= 2000, f"eğitim soru sayısı 2.000 altında: {n_unique}"
    if smoke:
        rows, topic = rows.head(16), None
    ds = to_dataset(rows, loss_name)
    epochs = tc["epochs"]
    total = epochs * math.ceil(len(ds) / tc["batch_size"])
    eval_steps = 1 if smoke else max(1, math.ceil(total / tc["eval_points"]))
    out_dir = f"{cfg['paths']['models_dir']}/{name}"
    best_dir, state_path = f"{out_dir}/best", f"{out_dir}/best_state.json"
    device_cuda = torch.cuda.is_available()
    model = load_model(cfg)
    evaluator = make_evaluator(cfg, f"val_{name}", topic, smoke)
    key = f"eval_val_{name}_cosine_ndcg@{cfg['eval']['k']}"
    resume = (mode == "full") and os.path.isdir(f"{out_dir}/checkpoints") and any(
        d.startswith("checkpoint-") for d in os.listdir(f"{out_dir}/checkpoints"))

    res = {"model_adi": name, "tohum": seed, "mod": mode, "veri": data_name, "val_konusu": topic or "tum_konular", "loss": loss_name, "lr": lr, "hardneg": bool(hardneg), "subset": subset, "n_benzersiz_soru": n_unique,
           "epoch": epochs, "batch_size": tc["batch_size"], "n_soru": int(len(rows)), "n_ornek": int(len(ds)), "toplam_adim": total,
           "eval_adimi": eval_steps, "margin": tc["margin"] if loss_name == "contrastive" else None,
           "mnrl_scale": tc["mnrl_scale"] if loss_name == "mnrl" else None,
           "baz_model": cfg["model"]["id"], "revizyon": cfg["model"]["revision"], "query_prompt": cfg["model"]["query_prompt"],
           "aday_kumesi": "adim 0 + duzenli adimlar + son adim"}
    tracker = BestTracker(model, key, best_dir, state_path)
    t = time.time(); s0 = evaluator(model); res["degerlendirme_suresi_sn"] = round(time.time() - t, 1)
    res["adim0_val"] = {k: float(v) for k, v in s0.items()}
    res["adim0_kosinus"] = pair_cosines(cfg, model, topic, smoke)
    if not resume:   # adım 0 = eğitimsiz model, ilk aday
        tracker.history, tracker.best, tracker.best_step = [], -1.0, None
        tracker.record(0, {"eval_" + k: v for k, v in s0.items()}, eligible=not (tc.get("select_trained_only") and mode == "full"))

    kwargs = dict(
        output_dir=f"{out_dir}/checkpoints", num_train_epochs=epochs, max_steps=2 if smoke else -1,
        per_device_train_batch_size=tc["batch_size"], learning_rate=lr, warmup_ratio=tc["warmup_ratio"],
        weight_decay=tc["weight_decay"], bf16=bool(tc["bf16"] and device_cuda), seed=seed, data_seed=seed,
        eval_strategy="steps", eval_steps=eval_steps,
        save_strategy="steps" if mode == "full" else "no", save_steps=eval_steps, save_total_limit=tc["save_total_limit"],
        load_best_model_at_end=False, logging_steps=10, report_to="none", dataloader_num_workers=0 if smoke else 2)
    if loss_name == "contrastive":
        kwargs["prompts"] = {"sentence1": cfg["model"]["query_prompt"]}      # yalnız soru; pasajda önek yok
        loss = ContrastiveLoss(model, distance_metric=SiameseDistanceMetric.COSINE_DISTANCE, margin=tc["margin"])
    else:
        kwargs["prompts"] = {"anchor": cfg["model"]["query_prompt"]}
        kwargs["batch_sampler"] = "no_duplicates"
        loss = MultipleNegativesRankingLoss(model, scale=tc["mnrl_scale"])
    trainer_cls = SentenceTransformerTrainer
    if cfg.get("experiment") == "d3":
        # HATA DÜZELTMESİ (adım 69): sentence-transformers tek veri kümesinde batch sampler'a tohum iletmiyor (varsayılan 0),
        # bu yüzden eğitim sırası TRAIN_SEED'den bağımsızdı (dahiliye s42 = s43 birebir). Sampler tohumu = seed - 42:
        # s42 -> 0 (önceki 8 sonuçla birebir aynı, yeniden eğitim gerekmez), s43 -> 1, s44 -> 2.
        _sampler_seed = seed - cfg["seed"]
        class _SeededTrainer(SentenceTransformerTrainer):
            def get_batch_sampler(self, dataset, batch_size, drop_last, valid_label_columns=None, generator=None, seed=0):
                return super().get_batch_sampler(dataset, batch_size, drop_last, valid_label_columns, generator, _sampler_seed)
        trainer_cls = _SeededTrainer
    trainer = trainer_cls(model=model, args=SentenceTransformerTrainingArguments(**kwargs),
                                         train_dataset=ds, loss=loss, evaluator=evaluator, callbacks=[tracker])
    if device_cuda:
        torch.cuda.reset_peak_memory_stats()
    t = time.time()
    trainer.train(resume_from_checkpoint=True if resume else None)
    res["egitim_suresi_sn"] = round(time.time() - t, 1)
    res["devam_edildi"] = bool(resume)
    res["adim_sayisi"] = int(trainer.state.global_step)
    res["adim_suresi_sn"] = round(res["egitim_suresi_sn"] / max(trainer.state.global_step, 1), 3)
    res["gpu_bellek_tepe_GB"] = round(torch.cuda.max_memory_allocated() / 1e9, 2) if device_cuda else None
    res["gpu"] = torch.cuda.get_device_name(0) if device_cuda else "yok (CPU)"
    res["loss_egrisi"] = [{"adim": h["step"], "loss": h["loss"]} for h in trainer.state.log_history if "loss" in h]
    res["val_gecmisi"] = tracker.history
    nd = lambda h: h[key]
    res["adim0_ndcg@10"] = nd(tracker.history[0])
    res["son_adim_ndcg@10"] = nd(tracker.history[-1])
    res["en_iyi_adim"] = tracker.best_step
    res["en_iyi_ndcg@10"] = tracker.best
    res["kazanc_ndcg@10"] = round(tracker.best - nd(tracker.history[0]), 4)
    res["adim0_en_iyi_olurdu"] = bool(nd(tracker.history[0]) >= max(nd(h) for h in tracker.history[1:]) - 1e-12) if len(tracker.history) > 1 else None
    res["checkpoint_kurali"] = "yalniz egitilmis adimlar (>0)" if (tc.get("select_trained_only") and mode == "full") else "adim 0 dahil"
    best_model = SentenceTransformer(best_dir, device=str(model.device))
    best_model.max_seq_length = cfg["model"]["max_seq_length"]
    res["en_iyi_val"] = {k: float(v) for k, v in evaluator(best_model).items()}
    res["en_iyi_kosinus"] = pair_cosines(cfg, best_model, topic, smoke)
    import sentence_transformers, transformers
    res["ortam"] = {"torch": torch.__version__, "sentence_transformers": sentence_transformers.__version__,
                    "transformers": transformers.__version__}
    os.makedirs(cfg["eval"]["results_dir"], exist_ok=True)
    path = f"{cfg['eval']['results_dir']}/train_{name}.json"
    json.dump(res, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in res.items() if k not in ("loss_egrisi", "val_gecmisi")}, ensure_ascii=False, indent=2))
    print("\nval nDCG@10 geçmişi (adım: değer):", {h["adim"]: round(h[key], 4) for h in res["val_gecmisi"]})
    print("kaydedildi:", path)


def cand_by_name(cfg, name):
    for c in cfg["diagnostic"]["candidates"]:
        if c["name"] == name:
            return c
    raise SystemExit(f"bilinmeyen aday: {name}. Adaylar: {[c['name'] for c in cfg['diagnostic']['candidates']]}")


def decide(cfg, section="diagnostic", out_name="diag_karar.json"):
    """config.yaml'daki ÖNCEDEN yazılmış kuralı uygular. Kabul: en iyi adım > 0 ve kazanç >= min_gain."""
    d = dict(cfg["diagnostic"]); d.update(cfg[section])
    mg, sg = d["min_gain_ndcg"], d["strong_gain_ndcg"]
    rdir = cfg["eval"]["results_dir"]

    def judge(path):
        r = json.load(open(path, encoding="utf-8"))
        gain = r["kazanc_ndcg@10"]
        ok = (r["en_iyi_adim"] > 0) and (gain >= mg - 1e-12)
        return {"ad": r["model_adi"], "loss": r["loss"], "lr": r["lr"], "konu": r["val_konusu"],
                "adim0": round(r["adim0_ndcg@10"], 4), "son_adim": round(r["son_adim_ndcg@10"], 4),
                "en_iyi_adim": r["en_iyi_adim"], "en_iyi": round(r["en_iyi_ndcg@10"], 4), "kazanc": gain,
                "kabul": bool(ok), "guc": ("guclu" if gain >= sg - 1e-12 else "zayif") if ok else "-"}

    out = {"kural": {"min_gain_ndcg": mg, "strong_gain_ndcg": sg}, "adaylar": [], "kazanan": None, "dogrulama": None}
    for c in d["candidates"]:
        p = f"{rdir}/train_{c['name']}.json"
        if os.path.exists(p):
            out["adaylar"].append(judge(p))
        else:
            out["adaylar"].append({"ad": c["name"], "durum": "henüz çalıştırılmadı"})
    done = [a for a in out["adaylar"] if "kabul" in a]
    ok = [a for a in done if a["kabul"]]
    if len(done) == len(d["candidates"]):
        if not ok:
            out["sonuc"] = "HİÇBİR ADAY KABUL EDİLMEDİ — DURULDU. Kullanıcıya bildirilecek, beş modele geçilmez."
        else:
            out["kazanan"] = max(ok, key=lambda a: a["en_iyi"])["ad"]
            out["sonuc"] = f"kazanan: {out['kazanan']} ({d['primary_topic']} val). Şimdi {d['confirm_topic']} uzmanında doğrula."
            pc = f"{rdir}/train_confirm_{out['kazanan']}.json"
            if os.path.exists(pc):
                out["dogrulama"] = judge(pc)
                out["sonuc"] = ("DOĞRULANDI — kazanan ayar beş modele uygulanabilir (config.yaml train.loss/lr güncellenecek)."
                                if out["dogrulama"]["kabul"] else "DOĞRULANMADI — DURULDU. Kullanıcıya bildirilecek, beş modele geçilmez.")
    else:
        out["sonuc"] = "tüm adaylar henüz çalıştırılmadı"
    json.dump(out, open(f"{rdir}/{out_name}", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for a in out["adaylar"]:
        print(a)
    if out["dogrulama"]:
        print("dogrulama:", out["dogrulama"])
    print("SONUÇ:", out["sonuc"])


if __name__ == "__main__":
    cfg = load_config()
    tc = cfg["train"]
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    arg = sys.argv[2] if len(sys.argv) > 2 else ""
    if what == "smoke":
        for ls in (("mnrl",) if cfg.get("experiment") == "d3" else ("contrastive", "mnrl")):
            run(cfg, f"smoke_{ls}", "general", None, ls, tc["lr"], "smoke", hardneg=(cfg.get("experiment") == "d3"))
    elif what == "diag":
        c = cand_by_name(cfg, arg)
        t = cfg["diagnostic"]["primary_topic"]
        run(cfg, c["name"], f"expert_{t}", t, c["loss"], c["lr"], "diag")
    elif what == "confirm":
        c = cand_by_name(cfg, arg)
        t = cfg["diagnostic"]["confirm_topic"]
        run(cfg, f"confirm_{c['name']}", f"expert_{t}", t, c["loss"], c["lr"], "diag")
    elif what == "decide":
        decide(cfg)
    elif what in ("hn", "hnconfirm", "hndecide", "hx", "hxconfirm", "hxdecide"):
        sec_name = "diagnostic_hardneg" if what.startswith("hn") else "diagnostic_hardex"
        sec = cfg[sec_name]
        if what.endswith("decide"):
            decide(cfg, sec_name, sec["decision_file"])
        else:
            c = next((x for x in sec["candidates"] if x["name"] == arg), None)
            if c is None:
                raise SystemExit(f"bilinmeyen aday: {arg}. Adaylar: {[x['name'] for x in sec['candidates']]}")
            if what in ("hn", "hx"):
                t = cfg["diagnostic"]["primary_topic"]; nm = c["name"]
            else:
                t = cfg["diagnostic"]["confirm_topic"]; nm = f"confirm_{c['name']}"
            run(cfg, nm, f"expert_{t}", t, c["loss"], c["lr"], "diag", hardneg=True, subset=c.get("subset"))
    elif what in ("dx", "dxconfirm", "dxdecide"):
        sec = cfg["diagnostic_d2"]
        if what == "dxdecide":
            decide(cfg, "diagnostic_d2", sec["decision_file"])
        else:
            c = next((x for x in sec["candidates"] if x["name"] == arg), None)
            if c is None:
                raise SystemExit(f"bilinmeyen aday: {arg}. Adaylar: {[x['name'] for x in sec['candidates']]}")
            t = sec["primary_topic"] if what == "dx" else sec["confirm_topic"]
            nm = c["name"] if what == "dx" else f"confirm_{c['name']}"
            run(cfg, nm, f"expert_{t}", t, c["loss"], c["lr"], "diag", hardneg=True)
    elif what in model_names(cfg):
        t = what[len("expert_"):] if what.startswith("expert_") else None
        run(cfg, what, what, t, tc["loss"], tc["lr"], "full", hardneg=tc.get("hardneg", False))
    elif what == "all":
        for n in model_names(cfg):
            t = n[len("expert_"):] if n.startswith("expert_") else None
            run(cfg, n, n, t, tc["loss"], tc["lr"], "full", hardneg=tc.get("hardneg", False))
    else:
        raise SystemExit("kullanım: python train.py smoke | diag|hn|hx <aday> | confirm|hnconfirm|hxconfirm <aday> | decide|hndecide|hxdecide | <model_adi> | all")
