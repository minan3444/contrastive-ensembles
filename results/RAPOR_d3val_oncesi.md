# Contrastive Ensembles — Proje Raporu

> **Durum: taslak, canlı belge.** Deney 2 tamamlandı (test dahil). Deney 1'in test aşaması beklemede. Yeni deney geldikçe bu belge güncellenir (bkz. §0).
> Son güncelleme: 17 Aralık 2026 · Ayrıntılı kronolojik kayıt: `yapilan-islemler.md` · Aşama tablosu: `proje-plani-asamalari.md` · Tüm sayılar/tohumlar/kurallar: `config.yaml`

---

## 0. Bu rapor nasıl okunur ve nasıl güncellenir (modül kuralları)

Rapor **modülerdir**: her deney kendi başına okunabilen bir bölümdür; ortak yöntem ayrı, karşılaştırma ve sınırlılıklar ayrı tutulur. Yeni bir deney eklemek mevcut bölümleri bozmaz.

| Modül | Bölüm | İçerik | Yeni deney geldiğinde |
|---|---|---|---|
| Özet | §1 | Üç cümlelik sonuç + ödev şartları tablosu | Yeni satır/cümle eklenir |
| Ortak yöntem | §2 | Model, ölçüm, istatistik, çalışma kuralları | Yalnız ortak olmayan fark varsa deney bölümünde belirtilir |
| Deney bölümleri | §3 (Deney 1), §4 (Deney 2), §5… | Veri → eğitim → val → test → yorum; her biri aynı alt başlıklarla | **Şablon: Ek B**; kopyala, doldur |
| Deney karşılaştırması | §6 | Deneyler arası (tanımlayıcı) kıyas | Yeni sütun/satır |
| Sınırlılıklar | §7 | Ortak + deney bazlı | Deneye özgü olanlar ilgili alt başlığa |
| Açık işler | §8 | Yapılacaklar listesi | Biten maddeler işaretlenir |
| Ek A | — | Dosya/sonuç haritası | Yeni deney dosyaları eklenir |
| Ek B | — | Yeni deney bölümü şablonu | — |
| Ek C | — | Sürüm geçmişi (değişiklik günlüğü) | Her güncellemede bir satır |

**Sonuç dosyası sözleşmesi (yeni deneyler için).** Kod zaten deney anahtarıyla çalışır (`EXPERIMENT=<ad>` ortam değişkeni → `evaluate.load_config` yolları/konuları/modelleri değiştirir; Deney 1 dosyalarına dokunulmaz). Sonuçlar şu adlandırmayla tutulur:

```
results_<deney>/compare_<split>.json      # tüm sistemler, genel + konu bazında, eşli bootstrap farkları (K*/T*)
results_<deney>/train_<model>.json        # her eğitimin val geçmişi (adım 0, en iyi adım, son adım)
models_<deney>/<model>/best               # val'e göre seçilmiş checkpoint
figures_<deney>/f*.png                    # `python make_figures.py <deney>` ile compare_*.json'dan üretilir (elle düzenlenmez)
data/processed_<deney>/                   # bölünmüş veri, çeldiriciler, sızıntı raporu
config.yaml → <deney> / compare_<deney> / test_<deney>   # kurallar, SONUÇTAN ÖNCE yazılır
```

`compare_*.json` içindeki alan adları deneyler arasında aynıdır (`sistemler`, `yonlendirici`, `karsilastirma`, `tek_uzman_kendi_konusunda`, `havuz`), böylece §6'daki karşılaştırma tablosu bir betikle üretilebilir.

---

## 1. Özet

