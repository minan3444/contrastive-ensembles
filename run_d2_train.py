"""Deney 2 — BEŞ MODELİN EĞİTİMİ, TEK KOMUT. Ayar config.yaml `train_d2` (tanı kazananı: MNRL lr 2e-5).
  python run_d2_train.py   # expert x3, general, control (bitmiş olanlar atlanır) -> val özet tablosu
TEST bu komutta YOKTUR.
"""
import json
import os
import subprocess
import sys

os.environ["EXPERIMENT"] = "d2"
from evaluate import load_config  # noqa: E402
from train import model_names  # noqa: E402

cfg = load_config()
R = cfg["eval"]["results_dir"]
ENV = dict(os.environ, EXPERIMENT="d2", PYTHONWARNINGS="ignore")
assert cfg["train"]["loss"] == "mnrl" and cfg["train"]["lr"] == 2.0e-5 and cfg["train"]["hardneg"], "train_d2 ayarı uygulanmadı"


def sh(args):
    print("\n>>>", " ".join(args), flush=True)
    r = subprocess.run([sys.executable] + args, env=ENV)
    if r.returncode != 0:
        raise SystemExit(f"HATA: {' '.join(args)} (çıkış kodu {r.returncode}). Son çıktıyı Claude'a yapıştır.")


def summary():
    print("\n" + "=" * 78 + "\nDENEY 2 — BEŞ MODEL (VALIDATION, test açılmadı)\n" + "=" * 78)
    print(f"ayar: loss={cfg['train']['loss']} lr={cfg['train']['lr']} epoch={cfg['train']['epochs']} batch={cfg['train']['batch_size']} zor_negatif={cfg['train']['hardneg']}")
    print(f"{'model':<28}{'val_konusu':<24}{'n_soru':>7}{'adım0':>8}{'en iyi':>8}{'(adım)':>8}{'kazanç':>8}{'son':>8}")
    for n in model_names(cfg):
        p = f"{R}/train_{n}.json"
        if not os.path.exists(p):
            print(f"{n:<28}YOK"); continue
        r = json.load(open(p, encoding="utf-8"))
        print(f"{n:<28}{r['val_konusu']:<24}{r['n_benzersiz_soru']:>7}{r['adim0_ndcg@10']:>8.4f}{r['en_iyi_ndcg@10']:>8.4f}{'('+str(r['en_iyi_adim'])+')':>8}{r['kazanc_ndcg@10']:>+8.4f}{r['son_adim_ndcg@10']:>8.4f}")


def main():
    for n in model_names(cfg):
        if not os.path.exists(f"{R}/train_{n}.json"):
            sh(["train.py", n])
    summary()


if __name__ == "__main__":
    main()
