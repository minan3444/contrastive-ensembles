"""Detaylı kişisel proje raporu (docx). Sayılar results*/compare_*.json dosyalarından okunur.
Çalıştırma (proje kökünden):  PYTHONIOENCODING=utf-8 python rapor_uretim/build_kisisel_rapor.py
Çıktı: Ozet_Kisisel_Proje_Raporu_detayli.docx  (mevcut Ozet_Kisisel_Proje_Raporu_guncel.docx'e dokunmaz)
Her bölümde 'Kısaca' kutusu (teknik olmayan okuyucu için) ve altında teknik ayrıntı bulunur.
"""
import json
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "rapor_uretim", "img")
IMGK = os.path.join(ROOT, "rapor_uretim", "img_kisisel")
OUT = os.path.join(ROOT, "Ozet_Kisisel_Proje_Raporu_detayli.docx")
os.makedirs(IMGK, exist_ok=True)

J = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf8"))
d1 = J("results/compare_test_d1.json")
d2 = J("results_d2/compare_test.json")
d3 = J("results_d3/compare_test.json")
ag = J("results_d3/compare_test_agirlikli.json")
K3 = "sistemler_tohum_ortalamasi"


def fmt(x, nd=4, sign=False):
    s = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    return s.replace(".", ",").replace("-", "−")


def nd(d, s, key="sistemler"):
    return d[key][s]["genel"]["ndcg"]["mean"]


def ci(x):
    return f"{fmt(x['fark'], 4, True)} [{fmt(x['ci_alt'], 4, True)}; {fmt(x['ci_ust'], 4, True)}]"


# ---------------------------------------------------------------- kaynakça (ilk kullanım sırasıyla numaralanır)
REFS = {
    "sbert": "N. Reimers and I. Gurevych, “Sentence-BERT: Sentence embeddings using Siamese BERT-networks,” in Proc. EMNLP-IJCNLP, 2019, pp. 3982–3992.",
    "dpr": "V. Karpukhin et al., “Dense passage retrieval for open-domain question answering,” in Proc. EMNLP, 2020, pp. 6769–6781.",
    "beir": "N. Thakur, N. Reimers, A. Rücklé, A. Srivastava, and I. Gurevych, “BEIR: A heterogeneous benchmark for zero-shot evaluation of information retrieval models,” in NeurIPS Datasets and Benchmarks, 2021, arXiv:2104.08663.",
    "gpl": "K. Wang, N. Thakur, N. Reimers, and I. Gurevych, “GPL: Generative pseudo labeling for unsupervised domain adaptation of dense retrieval,” in Proc. NAACL, 2022, arXiv:2112.07577.",
    "router": "H. Lee, L. Soldaini, A. Cohan, M. Seo, and K. Lo, “RouterRetriever: Routing over a mixture of expert embedding models,” arXiv:2409.02685.",
    "desire": "P. Kasela, G. Pasi, R. Perego, and N. Tonellotto, “DESIRE-ME: Domain-enhanced supervised information retrieval using mixture-of-experts,” arXiv:2403.13468, 2024.",
    "sokli": "E. Sokli et al., “Investigating mixture of experts in dense retrieval,” arXiv:2412.11864, 2024.",
    "btm": "M. Li et al., “Branch-Train-Merge: Embarrassingly parallel training of expert language models,” arXiv:2208.03306, 2022.",
    "btx": "S. Sukhbaatar et al., “Branch-Train-MiX: Mixing expert LLMs into a mixture-of-experts LLM,” arXiv:2403.07816, 2024.",
    "henderson": "M. Henderson et al., “Efficient natural language response suggestion for smart reply,” arXiv:1705.00652, 2017.",
    "modernbert": "B. Warner et al., “Smarter, better, faster, longer: A modern bidirectional encoder for fast, memory efficient, and long context finetuning and inference,” arXiv:2412.13663, 2024.",
    "cosmos": "YTÜ Cosmos, “ytu-ce-cosmos/modernbert-tr-embed,” Hugging Face model kartı. huggingface.co/ytu-ce-cosmos/modernbert-tr-embed",
    "turkembed": "Ezerceli et al., “TurkEmbed4Retrieval,” arXiv:2511.07595, 2025.",
    "msmarco": "T. Nguyen et al., “MS MARCO: A human generated machine reading comprehension dataset,” arXiv:1611.09268, 2016.",
    "trtriplets": "“newmindai/ms-marco-turkish-triplets,” Hugging Face veri kümesi. huggingface.co/datasets/newmindai/ms-marco-turkish-triplets",
    "doktor": "“alibayram/doktorsitesi,” Hugging Face veri kümesi. huggingface.co/datasets/alibayram/doktorsitesi",
    "ndcg": "K. Järvelin and J. Kekäläinen, “Cumulated gain-based evaluation of IR techniques,” ACM Trans. Inf. Syst., vol. 20, no. 4, pp. 422–446, 2002.",
    "bootstrap": "B. Efron and R. J. Tibshirani, An Introduction to the Bootstrap. New York, NY, USA: Chapman & Hall, 1993.",
    "holm": "S. Holm, “A simple sequentially rejective multiple test procedure,” Scand. J. Statist., vol. 6, no. 2, pp. 65–70, 1979.",
    "amasyali": "M. F. Amasyalı, “Kolektif öğrenme: Kararların birleştirilmesi,” Kolektif Öğrenme Ders Notları, Yıldız Teknik Üniversitesi, 2020.",
    "github": "minan3444, “contrastive-ensembles: Konu uzmanı gömme modelleri ve genel model karşılaştırması,” GitHub deposu, 2026. [Çevrimiçi]. Erişim: https://github.com/minan3444/contrastive-ensembles",
}
_order = []


def cite(*keys):
    nums = []
    for k in keys:
        if k not in _order:
            _order.append(k)
        nums.append(str(_order.index(k) + 1))
    return "[" + "], [".join(nums) + "]"


# ---------------------------------------------------------------- şekil: ağırlıklı birleştirme
def make_fig_agirlikli():
    items = [("yönl. + genel", d3["birincil"]["H3"], "Kayıtlı (H3)", "#1F5F73"),
             ("uzman (oracle)", d3["birincil"]["H1"], "Kayıtlı (H1)", "#1F5F73"),
             ("ens. (ağırlıklı)", ag["betimsel"]["soft_raw-general"], "Keşifsel", "#B5472F"),
             ("ens. (yönlendirmeli)", d3["birincil"]["H2"], "Kayıtlı (H2)", "#1F5F73"),
             ("ens. (ortalama)", d3["betimsel"]["K3"], "Betimsel", "#8A949B")]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    fig, ax = plt.subplots(figsize=(6.6, 2.9))
    ax.axvspan(-0.01, 0.01, color="#E4E6E8", zorder=0)
    ax.axvline(0, color="#1B2B34", lw=0.8, zorder=1)
    for i, (lab, x, tur, col) in enumerate(items):
        y = len(items) - 1 - i
        ax.plot([x["ci_alt"], x["ci_ust"]], [y, y], color=col, lw=2.2, zorder=2)
        ax.plot(x["fark"], y, "o", color=col, ms=7, zorder=3)
        ax.text(0.0375, y, f"{fmt(x['fark'], 4, True)}   {tur}", va="center", fontsize=8.5, color=col, fontweight="bold" if tur == "Keşifsel" else "normal")
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([i[0] for i in items][::-1])
    ax.set_xlim(-0.04, 0.085)
    ax.set_xlabel("nDCG@10 farkı (sistem − genel), %95 aralık; gri bant ±0,01 pratik marj")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _p: f"{v:.2f}".replace(".", ",").replace("-", "−")))
    fig.tight_layout()
    p = os.path.join(IMGK, "fig_agirlikli.png")
    fig.savefig(p, dpi=200)
    plt.close(fig)
    return p


