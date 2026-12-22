"""Deney 2 (doktorsitesi) tanı turu — TEK KOMUT. Kurallar config.yaml `d2` ve `diagnostic_d2` (önceden yazıldı).
  python run_d2.py            # baseline -> eşik -> madencilik -> 5 aday -> karar -> (kazanan varsa) doğrulama -> özet
Kaldığı yerden devam eder (bitmiş aşamaları atlar). Beş modelin tam eğitimi ve TEST bu komutta YOKTUR.
"""
import json
import os
import subprocess
import sys

os.environ["EXPERIMENT"] = "d2"
from evaluate import load_config  # noqa: E402

cfg = load_config()
R = cfg["eval"]["results_dir"]
ENV = dict(os.environ, EXPERIMENT="d2", PYTHONWARNINGS="ignore")


def sh(args):
    print("\n>>>", " ".join(args), flush=True)
    r = subprocess.run([sys.executable] + args, env=ENV)
    if r.returncode != 0:
        raise SystemExit(f"HATA: {' '.join(args)} (çıkış kodu {r.returncode}). Son çıktıyı Claude'a yapıştır.")


def summary():
    print("\n" + "=" * 70 + "\nDENEY 2 ÖZET\n" + "=" * 70)
    b = json.load(open(f"{R}/baseline_val_cekidiricili.json", encoding="utf-8"))
    print(f"Havuz: {b['havuz']['benzersiz_pasaj']} pasaj ({b['havuz']['cekidirici']} çeldirici), {b['havuz']['soru']} val sorusu")
    g = b["genel"]
    print(f"BASELINE val GENEL: Recall@10 {g['recall']['mean']:.4f} | MRR@10 {g['mrr']['mean']:.4f} | nDCG@10 {g['ndcg']['mean']:.4f} (±{g['ndcg']['se']:.4f})")
    for t, m in b["konu"].items():
        print(f"  {t:<24} R@10 {m['recall']['mean']:.4f} | MRR@10 {m['mrr']['mean']:.4f} | nDCG@10 {m['ndcg']['mean']:.4f} (n={m['n_soru']})")
    thr = cfg["d2"]["continue_if_baseline_val_ndcg_at_most"]
    print(f"Eşik: baseline nDCG@10 <= {thr}  ->  {'DEVAM' if g['ndcg']['mean'] <= thr else 'DURULDU (kazanç alanı yok)'}")
    p = f"{R}/{cfg['diagnostic_d2']['decision_file']}"
    if os.path.exists(p):
        d = json.load(open(p, encoding="utf-8"))
        print("\nTANI (primary_topic = %s):" % cfg["diagnostic_d2"]["primary_topic"])
        for a in d["adaylar"]:
            if "kabul" in a:
                print(f"  {a['ad']:<24} adım0 {a['adim0']:.4f} -> en iyi {a['en_iyi']:.4f} (adım {a['en_iyi_adim']}, kazanç {a['kazanc']:+.4f}) son {a['son_adim']:.4f} | kabul={a['kabul']}")
            else:
                print(" ", a)
        if d.get("dogrulama"):
            v = d["dogrulama"]
            print(f"DOĞRULAMA ({v['konu']}): adım0 {v['adim0']:.4f} -> en iyi {v['en_iyi']:.4f} (kazanç {v['kazanc']:+.4f}) kabul={v['kabul']}")
        print("SONUÇ:", d["sonuc"])


def main():
    # 1) baseline
    if not os.path.exists(f"{R}/baseline_val_cekidiricili.json"):
        sh(["evaluate.py", "baseline-val"])
    b = json.load(open(f"{R}/baseline_val_cekidiricili.json", encoding="utf-8"))
    nd = b["genel"]["ndcg"]["mean"]
    thr = cfg["d2"]["continue_if_baseline_val_ndcg_at_most"]
    json.dump({"baseline_val_ndcg_at_10": nd, "esik": thr, "devam": bool(nd <= thr)},
              open(f"{R}/d2_esik_karari.json", "w", encoding="utf-8"), indent=2)
    if nd > thr:
        summary()
        raise SystemExit(f"\nDURULDU: baseline val nDCG@10 {nd:.4f} > {thr}. Kural gereği Deney 2'ye devam edilmiyor. Özeti Claude'a ilet.")
    # 2) madencilik
    if not os.path.exists(f"{cfg['paths']['processed_dir']}/{cfg['hardneg']['out_file']}"):
        sh(["mine_hardneg.py"])
    # 3) tanı adayları
    for c in cfg["diagnostic_d2"]["candidates"]:
        if not os.path.exists(f"{R}/train_{c['name']}.json"):
            sh(["train.py", "dx", c["name"]])
    sh(["train.py", "dxdecide"])
    d = json.load(open(f"{R}/{cfg['diagnostic_d2']['decision_file']}", encoding="utf-8"))
    # 4) doğrulama
    if d.get("kazanan") and not os.path.exists(f"{R}/train_confirm_{d['kazanan']}.json"):
        sh(["train.py", "dxconfirm", d["kazanan"]])
        sh(["train.py", "dxdecide"])
    summary()


if __name__ == "__main__":
    main()
