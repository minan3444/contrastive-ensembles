// proje-sunumu.pptx üretici. Sayılar results*/compare_test*.json dosyalarından okunur.
//
// Gereksinim:  npm install pptxgenjs   (NODE_PATH ile de gösterilebilir)
// Çalıştırma (proje kökünden):
//   python rapor_uretim/make_deck_figures.py
//   node rapor_uretim/build_deck.js
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(ROOT, "proje-sunumu.pptx");
const IMG = path.join(ROOT, "rapor_uretim", "img_deck");
const THEME_SCRIPT = process.env.APPLY_THEME ||
  "C:/Users/minan/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/local-agent-mode-sessions/skills-plugin/9c70eb8f-d6d1-4a04-a287-9ae55a0c33f7/0a5cfa80-199c-4a39-a2dc-8f6337ebec94/skills/pptx/scripts/apply_theme.js";

const J = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, p), "utf8"));
const d1 = J("results/compare_test_d1.json");
const d2 = J("results_d2/compare_test.json");
const d3 = J("results_d3/compare_test.json");
const ag = J("results_d3/compare_test_agirlikli.json");

// ---- sayı biçimleri (Türkçe ondalık virgül) --------------------------------
const f = (x, n = 4) => x.toFixed(n).replace(".", ",").replace("-", "\u2212");
const sg = (x, n = 4) => (x >= 0 ? "+" : "") + f(x, n);
const nd = (d, s, key = "sistemler") => d[key][s].genel.ndcg.mean;
const K3 = "sistemler_tohum_ortalamasi";

// ---- tema -------------------------------------------------------------------
const THEME = {
  name: "Konu Uzmani",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B2B34", lt1: "FFFFFF", dk2: "1F5F73", lt2: "EEF1F3",
    accent1: "1F5F73", accent2: "6E9FB2", accent3: "B5472F", accent4: "C9CDD1",
    accent5: "5B6770", accent6: "3D7A5A", hlink: "1F5F73", folHlink: "5B6770",
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Konu uzmanı mı, genel model mi?";
pres.subject = "Türkçe bilgi getirmede üç deneyle karşılaştırma";
const C = pres.SchemeColor;
const SH = pres.shapes;

const L = 0.6;          // sol kenar boşluğu
const CW = 12.13;       // içerik genişliği
const FOOT = "Konu uzmanı mı, genel model mi?";

// ---- yerleşimler (layout) ---------------------------------------------------
pres.defineSlideMaster({
  title: "ICERIK",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: L, y: 0.42, w: CW, h: 1.05, fontSize: 30, bold: true,
        color: C.text1, valign: "top", align: "left", margin: 0 }, text: "" } },
    { text: { text: FOOT, options: { x: L, y: 7.02, w: 6, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 } } },
  ],
  slideNumber: { x: 12.1, y: 7.02, w: 0.63, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
});
pres.defineSlideMaster({
  title: "KAPAK",
  background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.0, w: 7.3, h: 2.3, fontSize: 46, bold: true,
        color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "sub", type: "body", x: 0.8, y: 4.5, w: 7.0, h: 0.95, fontSize: 20,
        color: C.accent4, valign: "top", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "meta", type: "body", x: 0.8, y: 6.35, w: 7.0, h: 0.4, fontSize: 14,
        color: C.accent2, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "KAPANIS",
  background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: L, y: 0.5, w: CW, h: 1.0, fontSize: 34, bold: true,
        color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.1, y: 7.02, w: 0.63, h: 0.3, fontSize: 10, color: C.accent4, align: "right" },
});

// ---- yardımcılar ------------------------------------------------------------
function slide(layout, section, title, notes) {
  const s = pres.addSlide({ masterName: layout, sectionTitle: section });
  if (title) s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
}

function card(s, x, y, w, h, name, fill = C.background2) {
  s.addShape(SH.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { type: "none" }, rectRadius: 0.1, objectName: name });
}

function txt(s, text, o) {
  s.addText(text, Object.assign({ isTextBox: true, margin: 0, valign: "top", fontSize: 16, color: C.text1 }, o));
}

function circleNum(s, x, y, d, label, fill = C.accent1, size = 16, objectName = "Numara") {
  s.addShape(SH.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName });
  s.addText(label, { x, y, w: d, h: d, isTextBox: true, align: "center", valign: "middle", margin: 0, fontSize: size,
    bold: true, color: C.background1 });
}

function stat(s, x, y, w, big, label, bigColor = C.accent1, bigSize = 40) {
  txt(s, big, { x, y, w, h: 0.75, fontSize: bigSize, bold: true, color: bigColor, valign: "bottom" });
  txt(s, label, { x, y: y + 0.82, w, h: 0.85, fontSize: 14, color: C.accent5 });
}

function bullets(items, size = 16, gap = 8) {
  return items.map((t, i) => ({
    text: t,
    options: { bullet: { indent: 16 }, breakLine: i < items.length - 1, paraSpaceAfter: gap, fontSize: size, color: C.text1 },
  }));
}

// kategori renkleri (grafikler arasında aynı)
const ORDER = [
  ["baseline", "baseline", "9AA2A8"],
  ["control", "kontrol", "C9CDD1"],
  ["ensemble_mean", "ens. (ortalama)", "A9C6D2"],
  ["ensemble_routed", "ens. (yönlendirmeli)", "4F8296"],
  ["expert_oracle", "uzman (oracle)", "6E9FB2"],
  ["general", "genel", "1F5F73"],
  ["routed_plus_general", "yönl. + genel", "B5472F"],
];

function barChart(s, d, key, x, y, w, h, maxVal) {
  const rows = ORDER.filter(([k]) => k in d[key]);
  const labels = rows.map((r) => r[1]);
  const values = rows.map(([k]) => nd(d, k, key));
  const colors = rows.map((r) => r[2]);
  s.addChart(pres.charts.BAR, [{ name: "nDCG@10", labels, values }], {
    x, y, w, h, barDir: "bar", chartColors: colors, catAxisOrientation: "maxMin", valAxisHidden: true,
    valAxisMinVal: 0, valAxisMaxVal: maxVal, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showValue: true, dataLabelFormatCode: "0.000", dataLabelPosition: "outEnd", dataLabelFontSize: 14,
    dataLabelColor: "1B2B34", dataLabelFontFace: "+mn-lt", catAxisLabelFontSize: 14, catAxisLabelColor: "1B2B34",
    catAxisLabelFontFace: "+mn-lt", barGapWidthPct: 38, showLegend: false, showTitle: false,
    objectName: "nDCG@10 grafiği",
  });
}

// ---- tablo ve resim yardımcıları --------------------------------------------
function table(s, rows, o, size = 15) {
  const data = rows.map((r, i) => r.map((t) => ({ text: t, options: i === 0
    ? { bold: true, color: C.background1, fill: { color: C.accent1 }, fontSize: size, valign: "middle", align: "left" }
    : { color: C.text1, fontSize: size, valign: "middle" } })));
  s.addTable(data, Object.assign({ border: { type: "solid", pt: 0.75, color: "C9CDD1" }, fill: { color: "FFFFFF" },
    margin: [0.04, 0.12, 0.04, 0.12] }, o));
}

function figure(s, name, x, y, h, altText) {
  const p = path.join(ROOT, "rapor_uretim", "img", name);
  const b = fs.readFileSync(p);
  const w = h * b.readUInt32BE(16) / b.readUInt32BE(20);
  s.addImage({ path: p, x, y, w, h, altText });
  return w;
}

// =============================================================================
// 1  Kapak
// =============================================================================
pres.addSection({ title: "Giriş" });
{
  const s = pres.addSlide({ masterName: "KAPAK", sectionTitle: "Giriş" });
  s.addText("Konu uzmanı mı, genel model mi?", { placeholder: "title" });
  s.addText("Türkçe bilgi getirmede üç deneyle karşılaştırma", { placeholder: "sub" });
  s.addText("Ad Soyad  ·  Ders / Kurum  ·  Aralık 2026", { placeholder: "meta" });
  // motif: büyük daire (genel model) ve çevresinde üç küçük daire (uzmanlar)
  const cx = 10.35, cy = 3.7;
  const sats = [[-1.95, -1.3], [2.0, -0.9], [0.15, 2.05]];
  sats.forEach(([dx, dy], i) => {
    s.addShape(SH.LINE, { x: Math.min(cx, cx + dx), y: Math.min(cy, cy + dy), w: Math.abs(dx), h: Math.abs(dy),
      flipV: (dx > 0) !== (dy > 0), line: { color: C.accent5, width: 1 }, objectName: `Bağlantı ${i + 1}` });
  });
  s.addShape(SH.OVAL, { x: cx - 1.25, y: cy - 1.25, w: 2.5, h: 2.5, fill: { color: C.accent1 }, line: { type: "none" }, objectName: "Genel model" });
  s.addText("genel", { x: cx - 1.25, y: cy - 1.25, w: 2.5, h: 2.5, align: "center", valign: "middle", fontSize: 22, bold: true, color: C.background1, margin: 0, isTextBox: true });
  const tones = [C.accent2, C.accent2, C.accent2];
  const names = ["uzman A", "uzman B", "uzman C"];
  sats.forEach(([dx, dy], i) => {
    s.addShape(SH.OVAL, { x: cx + dx - 0.6, y: cy + dy - 0.6, w: 1.2, h: 1.2, fill: { color: tones[i] }, line: { type: "none" }, objectName: names[i] });
    s.addText(names[i], { x: cx + dx - 0.6, y: cy + dy - 0.6, w: 1.2, h: 1.2, align: "center", valign: "middle", fontSize: 13, bold: true, color: C.text1, margin: 0, isTextBox: true });
  });
  s.addNotes("Çalışmanın sorusu şu: hazır bir Türkçe gömme modelini ince ayarlarken veriyi konulara bölüp her konu için ayrı uzman mı eğitmeliyiz, yoksa tüm veriyle tek bir genel model mi? Üç deneyle bunu sınadık.");
}

