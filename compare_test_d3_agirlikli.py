"""Deney 3C — D3 TESTİNDE AĞIRLIKLI ENSEMBLE (KEŞİFSEL, ikinci açılış). Plan: config.yaml `d3_agirlikli` (ölçümden önce yazıldı, DEĞİŞTİRİLMEZ).
Tek varyant: soft_raw = sum_k softmax(sims/T)_k * uzman_k skoru (T = 0,02; D2 val'den). Referanslar: general, expert_oracle, ensemble_mean,
ensemble_routed, routed_plus_general. Mantık compare_test_d3.py ile aynıdır (aynı havuz, tohumlar, yönlendirici).
Kapı: ortam TEST_APPROVED_D3 (D3 test kapısı) VE TEST_APPROVED_D3C = config d3_agirlikli.approved_by_user metninin ilk 10 karakteri. Çıktı varsa ÇALIŞMAZ.
  EXPERIMENT=d3 TEST_APPROVED_D3=2026-12-18 TEST_APPROVED_D3C=2026-12-21 python compare_test_d3_agirlikli.py
Çıktıda soru/cevap metni yok (yalnız sayılar).
"""
import json
import os
import time

os.environ["EXPERIMENT"] = "d3"
import numpy as np  # noqa: E402
import torch  # noqa: E402

from evaluate import build_pool, load_config, load_distractors, load_model, load_split, rank_metrics, summarize  # noqa: E402

cfg = load_config()
cc = cfg["compare_d3"]; ac = cfg["d3_agirlikli"]
assert cfg.get("experiment") == "d3" and ac["split"] == "test", "bu betik yalnız D3 testi içindir (EXPERIMENT=d3)"
ap = ac.get("approved_by_user")
assert ap and os.environ.get("TEST_APPROVED_D3C") == str(ap)[:10], "Deney 3C onayı yok/uyuşmuyor (TEST_APPROVED_D3C): test AÇILMAZ"
OUT = f"{cfg['eval']['results_dir']}/{ac['out_file']}"
assert not os.path.exists(OUT), f"{OUT} zaten var: tekrar çalıştırılmaz"
K = cfg["eval"]["k"]
TOPICS = list(cfg["data"]["topics"])
PROMPT, BS = cfg["model"]["query_prompt"], cfg["eval"]["batch_size"]
SEEDS = cc["train_d3"]["seeds"]
ALPHA = cc["routed_plus_general_weight"]
T_SOFT = ac["soft_T"]
REFS = ac["references"]
SYSTEMS = REFS + [ac["variant"]]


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


def softmax(x, T):
    z = x / T
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def boot(a, b, n, seed, ci):
    """Eşli bootstrap (sorular yeniden örneklenir). fark = ortalama(a-b); GA yüzdelik; iki yönlü p = 2*min(P(<=0), P(>=0))."""
    d = a - b
    idx = np.random.RandomState(seed).randint(0, len(d), size=(n, len(d)))
    means = d[idx].mean(axis=1)
    lo, hi = np.percentile(means, [(1 - ci) / 2 * 100, (1 + ci) / 2 * 100])
    p = min(1.0, 2 * min((means <= 0).mean(), (means >= 0).mean()))
    return {"fark": float(d.mean()), "ci_alt": float(lo), "ci_ust": float(hi), "p": float(max(p, 1.0 / n)), "n": int(len(d))}


