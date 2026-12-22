// proje-sunumu.pdf için sade, görsel ağırlıklı sunum. Sayılar sonuç JSON'larından okunur.
//
// Çalıştırma (proje kökünden):
//   node rapor_uretim/build_deck_pdf.js
//   soffice --headless --convert-to pdf rapor_uretim/proje-sunumu-sade.pptx --outdir <klasör>
// sonra çıkan PDF proje-sunumu.pdf adıyla proje köküne konur.
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(__dirname, "proje-sunumu-sade.pptx");
const J = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, p), "utf8"));
const d1 = J("results/compare_test_d1.json");
const d2 = J("results_d2/compare_test.json");
const d3 = J("results_d3/compare_test.json");
const cf = J("results_d3/compare_confirm_d3.json");

const f = (x, n = 3) => x.toFixed(n).replace(".", ",").replace("-", "\u2212");
const sg = (x, n = 3) => (x >= 0 ? "+" : "") + f(x, n);
const K3 = "sistemler_tohum_ortalamasi";
const nd = (d, s, key = "sistemler") => d[key][s].genel.ndcg.mean;

const INK = "1B2B34", TEAL = "1F5F73", SOFT = "6E9FB2", RUST = "B5472F", GRAY = "9AA2A8", PALE = "EEF1F3", MUTED = "5B6770", WHITE = "FFFFFF";
const HEAD = "Cambria", BODY = "Calibri";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };
pres.title = "Konu uzmanı mı, genel model mi?";
const SH = pres.shapes;

pres.defineSlideMaster({
  title: "ICERIK",
  background: { color: WHITE },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.42, w: 12.13, h: 0.8, fontFace: HEAD, fontSize: 30, bold: true, color: INK, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.1, y: 7.02, w: 0.63, h: 0.3, fontSize: 10, color: MUTED, align: "right" },
});

