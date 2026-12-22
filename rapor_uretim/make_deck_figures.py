"""Sunum (proje-sunumu.pptx) için iki şekil: D2 uzman matrisi ve D3 hipotez grafiği.
Sayılar results*/compare_test*.json dosyalarından okunur.
Çalıştırma (proje kökünden):  python rapor_uretim/make_deck_figures.py
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "rapor_uretim", "img_deck")
os.makedirs(OUT, exist_ok=True)
d2 = json.load(open(os.path.join(ROOT, "results_d2", "compare_test.json"), encoding="utf8"))
d3 = json.load(open(os.path.join(ROOT, "results_d3", "compare_test.json"), encoding="utf8"))

INK, TEAL, MID, ACC, GRID = "#1B2B34", "#1F5F73", "#6E9FB2", "#B5472F", "#E4E6E8"
plt.rcParams.update({
    "font.family": "Calibri", "font.size": 13, "text.color": INK, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.edgecolor": INK, "axes.linewidth": 0.8, "savefig.dpi": 250,
})


def tr(x, nd=4, sign=False):
    s = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    return s.replace(".", ",").replace("-", "−")


def heat():
    topics = ["kadin_dogum", "beyin_sinir_cerrahisi", "ruh_sagligi"]
    cols = ["Kadın hastalıkları\nve doğum", "Beyin ve sinir\ncerrahisi", "Ruh sağlığı"]
    bk = d2["sistemler"]["baseline"]["konu"]
    te = d2["tek_uzman_kendi_konusunda"]
    rows = [("Baseline (eğitimsiz)", [bk[t]["ndcg"]["mean"] for t in topics])]
    for k, lab in (("expert_kadin_dogum", "Uzman: kadın-doğum"), ("expert_beyin_sinir_cerrahisi", "Uzman: beyin-sinir"),
                   ("expert_ruh_sagligi", "Uzman: ruh sağlığı")):
        rows.append((lab, [te[k][t] for t in topics]))
    M = np.array([r[1] for r in rows])
    fig, ax = plt.subplots(figsize=(6.4, 3.9))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("c", ["#F4F6F7", "#9DBFCC", TEAL])
    ax.imshow(M, cmap=cmap, vmin=0.05, vmax=0.46, aspect="auto")
    for i in range(4):
        for j in range(3):
            diag = i >= 1 and i - 1 == j
            ax.text(j, i, tr(M[i, j], 3), ha="center", va="center", fontsize=15,
                    color="white" if M[i, j] > 0.30 else INK, fontweight="bold" if diag else "normal")
            if diag:
                ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, ec=ACC, lw=2.6))
    ax.set_xlim(-0.55, 2.55)
    ax.set_ylim(3.55, -0.55)
    ax.set_xticks(range(3))
    ax.set_xticklabels(cols, fontsize=12)
    ax.set_yticks(range(4))
    ax.set_yticklabels([r[0] for r in rows], fontsize=12.5)
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.subplots_adjust(left=0.30, right=0.995, top=0.84, bottom=0.01)
    fig.savefig(os.path.join(OUT, "d2_matris.png"), transparent=False, facecolor="white")
    plt.close(fig)


def forest():
    rows = []
    for k, name in (("H1", "H1  Uzman (oracle) − genel"), ("H2", "H2  Ens. (yönlendirmeli) − genel"),
                    ("H3", "H3  Yönlendirmeli + genel − genel")):
        b = d3["birincil"][k]
        rows.append((name, b["fark"], b["ci_alt"], b["ci_ust"]))
    fig, ax = plt.subplots(figsize=(7.4, 3.3))
    ax.axvspan(-0.01, 0.01, color="#EEF1F3", zorder=0)
    ax.axvline(0, color=INK, lw=1.0, zorder=1)
    for i, (name, f, lo, hi) in enumerate(rows):
        c = ACC if f > 0 else TEAL
        ax.plot([lo, hi], [i, i], color=c, lw=3.2, solid_capstyle="butt", zorder=3)
        ax.plot([f], [i], "o", ms=11, color=c, zorder=4)
        ax.text(f, i - 0.30, tr(f, 4, True), ha="center", va="bottom", fontsize=13, fontweight="bold", color=c)
    ax.set_yticks(range(3))
    ax.set_yticklabels([r[0] for r in rows], fontsize=13)
    ax.set_ylim(2.6, -0.8)
    ax.set_xlim(-0.028, 0.019)
    ax.set_xticks([-0.02, -0.01, 0, 0.01])
    ax.set_xticklabels(["−0,02", "−0,01", "0", "+0,01"], fontsize=12)
    ax.set_xlabel("Fark (nDCG@10), %95 eşli bootstrap aralığı", fontsize=12.5)
    ax.text(0.0, 2.52, "gölge: ±0,01 pratik marj", ha="center", va="center", fontsize=10.5, color="#5B6770")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.subplots_adjust(left=0.40, right=0.99, top=0.97, bottom=0.2)
    fig.savefig(os.path.join(OUT, "d3_hipotez.png"), facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    heat()
    forest()
    print("tamam:", sorted(os.listdir(OUT)))
