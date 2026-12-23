"""IEEE konferans şablonunu (conference-template-a4.docx) doldurup proje-raporu.docx üretir.

Şablonun stilleri, sayfa/sütun düzeni ve numaralandırması aynen korunur; yalnızca içerik değişir.
Çalıştırma (proje kökünden):
    python rapor_uretim/make_report_figures.py     # şekiller
    python rapor_uretim/build_report.py            # Word raporu
Tüm tablo sayıları results*/compare_test*.json dosyalarından okunur; metindeki sayılar
betiğin sonunda bu dosyalarla çapraz kontrol edilir.
"""
import json
import os
import re
import struct
import zipfile
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "conference-template-a4.docx")
OUT_DOCX = os.path.join(ROOT, "proje-raporu.docx")
IMG = os.path.join(ROOT, "rapor_uretim", "img")

d1 = json.load(open(os.path.join(ROOT, "results", "compare_test_d1.json"), encoding="utf8"))
d2 = json.load(open(os.path.join(ROOT, "results_d2", "compare_test.json"), encoding="utf8"))
d3 = json.load(open(os.path.join(ROOT, "results_d3", "compare_test.json"), encoding="utf8"))
ag = json.load(open(os.path.join(ROOT, "results_d3", "compare_test_agirlikli.json"), encoding="utf8"))
fv = json.load(open(os.path.join(ROOT, "results_d3", "fusion_val.json"), encoding="utf8"))


def fmt(x, nd=4, sign=False):
    s = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    return s.replace(".", ",").replace("-", "−")


def ndcg(d, s, key="sistemler"):
    return d[key][s]["genel"]["ndcg"]["mean"]


# --------------------------------------------------------------------------
# XML yardımcıları (şablon "strict" OOXML: ölçüler "pt" ekli, jc = start/end)
# --------------------------------------------------------------------------
LANG = '<w:lang w:val="tr-TR" w:eastAsia="x-none"/>'
TOKEN = re.compile(r"(</?(?:i|b|sub|sup)>)")


def runs(markup, font=None, size=None):
    """<i>, <b>, <sub>, <sup> işaretlerini w:r dizisine çevirir; \\n satır sonu olur."""
    out, st = [], {"i": 0, "b": 0, "sub": 0, "sup": 0}
    for tok in TOKEN.split(markup):
        m = re.fullmatch(r"<(/?)(i|b|sub|sup)>", tok)
        if m:
            st[m.group(2)] = 0 if m.group(1) else 1
            continue
        if tok == "":
            continue
        parts = tok.split("\n")
        for k, part in enumerate(parts):
            props = ""
            if font:
                props += f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>'
            if st["b"]:
                props += "<w:b/><w:bCs/>"
            if st["i"]:
                props += "<w:i/><w:iCs/>"
            if size:
                props += f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
            if st["sub"]:
                props += '<w:vertAlign w:val="subscript"/>'
            if st["sup"]:
                props += '<w:vertAlign w:val="superscript"/>'
            props += LANG
            br = "<w:br/>" if k > 0 else ""
            if part == "" and not br:
                continue
            t = f'<w:t xml:space="preserve">{escape(part)}</w:t>' if part else ""
            out.append(f"<w:r><w:rPr>{props}</w:rPr>{br}{t}</w:r>")
    return "".join(out)


def para(style, markup, ppr_extra="", **kw):
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{ppr_extra}</w:pPr>{runs(markup, **kw)}</w:p>'


def body(markup):
    return para("BodyText", markup)


def h1(t):
    return para("Heading1", t)


def h2(t):
    return para("Heading2", t)


def bullet(markup):
    return para("bulletlist", markup)


def equation(markup, no):
    r = runs("\t" + markup + "\t(" + str(no) + ")", font="Times New Roman")
    # sekmeler: çalıştırmadaki \t -> w:tab
    r = r.replace("\t", "</w:t><w:tab/><w:t xml:space=\"preserve\">")
    return f'<w:p><w:pPr><w:pStyle w:val="equation"/></w:pPr>{r}</w:p>'


_img_id = [0]
IMAGES = []  # (rId, dosya)
COL_W_IN = 3.30


def png_size(path):
    with open(path, "rb") as f:
        f.read(16)
        w, h = struct.unpack(">II", f.read(8))
    return w, h


def figure(fname, alt, caption_markup, width_in=COL_W_IN):
    _img_id[0] += 1
    n = _img_id[0]
    rid = f"rIdImg{n}"
    IMAGES.append((rid, fname))
    w, h = png_size(os.path.join(IMG, fname))
    cx = int(width_in * 914400)
    cy = int(cx * h / w)
    drawing = (
        '<w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
        '<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{n}" name="Şekil {n}" descr="{escape(alt, {chr(34): "&quot;"})}"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://purl.oclc.org/ooxml/drawingml/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic xmlns:a="http://purl.oclc.org/ooxml/drawingml/main">'
        '<a:graphicData uri="http://purl.oclc.org/ooxml/drawingml/picture">'
        '<pic:pic xmlns:pic="http://purl.oclc.org/ooxml/drawingml/picture">'
        f'<pic:nvPicPr><pic:cNvPr id="{n}" name="{fname}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
        '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>'
    )
    p_img = ('<w:p><w:pPr><w:keepNext/><w:spacing w:before="6pt" w:after="0pt"/><w:jc w:val="center"/></w:pPr>'
             f'{drawing}</w:p>')
    cap = para("figurecaption", caption_markup)
    return p_img + cap


def table(caption, col_w, rows, aligns=None, bold_cells=(), notes=None, header_rows=1):
    """caption: tablehead metni; col_w: pt cinsinden sütun genişlikleri; rows: hücre işaretlemeleri."""
    aligns = aligns or ["center"] * len(col_w)
    total = sum(col_w)
    grid = "".join(f'<w:gridCol w:w="{int(w * 20)}"/>' for w in col_w)
    tbl = ('<w:tbl><w:tblPr>'
           f'<w:tblW w:w="{total}pt" w:type="dxa"/><w:jc w:val="center"/>'
           '<w:tblBorders>'
           '<w:top w:val="single" w:sz="2" w:space="0" w:color="auto"/>'
           '<w:start w:val="single" w:sz="2" w:space="0" w:color="auto"/>'
           '<w:bottom w:val="single" w:sz="2" w:space="0" w:color="auto"/>'
           '<w:end w:val="single" w:sz="2" w:space="0" w:color="auto"/>'
           '<w:insideH w:val="single" w:sz="2" w:space="0" w:color="auto"/>'
           '<w:insideV w:val="single" w:sz="2" w:space="0" w:color="auto"/>'
           '</w:tblBorders><w:tblLayout w:type="fixed"/>'
           '<w:tblCellMar><w:start w:w="72" w:type="dxa"/><w:end w:w="72" w:type="dxa"/></w:tblCellMar>'
           '<w:tblLook w:firstRow="0" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" w:noHBand="0" w:noVBand="0"/>'
           f'</w:tblPr><w:tblGrid>{grid}</w:tblGrid>')
    for ri, row in enumerate(rows):
        hdr = ri < header_rows
        trpr = '<w:trPr><w:cantSplit/><w:trHeight w:val="240"/>' + ("<w:tblHeader/>" if hdr else "") + "<w:jc w:val=\"center\"/></w:trPr>"
        tbl += f"<w:tr>{trpr}"
        for ci, cell in enumerate(row):
            style = "tablecolhead" if hdr else "tablecopy"
            al = "center" if hdr else aligns[ci]
            txt = cell
            if (ri, ci) in bold_cells and not hdr:
                txt = f"<b>{cell}</b>"
            tbl += (f'<w:tc><w:tcPr><w:tcW w:w="{col_w[ci]}pt" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
                    f'<w:p><w:pPr><w:pStyle w:val="{style}"/><w:jc w:val="{al}"/></w:pPr>{runs(txt)}</w:p></w:tc>')
        tbl += "</w:tr>"
    tbl += "</w:tbl>"
    out = para("tablehead", caption, ppr_extra="<w:keepNext/>") + tbl
    if notes:
        out += ('<w:p><w:pPr><w:pStyle w:val="tablefootnote"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="0"/></w:numPr>'
                '<w:ind w:start="0pt" w:firstLine="0pt"/><w:jc w:val="both"/></w:pPr>' + runs(notes) + "</w:p>")
    else:
        out += '<w:p><w:pPr><w:spacing w:before="0pt" w:after="4pt"/><w:rPr><w:sz w:val="8"/></w:rPr></w:pPr></w:p>'
    return out


def ref(markup):
    jc = '<w:jc w:val="start"/>' if "huggingface.co" in markup else ""
    return ('<w:p><w:pPr><w:pStyle w:val="references"/><w:spacing w:after="0pt"/><w:ind w:start="17.70pt" w:hanging="17.70pt"/>' + jc + '</w:pPr>'
            + runs(markup) + "</w:p>")


# --------------------------------------------------------------------------
# İçerik
# --------------------------------------------------------------------------
TITLE = "Türkçe Bilgi Getirmede Konu Uzmanı Gömme Modelleri ve Genel Model: Üç Deneyle Karşılaştırma"

