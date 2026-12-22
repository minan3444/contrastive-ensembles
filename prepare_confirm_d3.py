"""D3 doğrulama test bölmesi. Kurallar config.yaml `confirm_d3` (bölme üretilmeden ÖNCE yazıldı).
Çıktı: data/processed_confirm_d3/{test,distractors_test}.parquet, distractors_report.json, selection_report.json.
Soru/cevap METNİ ekrana yazılmaz; yalnız sayılar. Var olan bölmenin üzerine yazmaz.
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
    c, d3, cc = cfg["d3"], cfg["d3"], cfg["confirm_d3"]
    cl = cfg["d2"]["clean"]
    out_dir = cc["processed_dir"]
    assert not os.path.exists(f"{out_dir}/test.parquet"), "bölme zaten var: üzerine yazılmaz"
    os.makedirs(out_dir, exist_ok=True)

    raw = pd.concat([pd.read_parquet(f"{c['raw_dir']}/{f}") for f in c["raw_files"]], ignore_index=True)
    df = raw.rename(columns={"doctor_speciality": "specialty", "question_content": "query_text", "question_answer": "pos_text"})
    df = df[["specialty", "query_text", "pos_text"]].copy()
    df["query_text"] = df.query_text.fillna("").astype(str).str.strip()
    df["pos_text"] = df.pos_text.fillna("").astype(str).str.strip()
    # temizlik: prepare_data_d3 ile aynı sıra ve kurallar
    df = df[df.query_text.str.len() >= cl["question_min_chars"]]
    pat = re.compile("|".join(f"(?:{cl[k]})" for k in ("email_regex", "url_regex", "phone_regex")), flags=re.I)
    df = df[~(df.query_text.str.contains(pat) | df.pos_text.str.contains(pat))]
    df = df[df.pos_text.str.len() >= cl["answer_min_chars"]].reset_index(drop=True)
    df["qnorm"] = df.query_text.map(norm)
    df["anorm"] = df.pos_text.map(norm)
    df = df[~df.qnorm.duplicated(keep="first")].reset_index(drop=True)
    df = df[df.anorm.map(df.anorm.value_counts()) <= cl["answer_max_duplicates"]]
    df = df[(df.qnorm != "") & (df.anorm != "")].reset_index(drop=True)
    clean_total = len(df)
    assert clean_total == 105998, f"temiz satır sayısı D3 ile uyuşmuyor: {clean_total}"
    df = df[~df.specialty.str.startswith(tuple(d3["excluded_topics_d2"]))].reset_index(drop=True)

    def topic_of(slug):
        for t, prefixes in d3["topics"].items():
            if any(slug.startswith(p) for p in prefixes):
                return t
        return None
    df["topic"] = df.specialty.map(topic_of)

    # D3'te herhangi bir rolde kullanılanlar
    pdir = d3["processed_dir"]
    used_q, used_a = set(), set()
    for s in ("train", "val", "test"):
        x = pd.read_parquet(f"{pdir}/{s}.parquet", columns=["qnorm", "pos_text"])   # test yalnız DIŞLAMA için okunur
        used_q |= set(x.qnorm)
        used_a |= set(x.pos_text.map(norm))
    ex = pd.read_parquet(f"{pdir}/mining_extra.parquet", columns=["anorm"])
    used_a |= set(ex.anorm)
    for s in ("val", "test"):
        x = pd.read_parquet(f"{pdir}/distractors_{s}.parquet")
        used_a |= set(x.passage.map(norm))
    fresh = df[~df.qnorm.isin(used_q) & ~df.anorm.isin(used_a)].sort_values(["anorm", "qnorm"]).drop_duplicates("anorm")
    avail = fresh.dropna(subset=["topic"]).topic.value_counts().astype(int).to_dict()

    n = cc["n_test_per_topic"]
    low = {t: avail.get(t, 0) for t in cc["topics"] if avail.get(t, 0) < n}
    if low:
        raise SystemExit(f"DUR: KOTA DOLMADI (sayı düşürülmedi): {low}; kullanılmamış satır: {avail}")
    rx = np.random.RandomState(cc["split_seed"])
    parts = []
    for t in cc["topics"]:
        sub = fresh[fresh.topic == t]
        parts.append(sub.iloc[rx.permutation(len(sub))[:n]])
    test = pd.concat(parts).sort_values(["topic", "qnorm"]).reset_index(drop=True)

    cand = fresh[~fresh.anorm.isin(set(test.anorm))]
    nd = cc["distractors"]["n"]
    assert len(cand) >= nd, f"çeldirici adayı yetersiz: {len(cand)}"
    dist = cand.iloc[np.random.RandomState(cc["distractors"]["seed"]).permutation(len(cand))[:nd]].sort_values("anorm")

    ps, ds = set(test.anorm), set(dist.anorm)
    leak = {"test sorusu & D3 sorulari": len(set(test.qnorm) & used_q), "test pozitifi & D3 pasajlari": len(ps & used_a),
            "celdirici & D3 pasajlari": len(ds & used_a), "celdirici & test pozitifi": len(ds & ps),
            "yinelenen test sorusu": int(test.qnorm.duplicated().sum()), "yinelenen test pozitifi": int(test.anorm.duplicated().sum()),
            "D2 konusu": int(sum(x.specialty.str.startswith(tuple(d3["excluded_topics_d2"])).sum() for x in (test, dist)))}
    assert all(v == 0 for v in leak.values()), leak

    test[["topic", "specialty", "qnorm", "query_text", "pos_text"]].to_parquet(f"{out_dir}/test.parquet", index=False)
    dist[["pos_text"]].rename(columns={"pos_text": "passage"}).reset_index(drop=True).to_parquet(f"{out_dir}/distractors_test.parquet", index=False)
    h = hashlib.sha256("\n".join(dist.pos_text).encode("utf-8")).hexdigest()
    json.dump({"test": {"n": int(len(dist)), "sha256": h}}, open(f"{out_dir}/distractors_report.json", "w"), indent=2)
    rep = {"temiz_toplam": int(clean_total), "kullanilmamis_konu": avail, "secim": test.topic.value_counts().astype(int).to_dict(),
           "celdirici_aday": int(len(cand)), "sizinti_kontrol": leak,
           "test_sha256": hashlib.sha256("\n".join(test.query_text).encode("utf-8")).hexdigest()}
    json.dump(rep, open(f"{out_dir}/selection_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
