"""Değerlendirme. Havuz: seçilen kümedeki TÜM soruların pozitif ve negatif pasajları (tek ortak havuz).
Her sorunun tek doğru cevabı kendi pozitif pasajıdır.

  python evaluate.py baseline-val     # eğitimsiz modeli VALIDATION'da ölç
Test kümesi yalnız ayrı, açıkça işaretli son aşamada kullanılacak; bu dosyada 'test' reddedilir.
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd
import torch
import yaml


def load_config(path="config.yaml"):
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if os.environ.get("EXPERIMENT") == "d2":    # Deney 2 (doktorsitesi): yollar ve konular değişir, Deney 1 dosyalarına dokunulmaz
        d2 = cfg["d2"]
        cfg["experiment"] = "d2"
        cfg["paths"]["processed_dir"] = d2["processed_dir"]
        cfg["paths"]["models_dir"] = "models_d2"
        cfg["eval"]["results_dir"] = "results_d2"
        cfg["data"]["topics"] = list(d2["topics"])
        cfg["data"]["n_train"] = d2["n_train"]
        cfg["distractors"]["hash_file"] = d2["distractors"]["hash_file"]
        cfg["distractors"]["n_per_split"] = d2["distractors"]["n_per_split"]
        cfg["train"]["control"]["n_queries"] = d2["n_train"]
        cfg["diagnostic"]["primary_topic"] = cfg["diagnostic_d2"]["primary_topic"]
        cfg["diagnostic"]["confirm_topic"] = cfg["diagnostic_d2"]["confirm_topic"]
        if "train_d2" in cfg:   # beş modelin eğitim ayarı (tanı turu kazananı; config'te önceden yazılı)
            cfg["train"].update(cfg["train_d2"])
    elif os.environ.get("EXPERIMENT") == "d3":  # Deney 3B (6 yeni konu): yollar ve konular; test kapısı D2'ye özel kalır (D3 testi burada AÇILAMAZ)
        d3 = cfg["d3"]
        cfg["experiment"] = "d3"
        cfg["paths"]["processed_dir"] = d3["processed_dir"]
        cfg["paths"]["models_dir"] = "models_d3"
        cfg["eval"]["results_dir"] = "results_d3"
        cfg["data"]["topics"] = list(d3["topics"])
        cfg["data"]["n_train"] = d3["n_train"]
        cfg["distractors"]["hash_file"] = d3["distractors"]["hash_file"]
        cfg["distractors"]["n_per_split"] = d3["distractors"]["n_per_split"]
        cfg["train"]["control"]["n_queries"] = d3["n_train"]
        td = cfg["compare_d3"]["train_d3"]      # eğitim ayarı (ön kayıtlı: MNRL, lr 2e-5, 3 epoch, batch 32, zor negatif)
        cfg["train"].update({k: td[k] for k in ("loss", "mnrl_scale", "lr", "epochs", "batch_size", "hardneg")})
    return cfg


def require_files(paths):
    missing = [p for p in paths if not os.path.exists(p)]
    if missing:
        raise SystemExit("EKSİK DOSYA (Drive'a yüklenmemiş ya da yanlış klasörde):\n  " + "\n  ".join(missing)
                         + f"\nÇalışma klasörü: {os.getcwd()}")


def load_split(cfg, name):
    # test yalnız kullanıcı onayıyla (config test_d2.approved_by_user) ve compare_test.py'nin ayarladığı ortam değişkeniyle açılır
    # D3 testi: config.test_d3.approved_by_user (onay metni, testten önce yazılır) VE TEST_APPROVED_D3 = o metnin ilk 10 karakteri (tarih) gerekir
    d3_ok = False
    if name == "test" and cfg.get("experiment") == "d3":
        ap = (cfg.get("test_d3") or {}).get("approved_by_user")
        d3_ok = bool(ap) and os.environ.get("TEST_APPROVED_D3") == str(ap)[:10]
    d2_ok = name == "test" and cfg.get("experiment") == "d2" and os.environ.get("TEST_APPROVED") == "2026-12-17"   # D2 (harcandı)
    # D1 testi: config.test_d1.approved_by_user (testten önce yazılır) VE TEST_APPROVED_D1 = o metnin ilk 10 karakteri (tarih); D2 anahtarı D1'de geçersiz
    d1_ok = False
    if name == "test" and cfg.get("experiment") is None:
        ap1 = (cfg.get("test_d1") or {}).get("approved_by_user")
        d1_ok = bool(ap1) and os.environ.get("TEST_APPROVED_D1") == str(ap1)[:10]
    assert name in ("train", "val") or d2_ok or d3_ok or d1_ok, \
        f"'{name}' bu aşamada okunamaz (test yalnız son değerlendirmede, kullanıcı onayıyla açılır)"
    path = f"{cfg['paths']['processed_dir']}/{name}.parquet"
    require_files([path])
    return pd.read_parquet(path)


def load_distractors(cfg, split):
    """Sabit çeldirici dosyasını yükler ve raporda kayıtlı sha256 ile doğrular (tüm modellerde aynı olmalı)."""
    import hashlib
    proc = cfg["paths"]["processed_dir"]
    require_files([f"{proc}/distractors_{split}.parquet", f"{proc}/{cfg['distractors']['hash_file']}"])
    d = pd.read_parquet(f"{proc}/distractors_{split}.parquet")
    rep = json.load(open(f"{proc}/{cfg['distractors']['hash_file']}", encoding="utf-8"))[split]
    h = hashlib.sha256("\n".join(d.passage).encode("utf-8")).hexdigest()
    assert h == rep["sha256"], f"{split} çeldirici dosyası değişmiş (sha256 uyuşmuyor)"
    assert len(d) == cfg["distractors"]["n_per_split"]
    return d.passage.tolist(), h


def build_pool(df, distractors=()):
    parts = [df.pos_text] + ([df.neg_text] if "neg_text" in df else []) + [pd.Series(list(distractors), dtype=object)]
    passages = pd.unique(pd.concat(parts, ignore_index=True))
    idx = {t: i for i, t in enumerate(passages)}
    pos_idx = df.pos_text.map(idx).to_numpy()
    return list(passages), pos_idx


def rank_metrics(scores, pos_idx, k):
    """scores: [n_query, n_pool]. Tek doğru pasaj: rank = 1 + kendisinden yüksek skorlu pasaj sayısı."""
    pos_scores = scores[np.arange(len(pos_idx)), pos_idx]
    rank = 1 + (scores > pos_scores[:, None]).sum(axis=1)
    hit = rank <= k
    return {"recall": hit.astype(float), "mrr": np.where(hit, 1.0 / rank, 0.0),
            "ndcg": np.where(hit, 1.0 / np.log2(rank + 1), 0.0)}


def summarize(m, mask=None):
    out = {}
    for name, v in m.items():
        v = v if mask is None else v[mask]
        out[name] = {"mean": float(v.mean()), "se": float(v.std(ddof=1) / np.sqrt(len(v)))}
    out["n_soru"] = int(len(v))
    return out


def load_model(cfg, device=None):
    from sentence_transformers import SentenceTransformer
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    m = SentenceTransformer(cfg["model"]["id"], revision=cfg["model"]["revision"], device=device)
    m.max_seq_length = cfg["model"]["max_seq_length"]
    return m


def encode_scores(model, cfg, queries, passages):
    bs = cfg["eval"]["batch_size"]
    q = model.encode(queries, prompt=cfg["model"]["query_prompt"], batch_size=bs,
                     normalize_embeddings=True, convert_to_numpy=True)
    p = model.encode(passages, batch_size=bs, normalize_embeddings=True, convert_to_numpy=True)
    return q @ p.T


def baseline_val(cfg):
    torch.manual_seed(cfg["seed"]); np.random.seed(cfg["seed"])
    df = load_split(cfg, "val")
    dist, dhash = load_distractors(cfg, "val")
    passages, pos_idx = build_pool(df, dist)
    qp = set(df.pos_text) | (set(df.neg_text) if "neg_text" in df else set())
    assert len(passages) == len(qp) + len(dist), "çeldirici ile soru pasajları çakışıyor"
    k = cfg["eval"]["k"]
    t0 = time.time()
    model = load_model(cfg)
    assert model.max_seq_length == cfg["model"]["max_seq_length"]
    prompt = cfg["model"]["query_prompt"]
    # kırpılma tanısı (tokenizer ile, kırpmasız uzunluk)
    tok = model.tokenizer
    plen = np.array([len(x) for x in tok(passages, add_special_tokens=True)["input_ids"]])
    qlen = np.array([len(x) for x in tok([prompt + q for q in df.query_text], add_special_tokens=True)["input_ids"]])
    scores = encode_scores(model, cfg, df.query_text.tolist(), passages)
    m = rank_metrics(scores, pos_idx, k)
    res = {
        "model": cfg["model"]["id"], "revision": cfg["model"]["revision"], "split": "val",
        "k": k, "max_seq_length": model.max_seq_length, "query_prompt": prompt,
        "havuz": {"soru": int(len(df)), "benzersiz_pasaj": int(len(passages)), "cekidirici": int(len(dist)),
                  "cekidirici_sha256": dhash, "soru_pasaji": int(len(passages) - len(dist)),
                  "benzersiz_pozitif": int(df.pos_text.nunique()), "benzersiz_negatif": int(df.neg_text.nunique()) if "neg_text" in df else 0},
        "kirpilma": {"pasaj_token_medyan": int(np.median(plen)), "pasaj_token_p99": int(np.percentile(plen, 99)),
                     "pasaj_token_max": int(plen.max()), "pasaj_>max_seq": float((plen > model.max_seq_length).mean()),
                     "sorgu(prompt dahil)_token_max": int(qlen.max())},
        "genel": summarize(m),
        "konu": {t: summarize(m, (df.topic == t).to_numpy()) for t in cfg["data"]["topics"]},
        "ortam": {"torch": torch.__version__, "cuda": torch.cuda.is_available(),
                  "device": str(model.device), "sure_sn": round(time.time() - t0, 1)},
    }
    import sentence_transformers, transformers
    res["ortam"].update(sentence_transformers=sentence_transformers.__version__, transformers=transformers.__version__)
    os.makedirs(cfg["eval"]["results_dir"], exist_ok=True)
    out = f"{cfg['eval']['results_dir']}/baseline_val_cekidiricili.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    cfg = load_config()
    stage = sys.argv[1] if len(sys.argv) > 1 else ""
    if stage == "baseline-val":
        baseline_val(cfg)
    else:
        raise SystemExit("kullanım: python evaluate.py baseline-val")