// =============================================================================
// 2  Soru
// =============================================================================
{
  const s = slide("ICERIK", "Giriş", "Tek genel model mi, konu başına uzman modeller mi?",
    "Genel model tüm konuların verisini görür. Uzmanlar yalnızca kendi konularını görür ama konuya odaklanır. Uzmanları kullanmak için soruyu doğru uzmana yönlendirmek gerekir. Üç sorumuz var: ince ayar işe yarıyor mu, uzmanlar genelden iyi mi, uzmanları birleştirmek yardım ediyor mu.");
  // sol kart: genel
  card(s, L, 1.75, 5.95, 2.85, "Genel model kartı");
  txt(s, "Genel model", { x: L + 0.3, y: 1.95, w: 5.3, h: 0.4, fontSize: 20, bold: true });
  ["Konu A", "Konu B", "Konu C"].forEach((t, i) => {
    s.addShape(SH.ROUNDED_RECTANGLE, { x: L + 0.3, y: 2.55 + i * 0.6, w: 1.5, h: 0.46, fill: { color: C.background1 }, line: { type: "none" }, rectRadius: 0.08, objectName: t });
    txt(s, t, { x: L + 0.3, y: 2.55 + i * 0.6, w: 1.5, h: 0.46, align: "center", valign: "middle", fontSize: 14 });
  });
  s.addShape(SH.LINE, { x: L + 1.85, y: 3.38, w: 1.15, h: 0, line: { color: C.accent5, width: 1.5, endArrowType: "triangle" }, objectName: "Ok" });
  s.addShape(SH.ROUNDED_RECTANGLE, { x: L + 3.1, y: 2.55, w: 2.5, h: 1.66, fill: { color: C.accent1 }, line: { type: "none" }, rectRadius: 0.1, objectName: "Tek model" });
  txt(s, "tek model\n(tüm veri)", { x: L + 3.1, y: 2.55, w: 2.5, h: 1.66, align: "center", valign: "middle", fontSize: 17, bold: true, color: C.background1 });
  // sağ kart: uzmanlar
  const rx = L + 6.18;
  card(s, rx, 1.75, 5.95, 2.85, "Uzman modeller kartı");
  txt(s, "Konu uzmanları + yönlendirici", { x: rx + 0.3, y: 1.95, w: 5.3, h: 0.4, fontSize: 20, bold: true });
  s.addShape(SH.ROUNDED_RECTANGLE, { x: rx + 0.3, y: 2.55, w: 1.3, h: 1.66, fill: { color: C.background1 }, line: { type: "none" }, rectRadius: 0.08, objectName: "Soru" });
  txt(s, "soru", { x: rx + 0.3, y: 2.55, w: 1.3, h: 1.66, align: "center", valign: "middle", fontSize: 14 });
  s.addShape(SH.LINE, { x: rx + 1.65, y: 3.38, w: 0.5, h: 0, line: { color: C.accent5, width: 1.5, endArrowType: "triangle" }, objectName: "Ok" });
  s.addShape(SH.ROUNDED_RECTANGLE, { x: rx + 2.2, y: 2.55, w: 1.3, h: 1.66, fill: { color: C.accent3 }, line: { type: "none" }, rectRadius: 0.08, objectName: "Yönlendirici" });
  txt(s, "yön-\nlendirici", { x: rx + 2.2, y: 2.55, w: 1.3, h: 1.66, align: "center", valign: "middle", fontSize: 14, bold: true, color: C.background1 });
  ["uzman A", "uzman B", "uzman C"].forEach((t, i) => {
    s.addShape(SH.ROUNDED_RECTANGLE, { x: rx + 3.95, y: 2.55 + i * 0.6, w: 1.7, h: 0.46, fill: { color: C.accent2 }, line: { type: "none" }, rectRadius: 0.08, objectName: t });
    txt(s, t, { x: rx + 3.95, y: 2.55 + i * 0.6, w: 1.7, h: 0.46, align: "center", valign: "middle", fontSize: 14, bold: true });
    s.addShape(SH.LINE, { x: rx + 3.55, y: Math.min(3.38, 2.78 + i * 0.6), w: 0.4, h: Math.abs((2.78 + i * 0.6) - 3.38), flipV: (2.78 + i * 0.6) < 3.38, line: { color: C.accent5, width: 1 }, objectName: "Bağlantı" });
  });
  // sorular
  const qs = [
    ["S1", "İnce ayar, test sorularında arama başarısını artırır mı?"],
    ["S2", "Konu uzmanları, tüm veriyle eğitilen genel modelden daha iyi mi?"],
    ["S3", "Uzmanları birleştirmek (ortalama, yönlendirme, karışım) yardımcı olur mu?"],
  ];
  qs.forEach(([k, t], i) => {
    const x = L + i * 4.1;
    circleNum(s, x, 5.3, 0.66, k, C.accent1, 17, "Soru " + k);
    txt(s, t, { x: x + 0.85, y: 5.25, w: 3.05, h: 1.5, fontSize: 17 });
  });
}

// =============================================================================
// İlgili çalışmalar
// =============================================================================
{
  const s = slide("ICERIK", "Giriş", "İlgili çalışmalar ve bizim katkımız",
    "Kayıp fonksiyonumuz MNRL, aynı batch'teki diğer örnekleri negatif kullanma fikrine dayanıyor. Uzman modeller literatürde genelde paylaşılan kodlayıcı üzerine hafif uzmanlar olarak kuruluyor; biz her uzmanı tam model olarak eğitip eşit boyutlu kontrol ve genel modelle aynı havuzda karşılaştırdık. Taramamız sistematik değil: birebir aynı tasarımı bulamadık ama yoktur diyemeyiz.");
  table(s, [
    ["Konu", "Çalışmalar", "Bizimle ilişkisi"],
    ["Gömme ve yoğun geri getirme", "Sentence-BERT [1], DPR [2], batch içi negatif [8]", "MNRL kaybı bu fikre dayanır"],
    ["Temel kodlayıcı", "ModernBERT [9], Türkçe damıtılmış model [10]", "Tüm sistemlerin başlangıcı"],
    ["Alan uyarlama", "BEIR [3], GPL [4], TurkEmbed4Retrieval [11]", "Alan verisiyle ince ayar yaygın çözüm"],
    ["Uzman modeller ve yönlendirme", "RouterRetriever [7], DESIRE-ME [12], SB-MoE [13], BTM / BTX [5], [6]", "Biz uzmanı tam model olarak eğitiyoruz"],
  ], { x: L, y: 1.7, w: CW, colW: [3.0, 5.33, 3.8], rowH: Array(5).fill(0.56) }, 14);
  txt(s, "Katkılarımız", { x: L, y: 4.8, w: 6, h: 0.4, fontSize: 20, bold: true, color: C.accent1 });
  s.addText(bullets([
    "Aynı protokolle üç deney (D3, D2'den ayrık altı konuda üç tohumlu tekrar)",
    "Sonuçtan önce yazılmış kurallar; her deneyde bir kez açılan test; D3'te düzeltmeli hipotezler",
    "Uzman, genel ve eşit boyutlu kontrol modeli aynı havuzda",
    "Olumsuz sonucun açıkça raporlanması: uzmanlar genel modeli geçemedi",
  ], 16, 6), { x: L, y: 5.3, w: CW, h: 1.6, isTextBox: true, margin: 0, valign: "top" });
}

// =============================================================================
// 3  Deneyler
// =============================================================================
{
  const s = slide("ICERIK", "Giriş", "Üç deney, tek temel model",
    "Temel model ödev gereği sabit: ytu-ce-cosmos/modernbert-tr-embed. Deney 1 çevrilmiş MS MARCO verisi, Deney 2 doktorsitesi sağlık soru-cevapları, Deney 3 aynı kaynaktan ama tamamen farklı altı konuyla yapılan replikasyon. Her deneyde konu başına 500 test sorusu var.");
  s.addShape(SH.ROUNDED_RECTANGLE, { x: L, y: 1.75, w: CW, h: 0.75, fill: { color: C.accent1 }, line: { type: "none" }, rectRadius: 0.1, objectName: "Model şeridi" });
  txt(s, [
    { text: "Temel model  ", options: { bold: true } },
    { text: "ytu-ce-cosmos/modernbert-tr-embed", options: { italic: true } },
    { text: "  ·  tüm sistemler bu modelin ince ayarlı kopyaları", options: {} },
  ], { x: L + 0.3, y: 1.75, w: CW - 0.6, h: 0.75, valign: "middle", fontSize: 17, color: C.background1 });
  const cards = [
    ["Deney 1", "MS MARCO-TR", "Çevrilmiş web arama derlemi", d1.havuz.soru, ["3 konu (anahtar kelimeyle etiket)", "1 tohum", "Baseline zaten ≈ 0,92"]],
    ["Deney 2", "doktorsitesi", "Sağlık soru-cevapları", d2.havuz.soru, ["3 konu (doktor uzmanlığı)", "1 tohum", "Baseline ≈ 0,19"]],
    ["Deney 3", "doktorsitesi", "D2'den ayrık 6 yeni konu", d3.havuz.soru, ["6 konu, genel model 12.000 soru", "3 tohum (24 model)", "Baseline ≈ 0,17"]],
  ];
  cards.forEach(([h, src, sub, n, items], i) => {
    const x = L + i * 4.115;
    card(s, x, 2.8, 3.9, 3.95, h + " kartı");
    txt(s, h, { x: x + 0.3, y: 3.0, w: 3.3, h: 0.4, fontSize: 20, bold: true, color: C.accent1 });
    txt(s, src, { x: x + 0.3, y: 3.42, w: 3.3, h: 0.35, fontSize: 16, bold: true });
    txt(s, sub, { x: x + 0.3, y: 3.76, w: 3.3, h: 0.35, fontSize: 14, color: C.accent5 });
    txt(s, n.toLocaleString("tr-TR"), { x: x + 0.3, y: 4.2, w: 3.3, h: 0.8, fontSize: 44, bold: true, color: C.accent1, valign: "bottom" });
    txt(s, "test sorusu", { x: x + 0.3, y: 5.02, w: 3.3, h: 0.3, fontSize: 14, color: C.accent5 });
    s.addText(bullets(items, 14, 4), { x: x + 0.3, y: 5.45, w: 3.4, h: 1.2, isTextBox: true, margin: 0, valign: "top" });
  });
}

