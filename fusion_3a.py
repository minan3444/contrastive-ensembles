"""Deney 3A — eğitimsiz birleştirme varyantları (VALIDATION). Plan: config.yaml `compare_d3a` (ölçümden önce yazıldı).
  python fusion_3a.py      # D2'nin 5 modeli + val; sonuç results_d3/fusion_val.json
Test bu betikte AÇILMAZ (load_split yalnız train/val ile çağrılır). Yeni eğitim yok.
"""
import json
import os
import time

import numpy as np
import torch

import compare as C  # EXPERIMENT=d2 ayarlar; enc, load_ft, boot_ci yeniden kullanılır
from evaluate import build_pool, load_config, load_distractors, load_model, load_split, rank_metrics, summarize

cfg = C.cfg
cd = cfg["compare_d3a"]
assert cd["split"] == "val" and cd["experiment"] == "d2"
K, TOPICS = C.K, C.TOPICS
OUT_DIR = "results_d3"


def zscore(S):
    return (S - S.mean(axis=1, keepdims=True)) / (S.std(axis=1, keepdims=True) + 1e-9)


def softmax(x, T):
    z = x / T
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def weight_avg_model():
    ms = [C.load_ft(f"expert_{t}") for t in TOPICS]
    sds = [m.state_dict() for m in ms]
    avg = {}
    for k, v in sds[0].items():
        avg[k] = torch.stack([s[k].float() for s in sds]).mean(0).to(v.dtype) if v.is_floating_point() else v
    ms[0].load_state_dict(avg)
    m = ms[0]
    del ms[1:], sds
    return m