function slide(title, notes) {
  const s = pres.addSlide({ masterName: "ICERIK" });
  s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
}
function txt(s, t, o) {
  s.addText(t, Object.assign({ isTextBox: true, margin: 0, valign: "top", fontFace: BODY, fontSize: 18, color: INK }, o));
}
function box(s, x, y, w, h, fill = PALE) {
  s.addShape(SH.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { type: "none" }, rectRadius: 0.1 });
}
function boxText(s, t, x, y, w, h, fill, o = {}) {
  box(s, x, y, w, h, fill);
  txt(s, t, Object.assign({ x: x + 0.15, y, w: w - 0.3, h, align: "center", valign: "middle" }, o));
}
function arrow(s, x, y, w) {
  s.addShape(SH.LINE, { x, y, w, h: 0, line: { color: MUTED, width: 2, endArrowType: "triangle" } });
}
function dot(s, x, y, d, label, fill = TEAL, size = 18) {
  s.addShape(SH.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" } });
  txt(s, label, { x, y, w: d, h: d, align: "center", valign: "middle", fontSize: size, bold: true, color: WHITE });
}
// her grafik slaytında aynı "Ne demek?" kutusu
function meaning(s, big, text, color = TEAL) {
  box(s, 8.75, 1.65, 3.98, 4.85);
  txt(s, "Ne demek?", { x: 9.05, y: 1.9, w: 3.4, h: 0.4, fontSize: 18, bold: true, color: MUTED });
  txt(s, big, { x: 9.05, y: 2.5, w: 3.4, h: 1.0, fontSize: 44, bold: true, color, valign: "middle" });
  txt(s, text, { x: 9.05, y: 3.7, w: 3.4, h: 2.6, fontSize: 19 });
}
function columns(s, labels, values, colors, max) {
  s.addChart(pres.charts.BAR, [{ name: "Başarı puanı", labels, values }], {
    x: 0.6, y: 1.55, w: 7.8, h: 5.05, barDir: "col", chartColors: colors, valAxisHidden: true,
    valAxisMinVal: 0, valAxisMaxVal: max, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showValue: true, dataLabelFormatCode: "0.000", dataLabelPosition: "outEnd", dataLabelFontSize: 20,
    dataLabelFontBold: true, dataLabelColor: INK, catAxisLabelFontSize: 16, catAxisLabelColor: INK,
    barGapWidthPct: 55, showLegend: false, showTitle: false,
  });
  txt(s, "Başarı puanı (nDCG@10): 0 ile 1 arası, yüksek olan iyi", { x: 0.6, y: 6.7, w: 7.8, h: 0.3, fontSize: 13, color: MUTED });
}

// 1 kapak
{
  const s = pres.addSlide();
  s.background = { color: INK };
  txt(s, "Konu uzmanı mı,\ngenel model mi?", { x: 0.8, y: 1.9, w: 7.6, h: 2.2, fontFace: HEAD, fontSize: 46, bold: true, color: WHITE, valign: "bottom" });
  txt(s, "Türkçe sorulara doğru metni bulan modeli eğitmek", { x: 0.8, y: 4.45, w: 7.4, h: 0.5, fontSize: 20, color: "C9CDD1" });
  txt(s, "Ad Soyad  ·  Ders / Kurum  ·  Aralık 2026", { x: 0.8, y: 6.35, w: 7, h: 0.4, fontSize: 14, color: SOFT });
  dot(s, 9.1, 2.45, 2.5, "genel", TEAL, 22);
  [["uzman A", 8.4, 1.0], ["uzman B", 11.5, 1.55], ["uzman C", 10.0, 5.1]].forEach(([t, x, y]) => dot(s, x, y, 1.2, t, SOFT, 13));
}

// 2 problem
{
  const s = slide("Problem: soruya doğru metni bulmak",
    "Bir arama sistemi düşünün. Kullanıcı soru soruyor, sistem binlerce metin arasından cevabı içeren metni üste getirmeli. Bunu yapan şey bir gömme modeli. Ekrandaki soru ve metinler temsilidir, veriden alınmadı.");
  boxText(s, "Soru\n\n“Diz ağrısı için hangi doktora gidilir?”", 0.6, 2.2, 3.4, 2.6, TEAL, { fontSize: 20, color: WHITE });
  arrow(s, 4.15, 3.5, 0.7);
  boxText(s, "Model\n\nsoruyu ve metinleri karşılaştırıp sıralar", 5.0, 2.2, 3.0, 2.6, PALE, { fontSize: 20 });
  arrow(s, 8.15, 3.5, 0.7);
  [["1.  Ortopedi uzmanına başvurabilirsiniz…", RUST, WHITE], ["2.  Baş ağrısında önce…", PALE, INK], ["3.  Cilt döküntüsü için…", PALE, INK]].forEach(([t, fill, col], i) => {
    boxText(s, t, 9.0, 2.2 + i * 0.93, 3.73, 0.75, fill, { fontSize: 16, color: col, align: "left" });
  });
  boxText(s, "Amaç: doğru metin mümkün olduğunca üst sırada gelsin", 0.6, 5.6, 12.13, 0.9, PALE, { fontSize: 22, bold: true });
  txt(s, "Temsili örnek.", { x: 0.6, y: 6.7, w: 4, h: 0.3, fontSize: 13, color: MUTED });
}

// 3 soru
{
  const s = slide("Sorumuz: tek model mi, konu uzmanları mı?",
    "İki yol var. Ya tüm konuların verisiyle tek bir model eğitiriz, ya da her konu için ayrı bir uzman model eğitip soruyu doğru uzmana göndeririz.");
  box(s, 0.6, 1.65, 5.95, 4.3);
  box(s, 6.78, 1.65, 5.95, 4.3);
  txt(s, "1. yol: Genel model", { x: 0.9, y: 1.9, w: 5.4, h: 0.45, fontSize: 24, bold: true, color: TEAL });
  txt(s, "2. yol: Konu uzmanları", { x: 7.08, y: 1.9, w: 5.4, h: 0.45, fontSize: 24, bold: true, color: RUST });
  ["Konu A", "Konu B", "Konu C"].forEach((t, i) => boxText(s, t, 0.9, 2.75 + i * 0.85, 1.7, 0.65, WHITE, { fontSize: 16 }));
  arrow(s, 2.75, 3.93, 0.9);
  boxText(s, "tek model\n(hepsini öğrenir)", 3.8, 2.75, 2.45, 2.35, TEAL, { fontSize: 18, bold: true, color: WHITE });
  boxText(s, "soru", 7.08, 3.6, 1.3, 0.65, WHITE, { fontSize: 16 });
  arrow(s, 8.45, 3.93, 0.4);
  boxText(s, "yön-\nlendirici", 8.95, 2.75, 1.4, 2.35, RUST, { fontSize: 16, bold: true, color: WHITE });
  arrow(s, 10.42, 3.93, 0.4);
  ["uzman A", "uzman B", "uzman C"].forEach((t, i) => boxText(s, t, 10.92, 2.75 + i * 0.85, 1.55, 0.65, SOFT, { fontSize: 16, bold: true }));
  boxText(s, "Hangisi doğru metni daha iyi buluyor?", 0.6, 6.15, 12.13, 0.75, PALE, { fontSize: 22, bold: true });
}

// 4 yöntem
{
  const s = slide("Ne yaptık: dört adım",
    "Hazır Türkçe model ytu-ce-cosmos/modernbert-tr-embed. Onu soru-doğru cevap çiftleriyle ince ayarladık. Test soruları eğitimde hiç kullanılmadı ve test bir kez açıldı. Aday havuzuna 10.000 çeldirici metin ekledik.");
  [["1", "Hazır model", "Türkçe bir embedding modeli aldık (ModernBERT tabanlı)"],
    ["2", "Eğitim", "Soru ve doğru cevap çiftleriyle modeli ince ayarladık"],
    ["3", "Test", "Eğitimde görmediği sorularla, 10.000 çeldirici metin arasında sınadık"],
    ["4", "Kıyas", "Hazır model, genel model ve uzmanları yan yana koyduk"]].forEach(([n, t, d], i) => {
    const x = 0.6 + i * 3.13;
    box(s, x, 1.9, 2.75, 4.2);
    dot(s, x + 0.95, 2.2, 0.85, n, i === 3 ? RUST : TEAL, 26);
    txt(s, t, { x: x + 0.2, y: 3.35, w: 2.35, h: 0.5, fontSize: 24, bold: true, align: "center" });
    txt(s, d, { x: x + 0.25, y: 4.1, w: 2.25, h: 1.8, fontSize: 18, align: "center" });
    if (i < 3) arrow(s, x + 2.8, 4.0, 0.28);
  });
}

// 5 puan
{
  const s = slide("Başarıyı nasıl ölçtük?",
    "Her soruya, doğru metnin kaçıncı sırada geldiğine göre puan veriyoruz. Bütün soruların puan ortalaması modelin başarı puanı. Bu ölçütün adı nDCG@10. Yüzde kaç soruyu bildi demek değildir.");
  const ranks = ["1. sırada", "2. sırada", "3. sırada", "5. sırada", "10. sırada", "ilk 10'da yok"];
  columns(s, ranks, [1, 1 / Math.log2(3), 0.5, 1 / Math.log2(6), 1 / Math.log2(11), 0], [TEAL, SOFT, SOFT, SOFT, SOFT, RUST], 1.15);
  meaning(s, "0 – 1", "Doğru metin ne kadar üstteyse puan o kadar yüksek.\n\nModelin puanı, tüm soruların ortalaması.");
}

// 6 veri
{
  const s = slide("Üç deney, üç veri düzeni",
    "Deney 1 İngilizceden makine çevirisi bir web arama verisi. Deney 2 ve 3 doktorsitesi sağlık soru-cevapları; Deney 3 tamamen farklı altı konu ve üç tekrar.");
  [["Deney 1", "Web arama soruları", "İngilizceden çeviri (MS MARCO-TR)", d1.havuz.soru, "3 konu"],
    ["Deney 2", "Sağlık soruları", "doktorsitesi soru-cevapları", d2.havuz.soru, "3 konu"],
    ["Deney 3", "Sağlık soruları, yeniden", "doktorsitesi, yeni konular, 3 tekrar", d3.havuz.soru, "6 konu"]].forEach(([h, a, b, n, k], i) => {
    const x = 0.6 + i * 4.115;
    box(s, x, 1.7, 3.9, 5.0);
    txt(s, h, { x: x + 0.3, y: 1.95, w: 3.3, h: 0.45, fontSize: 24, bold: true, color: TEAL });
    txt(s, a, { x: x + 0.3, y: 2.55, w: 3.3, h: 0.4, fontSize: 19, bold: true });
    txt(s, b, { x: x + 0.3, y: 3.05, w: 3.3, h: 0.7, fontSize: 16, color: MUTED });
    txt(s, n.toLocaleString("tr-TR"), { x: x + 0.3, y: 3.9, w: 3.3, h: 0.95, fontSize: 54, bold: true, color: TEAL, valign: "bottom" });
    txt(s, "test sorusu", { x: x + 0.3, y: 4.9, w: 3.3, h: 0.35, fontSize: 16, color: MUTED });
    boxText(s, k, x + 0.3, 5.6, 1.5, 0.6, WHITE, { fontSize: 18, bold: true });
  });
}

// 7 D1
{
  const s = slide("Deney 1: eğitim fark yaratmadı",
    "Hazır model bu veride zaten 0,92 aldı. İyileşecek yer çok azdı. Muhtemel neden modelin bu veriyi daha önce görmüş olması; bunu ayrıca sınamadık. Bu yüzden veriyi değiştirdik.");
  columns(s, ["Hazır model", "Genel model", "Uzmanlar"], [nd(d1, "baseline"), nd(d1, "general"), nd(d1, "expert_oracle")], [GRAY, TEAL, SOFT], 1.1);
  meaning(s, f(nd(d1, "baseline"), 2), "Hazır model baştan çok iyiydi; iyileşecek yer çok azdı.\n\nBu yüzden veriyi değiştirdik.", RUST);
}

// 8 D2
{
  const s = slide("Deney 2: sağlık verisinde eğitim işe yaradı",
    "Hazır model sağlık sorularında 0,19'da kaldı. Eğitimden sonra genel model 0,30, uzmanlar 0,31. Genel ile uzman arasındaki küçük fark kanıtlanamadı.");
  const b = nd(d2, "baseline"), g = nd(d2, "general");
  columns(s, ["Hazır model", "Genel model", "Uzmanlar"], [b, g, nd(d2, "expert_oracle")], [GRAY, TEAL, SOFT], 0.37);
  meaning(s, sg(g - b, 2), "Eğitim puanı belirgin artırdı.\n\nGenel model ile uzmanlar başa baş; kazanan söylenemiyor.");
}

// 9 D3
{
  const s = slide("Deney 3: genel model uzmanlardan iyi",
    "Altı yeni konu ve üç tekrar. Uzmanlar burada en iyi durumda ölçüldü: her soru doğru uzmana gönderildi. Buna rağmen genel model daha iyi. Genel ve uzman puanlarını karıştırmak en yüksek sonucu verdi ama kazancı küçük. Holm düzeltmeli p değeri 0,006.");
  const g = nd(d3, "general", K3), e = nd(d3, "expert_oracle", K3);
  columns(s, ["Hazır model", "Uzmanlar", "Genel model", "Genel + uzman"],
    [nd(d3, "baseline", K3), e, g, nd(d3, "routed_plus_general", K3)], [GRAY, SOFT, TEAL, RUST], 0.37);
  meaning(s, sg(g - e), "Genel model, doğru seçilen uzmandan bile iyi.\n\nFark küçük ama tesadüf gibi görünmüyor.");
}

// 10 lr
{
  const s = slide("Bir ayar daha: öğrenme hızını artırmak",
    "Öğrenme hızı, modelin her adımda ne kadar değiştiğini belirler. 4e-5 değeri doğrulama verisinde seçildi, sonra hiç kullanılmamış 4.000 soruda bir kez sınandı. Yalnız genel model için geçerli. Buradaki sayılar farklı bir test kümesinden olduğu için önceki slaytla yan yana kıyaslanmaz.");
  const v = (k) => cf.sistemler[k].genel.ndcg.mean;
  columns(s, ["Hazır model", "Genel model (hız 2e-5)", "Genel model (hız 4e-5)"], [v("baseline"), v("reference"), v("candidate")], [GRAY, TEAL, RUST], 0.37);
  meaning(s, sg(cf.birincil.fark), `${cf.birincil.n.toLocaleString("tr-TR")} yeni soruda sınandı.\n\nKüçük ama gerçek bir kazanç.`, RUST);
}

// 11 öğrendiklerimiz
{
  const s = slide("Üç cümlede sonuç",
    "İnce ayar iyileşme payı olan veride işe yarıyor. Uzmanlar genel modeli geçemedi. Küçük ek kazançlar mümkün.");
  [["1", "Eğitim işe yarıyor", "Sağlık sorularında puan 0,17–0,19'dan yaklaşık 0,30'a çıktı.", TEAL],
    ["2", "Tek genel model yeterli", "Konu uzmanları genel modeli geçemedi.", TEAL],
    ["3", "Küçük ek kazançlar mümkün", "Karışım ve daha yüksek öğrenme hızı, her biri yaklaşık +0,01.", RUST]].forEach(([n, a, b, c], i) => {
    const y = 1.65 + i * 1.7;
    box(s, 0.6, y, 12.13, 1.45);
    dot(s, 0.95, y + 0.3, 0.85, n, c, 26);
    txt(s, a, { x: 2.15, y: y + 0.24, w: 10.2, h: 0.5, fontSize: 26, bold: true });
    txt(s, b, { x: 2.15, y: y + 0.82, w: 10.2, h: 0.45, fontSize: 19, color: MUTED });
  });
}

// 12 sınırlar ve sonraki adım
{
  const s = slide("Sınırlar ve sonraki adımlar",
    "Puan hâlâ 0,30 civarında; çözülmüş bir problem değil. Sağlık verisi tek siteden. Sonraki adımlar henüz denenmedi.");
  [["Sınırlar", TEAL, ["Puan hâlâ düşük (yaklaşık 0,30)", "Sağlık verisi tek siteden", "Her soruda tek doğru metin sayılıyor"]],
    ["Sonraki adımlar", RUST, ["İlk sonuçları ikinci bir modelle yeniden sıralamak", "Daha çok ve farklı kaynaktan veri", "Uzmanları da yeni öğrenme hızıyla eğitmek"]]].forEach(([h, c, items], i) => {
    const x = 0.6 + i * 6.18;
    box(s, x, 1.65, 5.95, 5.0);
    txt(s, h, { x: x + 0.35, y: 1.9, w: 5.2, h: 0.5, fontSize: 24, bold: true, color: c });
    items.forEach((t, k) => {
      const y = 2.8 + k * 1.2;
      dot(s, x + 0.35, y, 0.5, String(k + 1), c, 16);
      txt(s, t, { x: x + 1.05, y, w: 4.6, h: 0.9, fontSize: 19 });
    });
  });
}

// 13 kapanış
{
  const s = pres.addSlide();
  s.background = { color: INK };
  txt(s, "Teşekkürler", { x: 0.8, y: 2.5, w: 11.7, h: 1.2, fontFace: HEAD, fontSize: 54, bold: true, color: WHITE, align: "center", valign: "bottom" });
  txt(s, "Sorularınız?", { x: 0.8, y: 4.0, w: 11.7, h: 0.7, fontSize: 28, color: SOFT, align: "center" });
  txt(s, "Kod ve sonuçlar: github.com/minan3444/contrastive-ensembles", { x: 0.8, y: 5.4, w: 11.7, h: 0.6, fontSize: 20, color: WHITE, align: "center" });
}

pres.writeFile({ fileName: OUT }).then(() => console.log("yazıldı:", OUT));
