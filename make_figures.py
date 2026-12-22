"""Rapor grafikleri — modüler: her deney kendi sonuç klasöründen okunur, kendi şekil klasörüne yazılır.
  python make_figures.py d2          # results_d2/compare_test.json (+ varsa compare_val.json) -> figures_d2/*.png
Yeni deney: aynı alan adlarıyla `results_<deney>/compare_test.json` üretildiyse bu betik değişmeden çalışır.
Yalnız toplu sayılar çizilir; soru/cevap metni kullanılmaz. Tek ve nötr renk mantığı: mavi = anlamlı/eğitilmiş, gri = baseline/kanıtlanamadı.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

BLUE, GRAY, INK, INK2, GRID, SURF = "#257de0", "#8c8c8c", "#191919", "#666666", "#e6e6e6", "#ffffff"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
                     "axes.edgecolor": GRID, "xtick.color": INK2, "ytick.color": INK, "figure.facecolor": SURF,
                     "axes.facecolor": SURF, "axes.spines.top": False, "axes.spines.right": False})

ADLAR = {"baseline": "baseline (eğitimsiz)", "general": "genel model", "control": "kontrol (karışık)",
         "expert_oracle": "uzman (oracle)", "ensemble_mean": "ensemble: skor ortalaması", "ensemble_routed": "ensemble: yönlendirmeli"}
SIRA = ["baseline", "control", "ensemble_mean", "ensemble_routed", "general", "expert_oracle"]


TR = {"kadin_dogum": "kadın-doğum", "beyin_sinir_cerrahisi": "beyin-sinir cerrahisi", "ruh_sagligi": "ruh sağlığı"}


def konu_ad(t):
    return TR.get(t, t.replace("_", " "))


def n3(x, sign=False):
    """Türkçe ondalık virgül."""
    return (f"{x:+.3f}" if sign else f"{x:.3f}").replace(".", ",")


def fig1(d, out, ad):
    """Sistem başına nDCG@10 (genel + konu bazında), ±1,96 SE."""
    topics = list(next(iter(d["sistemler"].values()))["konu"])
    panels = [("GENEL", lambda v: v["genel"])] + [(konu_ad(t), (lambda t: lambda v: v["konu"][t])(t)) for t in topics]
    fig, axes = plt.subplots(1, len(panels), figsize=(13, 3.9), sharey=True)
    for ax, (title, get) in zip(axes, panels):
        for i, s in enumerate(SIRA):
            m = get(d["sistemler"][s])["ndcg"]
            c = GRAY if s == "baseline" else BLUE
            ax.errorbar(m["mean"], i, xerr=1.96 * m["se"], fmt="o", color=c, ecolor=c, elinewidth=1.6, capsize=0, ms=7,
                        markeredgecolor=SURF, markeredgewidth=1.2)
            ax.text(m["mean"] + 1.96 * m["se"] + 0.006, i, n3(m["mean"]), ha="left", va="center", fontsize=8.5, color=INK2)
        ax.set_title(title, fontsize=10.5, loc="left", color=INK)
        ax.set_yticks(range(len(SIRA)), [ADLAR[s] for s in SIRA])
        ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
        xm = max(get(d["sistemler"][s])["ndcg"]["mean"] + 1.96 * get(d["sistemler"][s])["ndcg"]["se"] for s in SIRA)
        ax.set_xlim(0, xm * 1.18); ax.invert_yaxis()
        ax.tick_params(axis="y", length=0)
    axes[0].set_xlabel("nDCG@10")
    fig.suptitle(f"{ad} — test: sistem başına nDCG@10 (nokta ortalama, çizgi ±1,96 standart hata)", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 1, 0.93)); fig.savefig(out, dpi=170); plt.close(fig)


def fig2(d, out, ad):
    """Eşli bootstrap farkları (A−B) ve %95 aralık; dolu = aralık 0'ı dışlıyor."""
    sira = ["K5", "T2", "T3", "T4", "K1", "K4", "K2", "K6", "K3", "K7", "K8"]
    sira = [k for k in sira if k in d["karsilastirma"]]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    for i, k in enumerate(sira):
        r = d["karsilastirma"][k]; g = r["genel"]
        var = g["ci_alt"] > 0 or g["ci_ust"] < 0
        ax.plot([g["ci_alt"], g["ci_ust"]], [i, i], color=BLUE if var else GRAY, lw=2, solid_capstyle="round")
        ax.plot(g["fark"], i, "o", ms=8, color=BLUE if var else SURF, markeredgecolor=BLUE if var else GRAY, markeredgewidth=1.8)
        ax.text(0.145, i, f"{n3(g['fark'], True)}  [{n3(g['ci_alt'], True)}; {n3(g['ci_ust'], True)}]", va="center", fontsize=8.5, color=INK2)
    ax.axvline(0, color=INK, lw=1)
    ax.set_yticks(range(len(sira)), [f"{k}  {ADLAR[d['karsilastirma'][k]['A']]} − {ADLAR[d['karsilastirma'][k]['B']]}" for k in sira], fontsize=9)
    ax.invert_yaxis(); ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(axis="y", length=0)
    ax.set_xlim(-0.06, 0.27)
    ax.set_xlabel("nDCG@10 farkı (A − B)")
    ax.plot([], [], "o", color=BLUE, label="fark var (%95 aralık 0'ı dışlıyor)")
    ax.plot([], [], "o", color=SURF, markeredgecolor=GRAY, markeredgewidth=1.8, label="fark kanıtlanamadı")
    ax.legend(loc="upper center", bbox_to_anchor=(0.4, -0.11), ncol=2, frameon=False, fontsize=9)
    ax.set_title(f"{ad} — test: eşli bootstrap farkları (10.000 yeniden örnekleme)", loc="left", fontsize=11.5)
    fig.tight_layout(); fig.savefig(out, dpi=170); plt.close(fig)