- **Ödev şartı (test başarısı artışı) Deney 2'de testte sağlandı.** Doktorsitesi verisiyle (3 tıbbi konu), zorunlu model `ytu-ce-cosmos/modernbert-tr-embed` ince ayarlandığında, test nDCG@10 baseline'a göre **+0,086 ile +0,116** arttı; tüm eşli bootstrap %95 aralıkları 0'ın üstünde ve üç konunun hepsinde geçerli.
- **Konu uzmanları ile tüm veriyle eğitilen genel model arasında üstünlük kanıtlanamadı** (uzman−genel +0,006, aralık 0'ı içeriyor; yönlendirmeli ensemble−genel −0,001). Uzman model, aynı boyutta karışık veriyle eğitilen kontrolden anlamlı biçimde iyi (+0,030); genel model de kontrolden iyi (+0,024). Basit skor-ortalaması ensemble genelden **kötü** (−0,024).
- **Deney 1 (MS MARCO-TR) val'de anlamlı kazanç üretmedi** (baseline zaten 0,937; en iyi kazanç +0,005, kural +0,01); bu yüzden veri değiştirilip Deney 2'ye geçildi. Deney 1'in test aşaması henüz açılmadı.

### Ödev şartları

| Şart | Durum | Kanıt |
|---|---|---|
| Eğitimler ≥ 2.000 soru üzerinde | ✅ Deney 2: uzman başına 2.000, genel 6.000, kontrol 2.000 · Deney 1: uzman başına 2.500, genel 7.500 | `config.yaml` (`d2.n_train`, `data.n_train`) |
| Test ölçümü ≥ 500 soru | ✅ Deney 2: 1.500 (konu başına 500) · Deney 1: konu başına 500 hazır, test açılmadı | `compare_test.json` |
| Test başarısı artışı | ✅ Deney 2 · ⏳ Deney 1 (test beklemede, val'de artış yok) | §4.5 |
| Olmuyorsa model/hiperparametre/veri değişimi | ✅ Deney 1'de hiperparametre ve kayıp (val'de) tüketildi → veri değişti (Deney 2); model zorunlu olduğu için değiştirilmedi | §3.4, §4.1 |
| Model: `ytu-ce-cosmos/modernbert-tr-embed` | ✅ (revizyon sabit: `855820e0…`) | `config.yaml → model` |
| Konu bazlı uzmanlar + tüm veriyle model + ensemble karşılaştırması | ✅ | §4.5 |

---

## 2. Ortak yöntem (tüm deneyler)

**Sistemler.** `baseline` (eğitimsiz) · `general` (tüm konuların eğitim verisi) · 3 `expert_<konu>` (yalnız kendi konusu) · `control` (rastgele karışık, uzman boyutunda; veri miktarı karışıklığını ayırmak için) · `expert_oracle` (her soru kendi konusunun uzmanıyla; konu etiketi bilinir, üst sınır) · `ensemble_mean` (3 uzmanın kosinüs skoru ortalaması) · `ensemble_routed` (yönlendirici soru metninden uzman seçer).

**Yönlendirici.** Eğitim gerektirmez: *baz* modelle tüm *train* sorularının gömmesi alınır, konu başına ortalama (merkez) hesaplanır; soru, en yakın merkezin uzmanına gider. Val/test sorularını görmez.

**Ölçüm.** Ortak havuz = ilgili bölmenin tüm pasajları + 10.000 sabit çeldirici (val ve test çeldiricileri birbirinden ve train'den ayrık; sha256 ile doğrulanır). Her sorunun tek ilgili pasajı kendi pozitifidir. Sıra = 1 + (pozitiften yüksek skorlu pasaj sayısı), k = 10; Recall@10, MRR@10, nDCG@10 (ana ölçüt nDCG@10). Sorgu için sabit talimat öneki (`query_prompt`) kullanılır.

**Eğitim.** Kayıp ve öğrenme hızı her deneyde *tanı turuyla* val'de seçilir (kural: baseline'a göre kazanç ≥ +0,01; aday kümesi adım 0, düzenli adımlar ve son adım). Checkpoint yalnız eğitilmiş adımlar (>0) arasından, ilgili val nDCG@10'una göre seçilir; adım 0 ve son adım kayıtlıdır. Colab A100.

**İstatistik.** Standart hata soru bazlı; sistemler arası fark: **eşli bootstrap** (10.000 yeniden örnekleme, tohum 42, %95 yüzdelik aralığı; fark = A − B, nDCG@10). Yorum kuralı: yalnız aralığı 0'ı dışlayan fark "fark var"; aksi halde "fark kanıtlanamadı". Yön hipotezi önceden yazılmadı; çoklu karşılaştırma düzeltmesi **yok** → sonuçlar açıklayıcıdır.

**Çalışma kuralları (önceden kayıt).**
1. Önce böl, sonra etiketle. Test; ayar, eşik, checkpoint seçimi için hiç kullanılmaz; yalnız en sonda, tek seferde, kullanıcı onayıyla açılır. Açıldıktan sonra hiçbir şey değiştirilmez.
2. Kurallar/eşikler/planlar sonuç görülmeden `config.yaml`'a yazılır (yalnız ekleme; her aşamadan önce config yedeği `results/config_*_oncesi.yaml`).
3. Sonuç uydurulmaz; kota dolmazsa sayılar sessizce düşürülmez; olumsuz sonuç olduğu gibi raporlanır.
4. Sağlık verisi (Deney 2) için rapora/günlüğe soru-cevap **metni** konmaz, yalnız toplu sayılar.

---

## 3. Deney 1 — MS MARCO-TR (`newmindai/ms-marco-turkish-triplets`)

### 3.1 Veri
Konular anahtar kelimeyle etiketlendi: teknoloji, yemek-beslenme, coğrafya-seyahat. Havuz önce soru bazında 70/10/20 bölündü, sonra etiketlendi; telefon/numara soruları (2.016) ve çoklu eşleşmeler (121) dışlandı; üç yinelenen kalıp (ilçe/kalori/bilgisayar) %15 ile sınırlandı. Son veri: konu başına 2.500 train / 300 val / 500 test; sızıntı kontrolleri (pasaj, soru, havuz) 0.
### 3.2 Baseline
Çeldiricisiz havuzda nDCG@10 ≈ 0,95 (tavan; eğitim etkisi ölçülemezdi) → 10.000 çeldirici eklendi. Çeldiricili val: **nDCG@10 0,9373** (teknoloji 0,945 / yemek 0,924 / coğrafya 0,943). Baseline yine yüksek olduğu için kazanç alanı dardır.
### 3.3 Eğitim denemeleri (hepsi val; test kullanılmadı)
| Tur | Denenen | En iyi val kazancı (kural +0,01) |
|---|---|---|
| Deneme | ContrastiveLoss lr 2e-5, 1 epoch | −0,0448 (0,9450 → 0,9002; düştü) |
| Tur 1 | Contrastive lr 5e-6 / 1e-6, MNRL lr 2e-5 | 0,0000 / +0,0035 / +0,0036 → kabul yok |
| Tur 2 | Zor negatif madenciliği (yalnız train; yedek %2,8) | +0,0010 / 0,0000 / +0,0050 → kabul yok |
| Tur 3 | Zor örneklerle eğitim (en zor 2.000, 4× örnekleme) | +0,0050 / +0,0049 / +0,0018 → kabul yok |
### 3.4 Karar ve beş model (seçenek B)
Hiçbir aday kural eşiğini geçmediği için beş model, en az zarar veren ayarla eğitildi (zor negatifli ContrastiveLoss, lr 1e-6, 3 epoch). Val kazancı en iyi adımda +0,0013…+0,0050 (standart hata düzeyi), son adımda üç modelde düşüş. Ödev "test başarısı artmalı; olmazsa model/hiperparametre/veri değiştir" dediği ve model zorunlu olduğu için hiperparametre ve kayıp val'de tüketildikten sonra **veri değiştirildi → Deney 2**.
### 3.5 Test
**Açılmadı** (beklemede; bkz. §8). Plan: Deney 2 ile aynı sistem kümesi ve eşli bootstrap.
### 3.6 Yorum (hipotez, kanıtlanmadı)
Baz modelin eğitim verileri arasında MS MARCO-TR vardır (model kartı) ve öğretmen modelden damıtma ile eğitilmiştir; küçük bir ek veriyle eklenecek bilgi azdır. Bu açıklama doğrulanmadı.

---

## 4. Deney 2 — doktorsitesi (`alibayram/doktorsitesi`; model sabit)

### 4.1 Neden ve veri
Deney 1'de kayıp/hiperparametre tüketildiği için kalan serbestlik veri idi. Veri araştırmasında 8 `trmteb` adayı, 61M'luk veri seti ve haber setleri (TRNews, MLSUM) şartı karşılamadı veya zayıf bulundu; **doktorsitesi** seçildi (soru-cevap, doktor uzmanlığı etiketi hazır → anahtar kelime etiketlemesi yok).

Konular (uzmanlık etiketinden): `kadin_dogum` (kadın hastalıkları ve doğum), `beyin_sinir_cerrahisi`, `ruh_sagligi` (psikiyatri + psikoloji). Temizlik (hepsine aynı; içeriğe bakılarak ayarlanmadı): 187.632 ham satır → soru ≥ 20 karakter (−16) → url/e-posta/telefon yok (−8.580) → cevap ≥ 80 karakter (−49.356) → yinelenen soru (−19.268) → 3'ten fazla yinelenen cevap (−4.414) = **105.998 temiz satır** (kadın-doğum 26.494 · beyin-sinir 5.208 · ruh sağlığı 4.435). Bölme birimi: aynı normalize cevap grubu (grup tek bölmeye gider; pasaj çakışması 0). Kotalar dolduruldu: konu başına **2.000 train / 300 val / 500 test** (toplam 6.000 / 900 / 1.500); tüm sızıntı kontrolleri 0. `question_min_chars: 20` sonradan eklenen ek bir temizlik kuralıdır (anlamsız çok kısa sorular).

### 4.2 Baseline ve devam kararı
Kural (config'e baseline'dan önce yazıldı): baseline val nDCG@10 ≤ 0,85 ise devam. Ölçülen: **0,2225** (SE 0,012; kadın-doğum 0,200 · beyin-sinir 0,122 · ruh sağlığı 0,346) → kazanç alanı var, devam.

### 4.3 Tanı turu (val) ve kazanan ayar
Zor negatifler yalnız train'den madenlendi; uygun aday bulunamayanlar için yedek: başka konudan rastgele train pasajı (**%81** — yani zor negatiflerin çoğu aslında "kolay"; MNRL batch-içi negatifleri de kullandığı için model yine öğrendi, ama zor negatif etkisi ölçülmüş sayılmaz). Beş aday, beyin-sinir uzmanı, val:

| Aday | Kazanç (adım 0: 0,1188) |
|---|---|
| Contrastive lr 1e-6 | +0,0039 |
| Contrastive lr 5e-6 | 0,0000 |
| Contrastive lr 2e-5 | 0,0000 |
| MNRL lr 5e-6 | +0,0694 |
| **MNRL lr 2e-5** | **+0,1012** (kabul, kazanan) |

Doğrulama (ruh sağlığı uzmanı): 0,3469 → 0,5155 (**+0,1686**) → DOĞRULANDI. Beş modelin ayarı (`train_d2`, eğitimden önce yazıldı): MNRL, lr 2e-5, ölçek 20, 3 epoch, batch 32, zor negatif.

### 4.4 Beş model (val; kendi kümelerinde ölçüldü)
| Model | Eğitim | Adım 0 | En iyi (adım) | Son |
|---|---|---|---|---|
| expert_kadin_dogum | 2.000 | 0,2028 | 0,3130 (152) | 0,3059 |
| expert_beyin_sinir | 2.000 | 0,1188 | 0,2200 (171) | 0,2139 |
| expert_ruh_sagligi | 2.000 | 0,3469 | 0,5155 (152) | 0,5114 |
| general | 6.000 | 0,2228 | 0,3544 (564) | 0,3544 |
| control | 2.000 karışık | 0,2228 | 0,3137 (114) | 0,3032 |

Uzmanlar kendi konularının 300, general/kontrol 900 val sorusunda ölçüldü; bu yüzden bu tablo uzman-genel kıyası için kullanılmaz (kıyas §4.5'te ortak havuzda). General'in en iyi adımı son adımdır → daha fazla epoch ile iyileşmiş olabilir (sınırlılık).

### 4.5 Karşılaştırma ve test sonuçları

**Test (tek sefer açıldı; 1.500 soru, havuz 11.475 pasaj).**

| Sistem | Recall@10 | MRR@10 | nDCG@10 (±SE) | kadın-doğum | beyin-sinir | ruh sağlığı |
|---|---|---|---|---|---|---|
| baseline | 0,259 | 0,168 | 0,190 ± 0,009 | 0,168 | 0,090 | 0,312 |
| general | 0,415 | 0,264 | 0,300 ± 0,010 | 0,267 | 0,196 | 0,437 |
| control | 0,377 | 0,245 | 0,276 ± 0,010 | 0,253 | 0,171 | 0,405 |
| expert_oracle | 0,413 | 0,273 | 0,306 ± 0,010 | 0,274 | 0,201 | 0,444 |
| ensemble_mean | 0,375 | 0,246 | 0,276 ± 0,010 | 0,261 | 0,159 | 0,410 |
| ensemble_routed | 0,405 | 0,266 | 0,299 ± 0,010 | 0,267 | 0,194 | 0,436 |

Yönlendirici doğruluğu **0,941** (kadın-doğum 0,954 · beyin-sinir 0,910 · ruh sağlığı 0,958; en sık hata: beyin-sinir → ruh sağlığı, 36/500).

![Şekil 1 — test nDCG@10, sistem ve konu bazında](figures_d2/f1_ndcg_sistemler_test.png)
*Şekil 1. Test nDCG@10: sistem başına (genel ve konu bazında), çizgi ±1,96 standart hata. Mavi = eğitilmiş sistemler, gri = baseline.*

**Eşli bootstrap farkları (nDCG@10, A − B, %95 aralık).** Önceden kayıtlı K1–K8 + eğitim kazancı T2–T4 (T1 = K5).

| # | Karşılaştırma | Test | Val (hatırlatma; iyimser) | Test kararı |
|---|---|---|---|---|
| K5 | general − baseline | +0,1098 [+0,093; +0,126] | +0,1235 [+0,101; +0,145] | fark var (3 konuda da) |
| T2 | control − baseline | +0,0861 [+0,071; +0,101] | — | fark var |
| T3 | expert_oracle − baseline | +0,1160 [+0,100; +0,132] | — | fark var (3 konuda da) |
| T4 | ensemble_routed − baseline | +0,1091 [+0,093; +0,126] | — | fark var |
| K1 | expert_oracle − general | +0,0062 [−0,003; +0,015] | +0,0015 [−0,011; +0,014] | **kanıtlanamadı** (konu bazında da) |
| K4 | ensemble_routed − general | −0,0008 [−0,010; +0,009] | +0,0006 [−0,012; +0,012] | **kanıtlanamadı** |
| K2 | expert_oracle − control | +0,0299 [+0,020; +0,039] | +0,0351 [+0,022; +0,048] | fark var (3 konuda da) |
| K6 | general − control | +0,0237 [+0,014; +0,034] | +0,0335 [+0,019; +0,048] | fark var |
| K3 | ensemble_mean − general | −0,0235 [−0,034; −0,013] | −0,0364 [−0,051; −0,023] | fark var (genelden kötü) |
| K7 | ensemble_mean − expert_oracle | −0,0297 [−0,040; −0,020] | −0,0380 [−0,052; −0,025] | fark var |
| K8 | ensemble_routed − expert_oracle | −0,0069 [−0,011; −0,004] | −0,0010 [−0,005; +0,003] | fark var (küçük) |

![Şekil 2 — test eşli bootstrap farkları](figures_d2/f2_farklar_bootstrap_test.png)
*Şekil 2. Eşli bootstrap farkları (A − B) ve %95 aralık. Dolu nokta: aralık 0'ı dışlıyor; boş nokta: fark kanıtlanamadı.*

**Val** (adil olmayan, en iyi adım seçiminde kullanıldı): nDCG@10 baseline 0,222 · general 0,346 · control 0,312 · expert_oracle 0,348 · ensemble_mean 0,310 · ensemble_routed 0,347; yönlendirici doğruluğu 0,927. Test değerleri val'in biraz altındadır (val iyimserliği beklenen).

![Şekil 3 — val ve test](figures_d2/f3_val_test.png)
*Şekil 3. Genel nDCG@10: val (boş) ve test (dolu). Val, en iyi adım val'e göre seçildiği için iyimserdir; test her sistemde daha düşüktür.*

**Tek uzmanın her konudaki nDCG@10'u (test; yalnız bilgi amaçlı, önceden kayıtlı değil):**

| | kadın-doğum sorusu | beyin-sinir sorusu | ruh sağlığı sorusu |
|---|---|---|---|
| (baseline) | 0,168 | 0,090 | 0,312 |
| expert_kadin_dogum | **0,274** | 0,127 | 0,353 |
| expert_beyin_sinir | 0,221 | **0,201** | 0,329 |
| expert_ruh_sagligi | 0,224 | 0,129 | **0,444** |

![Şekil 4 — uzman × soru konusu](figures_d2/f4_uzman_konu_matrisi_test.png)
*Şekil 4. Her uzmanın her konunun test sorularındaki nDCG@10'u; kalın değer = uzmanın kendi konusu. İlk satır eğitimsiz baseline.*

### 4.6 Yorum
1. **Eğitim kazancı sağlam.** Her eğitilen sistem testte baseline'ı +0,086…+0,116 geçti; üç konuda da. Etki, standart hatanın (≈0,01) çok üstünde.
2. **Uzman ≈ genel.** Konu uzmanları ve yönlendirmeli ensemble, 3 kat veriyle eğitilen genel modelden daha iyi çıkmadı (kanıtlanamadı; aralıklar yaklaşık ±0,01). "Eşit" demek de kanıtlanmış değildir; yalnız ±0,01'den büyük bir fark görünmüyor.
3. **Konuya odaklanma veri miktarını dengeliyor.** Aynı boyutta (2.000) uzman, karışık veriyle eğitilen kontrolden +0,030 iyi; 3 kat veri de (general) kontrolden +0,024 iyi. İki yolun kazancı benzer büyüklükte (hipotez; tek tohumla ayrıştırılamaz).
4. **Skor-ortalaması ensemble zayıf.** Konu dışı uzmanların skorları sıralamaya gürültü katıyor (açıklama hipotez; test edilmedi).
5. **Yönlendirme küçük bir bedel ödetiyor** (−0,007; testte anlamlı, val'de değildi). Yanlış uzmana giden sorular yine de baseline'ın üstünde sonuç alıyor (§4.5 son tablo) → kazancın bir kısmı konuya özel değil, "doktor soru-cevap alanına uyum" gibi görünüyor (açıklayıcı gözlem; karşıt kıyas planlanmadı).
6. **Beklenen/olumsuz sonuç ayrımı.** Önceden "uzmanlar genelden iyi olmalı" hipotezi yazılmadı; sonuç olumsuz değil, nötr ve dürüstçe raporlandı.

---

## 5. (Yeni deney yeri) — Ek B şablonunu kullanın

---

## 6. Deney 1 ↔ Deney 2 karşılaştırması (tanımlayıcı, kontrollü değil)

Veri, görev zorluğu ve baseline farklı olduğu için sayılar doğrudan karşılaştırılamaz; yalnız örüntü anlatılır.

| | Deney 1 (MS MARCO-TR) | Deney 2 (doktorsitesi) |
|---|---|---|
| Baseline val nDCG@10 | 0,937 (tavana yakın) | 0,222 (geniş kazanç alanı) |
| Seçilen ayar | Contrastive lr 1e-6 (kural eşiği geçilmedi; en az zarar) | MNRL lr 2e-5 (kural eşiği geçildi) |
| Val kazancı (en iyi adım) | +0,001…+0,005 | +0,09…+0,17 |
| Test | açılmadı | tek sefer açıldı: +0,086…+0,116 |
| Uzman vs genel | ölçülmedi (test beklemede) | kanıtlanamadı |

Örüntü: baz model Deney 1 verisinin kaynağını zaten görmüştü; Deney 2 verisi baseline için zordu ve ince ayar büyük kazanç getirdi. Bu açıklama hipotezdir.

---

## 7. Sınırlılıklar

**Ortak**
- Tek tohum; farklı tohumlarla ±0,01 oynama beklenebilir.
- 11 karşılaştırma (K1–K8, T2–T4), çoklu karşılaştırma düzeltmesi yok → açıklayıcı.
- Val'de en iyi adım seçimi val sayılarını iyimser yapar; adil kıyas yalnız testtedir.
- Genel model ile uzmanların veri boyutu farkı (3×); kontrol modeli bunu ayırmak için eklendi ama kontrol de tek tohum.
- General'in en iyi adımı son adım: epoch sayısı artırılırsa farklı çıkabilir (bilerek yapılmadı; test açıldıktan sonra ayar yapılmaz).
- Tek pozitif/soru ve küçük havuz (≈11 bin pasaj) → gerçek bir arama sistemi ölçeğini temsil etmez.
- Baz modelin eğitim verileri (MS MARCO-TR, SQuAD-TR, NLI, STS-B…) ve damıtma geçmişi, ince ayarın katkısını sınırlamış olabilir.

**Deney 1**
- Çeviri kalitesi ve yer adı hataları; anahtar kelimeyle etiketleme hataları (elle kontrol sayıları bekleniyor, `etiket_kontrol_ornegi.md`).
- Şablon baskınlığı (%15 sınırla azaltıldı).
- Yönlendirmeli ensemble'da anahtar kelime yönlendirmesi iyimser olabilir (etiketler aynı kelimelerle üretildi).
- Zor negatiflerde yanlış negatif riski tamamen elenemedi.

**Deney 2**
- Zor negatiflerin %81'i yedek yöntemle seçildi (başka konudan rastgele pasaj) → "zor negatif" katkısı sınırlı.
- Sağlık verisi: yazar adları/imza, şablon cevaplar ve selamlama kalıpları kalmış olabilir; elle denetlenmedi, soru-cevap metni rapora konmadı. Veri lisansı (veri kartında cc-by-4.0) yeniden doğrulanmalı.
- Konu etiketi doktor uzmanlığından geliyor: psikiyatri+psikoloji tek konu; konu sınırları bulanık olabilir (yönlendirici hataları bunu gösteriyor).
- Eğitim ve test aynı kaynak sitenin soru-cevapları; farklı siteye genelleme ölçülmedi.
- `question_min_chars: 20` ek kuralı veri hazırlamada sonradan eklendi (baseline'dan önce yazıldı).

---

## 8. Açık işler (yapılacaklar)

| # | İş | Durum | Not |
|---|---|---|---|
| 1 | **Deney 1 test aşaması** (plan aşama 23–25: test için kod, tek seferlik açış, eşli bootstrap, tablolar) | ⛔ beklemede (kullanıcı kararıyla) | Açılış için ayrı, açık onay gerekir; Deney 2 ile aynı `compare_test` yapısı yeniden kullanılabilir |
| 2 | Deney 1 elle kontrol sayıları (50 soru/konu) | ⬜ kullanıcıdan bekleniyor | Etiket doğruluğu ve çeviri kalitesi §7'ye işlenecek |
| 3 | Grafikler (sistem karşılaştırması, güven aralıkları) | ✅ 17 Aralık | `make_figures.py`, `figures_d2/` (4 şekil); yeni deney için aynı betik çalışır |
| 4 | §6 tablosunun `compare_*.json`'lardan otomatik üretimi | ⬜ | Yeni deney eklenirse faydalı |
| 5 | Veri lisansı ve gizlilik kontrolü (Deney 2) | ⬜ | cc-by-4.0 doğrulaması |
| 6 | Raporun son okuması ve sürüm kapanışı | ⬜ | |

---

## Ek A — Dosya haritası

| Konu | Dosya |
|---|---|
| Şartname ve risk analizi | `PROJE_ANALIZI.md` |
| Tüm ayarlar/kurallar (önceden kayıtlı) | `config.yaml` (yedekler: `results/config_*_oncesi.yaml`) |
| Kronolojik işlem günlüğü / aşama tablosu | `yapilan-islemler.md` / `proje-plani-asamalari.md` |
| Ortak kod | `evaluate.py` (ölçüm; test yalnız onay anahtarıyla açılır), `train.py`, `mine_hardneg.py` |
| Deney 1 kodu/verisi | `prepare_data.py`, `keywords.py`, `train_difficulty.py`, `data/processed/`, `results/` |
| Deney 2 kodu | `prepare_data_d2.py`, `run_d2.py`, `run_d2_train.py`, `compare.py` (val), `compare_test.py` (test) |
| Deney 2 verisi | `data/processed_d2/` (train/val/test + çeldiriciler + `distractors_report.json`, `selection_report_d2.json`) |
| İlgili çalışmalar, değerlendirme ve Deney 3 yol haritası | `benzer-calismalar.md` |
| Grafikler | `make_figures.py <deney>` → `figures_<deney>/` (Deney 2: f1 sistemler, f2 farklar, f3 val-test, f4 uzman×konu) |
| Deney 2 sonuçları | `results_d2/` (`compare_val.json`, `compare_test.json`, eğitim/tanı JSON'ları) · modeller `models_d2/<ad>/best` (Drive'da) |
| Colab | `colab_runner.ipynb` (Drive: `contrastive-ensembles/`) |

## Ek B — Yeni deney bölümü şablonu

```
## N. Deney K — <veri/konu adı> (<kaynak>)
### N.1 Neden ve veri            (kaynak, temizlik hunisi, konular, kotalar, sızıntı kontrolleri)
### N.2 Baseline ve devam kararı (kabul eşiği config'e baseline'dan ÖNCE yazılmış olmalı)
### N.3 Tanı turu ve kazanan ayar (adaylar, kural, doğrulama)
### N.4 Modeller (val tablosu: adım 0 / en iyi / son)
### N.5 Test (tek sefer; sistemler tablosu + K*/T* farkları + yönlendirici doğruluğu)
### N.6 Yorum                    (kanıtlanmış ≠ hipotez ayrımı; olumsuz sonuç açıkça)
+ §7'ye deneye özgü sınırlılıklar, §6'ya yeni sütun, Ek A'ya dosyalar, Ek C'ye sürüm satırı.
Kod: EXPERIMENT=<ad> anahtarı, results_<ad>/, models_<ad>/, data/processed_<ad>/, config.yaml → <ad>, compare_<ad>, test_<ad>.
```

## Ek C — Sürüm geçmişi

| Tarih | Değişiklik |
|---|---|
| 2026-12-17 | Grafikler eklendi (Şekil 1–4, `make_figures.py`) |
| 2026-12-17 | İlk taslak: ortak yöntem, Deney 1 özeti, Deney 2 (val + test) eksiksiz, karşılaştırma, sınırlılıklar, açık işler |
