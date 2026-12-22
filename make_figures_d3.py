"""Deney 3 val grafikleri: results_d3/compare_val.json -> figures_d3/*.png (yalnız toplu sayılar; metin yok).
  python make_figures_d3.py
Renk: mavi = eğitilmiş sistem / anlamlı fark, gri = baseline / kanıtlanamadı. Tohum noktaları açık renk, ortalama koyu.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, LBLUE, GRAY, INK, INK2, GRID, SURF = "#257de0", "#9fc5f0", "#8c8c8c", "#191919", "#666666", "#e6e6e6", "#ffffff"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": INK2, "axes.edgecolor": GRID,
                     "xtick.color": INK2, "ytick.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF,
                     "axes.spines.top": False, "axes.spines.right": False})
AD = {"baseline": "baseline (eğitimsiz)", "control": "kontrol (karışık, 2.000)", "ensemble_mean": "ensemble: skor ortalaması",
      "ensemble_routed": "ensemble: yönlendirmeli", "expert_oracle": "uzman (oracle)", "general": "genel model (12.000)",
      "routed_plus_general": "yönlendirmeli + genel (0,5/0,5)"}
SIRA = ["baseline", "control", "ensemble_mean", "ensemble_routed", "expert_oracle", "general", "routed_plus_general"]
ETK = ["val (1.800 soru)", "val"]
n3 = lambda x, s=False: (f"{x:+.3f}" if s else f"{x:.3f}").replace(".", ",")


def fig1(o, out):
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    for i, s in enumerate(SIRA):
        m = o["sistemler_tohum_ortalamasi"][s]["genel"]["ndcg"]
        c = GRAY if s == "baseline" else BLUE
        for v in o["tohum_tablosu"][s].values():
            ax.plot(v, i, "o", color=(GRID if s == "baseline" else LBLUE), ms=5, zorder=2)
        ax.errorbar(m["mean"], i, xerr=1.96 * m["se"], fmt="o", color=c, ecolor=c, elinewidth=1.6, ms=8, markeredgecolor=SURF, markeredgewidth=1.2, zorder=3)
        ax.text(m["mean"] + 1.96 * m["se"] + 0.006, i, n3(m["mean"]), va="center", fontsize=9, color=INK2)
    ax.set_yticks(range(len(SIRA)), [AD[s] for s in SIRA]); ax.invert_yaxis(); ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.set_xlim(0, 0.40); ax.set_xlabel("nDCG@10")
    ax.set_title(f"Deney 3 — {ETK[0]}: sistem başına nDCG@10\nkoyu nokta = 3 tohum ortalaması (±1,96 SE), açık nokta = tek tohum",
                 loc="left", fontsize=10.5)
    fig.tight_layout(); fig.savefig(out, dpi=170); plt.close(fig)


def fig2(o, out):
    rows = [(k, o["birincil"][k]) for k in ("H1", "H2", "H3")] + [(k, o["betimsel"][k]) for k in ("K2", "K6", "D1")]
    lab = {"H1": "H1 uzman(oracle) − genel", "H2": "H2 ens.yönlendirmeli − genel", "H3": "H3 yönl.+genel − genel",
           "K2": "K2 uzman(oracle) − kontrol", "K6": "K6 genel − kontrol", "D1": "D1 yönl.+genel − ens.yönlendirmeli"}
    fig, ax = plt.subplots(figsize=(8.6, 3.9))
    for i, (k, r) in enumerate(rows):
        sig = r["ci_alt"] > 0 or r["ci_ust"] < 0
        c = BLUE if sig else GRAY
        ax.errorbar(r["fark"], i, xerr=[[r["fark"] - r["ci_alt"]], [r["ci_ust"] - r["fark"]]], fmt="o", color=c, ecolor=c, elinewidth=1.8, ms=7,
                    markeredgecolor=SURF, markeredgewidth=1.2)
        ax.text(r["ci_ust"] + 0.003, i, f"{n3(r['fark'], True)}", va="center", fontsize=9, color=INK2)
    ax.axvline(0, color=INK2, lw=1); ax.axhline(2.5, color=GRID, lw=1)
    ax.set_yticks(range(len(rows)), [lab[k] for k, _ in rows]); ax.invert_yaxis(); ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.set_xlabel("nDCG@10 farkı (A − B), %95 eşli bootstrap aralığı")
    ax.set_title(f"Deney 3 — {ETK[1]}: birincil (H1–H3, Holm) ve seçili betimsel farklar\nmavi = aralık 0'ı içermiyor, gri = kanıtlanamadı; çizgi altı betimsel (düzeltmesiz)",
                 loc="left", fontsize=10.5)
    fig.tight_layout(); fig.savefig(out, dpi=170); plt.close(fig)


if __name__ == "__main__":
    os.makedirs("figures_d3", exist_ok=True)
    if sys.argv[1:] == ["test"]:      # yalnız compare_test.json okunur (test zaten açıldı; bu betik testi AÇMAZ)
        ETK[:] = ["TEST (3.000 soru)", "TEST"]
        o = json.load(open("results_d3/compare_test.json", encoding="utf-8"))
        fig1(o, "figures_d3/f3_d3_test_sistemler.png"); fig2(o, "figures_d3/f4_d3_test_farklar.png")
    else:
        o = json.load(open("results_d3/compare_val.json", encoding="utf-8"))
        fig1(o, "figures_d3/f1_d3_val_sistemler.png"); fig2(o, "figures_d3/f2_d3_val_farklar.png")
    print("tamam")
