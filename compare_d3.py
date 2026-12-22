"""Deney 3 — tüm sistemlerin ortak havuzda karşılaştırması (VALIDATION). Plan: config.yaml `compare_d3` (ölçümden önce yazıldı).
  EXPERIMENT=d3 python compare_d3.py     # sonuç results_d3/compare_val.json
Her tohum (42, 43, 44) için 8 model değerlendirilir; topluluklar (oracle, mean, routed, routed_plus_general) tohum İÇİNDE kurulur.
Soru başına nDCG@10 tohumlar üzerinden ortalanır (config: seed_averaging = per_query_mean_over_seeds); birincil testler (H1-H3)
bu ortalama vektörler üzerinde eşli bootstrap + Holm. Tohum-içi (eğitim) varyansı bootstrap GA'sına GİRMEZ; tohum tablosu ayrıca verilir.
Test bu betikte AÇILMAZ (load_split yalnız train/val ile çağrılır). Yeni eğitim yok. Çıktıda soru/cevap metni yok (yalnız sayılar).
"""
import json
import os
import sys
import time

os.environ["EXPERIMENT"] = "d3"
import numpy as np  # noqa: E402
import torch  # noqa: E402

from evaluate import build_pool, load_config, load_distractors, load_model, load_split, rank_metrics, summarize  # noqa: E402

SMOKE = os.environ.get("CMP_SMOKE") == "1"
cfg = load_config()
cc = cfg["compare_d3"]
assert cfg.get("experiment") == "d3" and cc["split_val"] == "val", "bu betik yalnız D3 val'i ölçer"
K = cfg["eval"]["k"]
TOPICS = list(cfg["data"]["topics"])
PROMPT, BS = cfg["model"]["query_prompt"], cfg["eval"]["batch_size"]
SEEDS = cc["train_d3"]["seeds"][:1] if SMOKE else cc["train_d3"]["seeds"]
ALPHA = cc["routed_plus_general_weight"]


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


def boot(a, b, n, seed, ci):
    """Eşli bootstrap (sorular yeniden örneklenir). fark = ortalama(a-b); GA yüzdelik; iki yönlü p = 2*min(P(<=0), P(>=0))."""
    d = a - b
    idx = np.random.RandomState(seed).randint(0, len(d), size=(n, len(d)))
    means = d[idx].mean(axis=1)
    lo, hi = np.percentile(means, [(1 - ci) / 2 * 100, (1 + ci) / 2 * 100])
    p = min(1.0, 2 * min((means <= 0).mean(), (means >= 0).mean()))
    return {"fark": float(d.mean()), "ci_alt": float(lo), "ci_ust": float(hi), "p": float(max(p, 1.0 / n)), "n": int(len(d))}