FIG_AG = make_fig_agirlikli()
def make_fig_lr():
    """4.000 yeni soruluk testte baseline, lr 2e-5 ve lr 4e-5 (değerler Tablo 8 ile aynı: results_d3/compare_confirm_d3.json)."""
    vals = {"Baseline (eğitimsiz)": (0.1766, 0.2610, 0.1505), "Genel, lr 2e-5": (0.3004, 0.4298, 0.2601), "Genel, lr 4e-5": (0.3117, 0.4444, 0.2704)}
    cols = ["#9AA2A8", "#6E9FB2", "#1F5F73"]
    metrics = ["nDCG@10", "Recall@10", "MRR@10"]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    fig, ax = plt.subplots(figsize=(6.6, 3.0))
    w = 0.26
    for j, (lab, v) in enumerate(vals.items()):
        xs = [i + (j - 1) * w for i in range(3)]
        bars = ax.bar(xs, v, w * 0.92, color=cols[j], label=lab)
        for x, y in zip(xs, v):
            ax.text(x, y + 0.008, f"{y:.3f}".replace(".", ","), ha="center", fontsize=8)
    ax.set_xticks(range(3)); ax.set_xticklabels(metrics)
    ax.set_ylim(0, 0.52)
    ax.set_ylabel("skor (0–1)")
    ax.legend(frameon=False, loc="upper left", fontsize=8.5)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    pth = os.path.join(IMGK, "fig_lr.png")
    fig.savefig(pth, dpi=200)
    plt.close(fig)
    return pth


FIG_LR = make_fig_lr()

# ---------------------------------------------------------------- docx yardımcıları
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)

st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_after = Pt(5)
st.paragraph_format.line_spacing = 1.08
for lvl, size in ((1, 14), (2, 12)):
    hs = doc.styles[f"Heading {lvl}"]
    hs.font.name = "Times New Roman"; hs.font.size = Pt(size); hs.font.bold = True
    hs.font.color.rgb = RGBColor(0x1F, 0x5F, 0x73)
    hs.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    hs.paragraph_format.space_before = Pt(12 if lvl == 1 else 8)
    hs.paragraph_format.space_after = Pt(4)
    hs.paragraph_format.keep_with_next = True

TOKEN = re.compile(r"(</?[ib]>)")


def add_runs(p, markup, size=None, color=None):
    b = i = False
    for tok in TOKEN.split(markup):
        m = re.fullmatch(r"<(/?)([ib])>", tok)
        if m:
            on = not m.group(1)
            if m.group(2) == "b":
                b = on
            else:
                i = on
            continue
        if not tok:
            continue
        r = p.add_run(tok)
        r.bold, r.italic = b, i
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = color


def body(markup, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    add_runs(p, markup)
    return p


def h1(t):
    return doc.add_heading(t, level=1)


def h2(t):
    return doc.add_heading(t, level=2)


def bullet(markup):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(2)
    add_runs(p, markup)
    return p


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcolor)
    tcPr.append(sh)


def set_cell_margins(table, top=50, bottom=50, left=90, right=90):
    tblPr = table._tbl.tblPr
    m = OxmlElement("w:tblCellMar")
    for k, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        e = OxmlElement(f"w:{k}"); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); m.append(e)
    tblPr.append(m)


def box(title, markup, fill="E8F1F4"):
    """'Kısaca' kutusu: teknik olmayan okuyucu için sade anlatım."""
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    set_cell_margins(t, 90, 90, 140, 140)
    c = t.rows[0].cells[0]
    shade(c, fill)
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    add_runs(p, f"<b>{title}</b>", size=10.5, color=RGBColor(0x1F, 0x5F, 0x73))
    for para_text in markup.split("\n"):
        q = c.add_paragraph()
        q.paragraph_format.space_after = Pt(2)
        q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_runs(q, para_text, size=10.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


_tn = [0]
_fn = [0]


def caption(text, kind):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if kind == "Şekil" else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(4 if kind == "Tablo" else 8)
    p.paragraph_format.keep_with_next = (kind == "Tablo")
    n = _tn if kind == "Tablo" else _fn
    n[0] += 1
    add_runs(p, f"<b>{kind} {n[0]}.</b> {text}", size=10)
    return n[0]


def table(cap, rows, widths, bold_rows=(), align=None, size=9.5, highlight_rows=(), note=None):
    n = caption(cap, "Tablo")
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_cell_margins(t)
    for ri, r in enumerate(rows):
        for ci_, val in enumerate(r):
            c = t.cell(ri, ci_)
            c.width = Cm(widths[ci_])
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            a = (align[ci_] if align else "l")
            p.alignment = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER}[a]
            hdr = ri == 0
            add_runs(p, f"<b>{val}</b>" if (hdr or ri in bold_rows) else val, size=size,
                     color=RGBColor(255, 255, 255) if hdr else None)
            if hdr:
                shade(c, "1F5F73")
            elif ri in highlight_rows:
                shade(c, "F3DDD6")
    if note:
        q = doc.add_paragraph()
        q.paragraph_format.space_before = Pt(2)
        add_runs(q, note, size=9)
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return n


def figure(path, width_cm, cap):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(width_cm))
    return caption(cap, "Şekil")


# ================================================================= İÇERİK
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_runs(t, "<b>Türkçe Bilgi Getirmede Konu Uzmanı Gömme Modelleri ve Genel Model</b>", size=18, color=RGBColor(0x1F, 0x5F, 0x73))
t2 = doc.add_paragraph()
t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_runs(t2, "Üç Deneyle Karşılaştırma — Kişisel Proje Raporu", size=13)
t3 = doc.add_paragraph()
t3.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_runs(t3, "<b>Mehmet İnan</b>   |   Temel model: ytu-ce-cosmos/modernbert-tr-embed   |   Ana ölçüt: nDCG@10", size=10.5)

