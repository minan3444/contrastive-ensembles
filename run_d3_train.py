"""Deney 3B — 24 MODELİN EĞİTİMİ, TEK KOMUT. Ayar config.yaml `compare_d3.train_d3` (ön kayıtlı: MNRL, lr 2e-5, 3 epoch, batch 32, zor negatif).
  python run_d3_train.py   # tohum 42, 43, 44 x (6 uzman + general + control); bitmiş olanlar atlanır; yarıda kalan kaldığı yerden devam eder
TEST bu komutta YOKTUR. Eğitim sorusu/cevap metni yazdırılmaz.
"""
import json
import os
import subprocess
import sys
import time

os.environ["EXPERIMENT"] = "d3"
from evaluate import load_config  # noqa: E402
from train import model_names  # noqa: E402

cfg = load_config()
R = cfg["eval"]["results_dir"]
SEEDS = cfg["compare_d3"]["train_d3"]["seeds"]
assert cfg["train"]["loss"] == "mnrl" and cfg["train"]["lr"] == 2.0e-5 and cfg["train"]["hardneg"] and cfg["train"]["epochs"] == 3 and cfg["train"]["batch_size"] == 32, "train_d3 ayarı uygulanmadı"
assert os.path.exists(f"{cfg['paths']['processed_dir']}/{cfg['hardneg']['out_file']}"), "hardneg_train.parquet yok (Değişiklik 1 sonrası madencilik çalıştırılmadı)"


def sh(args, seed):
    print(f"\n>>> [tohum {seed}] {' '.join(args)}", flush=True)
    r = subprocess.run([sys.executable] + args, env=dict(os.environ, EXPERIMENT="d3", TRAIN_SEED=str(seed), PYTHONWARNINGS="ignore"))
    if r.returncode != 0:
        raise SystemExit(f"HATA: tohum {seed} {' '.join(args)} (çıkış kodu {r.returncode}). Son çıktıyı Claude'a yapıştır; tekrar çalıştırmak kaldığı yerden devam eder.")


def summary():
    print("\n" + "=" * 96 + "\nDENEY 3B — EĞİTİM ÖZETİ (VALIDATION, test açılmadı)\n" + "=" * 96)
    print(f"{'model':<30}{'val_konusu':<16}{'n_soru':>7}{'adım0':>8}{'en iyi':>8}{'(adım)':>8}{'kazanç':>8}{'son':>8}{'dk':>7}")
    for s in SEEDS:
        for n in model_names(cfg):
            p = f"{R}/train_{n}_s{s}.json"
            if not os.path.exists(p):
                print(f"{n + '_s' + str(s):<30}YOK"); continue
            r = json.load(open(p, encoding="utf-8"))
            print(f"{r['model_adi']:<30}{r['val_konusu'][:15]:<16}{r['n_benzersiz_soru']:>7}{r['adim0_ndcg@10']:>8.4f}{r['en_iyi_ndcg@10']:>8.4f}{'('+str(r['en_iyi_adim'])+')':>8}{r['kazanc_ndcg@10']:>+8.4f}{r['son_adim_ndcg@10']:>8.4f}{r['egitim_suresi_sn']/60:>7.1f}")


def main():
    t0 = time.time()
    for s in SEEDS:
        for n in model_names(cfg):
            if not os.path.exists(f"{R}/train_{n}_s{s}.json"):
                sh(["train.py", n], s)
    summary()
    print(f"\ntoplam süre (bu çalıştırma): {(time.time() - t0) / 60:.1f} dk")


if __name__ == "__main__":
    main()
