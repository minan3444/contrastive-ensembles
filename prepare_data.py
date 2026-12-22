"""Veri hazırlama. Aşama 1: soruları normalize et, tekrarları at, sorgu düzeyinde
train/val/test HAVUZLARINA böl (etiketlemeden önce). Konu etiketi sonraki aşamadadır.

Çalıştırma:  python prepare_data.py pools
"""
import glob
import re
import sys

import numpy as np
import pandas as pd
import yaml


def load_config(path="config.yaml"):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def tr_lower(s: str) -> str:
    # Python'un düz .lower() İ ve I için yanlış sonuç verir
    return s.replace("İ", "i").replace("I", "ı").lower()


def normalize(s: str) -> str:
    s = re.sub(r"[^\w\s]", " ", tr_lower(s))
    return re.sub(r"\s+", " ", s).strip()


def load_raw(cfg):
    files = sorted(glob.glob(f"{cfg['paths']['raw_dir']}/*.parquet"))
    assert files, "data/raw içinde parquet yok"
    df = pd.concat([pd.read_parquet(f, columns=cfg["data"]["columns"]) for f in files], ignore_index=True)
    return df


def make_pools(cfg):
    seed = cfg["seed"]
    fr = cfg["data"]["pool_fractions"]
    assert abs(sum(fr.values()) - 1.0) < 1e-9, "pool_fractions toplamı 1 olmalı"

    df = load_raw(cfg)
    n0 = len(df)
    df = df.dropna()
    df = df[(df.query_text.str.strip() != "") & (df.pos_text.str.strip() != "") & (df.neg_text.str.strip() != "")]
    df["qnorm"] = df.query_text.map(normalize)
    df = df[df.qnorm != ""].reset_index(drop=True)
    print(f"satır: ham={n0:,} temiz={len(df):,}")

    qs = np.array(sorted(df.qnorm.unique()))  # sıralı => tekrarlanabilir
    print(f"benzersiz normalize soru: {len(qs):,}")
    perm = np.random.RandomState(seed).permutation(len(qs))
    n_tr = int(round(len(qs) * fr["train"]))
    n_va = int(round(len(qs) * fr["val"]))
    pool_of = {}
    for i, idx in enumerate(perm):
        pool_of[qs[idx]] = "train" if i < n_tr else ("val" if i < n_tr + n_va else "test")
    df["pool"] = df.qnorm.map(pool_of)
    out = f"{cfg['paths']['processed_dir']}/rows_with_pool.parquet"
    import os
    os.makedirs(cfg["paths"]["processed_dir"], exist_ok=True)
    df.to_parquet(out, index=False)
    print("havuz başına benzersiz soru:", {p: int(g.qnorm.nunique()) for p, g in df.groupby("pool")})
    print("havuz başına satır:", df.pool.value_counts().to_dict())
    print("kaydedildi:", out)
    return df


def overlap_diagnostic(df, cfg):
    """Etiketten bağımsız tanı: train'e girecek kadar soru çekilirse val/test havuzunda
    kaç soru, train pasajlarıyla çakışmayan en az bir satıra sahip kalır?"""
    k = cfg["diagnostics"]["proxy_train_queries"]
    rs = np.random.RandomState(cfg["seed"] + 1)
    tr_q = df[df.pool == "train"].qnorm.unique()
    pick = set(rs.choice(tr_q, size=k, replace=False))
    tr_rows = df[df.qnorm.isin(pick)]
    P = set(tr_rows.pos_text) | set(tr_rows.neg_text)
    print(f"\n[tanı] vekil train: {k:,} soru, {len(tr_rows):,} satır, {len(P):,} benzersiz pasaj")
    for pool in ["val", "test"]:
        g = df[df.pool == pool].copy()
        g["clean"] = ~(g.pos_text.isin(P) | g.neg_text.isin(P))
        per_q = g.groupby("qnorm").clean.agg(["any", "all"])
        print(f"[tanı] {pool}: {len(per_q):,} soru | en az bir temiz satırı olan: "
              f"{per_q['any'].mean():.1%} | tüm satırları temiz: {per_q['all'].mean():.1%}")
        print(f"[tanı] {pool}: satırların pos'u train'de: {g.pos_text.isin(P).mean():.1%}, "
              f"neg'i train'de: {g.neg_text.isin(P).mean():.1%}")


