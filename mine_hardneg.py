"""Zor negatif madenciliği. YALNIZ train soruları ve train pasajları (train.parquet'in pozitif+negatif pasajları).
Val/test dosyaları bu dosyada hiç okunmaz. Kurallar config.yaml `hardneg` bölümünde (denemeden önce yazıldı).
Çalıştırma (GPU önerilir):  python mine_hardneg.py
"""
import json
import sys

import numpy as np
import pandas as pd

from evaluate import load_config


def mine(q_emb, p_emb, pos_idx, orig_neg_idx, skip_top, min_gap, top_k):
    """q_emb: (Q,d) normalize; p_emb: (P,d) normalize; pos_idx/orig_neg_idx: her sorunun pasaj indeksi.
    Döner: seçilen negatif indeksleri, fallback bayrakları, poz skoru, seçilen skor, seçilen sıra (pozitif hariç)."""
    Q = len(q_emb)
    chosen, fallback, spos, sneg, rank = np.zeros(Q, int), np.zeros(Q, bool), np.zeros(Q), np.zeros(Q), np.zeros(Q, int)
    for i in range(Q):
        s = p_emb @ q_emb[i]
        sp = s[pos_idx[i]]
        s[pos_idx[i]] = -9.0                       # pozitifin kendisi aday değil
        top = np.argpartition(-s, min(top_k + skip_top, len(s) - 1))[: top_k + skip_top]
        top = top[np.argsort(-s[top])]             # pozitif hariç azalan skor sırası
        cands = top[skip_top:]                     # en üstteki skip_top pasaj atlanır
        ok = [(r + skip_top + 1, j) for r, j in enumerate(cands) if s[j] <= sp - min_gap]
        spos[i] = sp
        if ok:
            rk, j = ok[0]                          # kalanlar arasında en yüksek skorlu
            chosen[i], sneg[i], rank[i] = j, s[j], rk
        else:
            chosen[i], fallback[i], sneg[i], rank[i] = orig_neg_idx[i], True, -1, -1
    return chosen, fallback, spos, sneg, rank


def other_topic_fallback(passages, tr, seed, pas_topic=None):
    """Her soru için, sorunun konusundan FARKLI bir konuya ait rastgele derlem pasajı (yalnız train/ek derlem).
    Deney 3: derlem = train pozitifleri + ek madencilik derlemi; `pas_topic` her derlem pasajının konusudur."""
    if pas_topic is None:
        topic_of = dict(zip(tr.pos_text, tr.topic))
        pas_topic = np.array([topic_of[p] for p in passages])
    rng = np.random.RandomState(seed)
    pool = {t: np.flatnonzero(pas_topic != t) for t in set(tr.topic)}
    return np.array([rng.choice(pool[t]) for t in tr.topic.values])