// =============================================================================
// 4  Hat
// =============================================================================
pres.addSection({ title: "Yöntem" });
{
  const s = slide("ICERIK", "Yöntem", "Her deneyde aynı hat, aynı kurallar",
    "Önce veri bölünür, sonra etiketlenir; böylece etiket kuralı testi etkileyemez. Kayıp ve öğrenme hızı doğrulama bölmesinde seçilir. Test bölmesi ayar için hiç kullanılmaz ve yalnızca bir kez, kurallar kilitlendikten sonra açılır.");
  const steps = [
    ["1", "Veri", "Soru–cevap kayıtları; konu etiketi hazır ya da anahtar kelimeyle"],
    ["2", "Bölme", "Önce böl, sonra etiketle; sızıntı kontrolleri 0"],
    ["3", "Eğitim", "Genel, uzman ve kontrol; kayıp ve öğrenme hızı val'de seçilir"],
    ["4", "Sistemler", "baseline, genel, uzman, kontrol ve üç ensemble"],
    ["5", "Test", "Tek seferlik; havuz + 10.000 çeldirici; eşli bootstrap"],
  ];
  steps.forEach(([n, t, d], i) => {
    const x = L + i * 2.46;
    card(s, x, 1.9, 2.28, 3.3, "Adım " + n);
    circleNum(s, x + 0.25, 2.15, 0.6, n, i === 4 ? C.accent3 : C.accent1, 18, "Adım numarası " + n);
    txt(s, t, { x: x + 0.25, y: 2.95, w: 1.85, h: 0.45, fontSize: 20, bold: true });
    txt(s, d, { x: x + 0.25, y: 3.5, w: 1.85, h: 1.6, fontSize: 16 });
  });
  s.addShape(SH.ROUNDED_RECTANGLE, { x: L, y: 5.55, w: CW, h: 1.0, fill: { color: C.accent1 }, line: { type: "none" }, rectRadius: 0.1, objectName: "Ön kayıt şeridi" });
  txt(s, "Kurallar ve hipotezler sonuçtan önce yapılandırma dosyasına yazılır; test ayar için kullanılmaz, yalnızca bir kez açılır.",
    { x: L + 0.35, y: 5.55, w: CW - 0.7, h: 1.0, valign: "middle", fontSize: 18, color: C.background1, bold: true });
}

// =============================================================================
// Veri hazırlığı ve deney kurgusu
// =============================================================================
{
  const s = slide("ICERIK", "Yöntem", "Veri nasıl hazırlandı?",
    "D1'de konu etiketi olmadığı için anahtar kelime kullandık; çeldiricisiz havuzda baseline yaklaşık 0,95 olduğundan 10.000 çeldirici ekledik, doğrulamada yine 0,937 çıktı. D2 ve D3'te konu etiketi doktor uzmanlığından hazır geliyor. Bölme birimi aynı cevap grubu olduğu için bir pasaj tek bölmeye düşüyor.");
  const cards = [
    ["Deney 1", "MS MARCO-TR [17], [18]", ["Konu etiketi yok; 3 konu anahtar kelimeyle (teknoloji, yemek, coğrafya)", "Önce %70/10/20 bölme, sonra etiket", "Telefon soruları ve çoklu eşleşmeler dışlandı", "Yinelenen kalıplar en fazla %15"]],
    ["Deney 2", "doktorsitesi [19]", ["187.632 ham kayıt → 105.998 temiz", "Kısa soru/cevap, iletişim bilgisi, tekrarlar atıldı", "Kadın-doğum, beyin-sinir, ruh sağlığı", "Aynı cevap tek bölmede; sızıntı 0"]],
    ["Deney 3", "doktorsitesi, D2'den ayrık", ["D2'nin 4 konu ailesi çıkarıldı: 69.861 kayıt", "En az 3.500 temiz kaydı olan 6 konu", "Konu listesi bölmeden önce yazıldı", "Dahiliye ve çocuk sağlığında sınırlar bulanık"]],
  ];
  cards.forEach(([h, src, items], i) => {
    const x = L + i * 4.115;
    card(s, x, 1.75, 3.9, 5.0, h + " veri kartı");
    txt(s, h, { x: x + 0.3, y: 1.98, w: 3.3, h: 0.4, fontSize: 20, bold: true, color: C.accent1 });
    txt(s, src, { x: x + 0.3, y: 2.42, w: 3.3, h: 0.35, fontSize: 15, bold: true });
    s.addText(bullets(items, 16, 14), { x: x + 0.3, y: 3.0, w: 3.35, h: 3.6, isTextBox: true, margin: 0, valign: "top" });
  });
}
{
  const s = slide("ICERIK", "Yöntem", "Deney kurgusu sayılarla",
    "Konu başına sayılar soru sayısıdır. Havuz, test pasajlarını ve 10.000 çeldiriciyi içerir. Genel model tüm konuların verisiyle eğitildiği için uzmandan 3 ya da 6 kat veri görür.");
  table(s, [
    ["", "D1", "D2", "D3"],
    ["Kaynak", "MS MARCO-TR", "doktorsitesi", "doktorsitesi"],
    ["Konu sayısı", "3", "3", "6"],
    ["Konu etiketi", "anahtar kelime", "doktor uzmanlığı", "doktor uzmanlığı"],
    ["Eğitim sorusu / konu", "2.500", "2.000", "2.000"],
    ["Doğrulama / test (konu başına)", "300 / 500", "300 / 500", "300 / 500"],
    ["Genel model eğitimi", "7.500", "6.000", "12.000"],
    ["Test sorusu", "1.500", "1.500", "3.000"],
    ["Test havuzu (pasaj)", "12.951", "11.475", "12.990"],
    ["Tohum", "1", "1", "3"],
    ["Kayıp, öğrenme hızı", "Contrastive, 1e-6", "MNRL, 2e-5", "MNRL, 2e-5"],
  ], { x: L, y: 1.7, w: CW, colW: [3.9, 2.743, 2.743, 2.744], rowH: Array(11).fill(0.45) });
}

// =============================================================================
// 5  Sistemler
// =============================================================================
{
  const s = slide("ICERIK", "Yöntem", "Karşılaştırılan sistemler",
    "Kontrol modeli önemli: uzmanla aynı boyutta ama konuları karışık veriyle eğitiliyor. Böylece uzmanlığın etkisini veri miktarı etkisinden kısmen ayırabiliyoruz. Oracle, konuyu bildiğimizi varsayan üst sınır. Yönlendirici eğitimsiz: konu başına ortalama gömme ile en yakın merkezi seçiyor.");
  const sys = [
    ["baseline", "Eğitimsiz model; kıyas noktası.", "9AA2A8"],
    ["genel", "Tüm konuların verisiyle eğitilmiş tek model.", "1F5F73"],
    ["uzman", "Yalnızca kendi konusunun verisiyle eğitilmiş, konu başına bir model.", "6E9FB2"],
    ["kontrol", "Uzmanla aynı boyutta, konuları karışık veriyle eğitilmiş model.", "C9CDD1"],
    ["uzman (oracle)", "Her soru kendi konusunun uzmanına gider; üst sınır.", "6E9FB2"],
    ["ens. (ortalama)", "Uzmanların skorlarının ortalaması.", "A9C6D2"],
    ["ens. (yönlendirmeli)", "Yönlendirici soruyu tek bir uzmana gönderir.", "4F8296"],
    ["yönl. + genel (D3)", "Yönlendirmeli uzman ile genel modelin eşit ağırlıklı ortalaması.", "B5472F"],
  ];
  sys.forEach(([t, d, col], i) => {
    const x = L + (i % 4) * 3.07;
    const y = 1.8 + Math.floor(i / 4) * 2.45;
    card(s, x, y, 2.9, 2.28, t + " kartı");
    s.addShape(SH.OVAL, { x: x + 0.25, y: y + 0.25, w: 0.3, h: 0.3, fill: { color: col }, line: { type: "none" }, objectName: "Renk işareti" });
    txt(s, t, { x: x + 0.7, y: y + 0.2, w: 2.05, h: 0.4, fontSize: 17, bold: true, valign: "middle" });
    txt(s, d, { x: x + 0.25, y: y + 0.85, w: 2.45, h: 1.3, fontSize: 16 });
  });
}

// =============================================================================
// Eğitim ayarları ve yönlendirici
// =============================================================================
{
  const s = slide("ICERIK", "Yöntem", "Eğitim ayarları ve yönlendirici",
    "Ayarlar doğrulama bölmesindeki tanı turuyla seçildi; önceden yazılan kural baseline'a göre en az +0,01 istiyordu. D1'de hiçbir aday geçmediği için en az zarar veren ayar kullanıldı. D3'te negatifler en zor karıştırıcılar değil, pozitiften en az 0,05 düşük skorlu en yakın pasajlar. Yönlendirici eğitilmiyor ve doğrulama ile test sorularını hiç görmüyor. Sorgu tarafında sabit bir talimat öneki kullanılıyor.");
  table(s, [
    ["Ayar", "D2 ve D3", "D1"],
    ["Kayıp fonksiyonu", "MNRL [8]", "ContrastiveLoss"],
    ["Öğrenme hızı", "2e-5", "1e-6"],
    ["Epoch", "3", "3"],
    ["Batch / ölçek", "32 / 20", "—"],
    ["Negatifler", "zor negatif (yalnız eğitim verisinden)", "zor negatif"],
    ["Checkpoint", "en iyi doğrulama nDCG@10", "en iyi doğrulama nDCG@10"],
  ], { x: L, y: 1.75, w: 7.7, colW: [1.9, 3.5, 2.3], rowH: Array(7).fill(0.55) }, 14);
  txt(s, "D2'de negatiflerin %81'i yedek yöntemle (başka konudan rastgele pasaj) seçildi. D3'te pozitiften en az 0,05 düşük skorlu en yakın pasaj (sıra medyanı 2.151).",
    { x: L, y: 5.85, w: 7.7, h: 0.9, fontSize: 14, color: C.accent5 });
  card(s, 8.6, 1.75, 4.13, 5.0, "Yönlendirici kartı");
  txt(s, "Yönlendirici", { x: 8.9, y: 1.95, w: 3.5, h: 0.4, fontSize: 20, bold: true, color: C.accent3 });
  txt(s, "Eğitim gerektirmez: her konunun eğitim sorularının ortalama gömmesi (merkez) alınır; soru en yakın merkezin uzmanına gider.",
    { x: 8.9, y: 2.45, w: 3.55, h: 1.5, fontSize: 15 });
  [["D1", "0,967"], ["D2", "0,941"], ["D3", "0,746"]].forEach(([k, v], i) => {
    const y = 4.2 + i * 0.7;
    txt(s, k + " test doğruluğu", { x: 8.9, y, w: 2.2, h: 0.55, fontSize: 15, valign: "middle", color: C.accent5 });
    txt(s, v, { x: 11.1, y, w: 1.35, h: 0.55, fontSize: 26, bold: true, color: C.accent1, align: "right", valign: "middle" });
  });
}