def main():
    t0 = time.time()
    torch.manual_seed(cfg["seed"]); np.random.seed(cfg["seed"])
    df = load_split(cfg, "val")
    dist, dhash = load_distractors(cfg, "val")
    passages, pos_idx = build_pool(df, dist)
    topic_arr = df.topic.to_numpy()
    queries = df.query_text.tolist()
    n = len(df)
    rows = np.arange(n)

    S = {}
    base = load_model(cfg)
    qb, pb = C.enc(base, queries, True), C.enc(base, passages)
    S["baseline"] = qb @ pb.T
    tr = load_split(cfg, "train")
    qtr = C.enc(base, tr.query_text.tolist(), True)
    cent = np.stack([qtr[(tr.topic == t).to_numpy()].mean(axis=0) for t in TOPICS])
    cent /= np.linalg.norm(cent, axis=1, keepdims=True)
    sims = qb @ cent.T                                            # [soru, konu]
    route = sims.argmax(axis=1)
    true_idx = np.array([TOPICS.index(t) for t in topic_arr])
    del base
    for name in ["general", "control"]:
        m = C.load_ft(name); S[name] = C.enc(m, queries, True) @ C.enc(m, passages).T; del m
    E = []
    for t in TOPICS:
        m = C.load_ft(f"expert_{t}"); E.append(C.enc(m, queries, True) @ C.enc(m, passages).T); del m
        torch.cuda.empty_cache() if torch.cuda.is_available() else None
    E = np.stack(E)                                               # [uzman, soru, pasaj]
    S["expert_oracle"] = E[true_idx, rows]
    S["ensemble_mean"] = E.mean(axis=0)
    S["ensemble_routed"] = E[route, rows]

    # --- yeni varyantlar ---
    Ez = np.stack([zscore(e) for e in E])
    S["mean_z"] = Ez.mean(axis=0)
    wstats = {}
    for T in cd["soft_T"]:
        w = softmax(sims, T)                                      # [soru, konu]
        wstats[str(T)] = {"ortalama_maks_agirlik": float(w.max(axis=1).mean()),
                          "dogru_konuya_ortalama_agirlik": float(w[rows, true_idx].mean())}
        S[f"soft_raw_{T}"] = np.einsum("qk,kqp->qp", w, E)
        S[f"soft_z_{T}"] = np.einsum("qk,kqp->qp", w, Ez)
    top2 = np.argsort(-sims, axis=1)[:, :2]
    S["top2_mean_raw"] = (E[top2[:, 0], rows] + E[top2[:, 1], rows]) / 2
    a = cd["general_mix_weight"]
    S["routed_plus_general"] = a * S["ensemble_routed"] + (1 - a) * S["general"]
    del E, Ez
    m = weight_avg_model(); S["weight_avg"] = C.enc(m, queries, True) @ C.enc(m, passages).T; del m

    names = cd["references"] + cd["variants"]
    M = {s: rank_metrics(S[s], pos_idx, K) for s in names}
    out = {"split": "val", "k": K, "havuz": {"soru": int(n), "benzersiz_pasaj": len(passages), "cekidirici_sha256": dhash},
           "yonlendirici_dogruluk": float((route == true_idx).mean()), "top2_icinde_dogru_konu": float((top2 == true_idx[:, None]).any(axis=1).mean()),
           "agirlik_istatistikleri": wstats, "sistemler": {}, "secim": {}, "karsilastirma": {}}
    for s in names:
        out["sistemler"][s] = {"genel": summarize(M[s]), "konu": {t: summarize(M[s], topic_arr == t) for t in TOPICS}}
    best = max(cd["variants"], key=lambda v: (out["sistemler"][v]["genel"]["ndcg"]["mean"], -cd["variants"].index(v)))
    out["secim"] = {"kural": "yeni 10 varyant arasında val nDCG@10 en yüksek; eşitlikte listedeki ilk", "birincil_varyant": best,
                    "uyari": "10 adaydan val'de seçildi; sonuç iyimser, kanıt yeni testte aranır"}
    bs = cd["bootstrap"]
    for b in ["general", "expert_oracle", "ensemble_routed", "ensemble_mean"]:
        r = {"A": best, "B": b, "genel": C.boot_ci(M[best]["ndcg"], M[b]["ndcg"], bs["seed"], bs["n"], bs["ci"]), "konu": {}}
        for t in TOPICS:
            mk = topic_arr == t
            r["konu"][t] = C.boot_ci(M[best]["ndcg"][mk], M[b]["ndcg"][mk], bs["seed"], bs["n"], bs["ci"])
        out["karsilastirma"][f"{best}-{b}"] = r
    out["sure_sn"] = round(time.time() - t0, 1)
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(f"{OUT_DIR}/{cd['out_file']}", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    report(out, names)


def report(o, names):
    print("\n" + "=" * 92 + "\nDENEY 3A — EĞİTİMSİZ BİRLEŞTİRME (val; test açılmadı)\n" + "=" * 92)
    print(f"yönlendirici doğruluğu {o['yonlendirici_dogruluk']:.3f} | top-2 içinde doğru konu {o['top2_icinde_dogru_konu']:.3f}")
    print("ağırlık istatistikleri:", o["agirlik_istatistikleri"])
    print(f"\n{'sistem':<22}{'nDCG':>8}{'R@10':>8}{'MRR':>8}" + "".join(f"{t[:10]:>12}" for t in TOPICS))
    for s in names:
        v = o["sistemler"][s]
        print(f"{s:<22}{v['genel']['ndcg']['mean']:>8.4f}{v['genel']['recall']['mean']:>8.4f}{v['genel']['mrr']['mean']:>8.4f}"
              + "".join(f"{v['konu'][t]['ndcg']['mean']:>12.4f}" for t in TOPICS))
    print("\nBİRİNCİL VARYANT:", o["secim"]["birincil_varyant"], "|", o["secim"]["uyari"])
    for k, r in o["karsilastirma"].items():
        g = r["genel"]
        print(f"{r['A']} - {r['B']}: {g['fark']:+.4f} [{g['ci_alt']:+.4f}, {g['ci_ust']:+.4f}] {g['yorum']}")
        print("      konu: " + " | ".join(f"{t[:10]} {x['fark']:+.3f} [{x['ci_alt']:+.3f},{x['ci_ust']:+.3f}]" for t, x in r["konu"].items()))


if __name__ == "__main__":
    main()
