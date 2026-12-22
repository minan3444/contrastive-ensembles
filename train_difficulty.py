"""Eğitim sorularının zorluğu: eğitimsiz baz modelde pozitif skoru - pozitif dışı en yüksek skor (marj).
YALNIZ train soruları ve train pasajları (train.parquet'in pozitif+negatif pasajları). Val/test okunmaz.
Çalıştırma (GPU önerilir):  python train_difficulty.py
"""
import json

import numpy as np
import pandas as pd

from evaluate import load_config, load_model


def difficulty(q_emb, p_emb, pos_idx, chunk=1000):
    """Döner: pozitif skor, pozitif dışı en yüksek skor, marj, pozitif sırası (1 = en üst; pozitif dışı skoru yüksek olanların sayısı + 1)."""
    Q = len(q_emb)
    sp, so, rk = np.zeros(Q), np.zeros(Q), np.zeros(Q, int)
    for a in range(0, Q, chunk):
        s = q_emb[a:a + chunk] @ p_emb.T
        idx = np.arange(s.shape[0])
        pos = s[idx, pos_idx[a:a + chunk]].copy()
        s[idx, pos_idx[a:a + chunk]] = -9.0
        sp[a:a + chunk] = pos
        so[a:a + chunk] = s.max(1)
        rk[a:a + chunk] = 1 + (s > pos[:, None]).sum(1)
    return sp, so, sp - so, rk


def main():
    cfg = load_config()
    hc = cfg["hardex"]
    proc = cfg["paths"]["processed_dir"]
    tr = pd.read_parquet(f"{proc}/train.parquet")           # yalnız train
    passages = list(pd.unique(pd.concat([tr.pos_text, tr.neg_text])))
    pid = {p: i for i, p in enumerate(passages)}
    model = load_model(cfg)
    kw = dict(batch_size=cfg["eval"]["batch_size"], normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
    q = model.encode(tr.query_text.tolist(), prompt=cfg["model"]["query_prompt"], **kw)
    p = model.encode(passages, **kw)
    pos_idx = np.array([pid[x] for x in tr.pos_text])
    sp, so, mg, rk = difficulty(q, p, pos_idx)
    out = pd.DataFrame({"row_id": np.arange(len(tr)), "topic": tr.topic.values, "query_text": tr.query_text.values,
                        "pos_score": sp, "best_other_score": so, "margin": mg, "pos_rank": rk})
    out.to_parquet(f"{proc}/{hc['difficulty_file']}", index=False)
    rep = {"n_soru": int(len(out)), "corpus_pasaj": len(passages),
           "marj_ort": float(mg.mean()), "marj_medyan": float(np.median(mg)),
           "marj_p10": float(np.percentile(mg, 10)), "marj_p90": float(np.percentile(mg, 90)),
           "poz_1_sirada_oran": float((rk == 1).mean()), "marj_negatif_sayi": int((mg < 0).sum()),
           "konu_marj_negatif": out[out.margin < 0].groupby("topic").size().astype(int).to_dict(),
           "konu_marj_medyan": out.groupby("topic").margin.median().round(4).to_dict()}
    json.dump(rep, open(f"{proc}/{hc['report_file']}", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    print("\nEN ZOR 3 ÖRNEK (marj en küçük):")
    for _, r in out.nsmallest(3, "margin").iterrows():
        print(f"[{r.topic}] marj {r.margin:.3f} sıra {r.pos_rank} | {r.query_text}")


if __name__ == "__main__":
    main()