def main():
    cfg = load_config()
    hc = cfg["hardneg"]
    if cfg.get("experiment") == "d3" and "hardneg_d3_degisiklik1" in cfg:     # config: Değişiklik 1 (arama penceresi tüm derlem)
        hc = dict(hc, top_k_search=cfg["hardneg_d3_degisiklik1"]["top_k_search"])
    proc = cfg["paths"]["processed_dir"]
    tr = pd.read_parquet(f"{proc}/train.parquet")           # yalnız train
    passages = list(pd.unique(pd.concat([tr.pos_text] + ([tr.neg_text] if "neg_text" in tr else []))))
    pas_topic = None
    n_train_passages = len(passages)
    if cfg.get("experiment") == "d3":
        # Deney 3: derlem = train pozitifleri + ek derlem (config compare_d3.hardneg_d3; seçilmemiş temiz satırlar, çeldirici/val/test ile ayrık)
        ex = pd.read_parquet(f"{proc}/mining_extra.parquet")
        assert not set(ex.pos_text) & set(passages), "ek derlem ile train pozitifleri çakışıyor"
        assert ex.pos_text.is_unique
        topic_of = dict(zip(tr.pos_text, tr.topic))
        topic_of.update(dict(zip(ex.pos_text, ex.topic)))
        passages = passages + ex.pos_text.tolist()
        pas_topic = np.array([topic_of[p] for p in passages])
    pid = {p: i for i, p in enumerate(passages)}
    from evaluate import load_model
    model = load_model(cfg)
    kw = dict(batch_size=cfg["eval"]["batch_size"], normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
    q = model.encode(tr.query_text.tolist(), prompt=cfg["model"]["query_prompt"], **kw)
    p = model.encode(passages, **kw)
    pos_idx = np.array([pid[x] for x in tr.pos_text])
    if "neg_text" in tr:
        neg_idx = np.array([pid[x] for x in tr.neg_text])
    else:    # Deney 2: orijinal negatif yok; yedek = aynı train korpusundan farklı konulu rastgele pasaj (seed sabit)
        neg_idx = other_topic_fallback(passages, tr, cfg["seed"], pas_topic)
    ch, fb, sp, sn, rk = mine(q, p, pos_idx, neg_idx, hc["skip_top"], hc["min_gap"], hc["top_k_search"])
    out = pd.DataFrame({"row_id": np.arange(len(tr)), "topic": tr.topic.values, "query_text": tr.query_text.values,
                        "pos_text": tr.pos_text.values, "orig_neg_text": [passages[j] for j in neg_idx],
                        "hn_text": [passages[j] for j in ch], "fallback": fb, "pos_score": sp, "hn_score": sn, "hn_rank": rk})
    assert (out.hn_text != out.pos_text).all()
    out.to_parquet(f"{proc}/{hc['out_file']}", index=False)
    ok = ~fb
    orig_sc = (q * p[neg_idx]).sum(1)
    rep = {"n_soru": int(len(out)), "corpus_pasaj": len(passages), "skip_top": hc["skip_top"], "min_gap": hc["min_gap"],
           "top_k_search": hc["top_k_search"], "fallback_sayisi": int(fb.sum()), "fallback_orani": float(fb.mean()),
           "fallback_konu": out.groupby("topic").fallback.sum().astype(int).to_dict(),
           "hn_rank_medyan": float(np.median(rk[ok])) if ok.any() else None,
           "poz_skor_ort": float(sp.mean()), "orijinal_neg_skor_ort": float(orig_sc.mean()),
           "hn_skor_ort": float(sn[ok].mean()) if ok.any() else None,
           "hn_poz_fark_ort": float((sp - sn)[ok].mean()) if ok.any() else None,
           "hn_orijinalden_farkli_oran": float((out.hn_text != out.orig_neg_text).mean())}
    if cfg.get("experiment") == "d3":
        hd = cfg["compare_d3"]["hardneg_d3"]
        ch_extra = np.array(ch) >= n_train_passages
        rep.update({"train_pasaj": int(n_train_passages), "ek_derlem_pasaj": int(len(passages) - n_train_passages),
                    "secilen_negatif_ek_derlemden_oran": float(ch_extra[ok].mean()) if ok.any() else None,
                    "fallback_orani_hedef_en_cok": hd["fallback_target_max"],
                    "fallback_hedefi_karsilandi": bool(fb.mean() <= hd["fallback_target_max"]),
                    "fallback_konu_orani": out.groupby("topic").fallback.mean().round(4).to_dict()})
    json.dump(rep, open(f"{proc}/{hc['report_file']}", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    if cfg.get("experiment") == "d3":
        return    # Deney 3: soru/cevap metni ekrana yazılmaz (sağlık verisi); yalnız toplu rapor
    print("\nÖRNEKLER (ilk 3 konu başına 2):")
    for t, g in out[~out.fallback].groupby("topic"):
        for _, r in g.sample(2, random_state=cfg["seed"]).iterrows():
            print(f"[{t}] S: {r.query_text}\n  POZ({r.pos_score:.3f}): {r.pos_text[:160]}\n  ZOR NEG({r.hn_score:.3f}, sıra {r.hn_rank}): {r.hn_text[:160]}\n")


if __name__ == "__main__":
    main()
