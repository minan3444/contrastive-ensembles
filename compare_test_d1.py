"""Deney 1 — TEST DEĞERLENDİRMESİ (tek sefer; kullanıcı onayı 18 Aralık: "Evet, Deney 1").
Plan: config.yaml `test_d1` (test'ten ÖNCE yazıldı). Mantık compare_test.py (Deney 2) ile aynıdır; yalnız D1 yolları/modelleri.
  python compare_test_d1.py   # sonuç results/compare_test_d1.json (zaten varsa ÇALIŞMAZ: test ikinci kez açılmaz)
"""
import json
import os
import time

os.environ.pop("EXPERIMENT", None)   # Deney 1 yolları (models/, results/, data/processed/)
os.environ["TEST_APPROVED_D1"] = "2026-12-18"
import numpy as np  # noqa: E402
import torch  # noqa: E402

from evaluate import build_pool, load_config, load_distractors, load_model, load_split, rank_metrics, summarize  # noqa: E402

cfg = load_config()
tc = cfg["test_d1"]; cc = {"systems": tc["systems"]}
assert cfg.get("experiment") is None and tc["split"] == "test" and tc.get("approved_by_user"), "test onayı config'te yazılı değil"
cc["bootstrap"] = tc["bootstrap"]; cc["out_file"] = tc["out_file"]
OUT = f"{cfg['eval']['results_dir']}/{cc['out_file']}"
assert not os.path.exists(OUT), f"{OUT} zaten var: test ikinci kez açılmaz"
K = cfg["eval"]["k"]
TOPICS = list(cfg["data"]["topics"])
PROMPT = cfg["model"]["query_prompt"]
BS = cfg["eval"]["batch_size"]


def enc(model, texts, query=False):
    kw = {"prompt": PROMPT} if query else {}
    return model.encode(texts, batch_size=BS, normalize_embeddings=True, convert_to_numpy=True, **kw)


def load_ft(name):
    from sentence_transformers import SentenceTransformer
    path = f"{cfg['paths']['models_dir']}/{name}/best"
    assert os.path.isdir(path), f"model yok: {path}"
    m = SentenceTransformer(path, device="cuda" if torch.cuda.is_available() else "cpu")
    m.max_seq_length = cfg["model"]["max_seq_length"]
    return m


def boot_ci(a, b, rng_seed, n, ci):
    """Eşli bootstrap: a ve b aynı sorular için nDCG vektörleri; fark = ortalama(a - b)."""
    d = a - b
    rng = np.random.RandomState(rng_seed)
    idx = rng.randint(0, len(d), size=(n, len(d)))
    means = d[idx].mean(axis=1)
    lo, hi = np.percentile(means, [(1 - ci) / 2 * 100, (1 + ci) / 2 * 100])
    return {"fark": float(d.mean()), "ci_alt": float(lo), "ci_ust": float(hi), "n": int(len(d)),
            "yorum": "fark var" if (lo > 0 or hi < 0) else "fark kanıtlanamadı"}


