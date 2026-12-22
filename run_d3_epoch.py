"""Deney 3 EK — epoch/lr taraması (YALNIZ VAL; D3 testi okunmaz). Ön kayıt: config.yaml `epoch_lr_d3` (eğitimden önce yazıldı).
  python run_d3_epoch.py stage1   # tohum 42, 5 aday (bitmiş olanlar atlanır)
  python run_d3_epoch.py stage2   # aşama 1 sonucuna göre kuralla seçilen (en çok 2) aday x tohum 43, 44
  python run_d3_epoch.py report   # tablo + results_d3/epoch_lr_d3.json
Eğitim sorusu/cevap metni yazdırılmaz.
"""
import json
import os
import sys

os.environ["EXPERIMENT"] = "d3"
from evaluate import load_config  # noqa: E402
import train  # noqa: E402

cfg = load_config()
E = cfg["epoch_lr_d3"]
R = cfg["eval"]["results_dir"]
REF = {int(k): v for k, v in E["reference"].items()}
C = {c["name"]: c for c in E["candidates"]}


def path(name, seed):
    return f"{R}/train_gen_{name}_s{seed}.json"


def train_one(name, seed):
    if os.path.exists(path(name, seed)):
        print(f"atlandı (var): {name} s{seed}"); return
    c = C[name]
    os.environ["TRAIN_SEED"] = str(seed)
    cf = load_config()                                   # temiz kopya; yalnız epoch ve lr değişir
    cf["train"]["epochs"] = c["epochs"]
    print(f"\n>>> {name} tohum {seed}: epoch {c['epochs']}, lr {c['lr']}", flush=True)
    train.run(cf, f"gen_{name}", "general", None, "mnrl", c["lr"], "full", hardneg=True)


def best(name, seed):
    r = json.load(open(path(name, seed), encoding="utf-8"))
    return r["en_iyi_ndcg@10"], r["en_iyi_adim"], r["toplam_adim"], r["son_adim_ndcg@10"]


def stage1_gains():
    return {n: best(n, E["stage1_seed"])[0] - REF[E["stage1_seed"]] for n in C if os.path.exists(path(n, E["stage1_seed"]))}


def advancing():
    g = stage1_gains()
    ok = sorted([(v, n) for n, v in g.items() if v >= E["advance_min_gain"]], reverse=True)[:E["advance_top_k"]]
    return [n for _, n in ok]


def report():
    s1 = E["stage1_seed"]
    print("=" * 90 + "\nDENEY 3 EK — epoch/lr taraması (VAL; test okunmadı)\n" + "=" * 90)
    print(f"referans (ep3, lr2e-5): {REF}\n\nAŞAMA 1 (tohum {s1})")
    out = {"referans": REF, "asama1": {}, "asama2": {}}
    for n, c in C.items():
        if os.path.exists(path(n, s1)):
            b, st, tot, last = best(n, s1)
            out["asama1"][n] = {"epoch": c["epochs"], "lr": c["lr"], "en_iyi": b, "en_iyi_adim": st, "toplam_adim": tot, "son": last, "kazanc": b - REF[s1]}
            print(f"  {n:<16} ep{c['epochs']} lr{c['lr']:g}: en iyi {b:.4f} (adım {st}/{tot}) son {last:.4f} kazanç {b - REF[s1]:+.4f}")
        else:
            print(f"  {n:<16} YOK")
    adv = advancing(); out["ilerleyen"] = adv
    print(f"\nilerleyen adaylar (kazanç ≥ {E['advance_min_gain']}, en çok {E['advance_top_k']}): {adv or 'YOK -> durulur'}")
    for n in adv:
        diffs = {}
        for s in [E["stage1_seed"]] + E["stage2_seeds"]:
            if os.path.exists(path(n, s)):
                diffs[s] = best(n, s)[0] - REF[s]
        out["asama2"][n] = {"fark_tohum": diffs}
        if len(diffs) == 3:
            m = sum(diffs.values()) / 3
            win = m >= E["win_min_mean_gain"] and all(v > 0 for v in diffs.values())
            out["asama2"][n].update({"ortalama_fark": m, "kazanc_var": bool(win)})
            print(f"  {n}: tohum farkları { {k: round(v, 4) for k, v in diffs.items()} } ortalama {m:+.4f} -> {'KAZANÇ VAR (val; doğrulanmadı)' if win else 'kazanç kanıtlanamadı'}")
        else:
            print(f"  {n}: eksik tohum {diffs}")
    json.dump(out, open(f"{R}/{E['out_file']}", "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "stage1":
        for n in C:
            train_one(n, E["stage1_seed"])
        report()
    elif what == "stage2":
        adv = advancing()
        print("ilerleyen adaylar:", adv or "YOK -> aşama 2 yapılmaz")
        for n in adv:
            for s in E["stage2_seeds"]:
                train_one(n, s)
        report()
    elif what == "report":
        report()
    else:
        raise SystemExit("kullanım: python run_d3_epoch.py stage1 | stage2 | report")