box("Bu rapor nasıl okunur?",
    "Her bölümün başında mavi bir <b>“Kısaca”</b> kutusu vardır; konuya yeni olan okuyucu için sade bir anlatımdır. "
    "Kutunun altındaki metin teknik ayrıntıyı verir (sayılar, aralıklar, kurallar). Yalnızca kutuları okuyan biri "
    "çalışmanın ne yaptığını ve ne bulduğunu anlayabilir; teknik okuyucu sayılara ve yönteme kutunun altından ulaşır.\n"
    "Raporda üç tür cümle ayrılır: <b>ölçülen</b> (sayıyla gösterilen), <b>betimsel gözlem</b> (sayıdan çıkan ama ayrıca "
    "sınanmayan yorum) ve <b>hipotez</b> (olası neden; sınanmadı).")

h1("1. Özet")
box("Kısaca",
    "Bir arama sisteminin Türkçe soruya doğru cevabı bulabilmesi için hazır bir yapay zekâ modelini kendi verimizle "
    "eğittik (ince ayar). Soru şuydu: veriyi konulara bölüp her konu için ayrı bir “uzman” model eğitmek mi, yoksa tüm "
    "veriyle tek bir “genel” model eğitmek mi daha iyi? Üç ayrı deney yaptık. Eğitim, modelin daha zayıf olduğu sağlık "
    "sorularında başarıyı belirgin biçimde artırdı. Ama uzmanlar genel modeli geçemedi; en sağlam deneyde genel model "
    "biraz daha iyi çıktı. Bu olumsuz sonucu olduğu gibi raporladık.")
body("Bu çalışma, Türkçe bilgi getirmede veriyi konulara bölüp ayrı uzman gömme modelleri eğitmenin mi, yoksa tüm "
     "veriyle tek bir genel model eğitmenin mi daha iyi sonuç verdiğini üç deneyle inceler. Hazır Türkçe gömme modeli "
     "(modernbert-tr-embed) MS MARCO-TR (D1), üç tıbbi uzmanlık (D2) ve D2'den ayrık altı tıbbi uzmanlıkta üç tohumlu "
     "bir replikasyon (D3) düzeninde ince ayarlandı. Tüm kurallar ve hipotezler sonuçlardan önce kilitlendi; test "
     "bölmesi her deneyde yalnızca bir kez açıldı.")
body(f"<b>S1 (Eğitimin etkisi).</b> D1'de baseline zaten {fmt(nd(d1, 'baseline'))} idi ve eğitim ölçülebilir bir kazanç "
     "getirmedi (olası neden tavan etkisi; sınanmadı). İyileşme payı olan D2 ve D3'te ince ayar baseline'ı +0,09 ile "
     "+0,13 puan arasında iyileştirdi. "
     f"<b>S2 (Uzman – genel).</b> D2'de fark kanıtlanamadı ({fmt(d2['karsilastirma']['K1']['genel']['fark'], 4, True)}). D3'te genel "
     f"model, oracle uzmanlardan {fmt(abs(d3['birincil']['H1']['fark']), 3)} puan (Holm p = {fmt(d3['birincil']['H1']['p_holm'])}), "
     f"yönlendirmeli topluluktan {fmt(abs(d3['birincil']['H2']['fark']), 3)} puan (p = {fmt(d3['birincil']['H2']['p_holm'])}) daha iyi çıktı. "
     f"<b>S3 (Birleştirme).</b> Skor ortalaması her iki deneyde genelden kötüydü. Yönlendirmeli uzman ile genelin karışımı "
     f"genelden {fmt(d3['birincil']['H3']['fark'], 4, True)} iyiydi; fark, önceden belirlenen 0,01'lik pratik marjın altında kaldı. "
     f"Ağırlıklı birleştirme ortalamayı düzeltti ama genele yetmedi (keşifsel). Ek taramada 4e-5 öğrenme hızı, 4.000 yeni "
     "soruda 2e-5'e göre +0,0113 nDCG@10 sağladı.")

h1("2. Giriş ve Amaç")
box("Kısaca",
    "Arama sistemleri soruyu ve metinleri sayılara (vektörlere) çevirir; anlamca yakın olanları bulur. Bu çeviriyi yapan "
    "modele <b>gömme modeli</b> denir. Hazır model genel Türkçe için iyidir ama belirli bir alanda (örneğin tıp) "
    "zayıf kalabilir. Çözüm, modeli o alanın örnekleriyle yeniden eğitmektir; buna <b>ince ayar</b> denir. "
    "Bu projede ince ayarın iki yolunu karşılaştırdık: <b>tek genel model</b> ve <b>konu başına uzman modeller</b>.")
body(f"Gömme modelleri bir soruyu ve pasajları aynı vektör uzayına yerleştirerek anlamsal arama yapılmasını sağlar "
     f"{cite('sbert', 'dpr')}. Genel amaçlı bir model belirli bir alanda yeterince iyi sıralama yapamadığında alan "
     f"verisiyle ince ayar yaygın bir çözümdür {cite('beir', 'gpl')}. Bu çalışma ince ayarın nasıl düzenleneceğine dair "
     "bir soruyu ele alır: veri konulara bölünüp her konu için ayrı bir uzman model mi eğitilmeli, yoksa tüm veriyle "
     "tek bir genel model mi?")
body("Uzman yaklaşımının çekici yanları vardır: uzmanlar birbirinden bağımsız ve paralel eğitilebilir, bir konunun "
     "verisi güncellendiğinde yalnızca ilgili model yeniden eğitilir ve her model kendi konusunun dağılımına odaklanır. "
     "Öte yandan her uzman verinin yalnızca bir bölümünü görür ve çıkarımda soruyu doğru uzmana yönlendirmek gerekir; "
     "yönlendirme hataları sıralamayı bozabilir. İki etkinin bileşkesi önceden bilinemez, bu yüzden ölçülmesi gerekir.")
body("<b>Araştırma soruları:</b>")
bullet("<b>S1:</b> Hazır bir Türkçe gömme modelinin ince ayarı, görülmemiş test sorularında arama başarısını artırır mı?")
bullet("<b>S2:</b> Konu uzmanları, tüm veriyle eğitilen genel modelden daha iyi midir?")
bullet("<b>S3:</b> Uzmanların birleşimi (skor ortalaması, yönlendirme, genel modelle karışım) tek başına uzmandan ya da genel modelden daha iyi midir?")
body("<b>Ödevin istediği ile bizim eklediğimiz.</b> Ödev; baseline (eğitimsiz model), genel model, konu uzmanları ve "
     "uzmanların birleşimi olan bir ensemble ister; birleştirme yöntemi belirtilmemiştir. Kontrol modeli, oracle "
     "değerlendirmesi, ikinci ve üçüncü birleştirme yöntemi (yönlendirmeli, yönlendirmeli + genel, ağırlıklı) ve ek "
     "öğrenme hızı taraması bizim eklediğimiz ölçümlerdir. Ödev metni klasörde olmadığından bu ayrım, proje analiz özetine dayanır.")

h1("3. Temel Kavramlar")
box("Kısaca",
    "Aşağıdaki tablo raporda geçen terimleri günlük dille açıklar. Teknik okuyucu için formül ve ayrıntı sonraki bölümlerdedir.")