// =============================================================================
// 6  Ölçüm
// =============================================================================
{
  const s = slide("ICERIK", "Yöntem", "Ölçüm: doğru pasaj ilk 10'da mı ve ne kadar üstte?",
    "Her soru için havuzdaki bütün pasajlar modele göre sıralanır. Sorunun tek doğru pasajı, veri setinde eşleştirilmiş cevabıdır. Örnekte doğru pasaj 2. sırada: Recall 1, MRR 0,50, nDCG 0,63. Ana ölçütümüz nDCG@10. Farkları eşli bootstrap ile %95 aralıkla değerlendiriyoruz; aralık sıfırı içeriyorsa 'fark kanıtlanamadı' diyoruz, 'fark yok' demiyoruz.");
  txt(s, "Örnek: soru için havuz sıralaması", { x: L, y: 1.75, w: 5.4, h: 0.35, fontSize: 15, bold: true, color: C.accent5 });
  const rows = [["1", "başka bir pasaj", false], ["2", "doğru pasaj", true], ["3", "başka bir pasaj", false], ["4", "başka bir pasaj", false], ["…", "10. sıraya kadar bakılır", false]];
  rows.forEach(([n, t, hit], i) => {
    const y = 2.2 + i * 0.7;
    s.addShape(SH.ROUNDED_RECTANGLE, { x: L, y, w: 5.4, h: 0.58, fill: { color: hit ? C.accent3 : C.background2 }, line: { type: "none" }, rectRadius: 0.08, objectName: "Sıra " + n });
    txt(s, n, { x: L + 0.2, y, w: 0.5, h: 0.58, valign: "middle", fontSize: 17, bold: true, color: hit ? C.background1 : C.accent5 });
    txt(s, t, { x: L + 0.8, y, w: 4.4, h: 0.58, valign: "middle", fontSize: 16, bold: hit, color: hit ? C.background1 : C.text1 });
  });
  const ms = [
    ["Recall@10", "doğru pasaj ilk 10'da mı?", "1"],
    ["MRR@10", "1 / sıra", "0,50"],
    ["nDCG@10  (ana ölçüt)", "1 / log₂(sıra + 1)", "0,63"],
  ];
  ms.forEach(([a, b, v], i) => {
    const y = 1.75 + i * 1.28;
    card(s, 6.6, y, 6.13, 1.14, a + " kartı");
    txt(s, a, { x: 6.9, y: y + 0.17, w: 4.0, h: 0.4, fontSize: 18, bold: true });
    txt(s, b, { x: 6.9, y: y + 0.6, w: 4.0, h: 0.35, fontSize: 14, color: C.accent5 });
    txt(s, v, { x: 11.0, y, w: 1.45, h: 1.14, fontSize: 32, bold: true, color: C.accent1, align: "right", valign: "middle" });
  });
  const chips = ["Havuz: test pasajları + 10.000 çeldirici", "Fark: eşli bootstrap, %95 aralık", "Test: yalnızca bir kez açılır"];
  chips.forEach((t, i) => {
    const x = L + i * 4.115;
    s.addShape(SH.ROUNDED_RECTANGLE, { x, y: 5.95, w: 3.9, h: 0.8, fill: { color: C.accent1 }, line: { type: "none" }, rectRadius: 0.1, objectName: "Not " + (i + 1) });
    txt(s, t, { x: x + 0.2, y: 5.95, w: 3.5, h: 0.8, valign: "middle", fontSize: 15, bold: true, color: C.background1 });
  });
}

// =============================================================================
// 7  D1
// =============================================================================
pres.addSection({ title: "Bulgular" });
{
  const b1 = nd(d1, "baseline");
  const g = d1.karsilastirma.T1.genel;
  const s = slide("ICERIK", "Bulgular", "Deney 1: baseline zaten 0,92; eğitim fark yaratmadı",
    "Baseline çeldiricili havuzda bile 0,92 çıktı, yani iyileşecek yer çok az. Önceden kayıtlı karşılaştırmaların hiçbirinde eğitilen sistem baseline'dan ayrışmadı; genel eksi baseline +0,0019 ve aralığı sıfırı içeriyor. Dört tur denemede (kayıp, öğrenme hızı, zor negatif, zor örnek) doğrulamada hiçbir aday +0,01 eşiğini geçmedi. Model zorunlu olduğu için veriyi değiştirdik. Olası neden: baz modelin eğitim verisinde MS MARCO-TR var; bu model kartında belirtiliyor; D1 sonucunun nedeni olduğu ise doğrulanmadı.");
  barChart(s, d1, "sistemler", L, 1.7, 7.5, 5.1, 1.1);
  stat(s, 8.6, 1.8, 4.1, f(b1), "baseline nDCG@10 (test, 1.500 soru)");
  stat(s, 8.6, 3.55, 4.1, sg(g.fark), `genel − baseline; aralık [${sg(g.ci_alt)}; ${sg(g.ci_ust)}] sıfırı içeriyor`, C.accent3);
  txt(s, "Önceden kayıtlı baseline karşılaştırmalarının hiçbiri ayrışmadı. Tavan etkisi olası bir neden (hipotez); veri değiştirildi.",
    { x: 8.6, y: 5.55, w: 4.1, h: 1.2, fontSize: 15, color: C.text1 });
}

// =============================================================================
// D2 tanı turu
// =============================================================================
{
  const s = slide("ICERIK", "Bulgular", "Deney 2 tanı turu: MNRL ve 2e-5 seçildi",
    "Tanı turu yalnızca beyin-sinir uzmanında ve yalnızca doğrulama bölmesinde yapıldı. Doğrulama baseline'ı 0,2225; kural 0,85'in altındaysa devam diyordu, yani iyileşme payı vardı. Seçilen ayar sonra ruh sağlığı uzmanında doğrulandı.");
  table(s, [
    ["Aday (kayıp, öğrenme hızı)", "Δ nDCG@10 (doğrulama)"],
    ["Contrastive, 1e-6", "+0,0039"],
    ["Contrastive, 5e-6", "0,0000"],
    ["Contrastive, 2e-5", "0,0000"],
    ["MNRL, 5e-6", "+0,0694"],
    ["MNRL, 2e-5 (seçilen)", "+0,1012"],
  ], { x: L, y: 1.8, w: 7.5, colW: [4.5, 3.0], rowH: Array(6).fill(0.6) }, 16);
  stat(s, 8.6, 1.8, 4.1, "+0,1686", "ruh sağlığı uzmanında doğrulama: 0,3469 → 0,5155", C.accent3);
  stat(s, 8.6, 3.55, 4.1, "0,2225", "doğrulama baseline'ı (D1'de 0,937 idi)", C.accent1);
  txt(s, "Kural sonuçtan önce yazıldı: aday, baseline'ı en az +0,01 geçmeli.", { x: L, y: 5.85, w: CW, h: 0.6, fontSize: 16, color: C.accent5 });
}

// =============================================================================
// 8  D2 kazanç
// =============================================================================
{
  const b = nd(d2, "baseline");
  const gains = ["control", "general", "expert_oracle", "ensemble_mean", "ensemble_routed"].map((k) => nd(d2, k) - b);
  const lo = Math.min(...gains), hi = Math.max(...gains);
  const s = slide("ICERIK", "Bulgular", "Deney 2: ince ayar baseline'ı 0,09–0,12 puan artırdı",
    "Veriyi doktorsitesi olarak değiştirince baseline 0,19'a düştü ve iyileşme payı oluştu. Tanı turunda beş aday ayar denendi, MNRL ve 2e-5 öğrenme hızı doğrulamada +0,101 ile kazandı. Testte eğitilen her sistem baseline'ı geçti ve üç konunun hepsinde aralıklar sıfırın üstünde.");
  barChart(s, d2, "sistemler", L, 1.7, 7.5, 5.1, 0.37);
  stat(s, 8.6, 1.8, 4.1, `${sg(lo, 3)} … ${sg(hi, 3)}`, "baseline'a göre kazanç; üç konunun hepsinde aralıklar 0'ın üstünde", C.accent1, 34);
  stat(s, 8.6, 3.55, 4.1, f(b, 3) + " → " + f(nd(d2, "general"), 3), "baseline → genel model (nDCG@10)", C.accent1, 34);
  txt(s, "Tanı turunda kazanan: MNRL, öğrenme hızı 2e-5 (doğrulamada +0,101).",
    { x: 8.6, y: 5.55, w: 4.1, h: 1.0, fontSize: 15 });
}

