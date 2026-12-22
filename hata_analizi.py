"""D3 hata analizi (config.yaml `hata_analizi`, ön kayıtlı). Yalnız TRAIN ve VAL okunur; TEST okunmaz; eğitim yok.
İlk çalıştırma: otomatik ölçümler + kör etiketleme dosyası (etiketleme.xlsx).
Etiketler doldurulup AYNI komut yeniden çalıştırılınca: etiket sayımları (model yeniden yüklenmez, dosyanın üzerine yazılmaz).
Ekrana soru/cevap METNİ yazılmaz (sağlık verisi); metin yalnız etiketleme.xlsx içindedir.
"""
import json
import math
import os
import random
import re

os.environ["EXPERIMENT"] = "d3"

LETTERS = "ABCD"
BAD_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")   # Excel'in kabul etmediği denetim karakterleri
CATS = ["soru belirsiz", "altın cevap şablon", "altın cevap uygun değil", "başka cevap da uygun", "model hatası", "etiketlenmedi/hatalı giriş"]


def pick(ranks, topics, n_wrong, n_correct, k, seed):
    """Konulara dengeli, rastgele: k dışındakiler (hatalı) ve k içindekiler (doğru). Dönen liste karışık sıradadır."""
    rng = random.Random(seed)
    names = sorted(set(topics))
    out = []
    for group, n, ok in (("hatali", n_wrong, lambda r: r > k), ("dogru", n_correct, lambda r: r <= k)):
        pools = {t: [i for i, r in enumerate(ranks) if topics[i] == t and ok(r)] for t in names}
        for t in names:
            rng.shuffle(pools[t])
        got = 0
        while got < n and any(pools.values()):
            for t in names:
                if got < n and pools[t]:
                    out.append((pools[t].pop(), group))
                    got += 1
    rng.shuffle(out)
    return out


def parse_letters(v):
    """'AC', 'a, c' -> {'A','C'}; 'YOK' veya '-' -> boş küme; boş/anlaşılmaz -> None."""
    s = str(v or "").upper().replace(",", "").replace(" ", "")
    if s in ("YOK", "-"):
        return set()
    return set(s) if s and set(s) <= set(LETTERS) else None


def categorize(gold, acceptable, state, template):
    acc, tpl = parse_letters(acceptable), parse_letters(template) if str(template or "").strip() else set()
    st = str(state or "").strip().upper().replace("İ", "I")
    if st == "BELIRSIZ":
        return CATS[0]
    if st != "NET" or acc is None or tpl is None:
        return CATS[5]
    if gold in tpl:
        return CATS[1]
    if gold not in acc:
        return CATS[2]
    return CATS[3] if acc - {gold} else CATS[4]


