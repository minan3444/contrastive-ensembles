"""Deney 3B ön adım (D3-1): uzmanlık başına ham ve TEMİZ satır sayıları. Temizlik kuralları D2 ile BİREBİR aynı (config.yaml d2.clean).
Yalnız toplu sayılar; soru/cevap metni yazılmaz. Çıktı: results_d3/uzmanlik_sayilari.json. Veri bölmesi/eğitim/test YOK.
"""
import json, os, re
import pandas as pd
from evaluate import load_config
from prepare_data_d2 import norm

cfg = load_config(); c = cfg["d2"]; cl = c["clean"]
raw = pd.concat([pd.read_parquet(f"{c['raw_dir']}/{f}") for f in c["raw_files"]], ignore_index=True)
df = raw.rename(columns={"doctor_speciality": "specialty", "question_content": "query_text", "question_answer": "pos_text"})[["specialty", "query_text", "pos_text"]].copy()
df["query_text"] = df.query_text.fillna("").astype(str).str.strip(); df["pos_text"] = df.pos_text.fillna("").astype(str).str.strip()
ham = df.specialty.value_counts().astype(int).to_dict()
df = df[df.query_text.str.len() >= cl["question_min_chars"]]
pat = re.compile("|".join(f"(?:{cl[k]})" for k in ("email_regex", "url_regex", "phone_regex")), flags=re.I)
df = df[~(df.query_text.str.contains(pat) | df.pos_text.str.contains(pat))]
df = df[df.pos_text.str.len() >= cl["answer_min_chars"]].reset_index(drop=True)
df["qnorm"] = df.query_text.map(norm); df["anorm"] = df.pos_text.map(norm)
df = df[~df.qnorm.duplicated(keep="first")].reset_index(drop=True)
cnt = df.anorm.map(df.anorm.value_counts())
df = df[cnt <= cl["answer_max_duplicates"]]
df = df[(df.qnorm != "") & (df.anorm != "")]
temiz = df.specialty.value_counts().astype(int).to_dict()
uniq = df.groupby("specialty").anorm.nunique().astype(int).to_dict()
rows = [{"uzmanlik": s, "ham": ham[s], "temiz": temiz.get(s, 0), "temiz_benzersiz_cevap": uniq.get(s, 0),
         "tutma_orani": round(temiz.get(s, 0) / ham[s], 3)} for s in ham]
rows.sort(key=lambda r: -r["temiz"])
os.makedirs("results_d3", exist_ok=True)
json.dump({"ham_toplam": int(len(raw)), "temiz_toplam": int(len(df)), "uzmanlik_sayisi": len(rows), "uzmanliklar": rows}, open("results_d3/uzmanlik_sayilari.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ham", len(raw), "temiz", len(df), "uzmanlik", len(rows))
print(f"{'uzmanlik':<48}{'ham':>8}{'temiz':>8}{'benz.cvp':>9}{'tutma':>7}")
for r in rows[:30]:
    print(f"{r['uzmanlik'][:47]:<48}{r['ham']:>8}{r['temiz']:>8}{r['temiz_benzersiz_cevap']:>9}{r['tutma_orani']:>7.2f}")