table("Raporda geçen terimler",
      [["Terim", "Ne demek? (sade)", "Teknik karşılığı"],
       ["Gömme modeli", "Metni anlamını koruyan bir sayı listesine çeviren model.", "Soru ve pasajı aynı vektör uzayına yerleştirir; skor kosinüs benzerliğidir."],
       ["İnce ayar", "Hazır modeli kendi örneklerimizle yeniden eğitmek.", "Soru–doğru pasaj çiftleriyle MNRL/Contrastive kaybı ile eğitim."],
       ["Baseline", "Eğitimden önceki model; karşılaştırma noktası.", "Aynı temel model, ince ayarsız."],
       ["Genel model", "Tüm konuların verisiyle eğitilen tek model.", "Konu etiketi kullanmaz."],
       ["Uzman", "Yalnızca bir konunun verisiyle eğitilen model.", "Konu başına bir model."],
       ["Kontrol", "Uzmanla aynı veri miktarında ama konuları karışık eğitilen model.", "Veri miktarı etkisini konu etkisinden ayırmaya yarar."],
       ["Oracle", "Sorunun konusu bilinseydi, doğru uzmana gidilseydi çıkacak sonuç (üst sınır).", "Gerçek konu etiketiyle uzman seçimi; gerçek bir sistem değildir."],
       ["Ensemble", "Birden fazla modelin skorunu birleştirmek.", "Ortalama, yönlendirmeli seçim, genelle karışım, ağırlıklı ortalama."],
       ["Yönlendirici", "Sorunun hangi konuya ait olduğuna karar veren basit kural.", "Eğitimsiz modelle konu merkezine en yakın uzman."],
       ["nDCG@10", "Doğru cevap ilk 10 sonuçta ve ne kadar üstteyse o kadar yüksek puan (0–1).", "r sırası ≤ 10 ise 1/log2(r+1), değilse 0; sorular üzerinde ortalama."],
       ["Tohum (seed)", "Eğitimin rastgelelik başlangıcı; tekrarda sonuç ne kadar oynuyor?", "D3'te 42, 43, 44."],
       ["Güven aralığı (%95)", "Farkın makul olarak hangi değerler arasında olabileceği.", "10.000 eşli bootstrap. Aralık 0'ı içeriyorsa fark kanıtlanamamıştır."],
       ["Holm düzeltmesi", "Aynı anda birden çok karşılaştırma yapınca şans eseri “anlamlı” çıkmayı engeller.", f"Çoklu karşılaştırma düzeltmesi {cite('holm')}; D3'te H1–H3."],
       ["Pratik marj", "Fark istatistiksel olarak gerçek olsa bile işe yarayacak kadar büyük mü?", "Kendi seçimimiz: 0,01 nDCG@10."]],
      [3.0, 6.9, 6.7], size=9)

h1("4. İlgili Çalışmalar")
box("Kısaca",
    "Başka araştırmacılar da farklı alanlarda modelin ince ayarını, konuya göre uzman modeller kurmayı ve uzmanları "
    "birleştirmeyi denemiş. Bizim farkımız, uzmanları aynı kaynağın konu dilimleri üzerinde <b>tam model</b> olarak "
    "eğitmemiz ve bir kontrol modeli ile genel modeli aynı testte karşılaştırmamız.")
body(f"<i>Alan uyarlama.</i> BEIR {cite('beir')}, gömme modellerinin eğitim verisi dışındaki alanlarda zayıflayabildiğini "
     f"gösteren heterojen bir kıyaslamadır. GPL {cite('gpl')}, hedef alanda etiketli soru yoksa sentetik soru üretimiyle "
     "uyarlama önerir; bizde etiketli soru–cevap çiftleri hazır olduğundan doğrudan denetimli ince ayar uygulandı.")
body(f"<i>Uzman ve yönlendirme.</i> RouterRetriever {cite('router')}, farklı alanlarda eğitilmiş uzmanlar arasında sorguya "
     f"göre seçim yapar; bizim yönlendirmeli topluluğumuza en yakın yaklaşımdır. DESIRE-ME {cite('desire')} uzmanların "
     f"etkisini sorunun alanına göre ayarlar. Sokli ve ark. {cite('sokli')} yoğun geri getirmede uzman karışımlarını inceler. "
     f"Branch-Train-Merge {cite('btm')} ve Branch-Train-MiX {cite('btx')} dil modelleme içindir; konu bazlı uzman "
     "eğitiminin kavramsal dayanağıdır.")
body(f"<i>Temel model ve kayıp.</i> Temel model, ModernBERT {cite('modernbert')} üzerine kurulu, Türkçe bir gömme "
     f"modelidir {cite('cosmos')}. MNRL kaybı, aynı toplu işteki (batch) diğer örnekleri negatif sayma fikrine dayanır {cite('henderson')}. "
     f"Türkçede MS MARCO-TR ile geri getirme ince ayarı yapan çalışmalar vardır {cite('turkembed')}.")
body("Yaptığımız literatür taraması sistematik değildir; birebir aynı tasarımı yapan bir çalışma bulamadık, ancak böyle "
     "bir çalışmanın olmadığını söyleyemeyiz.")

h1("5. Yöntem")
h2("5.1 Genel akış")
box("Kısaca",
    "Her deney aynı beş adımı izledi: veriyi hazırla, eğitim–doğrulama–test olarak ayır ve temizle, modelleri eğit, "
    "sistemleri kur, testi <b>tek sefer</b> çalıştır. Test sonucuna bakıp ayar değiştirmedik; kuralları önceden yazdık.")
figure(os.path.join(IMG, "fig1_akis.png"), 7.0, "Her deneyin akışı. Test, tüm ayarlar kilitlendikten sonra yalnızca bir kez çalıştırılır.")

h2("5.2 Üç deney ve veri")
box("Kısaca",
    "<b>D1:</b> Çevrilmiş bir web arama verisi. Model bunu zaten bilir, başlangıç başarısı çok yüksek (0,92) olduğu için "
    "iyileşme alanı dardır. <b>D2:</b> Bir doktor-soru–cevap sitesinden üç tıbbi konu. <b>D3:</b> Aynı siteden D2'de "
    "kullanılmayan altı yeni tıbbi konu; üç farklı tohumla tekrarlandı. D3, D2'nin belirsizliğini gidermek için kuruldu.")