def main():
    t0 = time.time()
    torch.manual_seed(cfg["seed"]); np.random.seed(cfg["seed"])
    df = load_split(cfg, "test")
    dist, dhash = load_distractors(cfg, "test")
    passages, pos_idx = build_pool(df, dist)
    topic_arr = df.topic.to_numpy()
    queries = df.query_text.tolist()
    n = len(df)
    assert n == tc["n_expected"]["soru"] and len(dist) == tc["n_expected"]["cekidirici"], (n, len(dist))

    # --- puan matrisleri ---
    S = {}
    base = load_model(cfg)
    qb, pb = enc(base, queries, True), enc(base, passages)
    S["baseline"] = qb @ pb.T
    # yönlendirici: baz model gömmeleriyle train sorularının konu merkezleri
    tr = load_split(cfg, "train")
    qtr = enc(base, tr.query_text.tolist(), True)
    cent = np.stack([qtr[(tr.topic == t).to_numpy()].mean(axis=0) for t in TOPICS])
    cent /= np.linalg.norm(cent, axis=1, keepdims=True)
    route = np.argmax(qb @ cent.T, axis=1)                       # val sorusu -> uzman indeksi
    true_idx = np.array([TOPICS.index(t) for t in topic_arr])
    del base
    for name in ["general", "control"]:
        m = load_ft(name); S[name] = enc(m, queries, True) @ enc(m, passages).T; del m
    E = []
    for t in TOPICS:
        m = load_ft(f"expert_{t}"); E.append(enc(m, queries, True) @ enc(m, passages).T); del m
        torch.cuda.empty_cache() if torch.cuda.is_available() else None
    E = np.stack(E)                                              # [uzman, soru, pasaj]
    rows = np.arange(n)
    S["expert_oracle"] = E[true_idx, rows]                       # her soru kendi konusunun uzmanıyla
    S["ensemble_mean"] = E.mean(axis=0)
    S["ensemble_routed"] = E[route, rows]

    # --- metrikler ---
    M = {s: rank_metrics(S[s], pos_idx, K) for s in cc["systems"]}
    out = {"split": "test", "k": K, "havuz": {"soru": int(n), "benzersiz_pasaj": len(passages), "cekidirici": len(dist), "cekidirici_sha256": dhash},
           "yonlendirici": {"dogruluk": float((route == true_idx).mean()),
                            "konu_bazinda_dogruluk": {t: float((route[true_idx == i] == i).mean()) for i, t in enumerate(TOPICS)},
                            "karisiklik[gercek][secilen]": {t: {TOPICS[j]: int(((true_idx == i) & (route == j)).sum()) for j in range(len(TOPICS))} for i, t in enumerate(TOPICS)}},
           "sistemler": {}, "tek_uzman_kendi_konusunda": {}, "karsilastirma": {}}
    for s in cc["systems"]:
        out["sistemler"][s] = {"genel": summarize(M[s]), "konu": {t: summarize(M[s], topic_arr == t) for t in TOPICS}}
    # her uzman, her konunun sorularında (yalnız bilgi amaçlı: uzman kendi dışındaki konuda nasıl?)
    for i, t in enumerate(TOPICS):
        mm = rank_metrics(E[i], pos_idx, K)
        out["tek_uzman_kendi_konusunda"][f"expert_{t}"] = {u: summarize(mm, topic_arr == u)["ndcg"]["mean"] for u in TOPICS}

    # --- eşli bootstrap ---
    bs = cc["bootstrap"]
    pairs = [("K1", "expert_oracle", "general"), ("K2", "expert_oracle", "control"), ("K3", "ensemble_mean", "general"),
             ("K4", "ensemble_routed", "general"), ("K5", "general", "baseline"), ("K6", "general", "control"),
             ("K7", "ensemble_mean", "expert_oracle"), ("K8", "ensemble_routed", "expert_oracle")] + [tuple(p) for p in tc["extra_pairs"]]
    for kid, a, b in pairs:
        r = {"A": a, "B": b, "genel": boot_ci(M[a]["ndcg"], M[b]["ndcg"], bs["seed"], bs["n"], bs["ci"]), "konu": {}}
        for t in TOPICS:
            mk = topic_arr == t
            r["konu"][t] = boot_ci(M[a]["ndcg"][mk], M[b]["ndcg"][mk], bs["seed"], bs["n"], bs["ci"])
        out["karsilastirma"][kid] = r
    out["sure_sn"] = round(time.time() - t0, 1)
    os.makedirs(cfg["eval"]["results_dir"], exist_ok=True)
    with open(OUT, "x", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    report(out)


def report(o):
    print("\n" + "=" * 92 + "\nDENEY 1 — TEST KARŞILAŞTIRMASI (tek sefer)\n" + "=" * 92)
    print(f"havuz: {o['havuz']['benzersiz_pasaj']} pasaj, {o['havuz']['soru']} soru | yönlendirici doğruluğu: {o['yonlendirici']['dogruluk']:.3f}  {o['yonlendirici']['konu_bazinda_dogruluk']}")
    hdr = f"{'sistem':<18}{'GENEL':>9}" + "".join(f"{t[:14]:>16}" for t in TOPICS)
    print("\nnDCG@10 (SE ~0.01–0.02)\n" + hdr)
    for s, v in o["sistemler"].items():
        print(f"{s:<18}{v['genel']['ndcg']['mean']:>9.4f}" + "".join(f"{v['konu'][t]['ndcg']['mean']:>16.4f}" for t in TOPICS))
    print("\nRecall@10 / MRR@10 (genel)")
    for s, v in o["sistemler"].items():
        print(f"{s:<18} R@10 {v['genel']['recall']['mean']:.4f} | MRR@10 {v['genel']['mrr']['mean']:.4f}")
    print("\nFARKLAR (nDCG@10, A - B, %95 eşli bootstrap)")
    for kid, r in o["karsilastirma"].items():
        g = r["genel"]
        print(f"{kid} {r['A']} - {r['B']}: {g['fark']:+.4f} [{g['ci_alt']:+.4f}, {g['ci_ust']:+.4f}] {g['yorum']}")
        print("      konu: " + " | ".join(f"{t[:10]} {x['fark']:+.3f} [{x['ci_alt']:+.3f},{x['ci_ust']:+.3f}]" for t, x in r["konu"].items()))


if __name__ == "__main__":
    main()