_URL = re.compile(r"https?://|www\.|\.(com|org|net|jpg|png)\b|cloudfront", re.I)


def _uniq_ratio(t: str) -> float:
    w = t.lower().split()
    return len(set(w)) / max(len(w), 1)


def _alpha_ratio(t: str) -> float:
    return sum(ch.isalpha() or ch == " " for ch in t) / max(len(t), 1)


def apply_quality(df, cfg):
    """Metne bakan kalite filtresi. Sorgu kuralı başarısızsa sorgunun tüm satırları, pasaj kuralı
    başarısızsa yalnız o satır atılır. Her havuza aynı kural uygulanır."""
    q = cfg["quality"]
    uq = df.drop_duplicates("qnorm")[["qnorm", "query_text"]].copy()
    nw = uq.query_text.str.split().str.len()
    rules_q = {
        "sorgu_kelime_sayisi": ~nw.between(q["query_min_words"], q["query_max_words"]),
        "sorgu_tekrar_dongusu": (nw >= 4) & (uq.query_text.map(_uniq_ratio) < q["query_min_unique_ratio"]),
        "sorgu_harf_orani": uq.query_text.map(_alpha_ratio) < q["query_min_alpha_ratio"],
        "sorgu_url": uq.query_text.map(lambda x: bool(_URL.search(x))) if q["drop_urls"] else False,
    }
    q_bad = pd.concat(list(rules_q.values()), axis=1).any(axis=1)
    bad_q = set(uq.qnorm[q_bad.values])

    rules_p = {}
    for col in ["pos_text", "neg_text"]:
        n = df[col].str.split().str.len()
        rules_p[f"{col}_kelime_sayisi"] = ~n.between(q["passage_min_words"], q["passage_max_words"])
        rules_p[f"{col}_tekrar_dongusu"] = df[col].map(_uniq_ratio) < q["passage_min_unique_ratio"]
        if q["drop_urls"]:
            rules_p[f"{col}_url"] = df[col].map(lambda x: bool(_URL.search(x)))
    p_bad = pd.concat(list(rules_p.values()), axis=1).any(axis=1)
    keep = ~(df.qnorm.isin(bad_q) | p_bad)

    rep = {"sorgu_kurallari_benzersiz_soru": {k: int(v.sum()) for k, v in rules_q.items()},
           "pasaj_kurallari_satir": {k: int(v.sum()) for k, v in rules_p.items()}, "havuz": {}}
    for pool in ["train", "val", "test"]:
        m = df.pool == pool
        rep["havuz"][pool] = {
            "satir_once": int(m.sum()), "satir_sonra": int((m & keep).sum()),
            "soru_once": int(df[m].qnorm.nunique()), "soru_sonra": int(df[m & keep].qnorm.nunique()),
            "kuraldan_tamamen_elenen_soru": int(df[m].qnorm.nunique() - df[m & keep].qnorm.nunique())}
    return df[keep].reset_index(drop=True), rep