ABSTRACT = (
    "<i>Özet</i>—Bu çalışma, konu başına eğitilen uzman gömme modellerinin, tüm konuların verisiyle eğitilen tek bir "
    "genel modele göre Türkçe bilgi getirmede fayda sağlayıp sağlamadığını inceler. Hazır bir Türkçe gömme modeli "
    "(ModernBERT tabanlı) üç ayrı veri düzeninde ince ayarlandı: çeviri bir web arama derlemi (Deney 1), üç tıbbi konu "
    "(Deney 2) ve birbirinden ayrık altı tıbbi konuda üç tohumlu bir replikasyon (Deney 3). Kurallar ve hipotezler "
    "sonuçlardan önce kaydedildi, her deneyde test bölmesi yalnızca bir kez açıldı. Deney 1'de baseline nDCG@10 değeri "
    "0,92 olduğundan eğitim ölçülebilir bir kazanç getirmedi. Deney 2 ve 3'te ince ayar, baseline'ı 0,09 ile 0,13 "
    "puan arasında iyileştirdi. Uzman ile genel model arasındaki fark Deney 2'de kanıtlanamadı; Deney 3'te genel model, "
    "oracle yönlendirmeli uzmanlardan 0,010 puan (Holm p = 0,006), yönlendirmeli topluluktan 0,016 puan (p = 0,0003) "
    "daha iyi çıktı. Yönlendirmeli uzman ile genel model skorlarının ortalaması genel modele göre +0,0095 kazandırdı; bu fark önceden "
    "belirlenen 0,01'lik pratik marjın altında kaldı. Sonradan yapılan bir taramada genel model için 4e-5 öğrenme hızı, 4.000 yeni test sorusunda nDCG@10'u +0,0113 artırdı. Farkların nedenleri ayrıştırılmadığından hipotez olarak sunulmuştur."
)
KEYWORDS = "Anahtar Kelimeler—bilgi getirme, gömme modeli, karşıt öğrenme, uzman topluluğu, Türkçe, ince ayar"

AUTHOR = ("Mehmet İnan\n<i>Elektronik ve Haberleşme Mühendisliği/ Haberleşme</i>\n<i>Yıldız Teknik Üniversitesi</i>\nİstanbul, Türkiye\nmehmet.inan@std.yildiz.edu.tr")