// =============================================================================
// 9  D2 uzman vs genel
// =============================================================================
{
  const k = d2.karsilastirma;
  const s = slide("ICERIK", "Bulgular", "Deney 2: uzman ile genel arasındaki fark kanıtlanamadı",
    "Matriste her uzman kendi konusunda en iyi, ama konu dışında da baseline'ı geçiyor; yani kazancın bir kısmı konuya özel değil, alana genel uyumdan gelmiş olabilir. Oracle uzman genelden +0,006 iyi ama aralık sıfırı içeriyor. Skor ortalaması ise genelden anlamlı biçimde kötü. D2 tek tohumluydu; bu belirsizlik D3'ün gerekçesi oldu.");
  s.addImage({ path: path.join(IMG, "d2_matris.png"), x: L, y: 1.75, w: 6.9, h: 6.9 * 3.9 / 6.4,
    altText: "Isı haritası: her uzmanın her konudaki test nDCG@10 değeri; köşegen kendi konusu" });
  txt(s, "Her uzman kendi konusunda en iyi; konu dışında da baseline'ı geçiyor.", { x: L, y: 6.1, w: 6.9, h: 0.6, fontSize: 14, color: C.accent5 });
  const facts = [
    [sg(k.K1.genel.fark), `uzman (oracle) − genel; aralık [${sg(k.K1.genel.ci_alt, 3)}; ${sg(k.K1.genel.ci_ust, 3)}]: fark kanıtlanamadı`, C.accent1],
    [sg(k.K3.genel.fark), "ens. (ortalama) − genel: genelden anlamlı biçimde kötü", C.accent3],
    [f(d2.yonlendirici.dogruluk, 3), "yönlendirici doğruluğu", C.accent1],
  ];
  facts.forEach(([big, label, col], i) => {
    const y = 1.75 + i * 1.65;
    card(s, 7.9, y, 4.83, 1.5, "Bulgu " + (i + 1));
    txt(s, big, { x: 8.2, y: y + 0.12, w: 2.0, h: 1.25, fontSize: 30, bold: true, color: col, valign: "middle" });
    txt(s, label, { x: 10.15, y: y + 0.12, w: 2.4, h: 1.25, fontSize: 14, valign: "middle" });
  });
}

// =============================================================================
// 10  D3 gerekçe
// =============================================================================
{
  const s = slide("ICERIK", "Bulgular", "Deney 3: D2'nin üç zayıflığını gidermek için replikasyon",
    "D2'nin sonucu üç nedenle zayıftı: tek tohum, düzeltmesiz çoklu karşılaştırma ve tek birleştirme seçeneği. D3'te yeni altı konu, üç tohum ve önceden kaydedilmiş üç hipotez kullandık. Eğitim sırasında tohumun örnekleme sırasına iletilmediği bir kütüphane sorunu bulduk ve düzelttik.");
  const rows = [
    ["Tek tohum", "3 tohum (42, 43, 44)", "(6 uzman + genel + kontrol) × 3 tohum = 24 model"],
    ["Düzeltmesiz karşılaştırma", "3 hipotez, Holm düzeltmesi", "H1–H3 ve 0,01'lik pratik marj sonuçtan önce kayıtlı"],
    ["Tek konu kümesi", "6 yeni, ayrık konu", "dahiliye, çocuk sağlığı, ortopedi, üroloji, genel cerrahi, fiziksel tıp"],
  ];
  rows.forEach(([a, b, c], i) => {
    const x = L + i * 4.115;
    card(s, x, 1.85, 3.9, 4.6, "Kart " + (i + 1));
    s.addShape(SH.ROUNDED_RECTANGLE, { x: x + 0.3, y: 2.15, w: 1.15, h: 0.36, fill: { color: C.accent4 }, line: { type: "none" }, rectRadius: 0.06, objectName: "Etiket D2" });
    txt(s, "D2'de", { x: x + 0.3, y: 2.15, w: 1.15, h: 0.36, align: "center", valign: "middle", fontSize: 13, bold: true });
    txt(s, a, { x: x + 0.3, y: 2.7, w: 3.3, h: 0.8, fontSize: 20, color: C.accent5 });
    s.addShape(SH.ROUNDED_RECTANGLE, { x: x + 0.3, y: 3.65, w: 1.15, h: 0.36, fill: { color: C.accent1 }, line: { type: "none" }, rectRadius: 0.06, objectName: "Etiket D3" });
    txt(s, "D3'te", { x: x + 0.3, y: 3.65, w: 1.15, h: 0.36, align: "center", valign: "middle", fontSize: 13, bold: true, color: C.background1 });
    txt(s, b, { x: x + 0.3, y: 4.2, w: 3.3, h: 0.8, fontSize: 20, bold: true, color: C.accent1 });
    txt(s, c, { x: x + 0.3, y: 5.05, w: 3.3, h: 1.3, fontSize: 16 });
  });
}

// =============================================================================
// 11  D3 sonuç
// =============================================================================
{
  const s = slide("ICERIK", "Bulgular", "Deney 3: genel model uzmanlardan daha iyi çıktı",
    "Altı yeni konuda ve üç tohumda eğitilen her sistem baseline'ı geçti; ödev şartı sağlandı. Ama genel model, konuyu bilen oracle uzmandan bile iyi. Yönlendirmeli uzman ile genel modelin ortalaması en yüksek değeri verdi, bunun anlamlılığı bir sonraki slaytta.");
  barChart(s, d3, K3, L, 1.7, 7.5, 5.1, 0.37);
  stat(s, 8.6, 1.8, 4.1, f(nd(d3, "general", K3), 3), "genel model", C.accent1);
  stat(s, 8.6, 3.55, 4.1, f(nd(d3, "expert_oracle", K3), 3), "uzman (oracle): konuyu bilsek bile genelin altında", C.accent1);
  stat(s, 8.6, 5.3, 4.1, f(nd(d3, "routed_plus_general", K3), 3), "yönlendirmeli uzman + genel: en yüksek", C.accent3);
}

// =============================================================================
// 11b  D3 konu bazında
// =============================================================================
{
  const s = slide("ICERIK", "Bulgular", "Hiçbir konuda uzman genel modeli geçemedi",
    "Ortalama bir konuyu gizliyor olabilir mi diye altı konuya ayrı ayrı baktık. Eğitim her konuda baseline'ın üstüne çıkardı. Kendi uzmanı dahiliye ve çocuk sağlığında genelle neredeyse eşit, diğer dört konuda 0,008 ile 0,020 geride. Konu bazındaki aralıklar düzeltmesiz: yalnız ürolojide aralık sıfırın altında, −0,020 [−0,036; −0,005].");
  const topics = [["dahiliye", "Dahiliye"], ["cocuk_sagligi", "Çocuk sağlığı"], ["ortopedi", "Ortopedi"],
    ["uroloji", "Üroloji"], ["genel_cerrahi", "Genel cerrahi"], ["fiziksel_tip", "Fiziksel tıp"]];
  const series = [["baseline", "baseline"], ["control", "kontrol"], ["expert_oracle", "kendi uzmanı"], ["general", "genel"]]
    .map(([k, name]) => ({ name, labels: topics.map((t) => t[1]), values: topics.map(([t]) => d3[K3][k].konu[t].ndcg.mean) }));
  s.addChart(pres.charts.BAR, series, {
    x: L, y: 1.6, w: CW, h: 4.25, barDir: "col", barGrouping: "clustered", chartColors: ["9AA2A8", "C9CDD1", "6E9FB2", "1F5F73"],
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 0.39, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showValue: true, dataLabelFormatCode: "0.000", dataLabelPosition: "outEnd", dataLabelFontSize: 10,
    dataLabelColor: "1B2B34", dataLabelFontFace: "+mn-lt", catAxisLabelFontSize: 14, catAxisLabelColor: "1B2B34",
    catAxisLabelFontFace: "+mn-lt", barGapWidthPct: 40, showLegend: true, legendPos: "t", legendFontSize: 14,
    legendColor: "1B2B34", legendFontFace: "+mn-lt", showTitle: false, objectName: "Konu bazında nDCG@10 grafiği",
  });
  card(s, L, 6.0, CW, 0.8, "Konu bazında sonuç şeridi", C.accent1);
  txt(s, "Eğitim her konuda kazandırdı; uzman − genel farkı 0,001 ile 0,020 arasında genelin lehine (betimsel).",
    { x: L + 0.35, y: 6.0, w: CW - 0.7, h: 0.8, valign: "middle", fontSize: 18, bold: true, color: C.background1 });
}

// =============================================================================
// 12  D3 hipotezler
// =============================================================================
{
  const h = d3.birincil;
  const s = slide("ICERIK", "Bulgular", "Üç hipotez: genel üstün, karışım küçük bir kazanç",
    "H1 ve H2'de genel model anlamlı biçimde üstün; üç tohumun üçünde de yön aynı. H3'te karışım genelden +0,0095 iyi ve Holm düzeltmesinden sonra anlamlı, ama önceden belirlediğimiz 0,01'lik pratik marjın altında. Yani gerçek ama küçük bir kazanç; tek başına bir genel modeli bırakıp karışıma geçmek için yeterli bir gerekçe değil. Karışımın kazancının uzmanlıktan mı yoksa herhangi iki modeli ortalamaktan mı geldiğini ayırmadık.");
  s.addImage({ path: path.join(IMG, "d3_hipotez.png"), x: L, y: 1.75, w: 7.9, h: 7.9 * 3.3 / 7.4,
    altText: "Orman grafiği: H1, H2 ve H3 için nDCG@10 farkı ve %95 aralık" });
  [["H1", h.H1], ["H2", h.H2], ["H3", h.H3]].forEach(([k, x], i) => {
    const y = 1.75 + i * 1.2;
    card(s, 8.85, y, 3.88, 1.08, k + " kartı");
    txt(s, k, { x: 9.1, y, w: 0.6, h: 1.08, fontSize: 20, bold: true, color: C.accent1, valign: "middle" });
    txt(s, sg(x.fark), { x: 9.7, y: y + 0.12, w: 1.6, h: 0.5, fontSize: 22, bold: true, valign: "middle", color: x.fark > 0 ? C.accent3 : C.accent1 });
    txt(s, "Holm p = " + f(x.p_holm), { x: 9.7, y: y + 0.62, w: 2.9, h: 0.35, fontSize: 13, color: C.accent5 });
  });
  card(s, L, 5.65, CW, 1.1, "Yorum şeridi", C.accent1);
  txt(s, "H3 istatistiksel olarak ayrışıyor, ancak fark 0,01'lik pratik marjın altında. Nedenleri bu çalışmada ayrıştırılmadı.",
    { x: L + 0.35, y: 5.65, w: CW - 0.7, h: 1.1, valign: "middle", fontSize: 18, bold: true, color: C.background1 });
}