def fig3(dt, dv, out, ad):
    """Val ↔ test genel nDCG@10: val iyimserliğini gösterir."""
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    for i, s in enumerate(SIRA):
        v = dv["sistemler"][s]["genel"]["ndcg"]["mean"]; t = dt["sistemler"][s]["genel"]["ndcg"]["mean"]
        ax.plot([t, v], [i, i], color=GRID, lw=3, solid_capstyle="round", zorder=1)
        ax.plot(v, i, "o", ms=8, color=SURF, markeredgecolor=BLUE, markeredgewidth=1.8, zorder=2)
        ax.plot(t, i, "o", ms=8, color=BLUE, markeredgecolor=SURF, markeredgewidth=1.2, zorder=3)
        ax.text(max(t, v) + 0.006, i, f"val {n3(v)} → test {n3(t)}", va="center", fontsize=8.5, color=INK2)
    ax.set_yticks(range(len(SIRA)), [ADLAR[s] for s in SIRA]); ax.invert_yaxis(); ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.set_xlim(0.15, 0.46)
    ax.set_xlabel("nDCG@10 (genel)")
    ax.plot([], [], "o", color=SURF, markeredgecolor=BLUE, markeredgewidth=1.8, label="val (900 soru; en iyi adım val'e göre seçildi)")
    ax.plot([], [], "o", color=BLUE, label="test (1.500 soru; tek seferlik)")
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    ax.set_title(f"{ad} — val ve test: val değerleri iyimser", loc="left", fontsize=11.5)
    fig.tight_layout(); fig.savefig(out, dpi=170); plt.close(fig)


def fig4(d, out, ad):
    """Her uzman her konunun sorularında (test) — sıralı tek-ton ısı haritası; satır/sütun etiketli, hücrede değer."""
    topics = list(next(iter(d["sistemler"].values()))["konu"])
    M = np.array([[d["tek_uzman_kendi_konusunda"][f"expert_{u}"][t] for t in topics] for u in topics])
    base = np.array([d["sistemler"]["baseline"]["konu"][t]["ndcg"]["mean"] for t in topics])
    M = np.vstack([base, M])
    rows = ["baseline (eğitimsiz)"] + [f"uzman: {konu_ad(u)}" for u in topics]
    fig, ax = plt.subplots(figsize=(8.2, 3.9))
    lo, hi = 0, M.max()
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("mavi", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
    ax.imshow(M, cmap=cmap, vmin=lo, vmax=hi, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            dark = M[i, j] / hi > 0.55
            ax.text(j, i, n3(M[i, j]), ha="center", va="center", fontsize=10, color="#ffffff" if dark else INK,
                    fontweight="bold" if i - 1 == j else "normal")
        ax.add_patch(plt.Rectangle((-0.5, i - 0.5), M.shape[1], 1, fill=False, ec=SURF, lw=3))
    ax.set_xticks(range(len(topics)), [f"{konu_ad(t)} soruları" for t in topics]); ax.xaxis.tick_top()
    ax.set_yticks(range(len(rows)), rows); ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(f"{ad} — test nDCG@10: uzman × soru konusu (kalın = kendi konusu)", loc="left", fontsize=11.5, pad=34)
    fig.tight_layout(); fig.savefig(out, dpi=170); plt.close(fig)


def main(exp):
    rd = f"results_{exp}"
    dt = json.load(open(f"{rd}/compare_test.json", encoding="utf-8"))
    vp = f"{rd}/compare_val.json"
    dv = json.load(open(vp, encoding="utf-8")) if os.path.exists(vp) else None
    out = f"figures_{exp}"; os.makedirs(out, exist_ok=True)
    ad = f"Deney {exp[1:]}" if exp.startswith("d") and exp[1:].isdigit() else exp
    fig1(dt, f"{out}/f1_ndcg_sistemler_test.png", ad)
    fig2(dt, f"{out}/f2_farklar_bootstrap_test.png", ad)
    if dv:
        fig3(dt, dv, f"{out}/f3_val_test.png", ad)
    fig4(dt, f"{out}/f4_uzman_konu_matrisi_test.png", ad)
    print("yazildi:", sorted(os.listdir(out)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "d2")