def select_final(cfg):
    """Etiketle (dondurulmuş keywords.py), sırayla seç: train -> test -> val.
    Val/test adayı, daha önce seçilmiş kümelerin pasajlarıyla çakışıyorsa o satır elenir;
    soru için temiz satır kalmazsa soru elenir."""
    import collections
    import json
    import os

    import keywords as K

    d = cfg["data"]
    topics = d["topics"]
    quota = {"train": d["n_train"], "val": d["n_val"], "test": d["n_test"]}
    df = pd.read_parquet(f"{cfg['paths']['processed_dir']}/rows_with_pool.parquet")
    df, qrep = apply_quality(df, cfg)
    pool_of = df.drop_duplicates("qnorm").set_index("qnorm").pool.to_dict()
    tcfg = cfg["template_cap"]
    import re as _re
    tmpl = {t: _re.compile(r"(?<!\w)" + _re.escape(normalize(k))) for t, k in tcfg["keyword"].items()}
    cap = {s_: int(tcfg["max_share"] * quota[s_]) for s_ in quota}

    # 1) etiketleme (bölmeden SONRA, her havuz aynı dondurulmuş kuralla)
    lab = {q: K.label_query(q) for q in pool_of}
    report = {"kalite_filtresi": qrep, "sablon_siniri": cap, "etiket_sayilari": {}, "coklu_eslesme": {}}
    for pool in ["train", "val", "test"]:
        qs = [q for q, p in pool_of.items() if p == pool]
        c = collections.Counter(lab[q][0] for q in qs)
        t = collections.Counter(lab[q][1] for q in qs if lab[q][0] == "single")
        m = collections.Counter("+".join(sorted(lab[q][2])) for q in qs if lab[q][0] == "multi")
        report["etiket_sayilari"][pool] = {"havuz_soru": len(qs), "durum": dict(c), "tek_konu": dict(t)}
        report["coklu_eslesme"][pool] = dict(m)

    # 2) satırları sorguya göre grupla
    rows_of = df.groupby("qnorm").indices
    cols = ["qnorm", "query_text", "pos_text", "neg_text"]
    arr = {c: df[c].to_numpy() for c in cols}

    def cand(pool, topic):
        return sorted(q for q, p in pool_of.items() if p == pool and lab[q][1] == topic)

    chosen, blocked = {}, set()
    skip = {}
    for si, split in enumerate(["train", "test", "val"]):  # sıra önemli
        rng = np.random.RandomState(cfg["seed"] + 10 + si)
        out, short = [], []
        for topic in topics:
            qs = cand(split, topic)
            order = rng.permutation(len(qs))
            got, n_conf, n_fallback, scanned, n_tmpl, n_tmpl_skip = 0, 0, 0, 0, 0, 0
            for i in order:
                if got >= quota[split]:
                    break
                scanned += 1
                is_t = bool(tmpl[topic].search(qs[i]))
                if is_t and n_tmpl >= cap[split]:
                    n_tmpl_skip += 1
                    continue
                idx = rows_of[qs[i]]
                idx = idx[rng.permutation(len(idx))]
                pick = None
                for j, r in enumerate(idx):
                    if split == "train" or (arr["pos_text"][r] not in blocked and arr["neg_text"][r] not in blocked):
                        pick = r
                        n_fallback += int(j > 0 and split != "train")
                        break
                if pick is None:
                    n_conf += 1
                    continue
                out.append({"topic": topic, **{c: arr[c][pick] for c in cols}})
                got += 1
                n_tmpl += int(is_t)
            skip[f"{split}/{topic}"] = {"aday": len(qs), "taranan": scanned, "pasaj_cakismasi_ile_elenen": n_conf,
                                        "ilk_satir_cakisti_baska_satir_alindi": n_fallback,
                                        "sablon_secilen": n_tmpl, "sablon_siniri_ile_atlanan": n_tmpl_skip, "secilen": got}
            if got < quota[split]:
                short.append(f"{split}/{topic}: {got}/{quota[split]} (aday {len(qs)})")
        if short:
            raise SystemExit("UYARI: KOTA DOLMADI, sayılar düşürülmedi, durduruldu -> " + "; ".join(short))
        chosen[split] = pd.DataFrame(out)
        blocked |= set(chosen[split].pos_text) | set(chosen[split].neg_text)

    # 3) sızıntı kontrolü
    sp = list(chosen)
    for a in sp:
        for b in sp:
            if a < b:
                qa, qb = set(chosen[a].qnorm), set(chosen[b].qnorm)
                pa = set(chosen[a].pos_text) | set(chosen[a].neg_text)
                pb = set(chosen[b].pos_text) | set(chosen[b].neg_text)
                assert not (qa & qb), f"ortak soru: {a}-{b}"
                assert not (pa & pb), f"ortak pasaj: {a}-{b}"
                assert not (set(chosen[a].query_text) & set(chosen[b].query_text)), f"ortak query_text: {a}-{b}"
    for s_, g in chosen.items():
        assert g.qnorm.is_unique, f"{s_}: tekrar eden soru"
        assert (g.pos_text != g.neg_text).all(), f"{s_}: pos==neg"
    print("sızıntı kontrolü (assert): GEÇTİ — train/val/test arasında ortak soru, query_text, pos ve neg yok")

    # 4) kaydet + rapor
    os.makedirs(cfg["paths"]["processed_dir"], exist_ok=True)
    for s_, g in chosen.items():
        g.to_parquet(f"{cfg['paths']['processed_dir']}/{s_}.parquet", index=False)
    share = {}
    for topic in topics:
        g = chosen["train"][chosen["train"].topic == topic]
        cnt = collections.Counter()
        for q in g.qnorm:
            ks = K.matching_keywords(q, topic)
            if ks:
                cnt[ks[0]] += 1
        share[topic] = {k.replace("(?<!\\w)", ""): round(v / len(g), 3) for k, v in cnt.most_common(4)}
    report["secim"] = skip
    report["train_ilk_eslesen_kelime_payi"] = share
    report["son_sayilar"] = {s_: chosen[s_].topic.value_counts().to_dict() for s_ in chosen}
    with open(f"{cfg['paths']['processed_dir']}/selection_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))


def check_sample(cfg):
    """Elle okuma için konu başına rastgele soru: yalnız train ve val'dan."""
    mc = cfg["manual_check"]
    assert "test" not in mc["splits"], "test'ten örnek alınamaz"
    names = {"teknoloji": "Teknoloji", "yemek_beslenme": "Yemek ve beslenme", "cografya_seyahat": "Coğrafya ve seyahat"}
    frames = []
    for sp in mc["splits"]:
        g = pd.read_parquet(f"{cfg['paths']['processed_dir']}/{sp}.parquet")
        g["split"] = sp
        frames.append(g)
    df = pd.concat(frames, ignore_index=True)
    lines = ["# Etiket ve çeviri kontrol örneği", "",
             f"Kaynak: nihai train ve val kümeleri (test kullanılmadı). Konu başına {mc['per_topic']} rastgele soru, seed {mc['seed']}.",
             "Her soru için iki şeyi işaretle: **Etiket doğru mu?** (soru etiketlenen konuya ait mi) ve **Çeviri iyi mi?** (soru ve pozitif pasaj doğal Türkçe mi).",
             "Bu örnekten sonra kurallar değiştirilmeyecek; yalnız oranlar rapora yazılacak.", ""]
    for ti, topic in enumerate(cfg["data"]["topics"]):
        g = df[df.topic == topic]
        pick = g.sample(n=mc["per_topic"], random_state=mc["seed"] + ti)
        lines += [f"## {names[topic]}", ""]
        for k, (_, r) in enumerate(pick.iterrows(), 1):
            clean = lambda t: " ".join(str(t).split())
            lines += [f"**{k}.** `{r['split']}` — Soru: {clean(r['query_text'])}", "",
                      f"Pozitif pasaj: {clean(r['pos_text'])}", "",
                      "Etiket doğru mu? [ ] evet  [ ] hayır   |   Çeviri iyi mi? [ ] evet  [ ] hayır", "", "---", ""]
    with open(mc["out_file"], "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("yazıldı:", mc["out_file"], "| satır:", len(df), "| konu başına:", mc["per_topic"])


def build_distractors(cfg):
    """Her değerlendirme kümesi (val, test) için sabit sayıda çeldirici pasaj üretir.
    Kaynak: o kümenin soru havuzunda olup SEÇİLMEMİŞ sorulara ait satırlar. Seçilmiş herhangi bir sorunun
    (train/val/test) tüm satırları dışarıda tutulur (aynı sorunun başka pozitifi yanlış negatif olurdu).
    Çeldirici, nihai train/val/test pasajlarından hiçbiriyle çakışmaz; val ve test çeldiricileri de ayrıktır."""
    import hashlib
    import json

    dc = cfg["distractors"]
    proc = cfg["paths"]["processed_dir"]
    df = pd.read_parquet(f"{proc}/rows_with_pool.parquet")
    df, _ = apply_quality(df, cfg)  # aynı metin kalite filtresi
    S = {s: pd.read_parquet(f"{proc}/{s}.parquet") for s in ["train", "val", "test"]}
    sel_q = set().union(*[set(S[s].qnorm) for s in S])
    sel_p = set().union(*[set(S[s].pos_text) | set(S[s].neg_text) for s in S])
    train_p = set(S["train"].pos_text) | set(S["train"].neg_text)
    taken, report, outs = set(), {}, {}
    for i, split in enumerate(dc["splits"]):
        g = df[(df.pool == split) & ~df.qnorm.isin(sel_q)]
        long = pd.concat([g[["pos_text", "qnorm"]].rename(columns={"pos_text": "passage"}),
                          g[["neg_text", "qnorm"]].rename(columns={"neg_text": "passage"})], ignore_index=True)
        n_all = long.passage.nunique()
        long = long[~long.passage.isin(sel_p) & ~long.passage.isin(taken)]
        long = long.drop_duplicates("passage").sort_values("passage").reset_index(drop=True)  # deterministik sıra
        if len(long) < dc["n_per_split"]:
            raise SystemExit(f"UYARI: {split} için yalnız {len(long)} aday çeldirici var, {dc['n_per_split']} gerekli; sayı düşürülmedi, durduruldu.")
        pick = long.sample(n=dc["n_per_split"], random_state=dc["seed"] + i).sort_values("passage").reset_index(drop=True)
        pick["split"] = split
        taken |= set(pick.passage)
        outs[split] = pick
        pick.to_parquet(f"{proc}/distractors_{split}.parquet", index=False)
        report[split] = {"kaynak_satir": int(len(g)), "kaynak_benzersiz_pasaj": int(n_all),
                         "secim_oncesi_uygun_aday": int(len(long)), "secilen": int(len(pick)),
                         "sha256": hashlib.sha256("\n".join(pick.passage).encode("utf-8")).hexdigest()}
    # sızıntı / ayrıklık kontrolleri
    names = list(outs)
    for s_, o in outs.items():
        ps = set(o.passage)
        assert len(ps) == dc["n_per_split"], f"{s_}: tekrar eden çeldirici"
        assert not (ps & train_p), f"{s_}: çeldirici train pasajıyla çakışıyor"
        assert not (ps & sel_p), f"{s_}: çeldirici nihai kümelerle çakışıyor"
        assert not (set(o.qnorm) & sel_q), f"{s_}: çeldirici seçilmiş bir sorudan geliyor"
    for a in range(len(names)):
        for b in range(a + 1, len(names)):
            assert not (set(outs[names[a]].passage) & set(outs[names[b]].passage)), "val ve test çeldiricileri çakışıyor"
    print("çeldirici kontrolleri (assert): GEÇTİ — train/val/test pasajlarıyla ve birbirleriyle çakışma yok")
    with open(f"{proc}/{dc['hash_file']}", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    cfg = load_config()
    stage = sys.argv[1] if len(sys.argv) > 1 else "pools"
    if stage == "pools":
        d = make_pools(cfg)
        overlap_diagnostic(d, cfg)
    elif stage == "check_sample":
        check_sample(cfg)
    elif stage == "distractors":
        build_distractors(cfg)
    elif stage == "select":
        select_final(cfg)
    else:
        raise SystemExit(f"bilinmeyen aşama: {stage}")