def main():
    t0 = time.time()
    torch.manual_seed(cfg["seed"]); np.random.seed(cfg["seed"])
    df = load_split(cfg, "test")
    dist, dhash = load_distractors(cfg, "test")
    assert len(df) == ac["n_expected"]["soru"] and len(dist) == ac["n_expected"]["cekidirici"], "test boyutu ön kayıtla uyuşmuyor"
    passages, pos_idx = build_pool(df, dist)
    topic_arr = df.topic.to_numpy()
    queries = df.query_text.tolist()
    n = len(df); rows = np.arange(n)

    base = load_model(cfg)
    qb = enc(base, queries, True)
    tr = load_split(cfg, "train")
    qtr = enc(base, tr.query_text.tolist(), True)
    cent = np.stack([qtr[(tr.topic == t).to_numpy()].mean(axis=0) for t in TOPICS])
    cent /= np.linalg.norm(cent, axis=1, keepdims=True)
    sims = qb @ cent.T                                    # [soru, konu]; yönlendirici ile aynı
    route = sims.argmax(axis=1)
    true_idx = np.array([TOPICS.index(t) for t in topic_arr])
    w = softmax(sims, T_SOFT)                             # [soru, konu]
    wstat = {"ortalama_maks_agirlik": float(w.max(axis=1).mean()), "dogru_konuya_ortalama_agirlik": float(w[rows, true_idx].mean())}
    del base

    per_seed = {}
    for s in SEEDS:
        S = {}
        m = load_ft(f"general_s{s}"); S["general"] = enc(m, queries, True) @ enc(m, passages).T; del m
        E = []
        for t in TOPICS:
            m = load_ft(f"expert_{t}_s{s}"); E.append(enc(m, queries, True) @ enc(m, passages).T); del m
            torch.cuda.empty_cache() if torch.cuda.is_available() else None
        E = np.stack(E)                                   # [uzman, soru, pasaj]
        S["expert_oracle"] = E[true_idx, rows]
        S["ensemble_mean"] = E.mean(axis=0)
        S["ensemble_routed"] = E[route, rows]
        S["routed_plus_general"] = ALPHA * S["ensemble_routed"] + (1 - ALPHA) * S["general"]
        S[ac["variant"]] = np.einsum("qk,kqp->qp", w, E)
        del E
        for name in SYSTEMS:
            per_seed.setdefault(name, {})[s] = rank_metrics(S[name], pos_idx, K)
        del S
        print(f"tohum {s} bitti ({time.time() - t0:.0f} sn)", flush=True)

    avg = {name: {k: np.mean([per_seed[name][s][k] for s in SEEDS], axis=0) for k in per_seed[name][SEEDS[0]]} for name in SYSTEMS}
    out = {"split": "test", "k": K, "tohumlar": SEEDS, "soft_T": T_SOFT, "durum": "KEŞİFSEL (D3 testi ikinci kez açıldı; Holm ailesine eklenmez)",
           "havuz": {"soru": int(n), "benzersiz_pasaj": len(passages), "cekidirici": len(dist), "cekidirici_sha256": dhash},
           "yonlendirici_dogruluk": float((route == true_idx).mean()), "agirlik_istatistikleri": wstat,
           "sistemler_tohum_ortalamasi": {}, "tohum_tablosu": {}, "betimsel": {}, "tutarlilik": {}}
    for s_ in SYSTEMS:
        out["sistemler_tohum_ortalamasi"][s_] = {"genel": summarize(avg[s_]), "konu": {t: summarize(avg[s_], topic_arr == t) for t in TOPICS}}
        out["tohum_tablosu"][s_] = {str(s): float(per_seed[s_][s]["ndcg"].mean()) for s in SEEDS}

    # tutarlılık: referanslar ilk D3 test sonucuyla uyuşmalı (yalnız kayıtlı sayılar okunur)
    old = json.load(open(f"{cfg['eval']['results_dir']}/{cfg['test_d3']['out_file']}", encoding="utf-8"))["sistemler_tohum_ortalamasi"]
    for name in REFS:
        a, b = out["sistemler_tohum_ortalamasi"][name]["genel"]["ndcg"]["mean"], old[name]["genel"]["ndcg"]["mean"]
        out["tutarlilik"][name] = {"yeni": a, "ilk_test": b, "fark": a - b, "uyumlu": bool(abs(a - b) <= ac["consistency_tol"])}

    bs = ac["bootstrap"]
    for a, b in ac["pairs"]:
        r = boot(avg[a]["ndcg"], avg[b]["ndcg"], bs["n"], bs["seed"], bs["ci"])
        r.update({"A": a, "B": b, "yorum": "betimsel/keşifsel (düzeltme yok)", "pratik_marj_asildi": bool(r["ci_alt"] > ac["practical_margin_ndcg"]),
                  "konu": {t: boot(avg[a]["ndcg"][topic_arr == t], avg[b]["ndcg"][topic_arr == t], bs["n"], bs["seed"], bs["ci"]) for t in TOPICS},
                  "tohum_basina_fark": {str(s): float((per_seed[a][s]["ndcg"] - per_seed[b][s]["ndcg"]).mean()) for s in SEEDS}})
        out["betimsel"][f"{a}-{b}"] = r
    out["sure_sn"] = round(time.time() - t0, 1)
    os.makedirs(cfg["eval"]["results_dir"], exist_ok=True)
    with open(OUT, "x", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    report(out)


def report(o):
    print("\n" + "=" * 96 + "\nDENEY 3C — AĞIRLIKLI ENSEMBLE, D3 TESTİ (KEŞİFSEL; tohum ortalaması)\n" + "=" * 96)
    h = o["havuz"]
    print(f"havuz: {h['benzersiz_pasaj']} pasaj, {h['soru']} soru | tohumlar {o['tohumlar']} | T={o['soft_T']} | yönlendirici doğruluğu {o['yonlendirici_dogruluk']:.3f}")
    print(f"ağırlık: ortalama maks {o['agirlik_istatistikleri']['ortalama_maks_agirlik']:.3f}, doğru konuya {o['agirlik_istatistikleri']['dogru_konuya_ortalama_agirlik']:.3f}")
    print(f"\n{'sistem':<22}{'nDCG':>8}{'R@10':>8}{'MRR':>8}" + "".join(f"{t[:10]:>12}" for t in TOPICS) + "   tohum başına nDCG")
    for s, v in o["sistemler_tohum_ortalamasi"].items():
        ts = o["tohum_tablosu"][s]
        print(f"{s:<22}{v['genel']['ndcg']['mean']:>8.4f}{v['genel']['recall']['mean']:>8.4f}{v['genel']['mrr']['mean']:>8.4f}"
              + "".join(f"{v['konu'][t]['ndcg']['mean']:>12.4f}" for t in TOPICS) + "   " + " ".join(f"{x:.4f}" for x in ts.values()))
    print("\nTUTARLILIK (ilk D3 testiyle)")
    for k, r in o["tutarlilik"].items():
        print(f"{k:<22} yeni {r['yeni']:.4f} | ilk {r['ilk_test']:.4f} | fark {r['fark']:+.4f} | uyumlu={r['uyumlu']}")
    print("\nBETİMSEL/KEŞİFSEL ÇİFTLER (düzeltmesiz)")
    for k, r in o["betimsel"].items():
        print(f"{k}: {r['fark']:+.4f} [{r['ci_alt']:+.4f}, {r['ci_ust']:+.4f}] marj_aşıldı={r['pratik_marj_asildi']} | tohum farkları {r['tohum_basina_fark']}")
        print("      konu: " + " | ".join(f"{t[:10]} {x['fark']:+.3f} [{x['ci_alt']:+.3f},{x['ci_ust']:+.3f}]" for t, x in r["konu"].items()))


if __name__ == "__main__":
    main()