def holm(ps):
    order = np.argsort(ps)
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def main():
    t0 = time.time()
    torch.manual_seed(cfg["seed"]); np.random.seed(cfg["seed"])
    df = load_split(cfg, "val")
    dist, dhash = load_distractors(cfg, "val")
    if SMOKE:
        df, dist = df.head(40), list(dist)[:200]
    passages, pos_idx = build_pool(df, dist)
    topic_arr = df.topic.to_numpy()
    queries = df.query_text.tolist()
    n = len(df); rows = np.arange(n)

    base = load_model(cfg)
    qb, pb = enc(base, queries, True), enc(base, passages)
    S_base = qb @ pb.T
    tr = load_split(cfg, "train")
    if SMOKE:
        tr = tr.groupby("topic").head(30)
    qtr = enc(base, tr.query_text.tolist(), True)
    cent = np.stack([qtr[(tr.topic == t).to_numpy()].mean(axis=0) for t in TOPICS])
    cent /= np.linalg.norm(cent, axis=1, keepdims=True)
    route = (qb @ cent.T).argmax(axis=1)                 # yönlendirici baz model ile; tohumdan bağımsız
    true_idx = np.array([TOPICS.index(t) for t in topic_arr])
    M_base = rank_metrics(S_base, pos_idx, K)
    del base, S_base

    systems = cc["systems"]
    per_seed = {}                                        # sistem -> tohum -> metrik sözlüğü (soru başına dizilerle)
    for s in SEEDS:
        S = {}
        for name in ("general", "control"):
            m = load_ft(f"{name}_s{s}"); S[name] = enc(m, queries, True) @ enc(m, passages).T; del m
        E = []
        for t in TOPICS:
            m = load_ft(f"expert_{t}_s{s}"); E.append(enc(m, queries, True) @ enc(m, passages).T); del m
            torch.cuda.empty_cache() if torch.cuda.is_available() else None
        E = np.stack(E)
        S["expert_oracle"] = E[true_idx, rows]
        S["ensemble_mean"] = E.mean(axis=0)
        S["ensemble_routed"] = E[route, rows]
        S["routed_plus_general"] = ALPHA * S["ensemble_routed"] + (1 - ALPHA) * S["general"]
        del E
        for name in systems:
            if name != "baseline":
                per_seed.setdefault(name, {})[s] = rank_metrics(S[name], pos_idx, K)
        del S
        print(f"tohum {s} bitti ({time.time() - t0:.0f} sn)", flush=True)

    # tohum ortalaması: soru başına metrik vektörleri ortalanır
    avg = {"baseline": M_base}
    for name in systems:
        if name == "baseline":
            continue
        avg[name] = {k: np.mean([per_seed[name][s][k] for s in SEEDS], axis=0) for k in M_base}
    out = {"split": "val", "k": K, "tohumlar": SEEDS, "smoke": SMOKE,
           "havuz": {"soru": int(n), "benzersiz_pasaj": len(passages), "cekidirici": len(dist), "cekidirici_sha256": dhash},
           "yonlendirici": {"dogruluk": float((route == true_idx).mean()),
                            "konu_bazinda": {t: float((route[true_idx == i] == i).mean()) for i, t in enumerate(TOPICS)}},
           "sistemler_tohum_ortalamasi": {}, "tohum_tablosu": {}, "birincil": {}, "betimsel": {}, "tohum_basina_birincil_fark": {}}
    for s_ in systems:
        out["sistemler_tohum_ortalamasi"][s_] = {"genel": summarize(avg[s_]), "konu": {t: summarize(avg[s_], topic_arr == t) for t in TOPICS}}
        if s_ != "baseline":
            out["tohum_tablosu"][s_] = {str(s): float(per_seed[s_][s]["ndcg"].mean()) for s in SEEDS}
    out["tohum_tablosu"]["baseline"] = {"tek_olcum": float(M_base["ndcg"].mean())}

    bs = cc["bootstrap"]
    prim = cc["primary"]
    res = [boot(avg[p["a"]]["ndcg"], avg[p["b"]]["ndcg"], bs["n"], bs["seed"], bs["ci"]) for p in prim]
    adj = holm([r["p"] for r in res])
    margin = cc["practical_margin_ndcg"]
    for p, r, a in zip(prim, res, adj):
        r.update({"A": p["a"], "B": p["b"], "p_holm": float(a), "anlamli_holm_0.05": bool(a < cc["alpha"]),
                  "pratik_marj_asildi": bool(r["ci_alt"] > margin), "konu": {}})
        for t in TOPICS:
            mk = topic_arr == t
            r["konu"][t] = boot(avg[p["a"]]["ndcg"][mk], avg[p["b"]]["ndcg"][mk], bs["n"], bs["seed"], bs["ci"])
        r["tohum_basina_fark"] = {str(s): float((per_seed[p["a"]][s]["ndcg"] - per_seed[p["b"]][s]["ndcg"]).mean()) for s in SEEDS}
        out["birincil"][p["id"]] = r
    for pid, a, b in cc["descriptive_pairs"]:
        r = boot(avg[a]["ndcg"], avg[b]["ndcg"], bs["n"], bs["seed"], bs["ci"])
        r.update({"A": a, "B": b, "yorum": "betimsel (düzeltme yok)"})
        if a != "baseline" and b != "baseline":
            r["tohum_basina_fark"] = {str(s): float((per_seed[a][s]["ndcg"] - per_seed[b][s]["ndcg"]).mean()) for s in SEEDS}
        out["betimsel"][pid] = r
    out["sure_sn"] = round(time.time() - t0, 1)
    os.makedirs(cfg["eval"]["results_dir"], exist_ok=True)
    fn = cc["out_file_val"].replace(".json", "_smoke.json") if SMOKE else cc["out_file_val"]
    with open(f"{cfg['eval']['results_dir']}/{fn}", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    report(out)


def report(o):
    print("\n" + "=" * 96 + "\nDENEY 3 — VALIDATION KARŞILAŞTIRMASI (tohum ortalaması; test açılmadı)\n" + "=" * 96)
    h = o["havuz"]
    print(f"havuz: {h['benzersiz_pasaj']} pasaj, {h['soru']} soru | tohumlar {o['tohumlar']} | yönlendirici doğruluğu {o['yonlendirici']['dogruluk']:.3f}")
    print(f"\n{'sistem':<22}{'nDCG':>8}{'R@10':>8}{'MRR':>8}" + "".join(f"{t[:10]:>12}" for t in TOPICS) + "   tohum başına nDCG")
    for s, v in o["sistemler_tohum_ortalamasi"].items():
        ts = o["tohum_tablosu"][s]
        print(f"{s:<22}{v['genel']['ndcg']['mean']:>8.4f}{v['genel']['recall']['mean']:>8.4f}{v['genel']['mrr']['mean']:>8.4f}"
              + "".join(f"{v['konu'][t]['ndcg']['mean']:>12.4f}" for t in TOPICS) + "   " + " ".join(f"{x:.4f}" for x in ts.values()))
    print("\nBİRİNCİL (Holm, alfa=0.05 iki yonlu; pratik marj 0.01)")
    for k, r in o["birincil"].items():
        print(f"{k} {r['A']} - {r['B']}: {r['fark']:+.4f} [{r['ci_alt']:+.4f}, {r['ci_ust']:+.4f}] p={r['p']:.4f} p_holm={r['p_holm']:.4f} "
              f"anlamlı={r['anlamli_holm_0.05']} marj_aşıldı={r['pratik_marj_asildi']} | tohum farkları {r['tohum_basina_fark']}")
        print("      konu: " + " | ".join(f"{t[:10]} {x['fark']:+.3f} [{x['ci_alt']:+.3f},{x['ci_ust']:+.3f}]" for t, x in r["konu"].items()))
    print("\nBETİMSEL ÇİFTLER (düzeltmesiz)")
    for k, r in o["betimsel"].items():
        print(f"{k} {r['A']} - {r['B']}: {r['fark']:+.4f} [{r['ci_alt']:+.4f}, {r['ci_ust']:+.4f}]")


if __name__ == "__main__":
    main()