rows = [["Özellik", "Deney 1 (D1)", "Deney 2 (D2)", "Deney 3 (D3)"],
        ["Kaynak", f"MS MARCO-TR {cite('msmarco', 'trtriplets')}", f"doktorsitesi {cite('doktor')}", "doktorsitesi (D2'den ayrık)"],
        ["Konular", "teknoloji, yemek-beslenme, coğrafya-seyahat (anahtar kelime)", "kadın hastalıkları ve doğum, beyin ve sinir cerrahisi, ruh sağlığı", "dahiliye, çocuk sağlığı, ortopedi, üroloji, genel cerrahi, fiziksel tıp"],
        ["Eğitim (konu / genel)", "2.500 / 7.500", "2.000 / 6.000", "2.000 / 12.000"],
        ["Doğrulama / test (konu başına)", "300 / 500", "300 / 500", "300 / 500"],
        ["Test sorusu / havuz (pasaj)", f"{d1['havuz']['soru']:,} / {d1['havuz']['benzersiz_pasaj']:,}".replace(",", "."),
         f"{d2['havuz']['soru']:,} / {d2['havuz']['benzersiz_pasaj']:,}".replace(",", "."), f"{d3['havuz']['soru']:,} / {d3['havuz']['benzersiz_pasaj']:,}".replace(",", ".")],
        ["Tohum sayısı", "1", "1", "3 (42, 43, 44)"],
        ["Kayıp / öğrenme hızı", "Contrastive (zor negatif), 1e-6", "MNRL, 2e-5", "MNRL, 2e-5"],
        ["Yönlendirici doğruluğu", fmt(d1["yonlendirici"]["dogruluk"], 3), fmt(d2["yonlendirici"]["dogruluk"], 3), fmt(d3["yonlendirici"]["dogruluk"], 3)]]
table("Üç deneyin kurgusu", rows, [3.6, 4.2, 4.4, 4.4], size=9)
body("Her sorunun havuzda tek ilgili pasajı vardır; havuz, test pasajları ve 10.000 sabit çeldiriciden oluşur. "
     "Çeldiriciler aynı dosyadan alınır ve dosya karması (sha256) her ölçümde doğrulanır. Konu etiketi D2 ve D3'te "
     "doktorun uzmanlığıdır; D1'de etiket olmadığından anahtar kelimeyle üretilmiştir (elle doğrulama sayıları tamamlanmadı).")

h2("5.3 Sistemler")
box("Kısaca",
    "Karşılaştırdığımız sekiz “sistemi” iki gruba ayırabiliriz: <b>tek model</b> olanlar (baseline, kontrol, genel) ve "
    "<b>uzmanlı</b> olanlar. Uzmanlı sistemlerde asıl fark, hangi uzmanın cevabına güvenildiğidir.")
table("Karşılaştırılan sistemler ve nasıl hesaplandıkları",
      [["Sistem", "Ne yapar?", "Nasıl hesaplanır?"],
       ["baseline", "Eğitimsiz temel model.", "Soru–pasaj kosinüs skoru."],
       ["genel", "Tüm konuların verisiyle eğitilmiş tek model.", "Kendi skoru."],
       ["kontrol", "Uzmanla aynı boyutta, konuları karışık veriyle eğitilmiş model.", "Kendi skoru."],
       ["uzman (oracle)", "Her soru, gerçek konusunun uzmanına gider (üst sınır).", "E[gerçek konu, soru]"],
       ["ens. (ortalama)", "Altı uzmanın skorlarının eşit ağırlıklı ortalaması.", "E.mean(uzman ekseni)"],
       ["ens. (yönlendirmeli)", "Soru, yönlendiricinin seçtiği tek uzmana gider.", "E[seçilen uzman, soru]"],
       ["yönl. + genel (yalnız D3)", "Yönlendirmeli uzman ile genel modelin eşit ağırlıklı ortalaması.", "0,5 × yönlendirmeli + 0,5 × genel"],
       ["ens. (ağırlıklı, keşifsel)", "Her uzmanın skoru, sorunun o konuya benzerliğinin softmax ağırlığıyla toplanır.", "Σ w_k × uzman_k; w = softmax(benzerlik / T), T = 0,02"]],
      [3.4, 6.6, 6.6], size=9)
body("Burada E, altı uzmanın tüm test sorularını ve havuz pasajlarını puanlamasıyla oluşan skor tablosudur. Oracle yeni bir "
     "model değildir ve yeniden eğitim gerektirmez: aynı uzmanların skorlarından, gerçek konu etiketiyle satır seçilir. "
     "Yönlendirmeli sistem de aynı tablodan satır seçer; tek fark seçimi yönlendiricinin yapmasıdır.")

h2("5.4 Yönlendirici")
box("Kısaca",
    "Yönlendirici eğitilen bir model değildir. Her konunun eğitim sorularının “ortalama noktası” hesaplanır; yeni bir "
    "soru hangi ortalama noktaya en yakınsa o konunun uzmanına gönderilir. Konular birbirine yakınsa (D3) yönlendirici daha sık yanılır.")
body(f"Eğitimsiz temel modelle tüm eğitim sorularının gömmeleri alınır ve konu başına ortalama (merkez) hesaplanır; "
     f"bir soru, kosinüs benzerliği en yüksek merkezin uzmanına gönderilir. Doğruluk D1'de {fmt(d1['yonlendirici']['dogruluk'], 3)}, "
     f"D2'de {fmt(d2['yonlendirici']['dogruluk'], 3)}, D3'te {fmt(d3['yonlendirici']['dogruluk'], 3)} olarak ölçüldü.")

h2("5.5 Ölçüm ve istatistik")
box("Kısaca",
    "nDCG@10, “doğru cevap ilk 10'da mı, ne kadar üstte?” sorusunun puanıdır. Doğru cevap 1. sıradaysa 1,0; ilk 10'un "
    "dışındaysa 0. Örneğin doğru cevap 2. sıradaysa puan yaklaşık 0,63, 6. sıradaysa yaklaşık 0,36'dır. "
    "Farkların şans eseri olup olmadığını “bootstrap” denen yeniden örnekleme ile ölçtük.")
body(f"<b>nDCG@10</b> {cite('ndcg')}: doğru pasajın sırası r ≤ 10 ise 1/log2(r + 1), değilse 0; tüm sorularda ortalama. "
     "Recall@10 ve MRR@10 de raporlanır. Farklar (A − B) aynı sorular üzerinde eşli bootstrap ile (10.000 yeniden örnekleme, "
     f"%95 aralık) {cite('bootstrap')} sınanır. D3'te H1–H3 için Holm düzeltmesi uygulanır; D1–D2 ve diğer karşılaştırmalar "
     "düzeltmesiz ve betimseldir. Pratik marj 0,01 nDCG@10'dur (kendi seçimimiz).")
body("<b>Test disiplini.</b> Test bölmesi her deneyde yalnızca bir kez açıldı; kurallar, hipotezler ve ağırlıklar testten önce "
     "yapılandırma dosyasına yazıldı. Test sonucu ile ayar yapılmadı.")

h1("6. Bulgular")
h2("6.1 S1: Eğitim başarıyı artırdı mı?")
box("Kısaca",
    "Evet, ama sadece iyileşme payı olan sağlık verisinde. Hazır model sağlık sorularında 0,17–0,19 aldı; ince ayardan sonra "
    "0,26–0,31'e çıktı. Çevrilmiş web aramasında model zaten 0,92 aldığı için eğitim fark yaratmadı. "
    "(Skorlar 0 ile 1 arasındadır; 1 en iyisidir.)")
