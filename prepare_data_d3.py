"""Deney 3B veri hazırlığı (D3-5). Kurallar config.yaml `d3` (+ `d2.clean`, `compare_d3.hardneg_d3`) bölümlerinde, veri görülmeden ÖNCE yazıldı.
Çıktı: data/processed_d3/{train,val,test}.parquet, distractors_{val,test}.parquet, mining_extra.parquet, distractors_report.json, selection_report_d3.json.
Soru/cevap METNİ ekrana ve rapora YAZILMAZ (sağlık verisi); yalnız sayılar. Çalıştırma: python prepare_data_d3.py
"""
import hashlib
import json
import os
import re

import numpy as np
import pandas as pd

from evaluate import load_config
from prepare_data_d2 import norm


def main():
    cfg = load_config()
    c = cfg["d3"]
    cl = cfg["d2"]["clean"]                       # temizlik kuralları D2 ile BİREBİR aynı
    hd = cfg["compare_d3"]["hardneg_d3"]
    out_dir = c["processed_dir"]
    os.makedirs(out_dir, exist_ok=True)
    seed = c["seed"]

    raw = pd.concat([pd.read_parquet(f"{c['raw_dir']}/{f}") for f in c["raw_files"]], ignore_index=True)
    rep = {"ham_satir": int(len(raw)), "huni": []}
    df = raw.rename(columns={"doctor_speciality": "specialty", "question_content": "query_text", "question_answer": "pos_text"})
    df = df[["specialty", "query_text", "pos_text"]].copy()
    df["query_text"] = df.query_text.fillna("").astype(str).str.strip()
    df["pos_text"] = df.pos_text.fillna("").astype(str).str.strip()

    def step(name, mask):
        nonlocal df
        n0 = len(df)
        keep = mask(df)
        rep["huni"].append({"adim": name, "once": n0, "atilan": int(n0 - keep.sum()), "sonra": int(keep.sum())})
        df = df[keep].reset_index(drop=True)

    step("soru >= %d karakter" % cl["question_min_chars"], lambda d: d.query_text.str.len() >= cl["question_min_chars"])
    pat = re.compile("|".join(f"(?:{cl[k]})" for k in ("email_regex", "url_regex", "phone_regex")), flags=re.I)
    step("soru/cevapta url-eposta-telefon yok", lambda d: ~(d.query_text.str.contains(pat) | d.pos_text.str.contains(pat)))
    step("cevap >= %d karakter" % cl["answer_min_chars"], lambda d: d.pos_text.str.len() >= cl["answer_min_chars"])
    df["qnorm"] = df.query_text.map(norm)
    df["anorm"] = df.pos_text.map(norm)
    step("yinelenen soru (ilk kalır)", lambda d: ~d.qnorm.duplicated(keep="first"))
    cnt = df.anorm.map(df.anorm.value_counts())
    step("cevap > %d kez yineleniyor (tüm kopyalar)" % cl["answer_max_duplicates"], lambda d: cnt.reindex(d.index) <= cl["answer_max_duplicates"])
    df = df[(df.qnorm != "") & (df.anorm != "")].reset_index(drop=True)
    rep["temiz_toplam"] = int(len(df))

    # D2 konuları TAMAMEN dışarıda (seçim, ek derlem ve çeldirici dahil)
    ex = tuple(c["excluded_topics_d2"])
    is_d2 = df.specialty.str.startswith(ex)
    rep["d2_konulari_cikarilan_satir"] = int(is_d2.sum())
    df = df[~is_d2].reset_index(drop=True)
    rep["d3_icin_kalan_temiz_satir"] = int(len(df))

    def topic_of(slug):
        for t, prefixes in c["topics"].items():
            if any(slug.startswith(p) for p in prefixes):
                return t
        return None
    df["topic"] = df.specialty.map(topic_of)
    rep["konu_temiz_satir"] = df.dropna(subset=["topic"]).topic.value_counts().astype(int).to_dict()
    rep["konu_temiz_benzersiz_cevap"] = df.dropna(subset=["topic"]).groupby("topic").anorm.nunique().astype(int).to_dict()
    low = {t: n for t, n in rep["konu_temiz_satir"].items() if n < c["min_clean_rows"]}
    if low:
        raise SystemExit(f"DUR: temiz satır eşiği ({c['min_clean_rows']}) altında konu: {low}")

    quotas = [("test", c["n_test"]), ("val", c["n_val"]), ("train", c["n_train"])]
    rng = np.random.RandomState(seed)
    chosen = {s: [] for s, _ in quotas}
    used_answers = set()
    eksik = {}
    for t in c["topics"]:
        sub = df[df.topic == t]
        groups = [g for _, g in sub.groupby("anorm", sort=True)]
        order = rng.permutation(len(groups))
        need = dict(quotas)
        got = {s: 0 for s, _ in quotas}
        for gi in order:
            g = groups[gi]
            split = next((s for s, _ in quotas if got[s] < need[s]), None)
            if split is None:
                break
            take = g.head(need[split] - got[split])
            chosen[split].append(take)
            got[split] += len(take)
            used_answers.add(g.anorm.iloc[0])       # grubun kalanı hiçbir yerde kullanılmaz
        if any(got[s] < need[s] for s in got):
            eksik[t] = got
    if eksik:
        raise SystemExit(f"DUR: KOTA DOLMADI (sayı düşürülmedi): {eksik}")
    sets = {s: pd.concat(v).sort_values(["topic", "qnorm"]).reset_index(drop=True) for s, v in chosen.items()}
    for s, d in sets.items():
        d[["topic", "specialty", "qnorm", "query_text", "pos_text"]].to_parquet(f"{out_dir}/{s}.parquet", index=False)

    sel_q = set().union(*[set(d.qnorm) for d in sets.values()])
    sel_a = set().union(*[set(d.pos_text.map(norm)) for d in sets.values()]) | used_answers
    left = df[~df.qnorm.isin(sel_q) & ~df.anorm.isin(sel_a)].drop_duplicates("anorm")

    # Ek madencilik derlemi: yalnız D3 konularının artığından, konu başına en çok N, tohum extra_corpus_seed
    rx = np.random.RandomState(hd["extra_corpus_seed"])
    parts = []
    for t in c["topics"]:
        lt = left[left.topic == t].sort_values("anorm")
        k = min(hd["extra_corpus_per_topic"], len(lt))
        parts.append(lt.iloc[rx.permutation(len(lt))[:k]])
    extra = pd.concat(parts).sort_values(["topic", "anorm"]).reset_index(drop=True)
    extra[["topic", "anorm", "pos_text"]].to_parquet(f"{out_dir}/mining_extra.parquet", index=False)
    rep["ek_derlem"] = {"konu_bazinda": extra.topic.value_counts().astype(int).to_dict(), "toplam": int(len(extra)),
                        "sha256": hashlib.sha256("\n".join(extra.pos_text).encode("utf-8")).hexdigest()}

    # Çeldiriciler: ek derlem dışındaki artıklar (D2 konuları zaten yok; D3 konuları ve diğer uzmanlıklar)
    cand = left[~left.anorm.isin(set(extra.anorm))]
    n = c["distractors"]["n_per_split"]
    if len(cand) < 2 * n:
        raise SystemExit(f"DUR: ÇELDİRİCİ ADAYI YETERSİZ: {len(cand)} < {2 * n}")
    perm = np.random.RandomState(seed + 1).permutation(len(cand))
    dist = {"val": cand.iloc[perm[:n]], "test": cand.iloc[perm[n:2 * n]]}
    hashes = {}
    for s, d in dist.items():
        d = d.sort_values("anorm")
        d[["pos_text"]].rename(columns={"pos_text": "passage"}).reset_index(drop=True).to_parquet(f"{out_dir}/distractors_{s}.parquet", index=False)
        hashes[s] = {"n": int(len(d)), "sha256": hashlib.sha256("\n".join(d.pos_text).encode("utf-8")).hexdigest()}
        dist[s] = d
    json.dump(hashes, open(f"{out_dir}/{c['distractors']['hash_file']}", "w", encoding="utf-8"), indent=2)
    rep["celdirici_aday_sayisi"] = int(len(cand))
    rep["celdirici_konu_dagilimi_ozet"] = {"D3_konulari": int(sum(d.topic.notna().sum() for d in dist.values())),
                                           "diger_uzmanliklar": int(sum(d.topic.isna().sum() for d in dist.values()))}

    # Sızıntı kontrolleri (bağımsız)
    qs = {s: set(d.qnorm) for s, d in sets.items()}
    ps = {s: set(d.pos_text.map(norm)) for s, d in sets.items()}
    ds = {s: set(d.anorm) for s, d in dist.items()}
    ea = set(extra.anorm)
    pairs = [("train", "val"), ("train", "test"), ("val", "test")]
    leak = {f"sorgu {a}&{b}": len(qs[a] & qs[b]) for a, b in pairs}
    leak.update({f"pozitif {a}&{b}": len(ps[a] & ps[b]) for a, b in pairs})
    allpos = ps["train"] | ps["val"] | ps["test"]
    leak.update({"çeldirici_val & tüm pozitifler": len(ds["val"] & allpos), "çeldirici_test & tüm pozitifler": len(ds["test"] & allpos),
                 "çeldirici_val & çeldirici_test": len(ds["val"] & ds["test"]),
                 "ek_derlem & tüm pozitifler": len(ea & allpos), "ek_derlem & çeldiriciler": len(ea & (ds["val"] | ds["test"])),
                 "ek_derlem sorusu & seçilen sorular": len(set(extra.qnorm) & sel_q)})
    d2_marked = sum(int(s.specialty.str.startswith(ex).sum()) for s in list(sets.values()) + [extra] + list(dist.values()))
    leak["D2 konusu satırı (herhangi bir D3 kümesinde)"] = d2_marked
    rep["sizinti_kontrol"] = leak
    assert all(v == 0 for v in leak.values()), leak
    for s, d in sets.items():
        assert d.topic.value_counts().to_dict() == {t: dict(quotas)[s] for t in c["topics"]}, (s, d.topic.value_counts().to_dict())
        assert not d.duplicated("qnorm").any()
    rep["secim"] = {s: d.topic.value_counts().astype(int).to_dict() for s, d in sets.items()}
    rep["secim_alt_uzmanlik_sayisi"] = {t: int(sets["train"][sets["train"].topic == t].specialty.nunique()) for t in c["topics"]}
    allsel = pd.concat(sets.values())
    wl = lambda s: s.str.split().str.len()
    rep["uzunluk_kelime"] = {"soru_medyan": int(wl(allsel.query_text).median()), "soru_p95": int(wl(allsel.query_text).quantile(.95)),
                             "cevap_medyan": int(wl(allsel.pos_text).median()), "cevap_p95": int(wl(allsel.pos_text).quantile(.95))}
    name_pat = re.compile(r"\b(?:Dr|Doç|Prof|Op|Uzm)\.?\s+[A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}")
    rep["isim_deseni_satir"] = {"soruda": int(allsel.query_text.str.contains(name_pat).sum()), "cevapta": int(allsel.pos_text.str.contains(name_pat).sum())}
    rep["cevap_merhaba_orani"] = float(allsel.pos_text.str.lower().str.startswith("merhaba").mean())
    json.dump(rep, open(f"{out_dir}/selection_report_d3.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