def wilson(x, n):
    if n == 0:
        return (0.0, 0.0)
    z, p = 1.96, x / n
    d = 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def tally(xlsx, key_path, out_path):
    from openpyxl import load_workbook
    ws = load_workbook(xlsx, data_only=True)["etiket"]
    key = json.load(open(key_path, encoding="utf-8"))
    res = {g: {c: 0 for c in CATS} for g in ("hatali", "dogru")}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        k = key[str(int(row[0]))]
        res[k["grup"]][categorize(k["altin"], row[6], row[7], row[8])] += 1
    labelled = sum(v for g in res.values() for c, v in g.items() if c != CATS[5])
    if labelled == 0:
        print("\nHenüz etiket yok. Dosyayı doldurup aynı hücreyi yeniden çalıştır.")
        return
    print("\n=== ETİKET SAYIMLARI ===")
    for g, counts in res.items():
        n = sum(counts.values()) - counts[CATS[5]]
        print(f"\n[{g}] etiketli {n}, etiketlenmemiş/hatalı giriş {counts[CATS[5]]}")
        for c in CATS[:5]:
            lo, hi = wilson(counts[c], n)
            print(f"  {c:26s} {counts[c]:3d}  %{100 * counts[c] / max(n, 1):.0f}  (%95: {100 * lo:.0f}-{100 * hi:.0f})")
    w = res["hatali"]
    n = sum(w.values()) - w[CATS[5]]
    groups = {"veri": w[CATS[0]] + w[CATS[1]] + w[CATS[2]], "ölçüm": w[CATS[3]], "model": w[CATS[4]]}
    top = max(groups, key=groups.get)
    verdict = f"baskın: {top}" if n and groups[top] / n > 0.5 else "karışık"
    print("\nHatalı grupta:", {k_: f"{v}/{n}" for k_, v in groups.items()}, "->", verdict)
    if w[CATS[5]]:
        print("UYARI: eksik etiket var; sonuç geçici.")
    json.dump({"sayim": res, "hatali_gruplar": groups, "karar": verdict}, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def compute(cfg, hc, out_dir):
    import numpy as np
    import torch
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    from openpyxl.worksheet.datavalidation import DataValidation
    from sentence_transformers import SentenceTransformer

    from evaluate import build_pool, load_distractors, load_model, load_split

    PROMPT, BS = cfg["model"]["query_prompt"], cfg["eval"]["batch_size"]
    K = cfg["eval"]["k"]
    assert hc["split"] == "val"
    val = load_split(cfg, "val")
    train = load_split(cfg, "train")
    train = train.groupby("topic").sample(n=hc["train_sample_per_topic"], random_state=hc["sample_seed"]).reset_index(drop=True)
    dist, _ = load_distractors(cfg, "val")
    sets = {}
    for name, df in (("val", val), ("train", train)):
        passages, pos_idx = build_pool(df[["pos_text"]], dist)
        sets[name] = (df, passages, np.asarray(pos_idx))
        print(f"{name}: {len(df)} soru, havuz {len(passages)} pasaj")

    def load_general(seed):
        path = f"{cfg['paths']['models_dir']}/general_s{seed}/best"
        assert os.path.isdir(path), f"model yok: {path}"
        m = SentenceTransformer(path, device="cuda" if torch.cuda.is_available() else "cpu")
        m.max_seq_length = cfg["model"]["max_seq_length"]
        return m

    def score(model, df, passages):
        q = model.encode(df.query_text.tolist(), batch_size=BS, normalize_embeddings=True, convert_to_numpy=True, prompt=PROMPT)
        p = model.encode(passages, batch_size=BS, normalize_embeddings=True, convert_to_numpy=True)
        return q @ p.T

    def ranks_of(S, pos_idx):
        return 1 + (S > S[np.arange(len(pos_idx)), pos_idx][:, None]).sum(axis=1)

    def stats(r):
        return {"recall@1": float((r <= 1).mean()), "recall@10": float((r <= 10).mean()), "recall@100": float((r <= 100).mean()),
                "ndcg@10": float(np.where(r <= 10, 1 / np.log2(r + 1), 0).mean()), "sira_medyan": float(np.median(r))}

    metrics, S_ex = {}, None
    runs = [("baseline", None)] + [(f"general_s{s}", s) for s in hc["seeds_for_metrics"]]
    for run_name, seed in runs:
        model = load_model(cfg) if seed is None else load_general(seed)
        for split, (df, passages, pos_idx) in sets.items():
            S = score(model, df, passages)
            r = ranks_of(S, pos_idx)
            metrics.setdefault(run_name, {})[split] = stats(r)
            if split == "val":
                metrics[run_name]["val_konu"] = {t: stats(r[(df.topic == t).to_numpy()]) for t in sorted(df.topic.unique())}
                if seed == hc["model_seed_for_examples"]:
                    S_ex, r_ex = S, r
        del model
        print(run_name, "bitti", flush=True)
    assert S_ex is not None

    df, passages, pos_idx = sets["val"]
    items = pick(r_ex.tolist(), df.topic.tolist(), hc["n_wrong"], hc["n_correct"], K, hc["sample_seed"])
    rng = random.Random(hc["sample_seed"])
    wb = Workbook()
    ws = wb.active
    ws.title = "etiket"
    ws.append(["No", "Soru", "Cevap A", "Cevap B", "Cevap C", "Cevap D",
               "Uygun cevaplar (ör. AC; hiçbiri: YOK)", "Soru (NET / BELIRSIZ)", "Şablon cevaplar (yoksa boş)"])
    key = {}
    for no, (i, group) in enumerate(items, start=1):
        gold = int(pos_idx[i])
        others = [int(j) for j in np.argsort(-S_ex[i])[:10] if int(j) != gold][:hc["n_candidates_from_model"]]
        cand = [gold] + others
        rng.shuffle(cand)
        texts = [df.query_text.iloc[i]] + [passages[j] for j in cand]
        ws.append([no] + [BAD_CHARS.sub(" ", str(x)) for x in texts] + [None, None, None])
        for c in range(2, 7):
            ws.cell(no + 1, c).data_type = "s"      # '=' ile başlayan metin formül sayılmasın
        key[str(no)] = {"grup": group, "altin": LETTERS[cand.index(gold)], "konu": df.topic.iloc[i], "sira": int(r_ex[i])}
    for col, width in zip("ABCDEFGHI", (5, 40, 45, 45, 45, 45, 18, 16, 18)):
        ws.column_dimensions[col].width = width
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    for cell in ws[1]:
        cell.font = Font(bold=True)
    ws.freeze_panes = "C2"
    dv = DataValidation(type="list", formula1='"NET,BELIRSIZ"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"H2:H{len(items) + 1}")
    wb.save(f"{out_dir}/etiketleme.xlsx")
    json.dump(key, open(f"{out_dir}/anahtar_ACMA.json", "w", encoding="utf-8"), ensure_ascii=False)
    n_miss = sum(1 for r in r_ex if r > K)
    json.dump({"olcumler": metrics, "val_hatali_soru_s42": int(n_miss), "secilen": len(items)},
              open(f"{out_dir}/otomatik.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def report(path):
    d = json.load(open(path, encoding="utf-8"))
    m = d["olcumler"]
    print("\n=== OTOMATİK ÖLÇÜMLER ===")
    print(f"{'model':14s}{'küme':7s}{'R@1':>7s}{'R@10':>7s}{'R@100':>7s}{'nDCG@10':>9s}{'sıra med.':>10s}")
    for name, v in m.items():
        for split in ("train", "val"):
            s = v[split]
            print(f"{name:14s}{split:7s}{s['recall@1']:7.3f}{s['recall@10']:7.3f}{s['recall@100']:7.3f}{s['ndcg@10']:9.4f}{s['sira_medyan']:10.0f}")
    print("\nKonu bazında val (general_s42): R@10 / R@100 / nDCG@10")
    for t, s in m["general_s42"]["val_konu"].items():
        print(f"  {t:16s}{s['recall@10']:.3f} / {s['recall@100']:.3f} / {s['ndcg@10']:.4f}")
    print(f"\nval'de ilk 10 dışı (general_s42): {d['val_hatali_soru_s42']} soru; etiketlemeye seçilen: {d['secilen']}")


def main():
    from evaluate import load_config
    cfg = load_config()
    assert cfg.get("experiment") == "d3"
    hc = cfg["hata_analizi"]
    out = hc["output_dir"]
    os.makedirs(out, exist_ok=True)
    auto, xlsx = f"{out}/otomatik.json", f"{out}/etiketleme.xlsx"
    if not os.path.exists(auto):
        assert not os.path.exists(xlsx), "etiketleme.xlsx var ama otomatik.json yok; etiketlerin silinmemesi için durdu"
        compute(cfg, hc, out)
    report(auto)
    tally(xlsx, f"{out}/anahtar_ACMA.json", f"{out}/etiket_sonuc.json")
    print(f"\nEtiketleme dosyası: {os.path.abspath(xlsx)}")


if __name__ == "__main__":
    main()