rows = [["Sistem", "D1 (MS MARCO-TR)", "D2 (3 tıbbi konu)", "D3 (6 konu, 3 tohum ort.)"]]
for lab, k in (("baseline", "baseline"), ("kontrol (karışık veri)", "control"), ("genel (tüm veri)", "general"),
               ("uzman (oracle)", "expert_oracle"), ("ens. (ortalama)", "ensemble_mean"), ("ens. (yönlendirmeli)", "ensemble_routed"),
               ("yönl. + genel", "routed_plus_general")):
    rows.append([lab, fmt(nd(d1, k)) if k in d1["sistemler"] else "—", fmt(nd(d2, k)) if k in d2["sistemler"] else "—", fmt(nd(d3, k, K3))])
table("Üç deneyde sistemlerin test nDCG@10 değerleri", rows, [4.4, 4.0, 4.0, 4.2], size=9.5, align=["l", "c", "c", "c"],
      note=f"D1'de sistemler arası farklar anlamlı değildir (en büyük fark +0,0019, aralık 0'ı içerir). D2 ve D3'te eğitilen her sistem baseline'ı geçti (+0,086 ile +0,134); tüm aralıklar 0'ın üstündedir.")
figure(os.path.join(IMG, "fig2_kazanc.png"), 8.0, "Baseline'a göre nDCG@10 kazancı, üç deney için. D1'de kazanç sıfıra yakındır.")

h2("6.2 S2: Uzman mı, genel mi?")
box("Kısaca",
    "Uzmanlar genel modeli geçemedi. D2'de iki model arasında fark kanıtlanamadı. Daha sağlam kurulan D3'te ise genel model "
    "uzmanlardan gerçekten biraz daha iyiydi. Yani “her konuya ayrı uzman” fikri bu verilerde işe yaramadı.")
h3 = d3["birincil"]
table("D3 birincil hipotezler (test, 3.000 soru; önceden kayıtlı, Holm düzeltmeli)",
      [["", "Karşılaştırma (A − B)", "Fark [%95 aralık]", "p (Holm)"],
       ["H1", "uzman (oracle) − genel", ci(h3["H1"]), fmt(h3["H1"]["p_holm"])],
       ["H2", "ens. (yönlendirmeli) − genel", ci(h3["H2"]), fmt(h3["H2"]["p_holm"])],
       ["H3", "yönl. + genel − genel", ci(h3["H3"]), fmt(h3["H3"]["p_holm"])]],
      [1.2, 5.4, 6.6, 2.4], align=["c", "l", "c", "c"],
      note=f"D2'de oracle − genel: {ci(d2['karsilastirma']['K1']['genel'])}; aralık 0'ı içerdiğinden fark kanıtlanamadı.")
figure(os.path.join(IMG, "fig3_farklar.png"), 7.4, "Uzman ve genel model arasındaki nDCG@10 farkları (%95 eşli bootstrap aralığı). Dolu nokta: aralık 0'ı dışlıyor. Gölge: ±0,01 pratik marj.")
body("D2 ve D3 farklı konu ve veri kümeleriyle yürütüldüğünden kontrollü bir karşılaştırma değildir; D3, D2'yi çürütmez, "
     "belirsizliğini daha güçlü bir tasarımla daraltır. D2'de her uzman kendi konusunda en iyisidir; ancak konu dışı "
     "uzmanlar da baseline'ı geçer, yani kazancın bir bölümü konuya özel olmayıp soru–cevap alanına genel bir uyumdan "
     "gelmiş olabilir (hipotez).")
figure(os.path.join(IMG, "fig4_uzman_matris.png"), 7.0, "D2 test: uzman × soru konusu nDCG@10. Çerçeveli hücreler uzmanın kendi konusudur; bu üç değer oracle sistemini oluşturur.")

h2("6.3 S3: Birleştirme işe yaradı mı?")
box("Kısaca",
    "Uzmanların skorlarını düz ortalamak genel modelden kötü sonuç verdi. Yönlendirmeli seçim biraz daha iyiydi ama yine "
    "genelin altında kaldı. Yalnızca <b>yönlendirmeli uzman + genel model</b> karışımı genelden biraz iyiydi; fark gerçek "
    "ama çok küçük (yaklaşık %3), önceden koyduğumuz “işe yarar” eşiğinin (0,01) altında.")
b3 = d3["betimsel"]
body(f"Skor ortalaması her iki deneyde de genel modelden kötüdür (D3: {ci(b3['K3'])}, düzeltmesiz). Yönlendirmeli topluluk "
     f"D2'de genelden ayrışmadı ({fmt(nd(d2, 'ensemble_routed') - nd(d2, 'general'), 4, True)}), D3'te genelin altında kaldı. "
     f"Yönlendirmenin oracle'a göre bedeli D3'te {ci(b3['K8'])}'dir. Eşit boyutlu karışık veriyle eğitilen kontrol modeli "
     f"oracle uzmandan {ci(b3['K2'])} düşüktür; aynı veri miktarında konuya odaklanmak fayda sağlamıştır. "
     f"H3'te karışım genelden {fmt(h3['H3']['fark'], 4, True)} iyidir ve üç tohumda da aynı yöndedir; ancak 0,01'lik marjın altındadır "
     "ve doğrulama bölmesinde aynı karşılaştırma ayrışmamıştı. Karışımın kazancının uzmanlıktan mı, herhangi iki farklı "
     "modelin ortalamasından mı geldiği ayrıştırılmadı.")

h2("6.4 Ağırlıklı birleştirme (keşifsel)")
box("Kısaca",
    "Düz ortalama her uzmana eşit söz hakkı verir; yönlendirmeli seçim tek uzmanı dinler. <b>Ağırlıklı ortalama</b> ikisinin "
    "arasıdır: sorunun konusuna yakın uzmana daha çok söz hakkı verir. Sonuç: ortalamadan daha iyi, genelden daha kötü. "
    "<b>Önemli:</b> bu ölçüm “keşifsel”dir, yani kanıt değil, ek bir gözlemdir. Nedeni aşağıda.")
body("Ağırlık, sorunun her konu merkezine kosinüs benzerliğinin softmax'ıyla (sıcaklık T = 0,02) hesaplandı. T değeri D2 "
     "doğrulamasından alındı, D3 testine bakılarak seçilmedi ve başka değer denenmedi. Ölçüm, D3 testi H1–H3 için "
     "tamamlandıktan sonra, aynı sorular, havuz ve tohumlarla yapıldı.")