def build_body():
    b = []

    # ---- I. GİRİŞ
    b.append(h1("Giriş"))
    b.append(body(
        "Gömme (embedding) modelleri, bir soruyu ve pasajları aynı vektör uzayına yerleştirerek anlamsal arama yapılmasını "
        "sağlar [4], [5]. Genel amaçlı bir model belirli bir alanda yeterince iyi sıralama yapamadığında, alan verisiyle "
        "ince ayar yaygın bir çözümdür [6], [7]. Bu çalışma, ince ayarın nasıl düzenleneceğine dair bir soruyu ele alır: "
        "veri konulara bölünüp her konu için ayrı bir uzman model mi eğitilmeli, yoksa tüm veriyle tek bir genel model mi?"))
    b.append(body(
        "Uzman yaklaşımının çekici yanları vardır. Uzmanlar birbirinden bağımsız ve paralel eğitilebilir, bir konunun "
        "verisi güncellendiğinde yalnızca ilgili model yeniden eğitilir ve her model kendi konusunun dağılımına odaklanır "
        "[11], [12]. Öte yandan her uzman verinin yalnızca bir bölümünü görür ve çıkarımda soruyu doğru uzmana "
        "yönlendirmek gerekir; yönlendirme hataları sıralamayı bozabilir [8]. İki etkinin bileşkesi önceden bilinemez, "
        "bu yüzden ölçülmesi gerekir."))
    b.append(body(
        "Makale üç soruyu sınar. <b>S1:</b> Hazır bir Türkçe gömme modelinin ince ayarı, görülmemiş test sorularında arama "
        "başarısını artırır mı? <b>S2:</b> Konu uzmanları, tüm veriyle eğitilen genel modelden daha iyi midir? "
        "<b>S3:</b> Uzmanların birleşimi (skor ortalaması, yönlendirme, genel modelle karışım) tek başına uzmandan ya da "
        "genel modelden daha iyi midir? Katkılarımız şunlardır:"))
    b.append(bullet("Aynı protokolle yürütülen üç deney: çeviri bir web arama derlemi (D1), üç tıbbi konu (D2) ve D2'den "
                    "ayrık altı tıbbi konuda üç tohumlu bir replikasyon (D3)."))
    b.append(bullet("Veri bölünmeden ve sonuçlar görülmeden önce yazılmış kurallar, her deneyde yalnızca bir kez açılan test "
                    "bölmesi ve D3'te çoklu karşılaştırma düzeltmeli hipotezler."))
    b.append(bullet("Uzman, genel ve eşit boyutlu karışık veriyle eğitilmiş kontrol modelinin aynı havuzda karşılaştırılması; "
                    "böylece veri miktarı etkisi ile konu odağı etkisi kısmen ayrılır."))
    b.append(bullet("Olumsuz bir sonucun açıkça raporlanması: kurulan düzenekte uzmanlar genel modeli geçemedi."))

    # ---- II. İLGİLİ ÇALIŞMALAR
    b.append(h1("İlgili Çalışmalar"))
    b.append(body(
        "<i>Gömme ve yoğun geri getirme.</i> İki kodlayıcılı (bi-encoder) geri getirme modelleri [4], [5], eşleşen "
        "soru–pasaj çiftlerini yakın, diğerlerini uzak tutacak şekilde karşıt (contrastive) kayıpla eğitilir. Aynı "
        "toplu işteki (batch) diğer örnekleri negatif olarak kullanmak [3] hem yaygın hem ucuzdur; bu çalışmadaki MNRL "
        "kaybı bu fikre dayanır. Temel kodlayıcı olarak, ModernBERT [1] mimarisi üzerinde büyük bir öğretmen modelden "
        "damıtma ile eğitilmiş Türkçe bir gömme modeli [2] kullanıldı."))
    b.append(body(
        "<i>Alan uyarlama.</i> Gömme modelleri eğitim verisinin dışındaki alanlarda zayıflayabilir. BEIR [6], çok "
        "sayıda farklı alandan veri kümesiyle bu durumu gösteren heterojen bir kıyaslamadır ve alan verisiyle ince "
        "ayarı gerekçelendirir. GPL [7], hedef alanda etiketli soru bulunmadığında, alan metinlerinden üretilen "
        "sentetik sorularla etiketsiz uyarlama önerir. Bu çalışmada alanın etiketli soru–cevap çiftleri hazır "
        "olduğundan sentetik veri üretimine gerek duyulmadı ve doğrudan denetimli ince ayar uygulandı. Türkçede, MS "
        "MARCO-TR ile geri getirme için ince ayar yapan çalışmalar vardır [13]. D1'de aynı çeviri derlemini "
        "kullanmamız bu çalışmalarla bağ kurar. Ancak temel model eğitiminde MS MARCO-TR'yi zaten görmüştür [2] ve "
        "baseline 0,92 olduğundan bu veride kazanç beklemek zordur (olası neden; sınanmadı)."))
    b.append(body(
        "<i>Uzman modeller ve yönlendirme.</i> Konu uzmanı fikri geri getirmede ve dil modellerinde farklı biçimlerde "
        "denenmiştir. RouterRetriever [8], paylaşılan bir kodlayıcı üzerine alan başına hafif (LoRA) uzmanlar ekler ve "
        "sorguyu uzmanlara benzerliğine göre yönlendirir; bu yönlendirme, bizim yönlendirmeli topluluğumuza en yakın "
        "yaklaşımdır. DESIRE-ME [9], sorgu gömmesi üzerinde alan bilgisine dayalı bir uzman karışımı kullanır ve "
        "uzmanların etkisini sorunun alanına göre ayarlar. SB-MoE [10], yoğun modele tek bir uzman bloğu ekler; "
        "kazancın küçük modellerde görüldüğünü, büyük modellerde sınırlı kaldığını bildirir. Bu bulgu, güçlü bir temel "
        "modelle çalıştığımız için uzmanların ek fayda sağlamamasıyla yönce uyumlu görünür; ancak çalışmalar farklı "
        "tasarımlar ve veriler kullandığından doğrudan karşılaştırılamaz. Dil modellerinde uzmanların bağımsız eğitilip "
        "sonra birleştirilmesi Branch-Train-Merge [11] ve Branch-Train-MiX [12] ile incelenmiştir; bu çalışmalar geri "
        "getirme değil dil modelleme içindir ve bizim konu bazlı uzman eğitimimizin kavramsal dayanağıdır."))
    b.append(body(
        "Bu çalışma, uzmanları aynı kaynağın konu dilimleri üzerinde tam model olarak eğitir ve her deneyde eşit boyutlu "
        "karışık veriyle eğitilmiş bir kontrolü ve tüm veriyle eğitilmiş bir genel modeli aynı test havuzunda "
        "karşılaştırır. Yaptığımız literatür taraması sistematik değildir; birebir aynı tasarımı yapan bir çalışma "
        "bulamadık, ancak böyle bir çalışmanın olmadığını söyleyemeyiz."))

    # ---- III. YÖNTEM
    b.append(h1("Yöntem"))
    b.append(h2("Model ve Sistemler"))
    b.append(body(
        "Tüm sistemler, zorunlu temel model <i>ytu-ce-cosmos/modernbert-tr-embed</i> [2] üzerine kuruludur (revizyon sabit). "
        "Sorgu tarafında sabit bir talimat öneki kullanılır. Karşılaştırılan sistemler Şekil 1'de özetlenmiştir: "
        "<i>baseline</i> (eğitimsiz model); <i>genel</i> (tüm konuların eğitim verisiyle eğitilmiş tek model); "
        "<i>uzman</i> (yalnızca kendi konusunun verisiyle eğitilmiş, konu başına bir model); <i>kontrol</i> (uzmanla aynı "
        "boyutta, konuları karışık veriyle eğitilmiş model); <i>uzman (oracle)</i> (her soru konusu bilinerek kendi "
        "uzmanına gider, üst sınır); <i>ens. (ortalama)</i> (uzmanların kosinüs skorlarının ortalaması); "
        "<i>ens. (yönlendirmeli)</i> (soru, yönlendiricinin seçtiği tek uzmana gider); <i>yönl. + genel</i> (yalnızca D3; "
        "yönlendirmeli uzman ile genel modelin skorlarının eşit ağırlıklı ortalaması); "
        "<i>ens. (ağırlıklı)</i> (yalnızca D3, keşifsel; her uzmanın skoru, soru ile uzman merkezleri arasındaki "
        "benzerliğe göre softmax ağırlıklarıyla toplanır, T = 0,02; sonuçlar “Ağırlıklı Birleştirme (Keşifsel)” "
        "bölümünde verilmiştir)."))
    b.append(figure("fig1_akis.png",
                    "Beş adımlı deney akışı: veri, bölme ve temizlik, eğitim, sistemler, tek seferlik test",
                    "Her deneyin akışı. Test, tüm ayarlar kilitlendikten sonra yalnızca bir kez çalıştırılır."))
    b.append(h2("Yönlendirici"))
    b.append(body(
        "Yönlendirici eğitim gerektirmez ve üç adımda çalışır. (1) Eğitimsiz temel model, her eğitim sorusunu bir vektöre "
        "(gömme) dönüştürür. (2) Aynı konudaki soruların vektörlerinin ortalaması alınır; bu ortalama, konunun merkezi "
        "olur. (3) Yeni bir soru geldiğinde vektörü çıkarılır ve her konu merkeziyle kosinüs benzerliği hesaplanır; soru, "
        "en benzer merkezin uzmanına gönderilir. Merkezler yalnızca eğitim sorularından hesaplandığı için yönlendirici "
        "doğrulama ve test sorularını hiç görmez. Test doğruluğu D1'de 0,967, D2'de 0,941 ve D3'te 0,746'dır."))
    b.append(h2("Eğitim ve Ayar Seçimi"))
    b.append(body(
        "D2 ve D3'te kayıp, MultipleNegativesRankingLoss'tur [3]: her soru için bir pozitif ve bir zor negatif pasaj "
        "verilir, aynı batch'teki diğer pozitifler ek negatiflerdir. Zor negatifler yalnızca eğitim verisinden, temel "
        "modelle madenlenir. Kayıp ve öğrenme hızı, doğrulama bölmesinde bir tanı turuyla seçilir; önceden yazılan kural, "
        "baseline'a göre en az +0,01 nDCG@10 kazancı ister. Kazanan ayar (MNRL, öğrenme hızı 2e-5, ölçek 20, batch 32, "
        "3 epoch) D3'te aynen kullanıldı. Checkpoint, yalnızca eğitilmiş adımlar arasından doğrulama nDCG@10'una göre "
        "seçilir. D1'de hiçbir aday eşiği geçmediği için en az zarar veren ayar kullanıldı (zor negatifli "
        "ContrastiveLoss, öğrenme hızı 1e-6, 3 epoch)."))
    b.append(body(
        "D2'de negatiflerin %81'i yedek yöntemle (başka konudan rastgele pasaj) seçildi; bu yüzden D2'de zor negatifin "
        "katkısı ölçülmüş sayılmaz. D3'te arama tüm havuza açıldı (ilk denemede 100 aday arandığında yedek oranı "
        "%84,8 idi, tüm havuzda %0'a düştü). Seçilen negatif, pozitiften en az 0,05 düşük skorlu en yüksek skorlu "
        "pasajdır (ilk 2 pasaj atlanır, sıra medyanı 2.151). Bu negatifler en zor olanlar değil, yanlış negatif "
        "riskini azaltmak için bilerek biraz daha kolay seçilmiş negatiflerdir."))
    b.append(h2("Değerlendirme"))
    b.append(body(
        "Her bölmenin pasajları ve 10.000 sabit çeldirici (val ve test çeldiricileri birbirinden ve eğitimden ayrık, "
        "sha256 ile doğrulandı) ortak bir havuz oluşturur. Her sorunun tek ilgili pasajı kendi eşleşmiş cevabıdır. "
        "<i>r</i><sub>q</sub>, ilgili pasajın havuzdaki sırası olsun (pozitiften yüksek skorlu pasaj sayısı + 1). "
        "Recall@10, <i>r</i><sub>q</sub> ≤ 10 ise 1, değilse 0 değerini alır; MRR@10 ve nDCG@10 ise"))
    b.append(equation("<i>RR</i><sub>q</sub> = 1 / <i>r</i><sub>q</sub>,    <i>r</i><sub>q</sub> ≤ 10", 1))
    b.append(equation("<i>nDCG</i><sub>q</sub> = 1 / log<sub>2</sub>(<i>r</i><sub>q</sub> + 1),    <i>r</i><sub>q</sub> ≤ 10", 2))
    b.append(body(
        "biçimindedir (<i>r</i><sub>q</sub> > 10 ise 0). Ölçütler sorular üzerinden ortalanır; ana ölçüt nDCG@10'dur "
        "[16]. Tek ilgili pasaj olduğu için idealin değeri 1'dir."))
    b.append(h2("İstatistik ve Protokol"))
    b.append(body(
        "Sistemler arası farklar eşli bootstrap ile (10.000 yeniden örnekleme, tohum 42, %95 yüzdelik aralığı) [15] "
        "değerlendirilir; fark, A − B biçiminde nDCG@10 ile hesaplanır. Aralık 0'ı dışlıyorsa “fark var”, aksi halde "
        "“fark kanıtlanamadı” denir; bu ifade “fark yok” anlamına gelmez. D1 ve D2'deki 11 karşılaştırma düzeltmesiz ve "
        "açıklayıcıdır. D3'te üç birincil hipotez (H1: uzman(oracle) − genel; H2: ens.(yönl.) − genel; H3: yönl.+genel − "
        "genel) ve 0,01'lik pratik marj sonuçtan önce kaydedilmiş, Holm düzeltmesi [14] uygulanmıştır. D3 sonuçları üç "
        "tohumun soru başına ortalamasıdır; tohum varyansı bootstrap aralığına girmediğinden tohum başına değerler ayrıca "
        "verilir."))
    b.append(body(
        "Protokol şöyledir: veri önce soru/cevap grubu düzeyinde bölünür, sonra etiketlenir; kurallar ve eşikler "
        "sonuçtan önce yapılandırma dosyasına eklenir; test bölmesi ayar, eşik ya da checkpoint seçimi için "
        "kullanılmaz ve yalnızca bir kez açılır."))

    # ---- IV. DENEYLER VE VERİ
    b.append(h1("Deneyler ve Veri"))
    b.append(body("Tablo I üç deneyin kurgusunu özetler. Deneyler art arda yürütüldü; her biri bir önceki deneyin "
                  "bıraktığı soruya yanıt arar."))
    t1 = [
        ["", "D1", "D2", "D3"],
        ["Kaynak", "MS MARCO-TR", "doktorsitesi", "doktorsitesi"],
        ["Konu sayısı", "3", "3", "6"],
        ["Konu etiketi", "anahtar kelime", "doktor uzmanlığı", "doktor uzmanlığı"],
        ["Eğitim / konu", "2.500", "2.000", "2.000"],
        ["Val / test (konu)", "300 / 500", "300 / 500", "300 / 500"],
        ["Genel model eğitimi", "7.500", "6.000", "12.000"],
        ["Test sorusu", f"{d1['havuz']['soru']:,}".replace(",", "."), f"{d2['havuz']['soru']:,}".replace(",", "."),
         f"{d3['havuz']['soru']:,}".replace(",", ".")],
        ["Test havuzu (pasaj)", f"{d1['havuz']['benzersiz_pasaj']:,}".replace(",", "."),
         f"{d2['havuz']['benzersiz_pasaj']:,}".replace(",", "."), f"{d3['havuz']['benzersiz_pasaj']:,}".replace(",", ".")],
        ["Tohum", "1", "1", "3"],
        ["Kayıp, öğrenme hızı", "Contrastive, 1e-6", "MNRL, 2e-5", "MNRL, 2e-5"],
    ]
    b.append(table("Deney Kurgusu", [74, 56, 56, 56], t1, aligns=["start", "center", "center", "center"],
                   notes="Konu başına sayılar soru sayısıdır. Havuz, test pasajlarını ve 10.000 çeldiriciyi içerir."))
    b.append(h2("Deney 1: MS MARCO-TR"))
    b.append(body(
        "Veri, MS MARCO [17] derleminin Türkçe çevirisidir [19]. Konu etiketi yoktur; üç konu (teknoloji, yemek-beslenme, "
        "coğrafya-seyahat) anahtar kelimeyle türetildi. Havuz önce soru düzeyinde %70/10/20 bölündü, sonra etiketlendi; "
        "telefon numarası soruları ve çoklu eşleşmeler dışlandı, üç yinelenen kalıp (ilçe, kalori, bilgisayar) bir "
        "konunun en fazla %15'i ile sınırlandı. Çeldiricisiz havuzda baseline zaten yaklaşık 0,95 olduğundan eğitim etkisi "
        "ölçülemezdi; 10.000 çeldirici eklendi. Doğrulamada baseline yine 0,937'ydi. Dört tur denemede (kayıp, öğrenme "
        "hızı, zor negatif, zor örnekle eğitim) hiçbir aday +0,01 eşiğini geçmedi (en iyi +0,005). Model zorunlu olduğu "
        "için veri değiştirildi."))
    b.append(h2("Deney 2: doktorsitesi"))
    b.append(body(
        "Veri, doktor uzmanlığı etiketli sağlık soru-cevap kayıtlarıdır [18]; etiket hazır olduğundan anahtar kelime "
        "etiketlemesi gerekmez. Tüm bölmelere aynı kurallarla yapılan temizlikten (çok kısa soru, url/e-posta/telefon, kısa "
        "cevap, yinelenen soru, aşırı yinelenen cevap) sonra 187.632 ham kayıttan 105.998'i kaldı. Üç konu seçildi: kadın "
        "hastalıkları ve doğum, beyin ve sinir cerrahisi, ruh sağlığı (psikiyatri ve psikoloji). Bölme birimi aynı "
        "normalize cevap grubudur; böylece bir pasaj tek bölmeye düşer ve tüm sızıntı kontrolleri 0 çıkar. Doğrulama "
        "baseline'ı 0,2225'tir (kural: ≤ 0,85 ise devam), yani iyileşme payı vardır. Tablo II tanı turunu özetler."))
    t2 = [
        ["Aday (kayıp, öğrenme hızı)", "Δ nDCG@10 (val)"],
        ["Contrastive, 1e-6", fmt(0.0039, 4, True)],
        ["Contrastive, 5e-6", fmt(0.0, 4, True).replace("+", "")],
        ["Contrastive, 2e-5", fmt(0.0, 4, True).replace("+", "")],
        ["MNRL, 5e-6", fmt(0.0694, 4, True)],
        ["MNRL, 2e-5 (seçilen)", fmt(0.1012, 4, True)],
    ]
    b.append(table("D2 Tanı Turu (Beyin-Sinir Uzmanı, Doğrulama)", [136, 90], t2, aligns=["start", "center"],
                   bold_cells={(5, 0), (5, 1)},
                   notes="Seçilen ayar, ruh sağlığı uzmanında doğrulandı (0,3469 → 0,5155, +0,1686)."))
    b.append(h2("Deney 3: Replikasyon"))
    b.append(body(
        "D3, D2 sonucunun belirsizliğini gidermek için kuruldu: tek tohum, düzeltmesiz karşılaştırma ve tek birleştirme "
        "seçeneği D2'nin zayıf yanlarıydı. Kaynak ve temizlik D2 ile aynıdır; D2'nin dört konu ailesi tamamen çıkarılınca "
        "69.861 kayıt kaldı. En az 3.500 temiz kaydı olan altı konu seçildi: dahiliye, çocuk sağlığı, ortopedi, "
        "üroloji, genel cerrahi ve fiziksel tıp. Konu listesi veri bölünmeden önce yapılandırma dosyasına yazıldı. Her konu "
        "2.000/300/500 soru içerir; genel model 12.000 soruyla eğitilir. Her model üç tohumla (42, 43, 44) eğitildi "
        "(toplam 24 model). Eğitim sırasında tohumun örnekleme sırasına iletilmediği bir kütüphane sorunu saptandı (iki "
        "tohum birebir aynı çıktı verdi); düzeltilip s43 ve s44 yeniden eğitildi. Dahiliye ve çocuk sağlığı çok sayıda "
        "alt uzmanlık içerdiğinden konu sınırları D2'ye göre daha bulanıktır."))

    # ---- V. BULGULAR
    b.append(h1("Bulgular"))
    b.append(h2("Eğitimin Etkisi (S1)"))
    sys_order = [("baseline", "baseline"), ("control", "kontrol"), ("general", "genel"),
                 ("expert_oracle", "uzman (oracle)"), ("ensemble_mean", "ens. (ortalama)"),
                 ("ensemble_routed", "ens. (yönlendirmeli)"), ("routed_plus_general", "yönl. + genel")]
    rows = [["Sistem", "D1", "D2", "D3"]]
    best = {1: -1, 2: -1, 3: -1}
    vals = {}
    for r, (k, lab) in enumerate(sys_order, start=1):
        v1 = ndcg(d1, k) if k in d1["sistemler"] else None
        v2 = ndcg(d2, k) if k in d2["sistemler"] else None
        v3 = ndcg(d3, k, "sistemler_tohum_ortalamasi")
        vals[k] = (v1, v2, v3)
        rows.append([lab, fmt(v1) if v1 is not None else "–", fmt(v2) if v2 is not None else "–", fmt(v3)])
    bold = set()
    for col in (1, 2, 3):
        idx = [(vals[k][col - 1], r) for r, (k, _) in enumerate(sys_order, start=1) if vals[k][col - 1] is not None]
        bold.add((max(idx)[1], col))
    b.append(body(
        "Tablo III her sistemin test nDCG@10 değerini, Şekil 2 ise baseline'a göre kazancı gösterir. D1'de baseline'a "
        "karşı önceden kayıtlı karşılaştırmaların (T1–T4) hiçbiri ayrışmadı: en büyük fark +0,0019'dur (genel − baseline, "
        "aralık [−0,0009; +0,0048]) ve baseline zaten 0,9196'dır (Recall@10 0,977). D2'de eğitilen her sistem baseline'ı +0,086 ile +0,116 arasında geçti; D3'te "
        "kazançlar +0,089 ile +0,134 arasındadır. D2 ve D3'te tüm aralıklar 0'ın üstündedir."))
    def se_range(d, key="sistemler"):
        se = [fmt(v["genel"]["ndcg"]["se"], 3) for v in d[key].values()]
        return min(se) if min(se) == max(se) else f"{min(se)}–{max(se)}"
    b.append(table("Test nDCG@10", [100, 42, 42, 42], rows, aligns=["start", "center", "center", "center"],
                   bold_cells=bold,
                   notes=("D3 değerleri üç tohumun ortalamasıdır. Kalın değer sütunun en yükseğidir; D1'de sistemler arası farklar anlamlı değildir. "
                          f"Standart hata ≈ {se_range(d1)} (D1), {se_range(d2)} (D2), {se_range(d3, 'sistemler_tohum_ortalamasi')} (D3).")))
    b.append(figure("fig2_kazanc.png",
                    "Çubuk grafik: her sistemin baseline'a göre nDCG@10 kazancı, üç deney için",
                    "Baseline'a göre nDCG@10 kazancı. Deney 1'de kazanç sıfıra yakındır."))

    b.append(h2("Uzman ve Genel Model (S2)"))
    b.append(body(
        "Şekil 3 uzman–genel farklarını üç deneyde gösterir. D1'de fark kanıtlanamadı, ancak tavan etkisi nedeniyle bu "
        "karşılaştırma bilgi vermez. D2'de oracle uzman genelden +0,0062 [−0,0031; +0,0154] iyiydi; aralık 0'ı "
        "içerdiğinden fark kanıtlanamadı. D3'te ise genel model, oracle uzmanlardan 0,0098 puan (Holm p = 0,0058) ve "
        "yönlendirmeli topluluktan 0,0160 puan (p = 0,0003) daha iyi bulundu; üç tohumun üçünde de yön aynıdır. D2'de "
        "belirsiz kalan yön, D3'te olumsuz tarafta netleşti. İki deney kontrollü bir karşılaştırma değildir (veri, "
        "konular, havuz ve tohum sayısı birlikte değişti); D3, D2'yi çürütmez, belirsizliğini daha güçlü bir tasarımla "
        "daraltır."))
    b.append(figure("fig3_farklar.png",
                    "Orman grafiği: uzman ve genel model arasındaki nDCG@10 farkları ve %95 aralıkları, üç deney için",
                    "Uzman ve genel model arasındaki nDCG@10 farkları (%95 eşli bootstrap aralığı). Dolu nokta: aralık 0'ı "
                    "dışlıyor. Gölge: ±0,01 pratik marj."))
    b.append(body(
        "Eşit boyutta (2.000) karışık veriyle eğitilen kontrol modeli, oracle uzmandan D2'de 0,0299 [0,0203; 0,0394], "
        "D3'te 0,0255 [0,0194; 0,0316] düşüktür; yani aynı veri miktarında konuya odaklanmak fayda sağlamıştır. Genel "
        "model de kontrolden iyidir (D2: +0,0237, D3: +0,0353); bu kıyaslar düzeltmesiz ve betimseldir."))
    b.append(body(
        "D3'te konu bazında da hiçbir uzman genel modeli geçmedi (Tablo IV). Fark dahiliye ve çocuk sağlığında 0,001, "
        "diğer dört konuda 0,008 ile 0,020 arasındadır. Konu bazındaki bu karşılaştırma betimseldir."))
    d3s = d3["sistemler_tohum_ortalamasi"]
    t_konu = [["Konu", "Baseline", "Kontrol", "Uzman", "Genel"]]
    for key, name in (("dahiliye", "Dahiliye"), ("cocuk_sagligi", "Çocuk sağlığı"), ("ortopedi", "Ortopedi"),
                      ("uroloji", "Üroloji"), ("genel_cerrahi", "Genel cerrahi"), ("fiziksel_tip", "Fiziksel tıp")):
        t_konu.append([name] + [fmt(d3s[x]["konu"][key]["ndcg"]["mean"], 4)
                                for x in ("baseline", "control", "expert_oracle", "general")])
    b.append(table("D3 Konu Bazında Test nDCG@10", [74, 40, 40, 40, 40], t_konu,
                   aligns=["start", "center", "center", "center", "center"], bold_cells={(r, 4) for r in range(1, 7)},
                   notes="Konu başına 500 soru, üç tohum ortalaması. “Uzman”, konunun kendi uzmanıdır."))
    b.append(body(
        "Şekil 4, D2'de her uzmanın her konudaki sonucunu gösterir. Her uzman kendi konusunda en iyisidir ve baseline'a "
        "göre kazancı +0,106 (kadın-doğum), +0,111 (beyin-sinir) ve +0,132 (ruh sağlığı) düzeyindedir. Konu dışı "
        "uzmanlar da baseline'ı geçer (örneğin kadın-doğum sorularında beyin-sinir uzmanı 0,221, baseline 0,168); "
        "kazancın bir bölümü konuya özel olmayıp soru-cevap alanına genel bir uyumdan gelmiş olabilir (hipotez)."))
    b.append(figure("fig4_uzman_matris.png",
                    "Isı haritası: D2'de her uzmanın her konunun test sorularındaki nDCG@10 değeri",
                    "D2 test: uzman × soru konusu nDCG@10. Çerçeveli hücreler uzmanın kendi konusudur; bu üç değer oracle "
                    "sistemini oluşturur."))

    b.append(h2("Birleştirme Yöntemleri (S3)"))
    b.append(body(
        "Skor ortalaması her iki deneyde de genel modelden kötüdür (D2: −0,0235 [−0,034; −0,013]; D3: −0,0266 "
        "[−0,0337; −0,0195], düzeltmesiz). Yönlendirmeli topluluk D2'de genelden ayrışmadı (−0,0008 [−0,0100; +0,0086]), "
        "D3'te genelin altında kaldı. Yönlendirmenin oracle'a göre bedeli D2'de −0,0069 [−0,0107; −0,0036], D3'te −0,0062 "
        "[−0,0098; −0,0028]'dir."))
    h = d3["birincil"]
    t4 = [["", "Karşılaştırma", "Fark [%95 aralık]", "p (Holm)"]]
    for k, name in (("H1", "uzman (oracle) − genel"), ("H2", "ens. (yönl.) − genel"), ("H3", "yönl. + genel − genel")):
        x = h[k]
        t4.append([k, name, f"{fmt(x['fark'], 4, True)} [{fmt(x['ci_alt'], 4, True)}; {fmt(x['ci_ust'], 4, True)}]",
                   fmt(x["p_holm"], 4)])
    b.append(body(
        "Tablo V, D3'ün önceden kaydedilmiş hipotezlerini verir. H3'te yönlendirmeli uzman ile genel modelin eşit "
        "ağırlıklı karışımı genelden +0,0095 iyidir; üç tohumda da fark aynı yöndedir (+0,008 ile +0,012). Ancak bu fark "
        "0,01'lik pratik marjın altındadır: istatistiksel olarak ayrışan ama küçük bir kazançtır. D3 doğrulamasında aynı "
        "karşılaştırma ayrışmamıştı (+0,0035 [−0,0021; +0,0089])."))
    b.append(table("D3 Birincil Hipotezler (Test, 3.000 Soru)", [20, 78, 104, 38], t4,
                   aligns=["center", "start", "center", "center"],
                   notes="Fark = A − B (nDCG@10). H1 ve H2 genel modelin anlamlı üstünlüğünü, H3 küçük bir karışım kazancını gösterir."))
    tt = d3["tohum_tablosu"]
    gs = [tt["general"][k] for k in sorted(tt["general"])]
    b.append(body(
        "Şekil 5, D3'te sistemlerin tohumlar arasındaki kararlılığını gösterir. Genel model için tohumlar arası yayılım "
        f"({fmt(max(gs) - min(gs), 3)}), uzman–genel farkından (0,010) küçüktür ve üç tohumun hepsinde farkın işareti "
        "aynıdır. Konu bazında (düzeltmesiz) H1 için yalnızca üroloji aralığı 0'ın altındadır (−0,020 [−0,036; −0,005]); "
        "H3 için yalnızca dahiliye (+0,014) ve çocuk sağlığı (+0,018) aralıkları 0'ın üstündedir."))
    b.append(figure("fig5_tohum.png",
                    "Nokta grafiği: D3 test nDCG@10 değerleri, her sistem için üç tohum",
                    "D3 test nDCG@10: her nokta bir tohum (42, 43, 44); sayı ortalamadır."))

    b.append(h2("Ağırlıklı Birleştirme (Keşifsel)"))
    bd = ag["betimsel"]
    def _r(k):
        x = bd[k]
        return f"{fmt(x['fark'], 4, True)} [{fmt(x['ci_alt'], 4, True)}; {fmt(x['ci_ust'], 4, True)}]"
    for k in ("soft_raw-general", "soft_raw-ensemble_routed", "soft_raw-ensemble_mean"):
        assert all((v > 0) == (bd[k]["fark"] > 0) for v in bd[k]["tohum_basina_fark"].values()), "tohum işareti tutarsız"
    w3 = ag["agirlik_istatistikleri"]["ortalama_maks_agirlik"]
    w2 = fv["agirlik_istatistikleri"]["0.02"]["ortalama_maks_agirlik"]
    nd_g, nd_w = (ag["sistemler_tohum_ortalamasi"][k]["genel"]["ndcg"]["mean"] for k in ("general", "soft_raw"))
    assert abs(ag["sistemler_tohum_ortalamasi"]["general"]["genel"]["ndcg"]["mean"] - ndcg(d3, "general", "sistemler_tohum_ortalamasi")) < 2e-3
    b.append(body(
        "Skor ortalaması her uzmana eşit ağırlık, yönlendirmeli topluluk tek uzmana tam ağırlık verir. Bu ikisinin ara "
        "biçimi olan ağırlıklı ortalama, D3 testi H1–H3 için tamamlandıktan sonra ayrıca ölçüldü. Ağırlık, sorunun her "
        "konu merkezine kosinüs benzerliğinin softmax'ıyla (sıcaklık T = 0,02) hesaplanır: konuya yakın uzman daha çok "
        "ağırlık alır. T değeri D2 doğrulamasından alındı, D3 testine bakılarak seçilmedi ve başka değer denenmedi. "
        f"Ağırlıklı topluluk eşit ağırlıklı ortalamadan daha iyidir ({_r('soft_raw-ensemble_mean')}); yönlendirmeliden "
        f"farkı küçüktür ve aralık 0'ı içerir ({_r('soft_raw-ensemble_routed')}); genel modelin altında kalır "
        f"({_r('soft_raw-general')}). Üç farkın işareti üç tohumda da aynıdır. Yani ağırlık vermek ortalamayı "
        "iyileştirmiş, ancak genel modeli geçmeye yetmemiştir. D2 doğrulamasında ağırlıklı topluluk genel modele "
        f"yakındı ({fmt(fv['sistemler']['soft_raw_0.02']['genel']['ndcg']['mean'])} ve {fmt(fv['sistemler']['general']['genel']['ndcg']['mean'])}); "
        "D3'te bu görülmedi. Olası bir neden, D3 konularının birbirine yakın olması nedeniyle ağırlıkların daha yumuşak "
        f"çıkmasıdır (ortalama en büyük ağırlık D2'de {fmt(w2, 2)}, D3'te {fmt(w3, 2)}); bu sınanmadı."))
    b.append(body("Bu karşılaştırma <i>keşifsel</i> olarak raporlanmıştır, kanıt olarak değil:"))
    b.append(bullet("<i>Test ikinci kez açıldı.</i> D3 testi H1–H3 için bir kez kullanılmıştı; aynı test üzerinde yeni "
                    "karşılaştırmalar yapıldıkça tesadüfen iyi görünen bir sonuç bulma ihtimali artar."))
    b.append(bullet("<i>Düzeltme yok.</i> H1–H3 Holm düzeltmesiyle sınandı; bu karşılaştırma o aileye eklenmedi, bu yüzden "
                    "aralıklar tek başına anlamlılık kanıtı sayılmaz."))
    b.append(bullet("<i>Ayar önceden yazıldı.</i> Yöntem ve T ölçümden önce kaydedildi ve D3 testine bakılarak değiştirilmedi; "
                    "bu, seçim hatası riskini azaltır, ortadan kaldırmaz."))
    b.append(body("Bu nedenle sonuç, ana bulguları değiştirmeyen tamamlayıcı bir gözlemdir (Tablo VI)."))
    def _row(name, key, tur, src=None):
        nd = ndcg(d3, key, "sistemler_tohum_ortalamasi")
        if key == "general":
            return [name, fmt(nd), "—", tur]
        x = src
        return [name, fmt(nd), f"{fmt(x['fark'], 4, True)} [{fmt(x['ci_alt'], 4, True)}; {fmt(x['ci_ust'], 4, True)}]", tur]
    t5 = [["Sistem", "nDCG@10", "Genelden fark [%95 aralık]", "Tür"],
          _row("yönl. + genel", "routed_plus_general", "Kayıtlı (H3)", d3["birincil"]["H3"]),
          _row("genel", "general", "Referans"),
          _row("uzman (oracle)", "expert_oracle", "Kayıtlı (H1)", d3["birincil"]["H1"]),
          [ "ens. (ağırlıklı)", fmt(nd_w), _r("soft_raw-general"), "Keşifsel"],
          _row("ens. (yönlendirmeli)", "ensemble_routed", "Kayıtlı (H2)", d3["birincil"]["H2"]),
          _row("ens. (ortalama)", "ensemble_mean", "Betimsel", d3["betimsel"]["K3"] if "K3" in d3["betimsel"] else None)]
    b.append(table("D3 Birleştirme Yöntemleri ve Genelden Fark (Test, 3.000 Soru)", [62, 36, 100, 46], t5,
                   aligns=["start", "center", "center", "center"], bold_cells={(4, 0), (4, 1), (4, 2), (4, 3)},
                   notes="Fark = sistem − genel (nDCG@10, üç tohum ortalaması). Kalın satır keşifsel ölçümdür: D3 testi ikinci kez "
                         "açıldı ve satır Holm ailesine dahil değildir. Kayıtlı: testten önce kaydedilen H1–H3 (Holm). Betimsel: düzeltmesiz."))

    b.append(h2("Ek Tarama: Epoch ve Öğrenme Hızı"))
    b.append(body(
        "Testler tamamlandıktan sonra, yalnızca D3'ün genel modeli için epoch sayısı ve öğrenme hızı tarandı. Tasarım "
        "eğitimden önce kaydedildi ve yalnızca doğrulama bölmesi kullanıldı; D3 testi bu taramada okunmadı. Beş aday "
        "tohum 42'de denendi; referansı en az +0,005 geçen aday tohum 43 ve 44 ile yinelendi (Tablo VII). Eşiği yalnızca "
        "4e-5 öğrenme hızlı aday geçti: üç tohum ortalamasında +0,0080, üçünde de pozitif. Epoch sayısını 5 veya 8'e "
        "çıkarmak eşiği geçen bir kazanç getirmedi; 1e-5'lik adaylar referansın altında kaldı."))
    b.append(table("D3 Genel Modeli: Epoch ve Öğrenme Hızı Taraması (Doğrulama)", [78, 32, 42, 54, 38], [
        ["Ayar", "Epoch", "Öğr. hızı", "nDCG@10", "Fark"],
        ["Referans", "3", "2e-5", "0,3103", "—"],
        ["A", "5", "2e-5", "0,3128", "+0,0025"],
        ["B", "8", "2e-5", "0,3091", "−0,0012"],
        ["C", "3", "1e-5", "0,2961", "−0,0142"],
        ["D", "3", "4e-5", "0,3225", "+0,0122"],
        ["E", "6", "1e-5", "0,3020", "−0,0083"],
        ["D, üç tohum ort.", "3", "4e-5", "0,3184", "+0,0080"],
    ], aligns=["start", "center", "center", "center", "center"], bold_cells={(7, 3), (7, 4)},
        notes="Son satır dışındaki değerler tohum 42'ye aittir. Son satırdaki fark, referansın üç tohum ortalamasına (0,3104) göredir."))
    b.append(body(
        "Aday, beş seçenek arasından doğrulama skoruna bakılarak seçildiği için bu değer iyimser olabilirdi. Bu yüzden "
        "D3'te hiç kullanılmamış satırlardan 4.000 soruluk (5 konu × 800) ve 10.000 yeni çeldiricili ayrı bir test "
        "bölmesi kuruldu; tek karşılaştırma ve karar kuralı önceden yazıldı, test bir kez açıldı. Yeni eğitim "
        "yapılmadı. Fiziksel tıpta kullanılmamış satır kalmadığından bu konu dışarıda kaldı."))
    b.append(table("lr 4e-5 Doğrulama Testi (Genel Model, 4.000 Yeni Soru)", [96, 52, 52, 44], [
        ["Sistem", "nDCG@10", "Recall@10", "MRR@10"],
        ["Baseline (eğitimsiz)", "0,1766", "0,2610", "0,1505"],
        ["Genel, lr 2e-5", "0,3004", "0,4298", "0,2601"],
        ["Genel, lr 4e-5", "0,3117", "0,4444", "0,2704"],
    ], aligns=["start", "center", "center", "center"], bold_cells={(3, 1), (3, 2), (3, 3)},
        notes="Üç tohum ortalaması. nDCG@10 farkı (4e-5 − 2e-5): +0,0113 [+0,0077; +0,0149], p = 0,0001."))
    b.append(body(
        "Kazanç yeni sorularda doğrulandı: aralığın alt sınırı 0'ın üstündedir ve üç tohumun üçünde de fark pozitiftir "
        "(+0,0054 ile +0,0190 arasında). Etki küçüktür (göreli yaklaşık %4) ve alt sınır 0,01'lik pratik marjın "
        "altındadır. Konu bazında (düzeltmesiz) ortopedide aralık 0'ı içerir. Sonuç yalnızca genel model içindir; "
        "uzmanlar bu ayarla eğitilmediğinden Tablo III–V'teki karşılaştırmalar 2e-5 ayarına aittir."))

    # ---- VI. TARTIŞMA
    b.append(h1("Tartışma"))
    b.append(body(
        "Kanıtlanan şudur: bu veride, bu temel modelle ve bu ayarlarla, aynı kaynağın konu dilimlerinde eğitilen "
        "uzmanlar genel modeli geçmedi; D3'te genel model anlamlı biçimde daha iyidir. Nedenleri bu çalışmada "
        "ayrıştırılmadı; aşağıdakiler hipotezdir."))
    b.append(bullet("<i>Veri miktarı.</i> Genel model, uzmandan 3 (D1, D2) ve 6 (D3) kat fazla veri görür. Kontrol modeli "
                    "uzmanlık ile veri etkisini kısmen ayırır ama tam ayırmaz; genel model aynı zamanda tüm konuların "
                    "pasajlarını da görür."))
    b.append(bullet("<i>Konu sınırı ve yönlendirme.</i> D3'te konular birbirine yakındır ve yönlendirici doğruluğu 0,746'dır. "
                    "Ancak oracle bile genelin altında kaldığından, farkın asıl kaynağı yönlendirme hatası görünmüyor "
                    "(oracle ile yönlendirmeli arasındaki fark 0,006, oracle ile genel arasındaki fark 0,010)."))
    b.append(bullet("<i>Dağılım kayması.</i> Uzman yalnızca kendi konusunun pasajlarını görerek eğitilirken değerlendirme havuzu "
                    "tüm konuların pasajlarını ve çeldiricileri içerir."))
    b.append(bullet("<i>Tavan etkisi (D1).</i> Temel modelin eğitim verileri arasında MS MARCO-TR bulunur [2]; baseline zaten "
                    "0,92 olduğundan eklenecek bilgi az olabilir."))
    b.append(body(
        "Skor ortalamasının zayıflığı için olası bir açıklama, konu dışı uzmanların sıralamaya gürültü katmasıdır; bu da "
        "sınanmadı. H3'ün kazancı göreli olarak yaklaşık %3'tür (0,0095 / 0,2947). Karışım yedi ayrı gömme indeksi (genel + altı uzman) ve "
        "daha fazla kodlama gerektirir (tahmini; gecikme ve bellek ölçülmedi). Kazancın uzmanlıktan mı, yoksa herhangi "
        "iki farklı modelin ortalamasından mı geldiği de ayrıştırılmadı: genel + kontrol ya da iki genel modelin "
        "ortalaması gibi kontroller yapılmadı. Ağırlıklı birleştirme ortalamayı düzeltse de (keşifsel) genel modelin altında "
        "kaldı; bu, yalnızca birleştirme biçiminin değil, uzmanların kendi sınırlarının da önemli olduğunu düşündürür (hipotez)."))

    # ---- VII. SINIRLILIKLAR
    b.append(h1("Sınırlılıklar"))
    b.append(bullet("Sağlık deneyleri (D2, D3) tek siteye (doktorsitesi), D1 tek bir çeviri derlemine dayanır; başka kaynaklara "
                    "genelleme ölçülmedi."))
    b.append(bullet("Her sorunun tek ilgili pasajı vardır; soruya iyi yanıt veren başka bir pasaj yukarı çıkarsa yanlış "
                    "sayılır. Havuz küçüktür (yaklaşık 11–14 bin pasaj) ve gerçek bir arama ölçeğini temsil etmez."))
    b.append(bullet("D1 ve D2 tek tohumludur. D1–D2'deki 11 karşılaştırma düzeltmesizdir; D3'te yalnızca H1–H3 düzeltmelidir, "
                    "konu bazlı aralıklar ve betimsel çiftler düzeltmesizdir."))
    b.append(bullet("Genel model, uzmandan 3–6 kat veri görür; kontrol bu farkı kısmen ayırır."))
    b.append(bullet("D2'de zor negatiflerin %81'i yedekle seçildi; D3'te negatifler kalibredir ve yanlış negatif riski ölçülmedi."))
    b.append(bullet("Sağlık verisinde imza ve şablon cevap kalıpları kalmış olabilir; elle denetlenmedi. Veri lisansı veri "
                    "kartında cc-by-4.0 olarak görünür ve ayrıca doğrulanmalıdır. Rapora soru-cevap metni konmadı; çalışma "
                    "tıbbi tavsiye sistemi değildir."))
    b.append(bullet("D1 konu etiketleri anahtar kelimeyle üretildi; elle doğrulama sayıları henüz tamamlanmadı. Temel modelin "
                    "eğitim verileri ve damıtma geçmişi ince ayarın katkısını sınırlamış olabilir."))

    b.append(bullet("Ağırlıklı birleştirme D3 testinde ikinci kez ve düzeltmesiz ölçüldü; sonucu keşifsel olarak değerlendirilmelidir."))
    b.append(bullet("4e-5 öğrenme hızının kazancı yalnızca D3'ün genel modeli ve 5 konu için doğrulandı; uzman, "
                    "kontrol ve topluluk sistemleri bu ayarla eğitilmedi."))

    # ---- VIII. SONUÇ
    b.append(h1("Sonuç"))
    b.append(body(
        "Hazır bir Türkçe gömme modelinin ince ayarı, iyileşme payı olan sağlık soru-cevap verisinde test başarısını "
        "anlamlı biçimde artırdı (nDCG@10 için +0,09 ile +0,13); baseline'ın zaten 0,92 olduğu çeviri web arama "
        "verisinde artırmadı. Konu uzmanlarını genel modele tercih etmek için kanıt bulunamadı: D2'de fark "
        "kanıtlanamadı, daha güçlü tasarımlı D3'te genel model uzmanlardan 0,010–0,016 puan daha iyi çıktı. Yönlendirmeli uzman ile "
        "genel model skorlarının karışımı genelden küçük bir kazanç sağladı (+0,0095), ancak bu kazanç önceden belirlenen "
        "pratik marjın altındadır. Bu koşullarda veri miktarı, konu odağından daha büyük bir etken olarak görünmektedir "
        "(betimsel gözlem)."))
    b.append(body(
        "Sonraki adımlar: veri miktarı ile konu odağını ayıran kontroller (eşit veriyle genel model, genel + kontrol "
        "karışımı), farklı kaynaklı veri, uzman modellerin de 4e-5 öğrenme hızıyla eğitilip karşılaştırılması ve "
        "karışımın çıkarım maliyetinin ölçülmesi. Kod, yapılandırma dosyaları ve sonuç dosyaları açık depoda "
        "paylaşılmıştır [20]."))

    # ---- KAYNAKÇA
    text_xml = "".join(b)
    order = list(dict.fromkeys(int(n) for n in re.findall(r"\[(\d{1,2})\]", text_xml)))
    new_no = {old: i for i, old in enumerate(order, start=1)}
    b = [re.sub(r"\[(\d{1,2})\]", lambda m: f"[{new_no[int(m.group(1))]}]", text_xml)]
    b.append(para("Heading5", "Kaynakça"))
    refs = [
        "B. Warner <i>et al.</i>, “Smarter, better, faster, longer: A modern bidirectional encoder for fast, memory efficient, and long context finetuning and inference,” arXiv:2412.13663, 2024.",
        "YTÜ Cosmos, “ytu-ce-cosmos/modernbert-tr-embed,” Hugging Face model kartı. [Çevrimiçi]. Erişim: huggingface.co/ytu-ce-cosmos/modernbert-tr-embed",
        "M. Henderson <i>et al.</i>, “Efficient natural language response suggestion for smart reply,” arXiv:1705.00652, 2017.",
        "N. Reimers and I. Gurevych, “Sentence-BERT: Sentence embeddings using Siamese BERT-networks,” in <i>Proc. EMNLP-IJCNLP</i>, 2019, pp. 3982–3992.",
        "V. Karpukhin <i>et al.</i>, “Dense passage retrieval for open-domain question answering,” in <i>Proc. EMNLP</i>, 2020, pp. 6769–6781.",
        "N. Thakur, N. Reimers, A. Rücklé, A. Srivastava, and I. Gurevych, “BEIR: A heterogeneous benchmark for zero-shot evaluation of information retrieval models,” in <i>NeurIPS Datasets and Benchmarks</i>, 2021, arXiv:2104.08663.",
        "K. Wang, N. Thakur, N. Reimers, and I. Gurevych, “GPL: Generative pseudo labeling for unsupervised domain adaptation of dense retrieval,” in <i>Proc. NAACL</i>, 2022, arXiv:2112.07577.",
        "H. Lee, L. Soldaini, A. Cohan, M. Seo, and K. Lo, “RouterRetriever: Routing over a mixture of expert embedding models,” arXiv:2409.02685.",
        "P. Kasela, G. Pasi, R. Perego, and N. Tonellotto, “DESIRE-ME: Domain-enhanced supervised information retrieval using mixture-of-experts,” arXiv:2403.13468, 2024.",
        "E. Sokli <i>et al.</i>, “Investigating mixture of experts in dense retrieval,” arXiv:2412.11864, 2024.",
        "M. Li <i>et al.</i>, “Branch-Train-Merge: Embarrassingly parallel training of expert language models,” arXiv:2208.03306, 2022.",
        "S. Sukhbaatar <i>et al.</i>, “Branch-Train-MiX: Mixing expert LLMs into a mixture-of-experts LLM,” arXiv:2403.07816, 2024.",
        "Ezerceli <i>et al.</i>, “TurkEmbed4Retrieval,” arXiv:2511.07595, 2025.",
        "S. Holm, “A simple sequentially rejective multiple test procedure,” <i>Scand. J. Statist.</i>, vol. 6, no. 2, pp. 65–70, 1979.",
        "B. Efron and R. J. Tibshirani, <i>An Introduction to the Bootstrap</i>. New York, NY, USA: Chapman &amp; Hall, 1993.",
        "K. Järvelin and J. Kekäläinen, “Cumulated gain-based evaluation of IR techniques,” <i>ACM Trans. Inf. Syst.</i>, vol. 20, no. 4, pp. 422–446, 2002.",
        "T. Nguyen <i>et al.</i>, “MS MARCO: A human generated machine reading comprehension dataset,” arXiv:1611.09268, 2016.",
        "“alibayram/doktorsitesi,” Hugging Face veri kümesi. [Çevrimiçi]. Erişim: huggingface.co/datasets/alibayram/doktorsitesi",
        "“newmindai/ms-marco-turkish-triplets,” Hugging Face veri kümesi. [Çevrimiçi]. Erişim: huggingface.co/datasets/newmindai/ms-marco-turkish-triplets",
        "minan3444, “contrastive-ensembles: Konu uzmanı gömme modelleri ve genel model karşılaştırması,” GitHub deposu, 2026. [Çevrimiçi]. Erişim: https://github.com/minan3444/contrastive-ensembles",
    ]
    assert sorted(order) == list(range(1, len(refs) + 1)), "metindeki atıflar kaynak listesiyle uyuşmuyor"
    for r in (refs[i - 1] for i in order):
        # "&amp;" zaten kaçışlı verilen tek giriş: runs() tekrar kaçıracağı için düzelt
        b.append(ref(r.replace("&amp;", "&")))
    return "".join(b)


