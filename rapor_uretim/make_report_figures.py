"""IEEE raporu için şekiller. Tüm sayılar results*/compare_test*.json dosyalarından okunur.

Çalıştırma (proje kökünden):  python rapor_uretim/make_report_figures.py
Çıktı: rapor_uretim/img/fig*.png (300 dpi, tek sütun genişliği ≈ 3,45 inç)
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "rapor_uretim", "img")
os.makedirs(OUT, exist_ok=True)

d1 = json.load(open(os.path.join(ROOT, "results", "compare_test_d1.json"), encoding="utf8"))
d2 = json.load(open(os.path.join(ROOT, "results_d2", "compare_test.json"), encoding="utf8"))
d3 = json.load(open(os.path.join(ROOT, "results_d3", "compare_test.json"), encoding="utf8"))

# ---- stil -----------------------------------------------------------------
INK = "#1B2B34"
TEAL = "#1F5F73"     # D3 / ana vurgu
MID = "#6E9FB2"      # D2
PALE = "#C9CDD1"     # D1
ACC = "#B5472F"      # sıcak vurgu
GRID = "#E4E6E8"

plt.rcParams.update({
    "font.family": "Times New Roman",
    "font.size": 7.5,
    "axes.labelsize": 7.5,
    "axes.titlesize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "axes.edgecolor": INK,
    "axes.linewidth": 0.6,
    "xtick.color": INK,
    "ytick.color": INK,
    "text.color": INK,
    "axes.labelcolor": INK,
    "savefig.dpi": 300,
    "svg.fonttype": "none",
})

W = 3.45  # inç, IEEE tek sütun

from matplotlib.ticker import FuncFormatter
COMMA = FuncFormatter(lambda v, _p: (f"{v:.2f}".replace(".", ",")).replace("-", "−"))


def tr(x, nd=3, sign=False):
    s = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    return s.replace(".", ",").replace("-", "−")


def nd(d, sysname, key="sistemler"):
    return d[key][sysname]["genel"]["ndcg"]["mean"]


LABELS = {
    "control": "Kontrol",
    "general": "Genel",
    "expert_oracle": "Uzman (oracle)",
    "ensemble_mean": "Ens. (ortalama)",
    "ensemble_routed": "Ens. (yönlendirmeli)",
    "routed_plus_general": "Yönl. + genel",
}


# ---- Şekil 1: yöntem akışı ------------------------------------------------
def fig_pipeline():
    fig, ax = plt.subplots(figsize=(W, 3.45))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10.2)
    ax.axis("off")
    stages = [
        ("1  Veri", "Soru–cevap kaydı; konu etiketi hazır (D2, D3)\nveya anahtar kelimeyle (D1)", PALE),
        ("2  Bölme ve temizlik", "Önce bölünür, sonra etiketlenir\nKonu başına 2.000–2.500 / 300 / 500 soru (train / val / test)", PALE),
        ("3  Eğitim", "Genel (tüm konular) · uzman (tek konu) · kontrol (karışık)\nKayıp ve öğrenme hızı val ile seçilir; D3'te 3 tohum", MID),
        ("4  Sistemler", "baseline · uzman (oracle) · ens. ortalama\nens. yönlendirmeli · yönlendirmeli + genel", MID),
        ("5  Tek seferlik test", "Havuz = test pasajları + 10.000 çeldirici\nnDCG@10, Recall@10, MRR@10, eşli bootstrap", TEAL),
    ]
    h, gap = 1.5, 0.46
    y = 9.95
    for i, (title, body, col) in enumerate(stages):
        y0 = y - h
        box = FancyBboxPatch((0.15, y0), 9.7, h, boxstyle="round,pad=0.0,rounding_size=0.18",
                             fc=col, ec=INK, lw=0.6)
        ax.add_patch(box)
        tc = "white" if col == TEAL else INK
        ax.text(0.5, y0 + h - 0.38, title, fontsize=8.6, fontweight="bold", color=tc, va="center")
        ax.text(0.5, y0 + 0.55, body, fontsize=7.3, color=tc, va="center", linespacing=1.25)
        if i < len(stages) - 1:
            ax.add_patch(FancyArrowPatch((5, y0), (5, y0 - gap + 0.03), arrowstyle="-|>",
                                         mutation_scale=7, lw=0.8, color=INK))
        y = y0 - gap
    fig.subplots_adjust(left=0.01, right=0.99, top=0.995, bottom=0.005)
    fig.savefig(os.path.join(OUT, "fig1_akis.png"))
    plt.close(fig)


# ---- Şekil 2: baseline'a göre kazanç --------------------------------------
def fig_gain():
    order = ["control", "general", "expert_oracle", "ensemble_mean", "ensemble_routed", "routed_plus_general"]
    exps = [("Deney 1", d1, "sistemler", PALE), ("Deney 2", d2, "sistemler", MID),
            ("Deney 3", d3, "sistemler_tohum_ortalamasi", TEAL)]
    fig, ax = plt.subplots(figsize=(W, 2.55))
    n = len(exps)
    bw = 0.26
    xs = np.arange(len(order))
    for j, (name, d, key, col) in enumerate(exps):
        base = nd(d, "baseline", key)
        vals = []
        for s in order:
            if s in d[key]:
                vals.append(nd(d, s, key) - base)
            else:
                vals.append(np.nan)
        pos = xs + (j - 1) * bw
        bars = ax.bar(pos, vals, width=bw * 0.92, color=col, ec=INK, lw=0.4, label=name, zorder=3)
        for p, v in zip(pos, vals):
            if np.isnan(v):
                continue
            if abs(v) < 0.01:
                ax.text(p, 0.004, "≈0", ha="center", va="bottom", fontsize=5.6, color=INK, rotation=90)
            else:
                ax.text(p, v + 0.003, tr(v, 2), ha="center", va="bottom", fontsize=5.6, color=INK, rotation=90)
    ax.set_xticks(xs)
    ax.set_xticklabels([LABELS[s].replace(" (", "\n(").replace("Yönl. + genel", "Yönl.\n+ genel").replace("Ens. ", "Ens.\n") if False else LABELS[s] for s in order],
                       rotation=28, ha="right", rotation_mode="anchor")
    ax.set_ylabel("Δ nDCG@10 (sistem − baseline)")
    ax.set_ylim(0, 0.175)
    ax.yaxis.set_major_formatter(COMMA)
    ax.yaxis.grid(True, color=GRID, lw=0.5, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, ncol=3, loc="upper left", fontsize=6.8, handlelength=1.1, columnspacing=1.0,
              bbox_to_anchor=(0.0, 1.02))
    fig.subplots_adjust(left=0.15, right=0.995, top=0.98, bottom=0.27)
    fig.savefig(os.path.join(OUT, "fig2_kazanc.png"))
    plt.close(fig)


# ---- Şekil 3: orman grafiği -----------------------------------------------
def fig_forest():
    rows = []  # (grup, etiket, fark, alt, üst)
    for lab, d in (("Deney 1", d1), ("Deney 2", d2)):
        for k, name in (("K1", "Uzman (oracle) − genel"), ("K4", "Ens. (yönl.) − genel")):
            g = d["karsilastirma"][k]["genel"]
            rows.append((lab, name, g["fark"], g["ci_alt"], g["ci_ust"]))
    for k, name in (("H1", "Uzman (oracle) − genel"), ("H2", "Ens. (yönl.) − genel"),
                    ("H3", "Yönl. + genel − genel")):
        b = d3["birincil"][k]
        rows.append(("Deney 3", name, b["fark"], b["ci_alt"], b["ci_ust"]))

    fig, ax = plt.subplots(figsize=(W, 2.75))
    ypos, ylabels = [], []
    y, last = 0.0, None
    for g, name, f, lo, hi in rows:
        if last is not None and g != last:
            y += 0.95
        ypos.append(y)
        ylabels.append(name)
        y += 1
        last = g
    ypos = np.array(ypos)
    ax.axvspan(-0.01, 0.01, color="#EEF1F3", zorder=0)
    ax.axvline(0, color=INK, lw=0.7, zorder=1)
    colmap = {"Deney 1": "#8A9097", "Deney 2": MID, "Deney 3": TEAL}
    for (g, name, f, lo, hi), yy in zip(rows, ypos):
        sig = (lo > 0) or (hi < 0)
        c = colmap[g]
        ax.plot([lo, hi], [yy, yy], color=c, lw=1.4, solid_capstyle="butt", zorder=3)
        ax.plot([f], [yy], marker="o", ms=4.6, mfc=c if sig else "white", mec=c, mew=1.1, zorder=4)
        ax.text(1.04, yy, f"{tr(f, 4, True)}  [{tr(lo, 4, True)}; {tr(hi, 4, True)}]",
                transform=ax.get_yaxis_transform(), va="center", ha="left", fontsize=5.5, color=INK)
    ax.set_yticks(ypos)
    ax.set_yticklabels(ylabels, fontsize=6.3)
    ax.set_xlim(-0.032, 0.017)
    ax.set_xticks([-0.03, -0.02, -0.01, 0, 0.01])
    ax.set_xticklabels(["−0,03", "−0,02", "−0,01", "0", "+0,01"], fontsize=6.4)
    ax.set_xlabel("Δ nDCG@10 (A − B), %95 aralık")
    ax.set_ylim(ypos.max() + 0.6, -1.15)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    fig.subplots_adjust(left=0.315, right=0.655, top=0.985, bottom=0.17)
    tf = matplotlib.transforms.blended_transform_factory(fig.transFigure, ax.transData)
    first = {}
    for (g, *_), yy in zip(rows, ypos):
        first.setdefault(g, yy)
    for g, yy in first.items():
        ax.annotate(g, xy=(0.012, yy - 0.72), xycoords=tf, fontsize=6.8, fontweight="bold",
                    color=colmap[g], va="center", ha="left")
    ax.text(1.04, -0.92, "fark  [%95 aralık]", transform=ax.get_yaxis_transform(),
            fontsize=5.5, style="italic", va="center", ha="left")
    fig.savefig(os.path.join(OUT, "fig3_farklar.png"))
    plt.close(fig)


# ---- Şekil 4: D2 uzman × konu matrisi -------------------------------------
def fig_matrix():
    topics = ["kadin_dogum", "beyin_sinir_cerrahisi", "ruh_sagligi"]
    tl = ["Kadın hast.\nve doğum", "Beyin ve sinir\ncerrahisi", "Ruh sağlığı"]
    bk = d2["sistemler"]["baseline"]["konu"]
    rows = [("baseline", [bk[t]["ndcg"]["mean"] for t in topics])]
    te = d2["tek_uzman_kendi_konusunda"]
    names = {"expert_kadin_dogum": "Uzman: kadın-doğum", "expert_beyin_sinir_cerrahisi": "Uzman: beyin-sinir",
             "expert_ruh_sagligi": "Uzman: ruh sağlığı"}
    for k in ("expert_kadin_dogum", "expert_beyin_sinir_cerrahisi", "expert_ruh_sagligi"):
        rows.append((names[k], [te[k][t] for t in topics]))
    M = np.array([r[1] for r in rows])
    fig, ax = plt.subplots(figsize=(W, 2.05))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("c", ["#F4F6F7", "#9DBFCC", TEAL])
    ax.imshow(M, cmap=cmap, vmin=0.05, vmax=0.46, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            diag = i >= 1 and (i - 1) == j
            col = "white" if M[i, j] > 0.30 else INK
            ax.text(j, i, tr(M[i, j], 3), ha="center", va="center", fontsize=7.4, color=col,
                    fontweight="bold" if diag else "normal")
            if diag:
                ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, ec=ACC, lw=1.5))
    ax.set_ylim(3.58, -0.58)
    ax.set_xlim(-0.58, 2.58)
    ax.set_xticks(range(3))
    ax.set_xticklabels(tl, fontsize=6.6)
    ax.set_yticks(range(4))
    ax.set_yticklabels([r[0] for r in rows], fontsize=6.8)
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xlabel("")
    fig.subplots_adjust(left=0.33, right=0.995, top=0.80, bottom=0.01)
    fig.savefig(os.path.join(OUT, "fig4_uzman_matris.png"))
    plt.close(fig)


# ---- Şekil 5: D3 tohum kararlılığı ----------------------------------------
def fig_seeds():
    tt = d3["tohum_tablosu"]
    order = ["baseline", "control", "ensemble_mean", "ensemble_routed", "expert_oracle", "general", "routed_plus_general"]
    lab = dict(LABELS)
    lab["baseline"] = "Baseline"
    fig, ax = plt.subplots(figsize=(W, 2.35))
    for i, s in enumerate(order):
        vals = [tt[s][k] for k in sorted(tt[s].keys())]
        col = TEAL if s != "baseline" else "#8A9097"
        if s == "routed_plus_general":
            col = ACC
        ax.plot([min(vals), max(vals)], [i, i], color=col, lw=1.0, alpha=0.45, zorder=2)
        ax.scatter(vals, [i] * len(vals), s=15, color=col, ec=INK, lw=0.35, zorder=3)
        ax.text(max(vals) + 0.0035, i, tr(float(np.mean(vals)), 3), va="center", fontsize=6.4)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([lab[s] for s in order], fontsize=6.8)
    ax.set_xlim(0.15, 0.33)
    ax.xaxis.set_major_formatter(COMMA)
    ax.set_xticks([0.15, 0.20, 0.25, 0.30])
    ax.set_xlabel("Test nDCG@10 (her nokta bir tohum: 42, 43, 44)")
    ax.invert_yaxis()
    ax.xaxis.grid(True, color=GRID, lw=0.5, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.subplots_adjust(left=0.30, right=0.985, top=0.98, bottom=0.17)
    fig.savefig(os.path.join(OUT, "fig5_tohum.png"))
    plt.close(fig)


if __name__ == "__main__":
    fig_pipeline()
    fig_gain()
    fig_forest()
    fig_matrix()
    fig_seeds()
    print("tamam:", sorted(os.listdir(OUT)))
