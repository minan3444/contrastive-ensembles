"""D2 yedek negatiflerin zorluğu (config.yaml `fallback_zorluk_d2`). Yalnız train; eğitim yok; yalnız toplu sayılar yazılır (metin yazılmaz)."""
import json
import os

os.environ["EXPERIMENT"] = "d2"
import numpy as np
import pandas as pd

from evaluate import load_config, load_model


def neg_ranks(S, pos_idx, neg_idx):
    """S: (Q,P) skor; pozitif hariç, negatiften yüksek skorlu pasaj sayısı + 1 ve poz-neg skor farkı."""
    ar = np.arange(len(pos_idx))
    sn, sp = S[ar, neg_idx], S[ar, pos_idx]
    higher = (S > sn[:, None]).sum(1) - (sp > sn).astype(int)
    return higher + 1, sp - sn, sn >= sp


def summarize(rank, gap, ge, zmax, omax):
    n = len(rank)
    if n == 0:
        return {"n": 0}
    q = lambda a: {f"p{p}": float(np.percentile(a, p)) for p in (10, 25, 50, 75, 90)}
    return {"n": int(n), "zor": int((rank <= zmax).sum()), "orta": int(((rank > zmax) & (rank <= omax)).sum()), "kolay": int((rank > omax).sum()),
            "zor_oran": float((rank <= zmax).mean()), "orta_oran": float(((rank > zmax) & (rank <= omax)).mean()), "kolay_oran": float((rank > omax).mean()),
            "pozitiften_yuksek_veya_esit": int(ge.sum()), "sira": q(rank), "gap": q(gap)}


def main():
    cfg = load_config()
    fc = cfg["fallback_zorluk_d2"]
    assert cfg.get("experiment") == "d2"
    proc = cfg["paths"]["processed_dir"]
    tr = pd.read_parquet(f"{proc}/train.parquet")
    hn = pd.read_parquet(f"{proc}/{fc['hardneg_file']}")
    assert len(tr) == len(hn) and (tr.query_text.values == hn.query_text.values).all()
    passages = list(pd.unique(tr.pos_text))
    pid = {p: i for i, p in enumerate(passages)}
    fb = hn.fallback.to_numpy(bool)
    assert (hn.hn_text[fb] == hn.orig_neg_text[fb]).all(), "yedek satırlarda seçilen negatif orijinal negatif olmalı"
    model = load_model(cfg)
    kw = dict(batch_size=cfg["eval"]["batch_size"], normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
    q = model.encode(tr.query_text.tolist(), prompt=cfg["model"]["query_prompt"], **kw)
    p = model.encode(passages, **kw)
    S = q @ p.T
    pos_idx = np.array([pid[x] for x in tr.pos_text])
    neg_idx = np.array([pid[x] for x in hn.hn_text])
    topic = tr.topic.to_numpy()
    topic_of = np.array([dict(zip(tr.pos_text, tr.topic))[x] for x in passages])
    rank, gap, ge = neg_ranks(S, pos_idx, neg_idx)
    z, o = fc["classes"]["zor_max_rank"], fc["classes"]["orta_max_rank"]
    out = {"korpus_pasaj": len(passages), "n_soru": int(len(tr)), "fallback_sayisi": int(fb.sum()),
           "yedek": summarize(rank[fb], gap[fb], ge[fb], z, o), "yedek_olmayan_minelenmis": summarize(rank[~fb], gap[~fb], ge[~fb], z, o),
           "yedek_ayni_konu_orani": float((topic_of[neg_idx][fb] == topic[fb]).mean()),
           "yedek_konu": {t: summarize(rank[fb & (topic == t)], gap[fb & (topic == t)], ge[fb & (topic == t)], z, o) for t in sorted(set(topic))},
           "rastgele_beklenti_zor_orani": float(min(z, len(passages) - 1) / (len(passages) - 1))}
    os.makedirs(os.path.dirname(fc["out_file"]), exist_ok=True)
    json.dump(out, open(fc["out_file"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