// =============================================================================
// D3 tohum kararlılığı ve ek karşılaştırmalar
// =============================================================================
{
  const s = slide("ICERIK", "Bulgular", "Deney 3 sonuçları tohumdan tohuma değişmiyor",
    "Her nokta bir tohum. Genel modelin tohumlar arası yayılımı 0,006; uzman-genel farkı 0,010 ve üç tohumda da işareti aynı. Konu bazındaki aralıklar düzeltmesizdir. H3 doğrulama bölmesinde ayrışmamıştı. Eğitim sırasında iki tohumun aynı çıktıyı vermesine yol açan kütüphane sorunu düzeltilip s43 ve s44 yeniden eğitildi.");
  figure(s, "fig5_tohum.png", L, 1.7, 5.1, "Her sistemin üç tohumdaki D3 test nDCG@10 değerleri");
  const facts = [
    ["0,006 < 0,010", "genel modelin tohum yayılımı, uzman − genel farkından küçük"],
    ["üroloji", "H1'de konu bazında aralığı 0'ın altında olan tek konu: −0,020 [−0,036; −0,005]"],
    ["2 konu", "H3'te aralığı 0'ın üstünde: dahiliye +0,014, çocuk sağlığı +0,018"],
  ];
  facts.forEach(([big, label], i) => {
    const y = 1.75 + i * 1.65;
    card(s, 8.6, y, 4.13, 1.5, "Kararlılık " + (i + 1));
    txt(s, big, { x: 8.85, y: y + 0.14, w: 3.7, h: 0.45, fontSize: 24, bold: true, color: C.accent1 });
    txt(s, label, { x: 8.85, y: y + 0.68, w: 3.7, h: 0.72, fontSize: 14 });
  });
}
{
  const s = slide("ICERIK", "Bulgular", "Kontrol ve birleştirme yöntemleri: diğer farklar",
    "Kontrol modeli uzmanla aynı boyutta ama karışık veriyle eğitildi; oracle uzmanın ondan iyi olması, aynı veri miktarında konuya odaklanmanın fayda sağladığını gösteriyor. Kontrol ve ortalama satırları düzeltmesiz ve betimseldir. Skor ortalamasının zayıflığı için olası açıklama konu dışı uzmanların gürültü katması; sınanmadı. H3'ün göreli kazancı yaklaşık yüzde üç ve karışım yedi ayrı gömme indeksi gerektiriyor; gecikme ve bellek ölçülmedi.");
  table(s, [
    ["Karşılaştırma (nDCG@10 farkı)", "D2 [%95 aralık]", "D3 [%95 aralık]"],
    ["uzman (oracle) − kontrol", "+0,0299 [+0,0203; +0,0394]", "+0,0255 [+0,0194; +0,0316]"],
    ["genel − kontrol", "+0,0237", "+0,0353"],
    ["ens. (ortalama) − genel", "−0,0235 [−0,034; −0,013]", "−0,0266 [−0,0337; −0,0195]"],
    ["ens. (yönlendirmeli) − genel", "−0,0008 [−0,0100; +0,0086]", "−0,0160 [−0,0232; −0,0092]"],
    ["yönlendirmenin bedeli (oracle'a göre)", "−0,0069 [−0,0107; −0,0036]", "−0,0062 [−0,0098; −0,0028]"],
  ], { x: L, y: 1.75, w: CW, colW: [4.33, 3.9, 3.9], rowH: Array(6).fill(0.56) });
  s.addText(bullets([
    "Aynı veri miktarında konuya odaklanmak fayda sağladı (oracle > kontrol)",
    "Skor ortalaması iki deneyde de genel modelden kötü",
    "H3 karışımı yedi gömme indeksi ister; maliyet ölçülmedi, göreli kazanç yaklaşık %3",
  ], 17, 8), { x: L, y: 5.4, w: CW, h: 1.4, isTextBox: true, margin: 0, valign: "top" });
}

// =============================================================================
// Ağırlıklı birleştirme (keşifsel; D3 testi ikinci kez açıldı)
// =============================================================================
{
  const bd = ag.betimsel;
  const rg = (k) => `${sg(bd[k].fark)} [${sg(bd[k].ci_alt)}; ${sg(bd[k].ci_ust)}]`;
  const fx = (x) => `${sg(x.fark)} [${sg(x.ci_alt)}; ${sg(x.ci_ust)}]`;
  const s = slide("ICERIK", "Bulgular", "Ağırlıklı birleştirme ortalamayı düzeltti, genele yetmedi (keşifsel)",
    "Ağırlıklı birleştirmede her uzmanın skoru, sorunun o konuya benzerliğinin softmax'ı (T = 0,02) ile ağırlıklandırıldı. T değeri D2 doğrulamasından geldi, D3 testine bakılarak seçilmedi ve başka değer denenmedi. Sonuç: eşit ağırlıklı ortalamadan +0,0138 iyi, yönlendirmeliden farkı küçük ve aralık 0'ı içeriyor, genelin ise 0,0128 altında; üç farkın işareti üç tohumda da aynı. Bu ölçüm keşifsel: D3 testi H1-H3 için bir kez açılmıştı, bu ikinci açılış; Holm ailesine eklenmedi; yani aralıklar tek başına kanıt değil, tamamlayıcı bir gözlem. D2 doğrulamasında ağırlıklı topluluk genele yakındı (0,3471 ve 0,3460), D3'te görülmedi; olası neden konuların birbirine yakın olması ve ağırlıkların daha yumuşak çıkması (ortalama en büyük ağırlık D2'de 0,90, D3'te 0,61); bu sınanmadı.");
  const rows = [
    ["Sistem", "nDCG@10", "Genelden fark [%95 aralık]", "Tür"],
    ["yönl. + genel", f(nd(d3, "routed_plus_general", K3)), fx(d3.birincil.H3), "Kayıtlı (H3)"],
    ["genel", f(nd(d3, "general", K3)), "—", "Referans"],
    ["uzman (oracle)", f(nd(d3, "expert_oracle", K3)), fx(d3.birincil.H1), "Kayıtlı (H1)"],
    ["ens. (ağırlıklı)", f(nd(ag, "soft_raw", K3)), rg("soft_raw-general"), "Keşifsel"],
    ["ens. (yönlendirmeli)", f(nd(d3, "ensemble_routed", K3)), fx(d3.birincil.H2), "Kayıtlı (H2)"],
    ["ens. (ortalama)", f(nd(d3, "ensemble_mean", K3)), fx(d3.betimsel.K3), "Betimsel"],
  ];
  const data = rows.map((r, i) => r.map((t) => ({ text: t, options: i === 0
    ? { bold: true, color: C.background1, fill: { color: C.accent1 }, fontSize: 14, valign: "middle", align: "left" }
    : { color: C.text1, fontSize: 14, valign: "middle", bold: i === 4, fill: { color: i === 4 ? "F3DDD6" : "FFFFFF" } } })));
  s.addTable(data, { x: L, y: 1.75, w: 7.9, colW: [2.2, 1.1, 3.05, 1.55], rowH: Array(7).fill(0.55),
    border: { type: "solid", pt: 0.75, color: "C9CDD1" }, margin: [0.04, 0.1, 0.04, 0.1] });
  txt(s, "Fark = sistem − genel (üç tohum ortalaması, 3.000 soru). Kayıtlı: testten önce kaydedilen H1–H3 (Holm). Betimsel: düzeltmesiz.",
    { x: L, y: 5.7, w: 7.9, h: 0.45, fontSize: 11, color: C.accent5 });
  card(s, 8.8, 1.75, 3.93, 4.4, "Neden keşifsel kartı");
  txt(s, "Neden keşifsel?", { x: 9.05, y: 1.88, w: 3.5, h: 0.4, fontSize: 18, bold: true, color: C.accent1 });
  [["Test ikinci kez açıldı", "D3 testi H1–H3 için bir kez kullanılmıştı; tesadüfen iyi görünen sonuç ihtimali artar."],
   ["Düzeltme yok", "Bu karşılaştırma Holm ailesine eklenmedi; aralıklar tek başına kanıt sayılmaz."],
   ["Ayar önceden yazıldı", "Yöntem ve T ölçümden önce kaydedildi; seçim riski azalır, ortadan kalkmaz."]].forEach(([h1_, b_], i) => {
    const y = 2.4 + i * 1.22;
    circleNum(s, 9.05, y + 0.02, 0.38, String(i + 1), C.accent1, 14, "Neden " + (i + 1));
    txt(s, h1_, { x: 9.55, y, w: 3.0, h: 0.3, fontSize: 14, bold: true });
    txt(s, b_, { x: 9.55, y: y + 0.32, w: 3.0, h: 0.85, fontSize: 12 });
  });
  card(s, L, 6.25, CW, 0.62, "Yorum şeridi", C.accent1);
  txt(s, `Ağırlık ortalamayı düzeltti (${rg("soft_raw-ensemble_mean")}) ama genelin altında kaldı; tamamlayıcı gözlem, kanıt değil.`,
    { x: L + 0.3, y: 6.25, w: CW - 0.6, h: 0.62, valign: "middle", fontSize: 16, bold: true, color: C.background1 });
}