# --------------------------------------------------------------------------
# Paketleme
# --------------------------------------------------------------------------
def main():
    zin = zipfile.ZipFile(TEMPLATE)
    doc = zin.read("word/document.xml").decode("utf8")
    head = doc[: doc.index("<w:body>") + len("<w:body>")]

    # Bölüm özellikleri (şablondan)
    sect1 = ('<w:sectPr><w:footerReference w:type="first" r:id="rId8"/><w:pgSz w:w="595.30pt" w:h="841.90pt" w:code="9"/>'
             '<w:pgMar w:top="27pt" w:right="44.65pt" w:bottom="72pt" w:left="44.65pt" w:header="36pt" w:footer="36pt" w:gutter="0pt"/>'
             '<w:cols w:space="36pt"/><w:titlePg/><w:docGrid w:linePitch="360"/></w:sectPr>')
    sect2 = ('<w:sectPr><w:type w:val="continuous"/><w:pgSz w:w="595.30pt" w:h="841.90pt" w:code="9"/>'
             '<w:pgMar w:top="22.50pt" w:right="44.65pt" w:bottom="72pt" w:left="44.65pt" w:header="36pt" w:footer="36pt" w:gutter="0pt"/>'
             '<w:cols w:space="36pt"/><w:docGrid w:linePitch="360"/></w:sectPr>')
    sect_final = ('<w:sectPr><w:type w:val="continuous"/><w:pgSz w:w="595.30pt" w:h="841.90pt" w:code="9"/>'
                  '<w:pgMar w:top="54pt" w:right="45.35pt" w:bottom="72pt" w:left="45.35pt" w:header="36pt" w:footer="36pt" w:gutter="0pt"/>'
                  '<w:cols w:num="2" w:space="18pt"/><w:docGrid w:linePitch="360"/></w:sectPr>')

    title = para("papertitle", TITLE, ppr_extra='<w:spacing w:before="5pt" w:after="5pt"/>')
    title_break = (f'<w:p><w:pPr><w:pStyle w:val="Author"/><w:spacing w:before="0pt" w:after="0pt" w:line="6pt" w:lineRule="auto"/>'
                   f'<w:rPr><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr>{sect1}</w:pPr></w:p>')
    author = para("Author", AUTHOR, ppr_extra='<w:spacing w:before="6pt" w:after="6pt"/>', size=20)
    author_break = (f'<w:p><w:pPr><w:pStyle w:val="Author"/><w:spacing w:before="0pt" w:after="0pt" w:line="6pt" w:lineRule="auto"/>'
                    f'<w:rPr><w:sz w:val="8"/><w:szCs w:val="8"/></w:rPr>{sect2}</w:pPr></w:p>')
    abstract = para("Abstract", ABSTRACT)
    keywords = para("Keywords", KEYWORDS)

    new_doc = (head + title + title_break + author + author_break + abstract + keywords + build_body()
               + sect_final + "</w:body></w:document>")

    # numbering.xml: Türkçe başlıklar
    num = zin.read("word/numbering.xml").decode("utf8")
    assert 'w:val="Fig. %1."' in num and 'w:val="TABLE %1. "' in num
    num = num.replace('w:val="Fig. %1."', 'w:val="Şekil %1."').replace('w:val="TABLE %1. "', 'w:val="TABLO %1. "')

    # footer
    foot = zin.read("word/footer1.xml").decode("utf8")
    assert "XXX-X-XXXX-XXXX-X/XX/$XX.00 ©20XX IEEE" in foot
    foot = foot.replace("XXX-X-XXXX-XXXX-X/XX/$XX.00 ©20XX IEEE", "Proje raporu · Aralık 2026")

    # rels ve içerik türleri
    rels = zin.read("word/_rels/document.xml.rels").decode("utf8")
    rels = re.sub(r'<Relationship Id="rId(9|10)"[^>]*/>', "", rels)
    add = "".join(
        f'<Relationship Id="{rid}" Type="http://purl.oclc.org/ooxml/officeDocument/relationships/image" Target="media/{fn}"/>'
        for rid, fn in IMAGES)
    rels = rels.replace("</Relationships>", add + "</Relationships>")
    ct = zin.read("[Content_Types].xml").decode("utf8")
    if 'Extension="png"' not in ct:
        ct = ct.replace('<Default Extension="xml"', '<Default Extension="png" ContentType="image/png"/><Default Extension="xml"')

    core = zin.read("docProps/core.xml").decode("utf8")
    core = re.sub(r"<dc:title>.*?</dc:title>", f"<dc:title>{escape(TITLE)}</dc:title>", core)
    core = re.sub(r"<dc:creator>.*?</dc:creator>", "<dc:creator></dc:creator>", core)
    core = re.sub(r"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>", "<cp:lastModifiedBy></cp:lastModifiedBy>", core)
    core = re.sub(r"(<dcterms:(created|modified)[^>]*>)[^<]*", r"\g<1>2026-12-19T09:00:00Z", core)

    replace = {
        "word/document.xml": new_doc.encode("utf8"),
        "word/numbering.xml": num.encode("utf8"),
        "word/footer1.xml": foot.encode("utf8"),
        "word/_rels/document.xml.rels": rels.encode("utf8"),
        "[Content_Types].xml": ct.encode("utf8"),
        "docProps/core.xml": core.encode("utf8"),
    }
    with zipfile.ZipFile(OUT_DOCX, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename.endswith("/"):
                continue
            data = replace.get(item.filename, zin.read(item.filename))
            zout.writestr(item.filename, data)
        for _rid, fn in IMAGES:
            zout.write(os.path.join(IMG, fn), f"word/media/{fn}")
    print("yazıldı:", OUT_DOCX)


def self_check():
    """Metinde elle yazılan başlıca sayıları sonuç dosyalarıyla karşılaştırır."""
    h = d3["birincil"]
    assert round(h["H1"]["fark"], 4) == -0.0098 and round(h["H2"]["fark"], 4) == -0.0160
    assert round(h["H3"]["fark"], 4) == 0.0095
    assert round(h["H1"]["p_holm"], 4) == 0.0058
    assert round(d3["yonlendirici"]["dogruluk"], 3) == 0.746
    assert round(d2["yonlendirici"]["dogruluk"], 3) == 0.941
    assert round(d1["yonlendirici"]["dogruluk"], 3) == 0.967
    k = d2["karsilastirma"]
    assert round(k["K1"]["genel"]["fark"], 4) == 0.0062 and round(k["K2"]["genel"]["fark"], 4) == 0.0299
    assert round(k["K3"]["genel"]["fark"], 4) == -0.0235 and round(k["K6"]["genel"]["fark"], 4) == 0.0237
    assert round(k["K4"]["genel"]["fark"], 4) == -0.0008 and round(k["K8"]["genel"]["fark"], 4) == -0.0069
    k1 = d1["karsilastirma"]
    assert round(k1["T1"]["genel"]["fark"], 4) == 0.0019
    bd = d3["betimsel"]
    assert round(bd["K2"]["fark"], 4) == 0.0255 and round(bd["K6"]["fark"], 4) == 0.0353
    assert round(bd["K3"]["fark"], 4) == -0.0266
    assert (d1["havuz"]["soru"], d2["havuz"]["soru"], d3["havuz"]["soru"]) == (1500, 1500, 3000)
    assert round(ndcg(d3, "general", "sistemler_tohum_ortalamasi"), 4) == 0.2947
    with open(os.path.join(ROOT, "results_d3", "epoch_lr_d3.json"), encoding="utf8") as fh:
        sw = json.load(fh)
    a1 = sw["asama1"]
    assert [round(a1[n]["en_iyi"], 4) for n in sorted(a1)] == [0.3128, 0.3091, 0.2961, 0.3225, 0.3020]
    assert [round(a1[n]["kazanc"], 4) for n in sorted(a1)] == [0.0025, -0.0012, -0.0142, 0.0122, -0.0083]
    seeds = sw["asama2"]["D_ep3_lr4e-5"]
    assert round(seeds["ortalama_fark"], 4) == 0.0080
    assert round((seeds["fark_tohum"]["43"] + seeds["fark_tohum"]["44"]) / 2, 4) == 0.0059
    with open(os.path.join(ROOT, "results_d3", "compare_confirm_d3.json"), encoding="utf8") as fh:
        cf = json.load(fh)
    b1 = cf["birincil"]
    assert [round(b1[x], 4) for x in ("fark", "ci_alt", "ci_ust", "p")] == [0.0113, 0.0077, 0.0149, 0.0001]
    assert b1["n"] == 4000
    seed_d = b1["tohum_basina_fark"].values()
    assert (round(min(seed_d), 4), round(max(seed_d), 4)) == (0.0054, 0.0190)
    for key, vals in (("baseline", (0.1766, 0.2610, 0.1505)), ("reference", (0.3004, 0.4298, 0.2601)),
                      ("candidate", (0.3117, 0.4444, 0.2704))):
        g = cf["sistemler"][key]["genel"]
        assert tuple(round(g[m]["mean"], 4) for m in ("ndcg", "recall", "mrr")) == vals, key
    assert b1["konu"]["ortopedi"]["ci_alt"] < 0 < b1["konu"]["ortopedi"]["ci_ust"]
    print("sayı kontrolü tamam")


if __name__ == "__main__":
    self_check()
    main()