bd = ag["betimsel"]
rows = [["Sistem", "nDCG@10", "Genelden fark [%95 aralık]", "Tür"],
        ["yönl. + genel", fmt(nd(d3, "routed_plus_general", K3)), ci(h3["H3"]), "Kayıtlı (H3)"],
        ["genel", fmt(nd(d3, "general", K3)), "—", "Referans"],
        ["uzman (oracle)", fmt(nd(d3, "expert_oracle", K3)), ci(h3["H1"]), "Kayıtlı (H1)"],
        ["ens. (ağırlıklı)", fmt(nd(ag, "soft_raw", K3)), ci(bd["soft_raw-general"]), "Keşifsel"],
        ["ens. (yönlendirmeli)", fmt(nd(d3, "ensemble_routed", K3)), ci(h3["H2"]), "Kayıtlı (H2)"],
        ["ens. (ortalama)", fmt(nd(d3, "ensemble_mean", K3)), ci(b3["K3"]), "Betimsel"]]
table("D3 birleştirme yöntemleri ve genelden fark (test, 3.000 soru, 3 tohum ortalaması)", rows, [3.9, 2.2, 6.6, 3.2],
      highlight_rows=(4,), bold_rows=(4,), align=["l", "c", "c", "c"],
      note="Kayıtlı: testten önce kaydedilen H1–H3 (Holm). Betimsel: düzeltmesiz. Vurgulu satır keşifsel ölçümdür.")
figure(FIG_AG, 14.5, "Genelden fark ve %95 aralık. Turuncu satır keşifsel ölçümdür; D3 testi bu ölçüm için ikinci kez açılmıştır.")
body(f"Ağırlıklı topluluk, eşit ağırlıklı ortalamadan daha iyidir ({ci(bd['soft_raw-ensemble_mean'])}); yönlendirmeliden farkı "
     f"küçüktür ve aralık 0'ı içerir ({ci(bd['soft_raw-ensemble_routed'])}); genel modelin altında kalır ({ci(bd['soft_raw-general'])}). "
     "Üç farkın işareti üç tohumda da aynıdır. Yani ağırlık vermek ortalamayı iyileştirmiş, ancak genel modeli geçmeye yetmemiştir.")
body("<b>Neden keşifsel?</b>")
bullet("<b>Test ikinci kez açıldı.</b> D3 testi H1–H3 için bir kez kullanılmıştı; aynı test üzerinde yeni karşılaştırmalar yapıldıkça tesadüfen iyi görünen bir sonuç bulma ihtimali artar.")
bullet("<b>Düzeltme yok.</b> H1–H3 Holm düzeltmesiyle sınandı; bu karşılaştırma o aileye eklenmedi, bu yüzden aralıklar tek başına anlamlılık kanıtı sayılmaz.")
bullet("<b>Ayar önceden yazıldı.</b> Yöntem ve T ölçümden önce kaydedildi ve D3 testine bakılarak değiştirilmedi; bu, seçim hatası riskini azaltır, ortadan kaldırmaz.")
body("Bu nedenle sonuç, ana bulguları değiştirmeyen tamamlayıcı bir gözlemdir. D2 doğrulamasında ağırlıklı topluluk genel "
     "modele yakındı; D3'te bu görülmedi. Olası bir neden, D3 konularının birbirine yakın olması nedeniyle ağırlıkların daha "
     f"yumuşak çıkmasıdır (ortalama en büyük ağırlık D3'te {fmt(ag['agirlik_istatistikleri']['ortalama_maks_agirlik'], 2)}); bu sınanmadı. "
     f"Bir ders notunda {cite('amasyali')}, klasik sınıflandırma toplulukları için ağırlıklandırmanın yalnızca üyelerin kararları "
     "birbirinden en çok farklı olduğu algoritmada fayda sağladığı, üyeler birbirine benzediğinde etkisiz kaldığı belirtilir; "
     "bu bulgu bizim geri getirme ortamımıza doğrudan taşınamaz.")

h2("6.5 Sonuçlar tohumdan tohuma değişiyor mu?")
box("Kısaca",
    "D3'ü üç ayrı rastgele başlangıçla tekrarladık. Sonuçlar birbirine çok yakın çıktı; yani bulduğumuz farklar şans eseri bir "
    "başlangıç etkisi değil.")
gs = [d3["tohum_tablosu"]["general"][k] for k in sorted(d3["tohum_tablosu"]["general"])]
body(f"Genel model için tohumlar arası yayılım ({fmt(max(gs) - min(gs), 3)}), uzman–genel farkından (0,010) küçüktür ve üç "
     "tohumun hepsinde farkın işareti aynıdır. Eğitim sırasında tohumun örnekleme sırasına iletilmediği bir kütüphane sorunu "
     "saptandı (iki tohum birebir aynı çıktı verdi); düzeltilip s43 ve s44 yeniden eğitildi.")
figure(os.path.join(IMG, "fig5_tohum.png"), 7.4, "D3 test nDCG@10: her nokta bir tohum (42, 43, 44); sayı ortalamadır.")

h2("6.6 Ek tarama: öğrenme hızı ve epoch")
box("Kısaca",
    "Ana testler bittikten sonra, yalnızca genel model için “daha fazla mı eğitelim, daha hızlı mı öğretelim?” sorusunu "
    "doğrulama verisinde denedik. Yalnızca öğrenme hızını 2e-5'ten 4e-5'e çıkarmak işe yaradı. Bu kazancı yeni 4.000 soruluk "
    "bir testte doğruladık: küçük ama gerçek bir iyileşme.")
table("D3 genel modeli: epoch ve öğrenme hızı taraması (doğrulama)",
      [["Ayar", "Epoch", "Öğr. hızı", "nDCG@10", "Fark"],
       ["Referans", "3", "2e-5", "0,3103", "—"], ["A", "5", "2e-5", "0,3128", "+0,0025"], ["B", "8", "2e-5", "0,3091", "−0,0012"],
       ["C", "3", "1e-5", "0,2961", "−0,0142"], ["D", "3", "4e-5", "0,3225", "+0,0122"], ["E", "6", "1e-5", "0,3020", "−0,0083"],
       ["D, üç tohum ort.", "3", "4e-5", "0,3184", "+0,0080"]],
      [4.2, 2.0, 2.6, 3.0, 3.0], bold_rows=(7,), align=["l", "c", "c", "c", "c"],
      note="Son satır dışındaki değerler tohum 42'ye aittir. Son satırdaki fark, referansın üç tohum ortalamasına (0,3104) göredir.")
table("lr 4e-5 doğrulama testi (genel model, 4.000 yeni soru, 5 konu × 800)",
      [["Sistem", "nDCG@10", "Recall@10", "MRR@10"],
       ["Baseline (eğitimsiz)", "0,1766", "0,2610", "0,1505"], ["Genel, lr 2e-5", "0,3004", "0,4298", "0,2601"],
       ["Genel, lr 4e-5", "0,3117", "0,4444", "0,2704"]],
      [5.8, 3.0, 3.0, 3.0], bold_rows=(3,), align=["l", "c", "c", "c"],
      note="Üç tohum ortalaması. nDCG@10 farkı (4e-5 − 2e-5): +0,0113 [+0,0077; +0,0149], p = 0,0001; üç tohumun üçünde de pozitif. "
           "Etki küçüktür (göreli yaklaşık %4) ve alt sınır 0,01'lik pratik marjın altındadır. Fiziksel tıpta kullanılmamış satır kalmadığından bu konu yoktur.")