// =============================================================================
// 12b  Ek tarama: epoch ve öğrenme hızı (yalnız doğrulama)
// =============================================================================
{
  const sw = J("results_d3/epoch_lr_d3.json");
  const a = sw.asama1;
  const d = sw.asama2["D_ep3_lr4e-5"];
  const refSeed = sw.referans["42"];
  const s = slide("ICERIK", "Bulgular", "Ek tarama: yüksek öğrenme hızı kazandırdı, fazla epoch değil",
    "Testler bittikten sonra yalnızca D3'ün genel modeli için, yalnızca doğrulama verisinde bir tarama yaptık. Kural önceden yazıldı: referansı en az 0,005 geçen aday iki tohumla daha denenecek. Sadece 4e-5 öğrenme hızı geçti. Adayı doğrulama skoruna bakarak seçtiğimiz için bu değer iyimser olabilir; bir sonraki slaytta yeni bir testte sınıyoruz.");
  const hd = { bold: true, color: C.background1, fill: { color: C.accent1 }, fontSize: 15, valign: "middle", align: "left" };
  const cell = (t, o = {}) => ({ text: t, options: Object.assign({ fontSize: 15, valign: "middle", color: C.text1 }, o) });
  const row = (name, ep, lr, val, diff, o = {}) => [cell(name, o), cell(ep, o), cell(lr, o), cell(val, o), cell(diff, o)];
  const rows = [
    ["Ayar", "Epoch", "Öğrenme hızı", "nDCG@10", "Fark"].map((t) => ({ text: t, options: hd })),
    row("Referans", "3", "2e-5", f(refSeed), "\u2014"),
  ];
  Object.keys(a).sort().forEach((k) => {
    const c = a[k];
    const best = k.startsWith("D_");
    rows.push(row(k[0], String(c.epoch), c.lr.toExponential(0), f(c.en_iyi), sg(c.kazanc),
      best ? { bold: true, color: C.accent3 } : {}));
  });
  s.addTable(rows, { x: L, y: 1.8, w: 7.5, colW: [1.7, 1.0, 1.9, 1.5, 1.4], rowH: Array(7).fill(0.52),
    border: { type: "solid", pt: 0.75, color: "C9CDD1" }, fill: { color: "FFFFFF" }, margin: [0.04, 0.12, 0.04, 0.12] });
  txt(s, "Doğrulama nDCG@10, tohum 42; yalnız genel model.", { x: L, y: 5.65, w: 7.5, h: 0.35, fontSize: 14, color: C.accent5 });
  stat(s, 8.6, 1.8, 4.1, sg(d.ortalama_fark), "D adayı, üç tohum ortalaması; 3 tohumun 3'ünde pozitif", C.accent3);
  stat(s, 8.6, 3.55, 4.1, sg((d.fark_tohum["43"] + d.fark_tohum["44"]) / 2), "seçimde kullanılmayan iki tohumun ortalaması", C.accent1);
  card(s, L, 6.1, CW, 0.7, "Uyarı şeridi", C.accent1);
  txt(s, "Bu slayttaki değerler doğrulama verisinden; yeni test sonucu sonraki slaytta.",
    { x: L + 0.35, y: 6.1, w: CW - 0.7, h: 0.7, valign: "middle", fontSize: 17, bold: true, color: C.background1 });
}

// =============================================================================
// 12c  lr 4e-5 doğrulama testi (yeni test bölmesi)
// =============================================================================
{
  const cf = J("results_d3/compare_confirm_d3.json");
  const p = cf.birincil;
  const val = (k) => cf.sistemler[k].genel.ndcg.mean;
  const s = slide("ICERIK", "Bulgular", "Yeni testte doğrulandı: lr 4e-5 küçük ama gerçek bir kazanç",
    "Doğrulamada gördüğümüz kazanç, seçim yüzünden iyimser olabilirdi. Bu yüzden hiç kullanılmamış satırlardan 4.000 soruluk yeni bir test kurduk, karar kuralını önceden yazdık ve bir kez açtık. Fark +0,0113, aralık sıfırın üstünde. Etki küçük; yalnız genel model için geçerli. Ortopedide tek başına bakınca fark ayrışmıyor.");
  s.addChart(pres.charts.BAR, [{ name: "nDCG@10", labels: ["baseline", "genel, lr 2e-5", "genel, lr 4e-5"],
    values: [val("baseline"), val("reference"), val("candidate")] }], {
    x: L, y: 1.7, w: 7.5, h: 2.3, barDir: "bar", chartColors: ["9AA2A8", "1F5F73", "B5472F"], catAxisOrientation: "maxMin",
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 0.37, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showValue: true, dataLabelFormatCode: "0.000", dataLabelPosition: "outEnd", dataLabelFontSize: 14,
    dataLabelColor: "1B2B34", dataLabelFontFace: "+mn-lt", catAxisLabelFontSize: 14, catAxisLabelColor: "1B2B34",
    catAxisLabelFontFace: "+mn-lt", barGapWidthPct: 38, showLegend: false, showTitle: false,
    objectName: "Doğrulama testi grafiği",
  });
  table(s, [["Sistem", "nDCG@10", "Recall@10", "MRR@10"]].concat([["Baseline (eğitimsiz)", "baseline"], ["Genel, lr 2e-5", "reference"], ["Genel, lr 4e-5", "candidate"]]
    .map(([t, k]) => [t].concat(["ndcg", "recall", "mrr"].map((m) => f(cf.sistemler[k].genel[m].mean))))),
    { x: L, y: 4.15, w: 7.5, colW: [3.0, 1.5, 1.5, 1.5], rowH: Array(4).fill(0.42) }, 14);
  stat(s, 8.6, 1.8, 4.1, sg(p.fark), `4e-5 \u2212 2e-5; aralık [${sg(p.ci_alt)}; ${sg(p.ci_ust)}]`, C.accent3);
  stat(s, 8.6, 3.55, 4.1, p.n.toLocaleString("tr-TR"), "yeni test sorusu (5 konu); 3 tohumun 3'ünde pozitif", C.accent1);
  card(s, L, 6.0, CW, 0.8, "Kapsam şeridi doğrulama", C.accent1);
  txt(s, "Yalnız genel model için geçerli; uzmanlar 4e-5 ile eğitilmedi.",
    { x: L + 0.35, y: 6.0, w: CW - 0.7, h: 0.8, valign: "middle", fontSize: 18, bold: true, color: C.background1 });
}

// =============================================================================
// 13  Üç deney yan yana
// =============================================================================
{
  const s = slide("ICERIK", "Bulgular", "Üç deney yan yana",
    "Tabloda D1 tavan etkisi nedeniyle uzman-genel karşılaştırması için bilgi vermiyor. D2'de yön belirsiz. D3'te yön olumsuz ve anlamlı. Bu üç deney kontrollü bir karşılaştırma değil: veri, konular, havuz ve tohum sayısı birlikte değişti. D3, D2'yi çürütmüyor; D2'nin belirsizliğini daha güçlü bir tasarımla daraltıyor.");
  const gainRange = (d, key) => {
    const b = nd(d, "baseline", key);
    const v = Object.keys(d[key]).filter((k) => k !== "baseline").map((k) => nd(d, k, key) - b);
    return [Math.min(...v), Math.max(...v)];
  };
  const [a1, b1] = gainRange(d1, "sistemler");
  const [a2, b2] = gainRange(d2, "sistemler");
  const [a3, b3] = gainRange(d3, K3);
  const hd = { bold: true, color: C.background1, fill: { color: C.accent1 }, fontSize: 15, valign: "middle", align: "left" };
  const cell = (t, o = {}) => ({ text: t, options: Object.assign({ fontSize: 15, valign: "middle", color: C.text1 }, o) });
  const rows = [
    [{ text: "", options: hd }, { text: "Baseline (test)", options: hd }, { text: "Eğitim kazancı", options: hd }, { text: "Uzman − genel", options: hd }, { text: "Sonuç", options: hd }],
    [cell("Deney 1", { bold: true }), cell(f(nd(d1, "baseline"))), cell(`${sg(a1, 3)} … ${sg(b1, 3)}\nkanıtlanamadı`), cell(`${sg(d1.karsilastirma.K1.genel.fark)}\nkanıtlanamadı`), cell("Tavan etkisi; bilgi vermiyor")],
    [cell("Deney 2", { bold: true }), cell(f(nd(d2, "baseline"))), cell(`${sg(a2, 3)} … ${sg(b2, 3)}`), cell(`${sg(d2.karsilastirma.K1.genel.fark)}\nkanıtlanamadı`), cell("Eğitim işe yaradı; yön belirsiz")],
    [cell("Deney 3", { bold: true }), cell(f(nd(d3, "baseline", K3))), cell(`${sg(a3, 3)} … ${sg(b3, 3)}`), cell(`${sg(d3.birincil.H1.fark)}\ngenel anlamlı üstün`, { bold: true, color: C.accent3 }), cell("Genel model uzmanlardan iyi")],
  ];
  s.addTable(rows, { x: L, y: 1.85, w: CW, colW: [1.5, 2.0, 2.9, 2.9, 2.83], rowH: [0.55, 1.05, 1.05, 1.05],
    border: { type: "solid", pt: 0.75, color: "C9CDD1" }, fill: { color: "FFFFFF" }, margin: [0.06, 0.12, 0.06, 0.12] });
  txt(s, "Deneyler kontrollü bir karşılaştırma değildir: veri, konular, havuz ve tohum sayısı birlikte değişti.",
    { x: L, y: 6.2, w: CW, h: 0.5, fontSize: 14, color: C.accent5 });
}

// =============================================================================
// Uzman ve genel: üç deney tek grafikte
// =============================================================================
{
  const s = slide("ICERIK", "Bulgular", "Uzman ile genel farkı üç deneyde",
    "Dolu nokta aralığın sıfırı dışladığını gösteriyor; gölgeli alan artı eksi 0,01'lik pratik marj. D1 tavan etkisi yüzünden bilgi vermiyor, D2'de aralıklar sıfırı içeriyor, D3'te genel model üstün.");
  const w = figure(s, "fig3_farklar.png", L, 1.65, 5.2, "D1, D2 ve D3 için uzman ile genel model farkları ve %95 aralıklar");
  const x = L + w + 0.4, cw = 12.73 - x;
  [["D1", "Fark kanıtlanamadı; tavan etkisi nedeniyle bilgi vermiyor."], ["D2", "Aralıklar sıfırı içeriyor; yön belirsiz."], ["D3", "Genel model uzmanlardan iyi; karışım küçük kazanç."]].forEach(([k, t], i) => {
    const y = 1.75 + i * 1.65;
    card(s, x, y, cw, 1.5, k + " yorum kartı");
    txt(s, k, { x: x + 0.25, y: y + 0.15, w: cw - 0.5, h: 0.4, fontSize: 20, bold: true, color: C.accent1 });
    txt(s, t, { x: x + 0.25, y: y + 0.65, w: cw - 0.5, h: 0.75, fontSize: 15 });
  });
}

// =============================================================================
// 14  Ölçüldü / hipotez
// =============================================================================
pres.addSection({ title: "Tartışma" });
{
  const s = slide("ICERIK", "Tartışma", "Ne ölçüldü, ne hipotez?",
    "Sol taraftakiler ölçüm: test sonuçları, aralıklar ve p değerleri var. Sağ taraftakiler olası açıklamalar ama bu çalışmada sınanmadı. Özellikle veri miktarı ile uzmanlık etkisini tam ayıramadık; kontrol modeli bunu kısmen yapıyor.");
  card(s, L, 1.8, 5.95, 4.95, "Ölçüldü kartı");
  txt(s, "Ölçüldü", { x: L + 0.35, y: 2.0, w: 5.2, h: 0.45, fontSize: 22, bold: true, color: C.accent1 });
  s.addText(bullets([
    "İnce ayar, sağlık verisinde baseline'ı +0,09 … +0,13 artırdı (D2, D3)",
    "D3'te genel model uzmanlardan 0,010–0,016 puan iyi; 3/3 tohumda aynı yön",
    "Skor ortalaması her iki deneyde genelden kötü",
    "Yönlendirmenin bedeli yaklaşık 0,006 (oracle'a göre)",
    "Karışım genelden +0,0095 iyi; pratik marjın altında",
    "lr 4e-5 (genel model): yeni testte +0,0113",
  ], 18, 14), { x: L + 0.35, y: 2.65, w: 5.3, h: 4.0, isTextBox: true, margin: 0, valign: "top" });
  const rx = L + 6.18;
  card(s, rx, 1.8, 5.95, 4.95, "Hipotez kartı");
  txt(s, "Hipotez (sınanmadı)", { x: rx + 0.35, y: 2.0, w: 5.2, h: 0.45, fontSize: 22, bold: true, color: C.accent3 });
  s.addText(bullets([
    "Veri miktarı: genel model 3–6 kat veri görüyor",
    "Konu sınırları bulanık; D3 yönlendirici doğruluğu 0,746",
    "Dağılım kayması: uzman yalnızca kendi konusunu görüyor",
    "D1'de tavan etkisi",
    "Karışım kazancı, iki modelin farklı hata yapmasından geliyor olabilir",
  ], 18, 14), { x: rx + 0.35, y: 2.65, w: 5.3, h: 4.0, isTextBox: true, margin: 0, valign: "top" });
}

// =============================================================================
// 15  Sınırlılıklar ve sonraki adımlar
// =============================================================================
{
  const s = slide("ICERIK", "Tartışma", "Sınırlılıklar ve sonraki adımlar",
    "Sonuçlar tek kaynak site ve küçük bir havuz için geçerli. D1 ve D2 tek tohumlu, ve D1-D2'deki karşılaştırmalar düzeltmesiz. Bir sonraki adımda en bilgilendirici kontrol, eşit veriyle genel model ve genel artı kontrol karışımı olur.");
  card(s, L, 1.8, 5.95, 3.95, "Sınırlılıklar kartı");
  txt(s, "Sınırlılıklar", { x: L + 0.35, y: 2.0, w: 5.2, h: 0.45, fontSize: 22, bold: true });
  s.addText(bullets([
    "Sağlık deneyleri tek siteden; genelleme ölçülmedi",
    "Tek doğru pasaj ve yaklaşık 11–14 bin pasajlık havuz",
    "D1 ve D2 tek tohumlu; karşılaştırmalar düzeltmesiz",
    "Genel model 3–6 kat veri görüyor",
    "D2'de zor negatiflerin %81'i yedekle seçildi",
    "İmza/şablon cevaplar ve veri lisansı elle denetlenmedi",
    "D1 konu etiketlerinin elle doğrulaması tamamlanmadı",
  ], 16, 7), { x: L + 0.35, y: 2.65, w: 5.3, h: 3.0, isTextBox: true, margin: 0, valign: "top" });
  const rx = L + 6.18;
  card(s, rx, 1.8, 5.95, 3.95, "Sonraki adımlar kartı");
  txt(s, "Sonraki adımlar", { x: rx + 0.35, y: 2.0, w: 5.2, h: 0.45, fontSize: 22, bold: true, color: C.accent1 });
  s.addText(bullets([
    "Eşit veriyle genel model: veri etkisini ayırmak",
    "Genel + kontrol karışımı: kazanç uzmanlıktan mı?",
    "Farklı kaynaklı veriyle tekrar",
    "Karışımın çıkarım maliyetini ölçmek",
    "Uzmanları da lr 4e-5 ile eğitip karşılaştırmak",
  ], 18, 14), { x: rx + 0.35, y: 2.65, w: 5.3, h: 3.0, isTextBox: true, margin: 0, valign: "top" });
  s.addShape(SH.ROUNDED_RECTANGLE, { x: L, y: 5.95, w: CW, h: 0.8, fill: { color: C.accent1 }, line: { type: "none" }, rectRadius: 0.1, objectName: "Kapsam şeridi" });
  txt(s, "Sonuçlar bu veri, bu temel model ve bu ayarlar için geçerlidir.", { x: L + 0.35, y: 5.95, w: CW - 0.7, h: 0.8, valign: "middle", fontSize: 18, bold: true, color: C.background1 });
}

// =============================================================================
// 16  Kapanış
// =============================================================================
{
  const s = pres.addSlide({ masterName: "KAPANIS", sectionTitle: "Tartışma" });
  s.addText("Özet", { placeholder: "title" });
  const pts = [
    ["1", "İnce ayar, iyileşme payı olan veride işe yarıyor", "Sağlık verisinde +0,09 … +0,13; baseline 0,92 olan D1'de fark yok."],
    ["2", "Uzmanlar genel modeli geçemedi", "D2'de kanıtlanamadı; D3'te genel model 0,010–0,016 puan iyi."],
    ["3", "Karışım küçük ama gerçek bir kazanç", "+0,0095; pratik marjın (0,01) altında, nedeni ayrıştırılmadı."],
  ];
  pts.forEach(([n, a, b], i) => {
    const y = 1.8 + i * 1.45;
    circleNum(s, L, y + 0.1, 0.8, n, C.accent2, 24, "Madde " + n);
    s.addText(a, { x: L + 1.2, y, w: 10.8, h: 0.6, isTextBox: true, margin: 0, valign: "middle", fontSize: 24, bold: true, color: C.background1 });
    s.addText(b, { x: L + 1.2, y: y + 0.62, w: 10.8, h: 0.55, isTextBox: true, margin: 0, valign: "top", fontSize: 17, color: C.accent4 });
  });
  s.addText("Sorular?", { x: L, y: 6.2, w: 3.5, h: 0.6, isTextBox: true, margin: 0, fontSize: 26, bold: true, color: C.accent2, valign: "middle" });
  s.addText([{ text: "Kod ve sonuçlar: ", options: { color: C.accent4 } }, { text: "github.com/minan3444/contrastive-ensembles", options: { color: C.background1, bold: true, hyperlink: { url: "https://github.com/minan3444/contrastive-ensembles" } } }],
    { x: L + 3.6, y: 6.2, w: CW - 3.6, h: 0.6, isTextBox: true, margin: 0, fontSize: 18, align: "right", valign: "middle", objectName: "GitHub bağlantısı" });
  s.addNotes("Üç cümlelik özet: ince ayar iyileşme payı olan veride işe yarıyor; uzmanlar bu kurguda genel modeli geçemedi; uzman ve genel skorlarını karıştırmak küçük ama gerçek bir kazanç sağladı. Nedenleri hipotez olarak sunuldu, ayrıştırılmadı.");
}

// =============================================================================
// Kaynakça
// =============================================================================
{
  const s = slide("ICERIK", "Tartışma", "Kaynakça");
  const refs = [
    "Reimers & Gurevych, “Sentence-BERT”, EMNLP-IJCNLP, 2019.",
    "Karpukhin vd., “Dense passage retrieval for open-domain QA”, EMNLP, 2020.",
    "Thakur vd., “BEIR”, NeurIPS Datasets and Benchmarks, 2021.",
    "Wang vd., “GPL: Generative pseudo labeling”, NAACL, 2022.",
    "Li vd., “Branch-Train-Merge”, arXiv:2208.03306, 2022.",
    "Sukhbaatar vd., “Branch-Train-MiX”, arXiv:2403.07816, 2024.",
    "Lee vd., “RouterRetriever”, arXiv:2409.02685.",
    "Henderson vd., “Efficient natural language response suggestion”, arXiv:1705.00652, 2017.",
    "Warner vd., “Smarter, better, faster, longer” (ModernBERT), arXiv:2412.13663, 2024.",
    "YTÜ Cosmos, “ytu-ce-cosmos/modernbert-tr-embed”, Hugging Face model kartı.",
    "Ezerceli vd., “TurkEmbed4Retrieval”, arXiv:2511.07595, 2025.",
    "Kasela vd., “DESIRE-ME”, arXiv:2403.13468, 2024.",
    "Sokli vd., “Mixture of experts in dense retrieval”, arXiv:2412.11864, 2024.",
    "Järvelin & Kekäläinen, “Cumulated gain-based evaluation”, ACM TOIS 20(4), 2002.",
    "Efron & Tibshirani, An Introduction to the Bootstrap, 1993.",
    "Holm, “A simple sequentially rejective multiple test procedure”, Scand. J. Statist., 1979.",
    "Nguyen vd., “MS MARCO”, arXiv:1611.09268, 2016.",
    "“newmindai/ms-marco-turkish-triplets”, Hugging Face veri kümesi.",
    "“alibayram/doktorsitesi”, Hugging Face veri kümesi.",
  ].map((t, i) => `[${i + 1}]  ${t}`);
  [refs.slice(0, 10), refs.slice(10)].forEach((col, c) => {
    s.addText(col.map((t, i) => ({ text: t, options: { breakLine: i < col.length - 1, paraSpaceAfter: 9, fontSize: 13, color: C.text1 } })),
      { x: L + c * 6.18, y: 1.6, w: 5.95, h: 5.25, isTextBox: true, margin: 0, valign: "top" });
  });
}

// =============================================================================
(async () => {
  await pres.writeFile({ fileName: OUT });
  const { applyTheme } = require(THEME_SCRIPT);
  await applyTheme(OUT, THEME);
  console.log("yazıldı:", OUT);
})();