figure(FIG_LR, 13.5, "4.000 yeni soruluk testte baseline, lr 2e-5 ve lr 4e-5 (üç tohum ortalaması). Kazanç yalnızca genel model içindir; uzmanlar 4e-5 ile eğitilmedi.")

h1("7. Tartışma: Ne ölçüldü, ne hipotez?")
box("Kısaca",
    "Aşağıdaki tablo, bulduklarımızı iki sütuna ayırır: sayıyla gösterdiğimiz şeyler ve bunların olası nedenleri. "
    "Olası nedenleri bu çalışmada ayrıca sınamadık.")
table("Ölçülen ve hipotez olan ifadeler",
      [["Ölçülen / betimsel gözlem", "Hipotez (olası neden; sınanmadı)"],
       ["İyileşme payı olan sağlık verisinde ince ayar +0,09…+0,13 kazandırdı; D1'de kazanç yok.", "D1'de baseline'ın zaten 0,92 olması (tavan etkisi) ve temel modelin MS MARCO-TR'yi eğitimde görmüş olması."],
       ["D3'te genel model oracle uzmanlardan ve yönlendirmeli topluluktan anlamlı biçimde iyi.", "Veri miktarı: genel model uzmandan 3 (D1, D2) ve 6 (D3) kat fazla veri görür; kontrol bunu kısmen ayırır."],
       ["Oracle bile genelin altında; yönlendirmenin bedeli (≈0,006) farkın küçük bir kısmıdır.", "Kaybın asıl kaynağı yönlendirme hatası değil, uzmanların kendi sınırlarıdır."],
       ["Skor ortalaması genelden kötü; ağırlıklı ortalama bunu düzeltiyor ama genele yetmiyor (keşifsel).", "Konu dışı uzmanlar sıralamaya gürültü katıyor; D3'te konular birbirine yakın olduğundan ağırlıklar yumuşak."],
       ["Yönl. + genel genelden +0,0095 iyi, marjın altında.", "Kazanç uzmanlıktan değil, herhangi iki farklı modelin ortalamasından gelebilir (genel + kontrol gibi bir kontrol yapılmadı)."]],
      [8.3, 8.3], size=9)
body("Karışım yedi ayrı gömme indeksi (genel + altı uzman) ve soru başına iki kodlama gerektirir (tahmini; gecikme ve bellek "
     "ölçülmedi). Göreli kazancı yaklaşık %3 olduğundan (0,0095 / 0,2947) tek başına bir genel modeli bırakıp karışıma "
     "geçmek için yeterli bir gerekçe değildir.")

h1("8. Sınırlılıklar")
for s in ("Sağlık deneyleri (D2, D3) tek siteye (doktorsitesi), D1 tek bir çeviri derlemine dayanır; başka kaynaklara genelleme ölçülmedi.",
          "Her sorunun tek ilgili pasajı vardır; soruya iyi yanıt veren başka bir pasaj yukarı çıkarsa yanlış sayılır. Havuz küçüktür (yaklaşık 11–14 bin pasaj) ve gerçek bir arama ölçeğini temsil etmez.",
          "D1 ve D2 tek tohumludur. D1–D2'deki karşılaştırmalar düzeltmesizdir; D3'te yalnızca H1–H3 düzeltmelidir, konu bazlı aralıklar ve betimsel çiftler düzeltmesizdir.",
          "Genel model uzmandan 3–6 kat veri görür; kontrol bu farkı kısmen ayırır.",
          "D3 testi ağırlıklı birleştirme için ikinci kez açıldı; bu ölçüm keşifsel olarak değerlendirilmelidir.",
          "Sağlık verisinde imza ve şablon cevap kalıpları kalmış olabilir; elle denetlenmedi. Rapora soru–cevap metni konmadı; çalışma tıbbi tavsiye sistemi değildir.",
          "D1 konu etiketleri anahtar kelimeyle üretildi. Temel modelin eğitim verileri ve damıtma geçmişi ince ayarın katkısını sınırlamış olabilir.",
          "4e-5 öğrenme hızının kazancı yalnızca D3'ün genel modeli ve 5 konu için doğrulandı; uzman, kontrol ve topluluk sistemleri bu ayarla eğitilmedi."):
    bullet(s)

h1("9. Sonuç ve Sonraki Adımlar")
box("Kısaca",
    "Hazır Türkçe modeli kendi sağlık verimizle eğitmek başarıyı belirgin artırdı. Ama “her konuya ayrı uzman” fikri, "
    "tek genel modeli geçemedi. Bu olumsuz sonuç da değerli: bu koşullarda veri miktarı, konu odağından daha önemli görünüyor.")
body("Hazır bir Türkçe gömme modelinin ince ayarı, iyileşme payı olan sağlık soru–cevap verisinde test başarısını anlamlı biçimde "
     "artırdı (nDCG@10 için +0,09 ile +0,13); baseline'ın zaten 0,92 olduğu çeviri web arama verisinde artırmadı. Konu uzmanlarını "
     "genel modele tercih etmek için kanıt bulunamadı: D2'de fark kanıtlanamadı, daha güçlü tasarımlı D3'te genel model uzmanlardan "
     "0,010–0,016 puan daha iyi çıktı. Yönlendirmeli uzman ile genel model skorlarının karışımı genelden küçük bir kazanç sağladı "
     "(+0,0095), ancak bu kazanç pratik marjın altındadır. Bu koşullarda veri miktarı, konu odağından daha büyük bir etken olarak "
     "görünmektedir (betimsel gözlem; ayrıca sınanmadı).")
body("<b>Sonraki adımlar:</b> eşit veriyle genel–uzman kontrolü, genel + kontrol karışımı, uzmanların 4e-5 ile yeniden eğitilmesi "
     "(önceden kaydedilmiş bir kuralla, kullanılmamış bir testte) ve karışımın gecikme/bellek maliyetinin ölçülmesi.")
body(f"Kod, yapılandırma dosyaları ve sonuç dosyaları açık depoda paylaşılmıştır {cite('github')}.")

h1("Kaynakça")
for i, k in enumerate(_order, start=1):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.9)
    p.paragraph_format.first_line_indent = Cm(-0.9)
    p.paragraph_format.space_after = Pt(2)
    add_runs(p, f"[{i}]  {REFS[k]}", size=9.5)
unused = [k for k in REFS if k not in _order]
assert not unused, f"kullanılmayan kaynak: {unused}"

# sayfa numarası (alt bilgi)
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run()
for tag, txt_ in (("begin", None), (None, "PAGE"), ("end", None)):
    if tag:
        e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag); r._r.append(e)
    else:
        e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt_; r._r.append(e)
r.font.size = Pt(9)

doc.save(OUT)
print("yazıldı:", OUT, "| şekil", _fn[0], "| tablo", _tn[0], "| kaynak", len(_order))
