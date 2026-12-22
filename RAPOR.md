# Contrastive Ensembles — Proje Raporu

> **Durum: taslak, canlı belge.** Deney 2 tamamlandı (test dahil). Deney 3: 3A ve 3B tamamlandı; **D3 testi 18 Aralık'ta tek sefer açıldı** (§5.8). **Deney 1 testi de 18 Aralık'ta tek sefer açıldı (§3.5): eğitimle artış kanıtlanamadı.** **19 Aralık: D3 genel modelinde lr 4e-5 kazancı yeni bir test bölmesinde doğrulandı (§5.10–5.11).** Yeni deney geldikçe bu belge güncellenir (bkz. §0).
> Son güncelleme: 19 Aralık 2026 · Ayrıntılı kronolojik kayıt: `yapilan-islemler.md` · Aşama tablosu: `proje-plani-asamalari.md` · Tüm sayılar/tohumlar/kurallar: `config.yaml`

---

## 0. Bu rapor nasıl okunur ve nasıl güncellenir (modül kuralları)

Rapor **modülerdir**: her deney kendi başına okunabilen bir bölümdür; ortak yöntem ayrı, karşılaştırma ve sınırlılıklar ayrı tutulur. Yeni bir deney eklemek mevcut bölümleri bozmaz.

| Modül | Bölüm | İçerik | Yeni deney geldiğinde |
|---|---|---|---|
| Özet | §1 | Kısa sonuç maddeleri + ödev şartları tablosu | Yeni satır/cümle eklenir |
| İlgili çalışmalar | (§1 ile §2 arası) | Yalnız başka çalışmalar ve kaynak listesi | Yeni kaynak eklenir |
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

Deney 1–2'nin `compare_*.json` alanları aynıdır (`sistemler`, `yonlendirici`, `karsilastirma`, `tek_uzman_kendi_konusunda`, `havuz`). Deney 3 çoklu tohum nedeniyle farklı adlar kullanır (`sistemler_tohum_ortalamasi`, `tohum_tablosu`, `birincil`, `betimsel`); §6'yı bir betikle üretmek isteyen bu farkı hesaba katmalıdır.

---

## 1. Özet

- **Ödev şartı (test başarısı artışı) Deney 2'de testte sağlandı.** Doktorsitesi verisiyle (3 tıbbi konu), zorunlu model `ytu-ce-cosmos/modernbert-tr-embed` ince ayarlandığında, test nDCG@10 baseline'a göre **+0,086 ile +0,116** arttı; tüm eşli bootstrap %95 aralıkları 0'ın üstünde ve üç konunun hepsinde geçerli.
- **Konu uzmanları ile tüm veriyle eğitilen genel model arasında üstünlük kanıtlanamadı** (uzman−genel +0,006, aralık 0'ı içeriyor; yönlendirmeli ensemble−genel −0,001). Uzman model, aynı boyutta karışık veriyle eğitilen kontrolden anlamlı biçimde iyi (+0,030); genel model de kontrolden iyi (+0,024). Basit skor-ortalaması ensemble genelden **kötü** (−0,024).
- **Deney 1 (MS MARCO-TR) val'de anlamlı kazanç üretmedi** (baseline zaten 0,937; en iyi kazanç +0,005, kural +0,01); bu yüzden veri değiştirilip Deney 2'ye geçildi. Deney 1'in testi 18 Aralık'ta açıldı: eğitilen hiçbir sistem baseline'dan ayrışmadı (genel−baseline +0,0019 [−0,0009, +0,0048]); bu, val'deki sonucu (kazanç kural eşiğinin altında) doğrulayan olumsuz sonuçtur (§3.5).
- **Deney 3 (val ve TEST; 18 Aralık):** Yeni 6 tıbbi konu ve 3 tohumla yapılan replikasyonda, **testte** de (3.000 soru) tüm veriyle eğitilen genel model konu uzmanlarından **anlamlı biçimde iyi** çıktı: oracle−genel −0,0098 [−0,017, −0,003] (Holm p = 0,006), yönlendirmeli ensemble−genel −0,0160 [−0,023, −0,009] (p = 0,0003); 3/3 tohumda aynı yön. Fark val'dekinden (−0,022 / −0,029) küçük, yön aynı. Yönlendirmeli+genel karışım (H3) testte genelden **anlamlı ama küçük** üstün: +0,0095 [+0,005, +0,014] (p = 0,0003; pratik marj 0,01 aşılmadı); val'de bu fark kanıtlanamamıştı (+0,0035). Ödev şartı D3 testinde de sağlandı: her eğitilen sistem baseline'ı geçti (+0,089…+0,134). Uzman, eşit boyutlu kontrolden iyi (+0,026; betimsel). Yani Deney 2'de kanıtlanamayan uzman−genel farkı, Deney 3'te genel model lehine çıktı (iki deney kontrollü karşılaştırma değildir).
- **Öğrenme hızı doğrulaması (19 Aralık, §5.10–5.11):** D3 genel modelinde lr 2e-5 yerine 4e-5, 4.000 yeni test sorusunda nDCG@10'u **+0,0113 [+0,0077, +0,0149]** artırdı (0,3004 → 0,3117; 3/3 tohum pozitif; 5 konu). Yalnız genel model için; uzman−genel karşılaştırmaları bu ayarla yapılmadı.

### Ödev şartları

| Şart | Durum | Kanıt |
|---|---|---|
| Eğitimler ≥ 2.000 soru üzerinde | ✅ Deney 2: uzman başına 2.000, genel 6.000, kontrol 2.000 · Deney 3: uzman başına 2.000, genel 12.000, kontrol 2.000 · Deney 1: uzman başına 2.500, genel 7.500 | `config.yaml` (`d2.n_train`, `data.n_train`) |
| Test ölçümü ≥ 500 soru | ✅ Deney 2: 1.500 (konu başına 500) · ✅ Deney 3: 3.000 (konu başına 500; 18 Aralık) · ✅ Deney 1: 1.500 (konu başına 500; 18 Aralık) | `compare_test.json` |
| Test başarısı artışı | ✅ Deney 2 · ✅ Deney 3 (her eğitilen sistem baseline'ı geçti, +0,089…+0,134) · ❌ Deney 1 (testte artış kanıtlanamadı: +0,000…+0,002, aralıklar 0'ı içeriyor; veri değişimi Deney 2'ye yol açtı) | §4.5, §5.8 |
| Olmuyorsa model/hiperparametre/veri değişimi | ✅ Deney 1'de hiperparametre ve kayıp (val'de) tüketildi → veri değişti (Deney 2); model zorunlu olduğu için değiştirilmedi | §3.4, §4.1 |
| Model: `ytu-ce-cosmos/modernbert-tr-embed` | ✅ (revizyon sabit: `855820e0…`) | `config.yaml → model` |
| Konu bazlı uzmanlar + tüm veriyle model + ensemble karşılaştırması | ✅ | §4.5, §5.8 |

---

## İlgili çalışmalar

Bu bölüm yalnız **başka çalışmaları** anlatır; bizim sonuçlarımız §3–§6'dadır. Tarama sistematik değildir (yaklaşık 10 web araması); burada olmayan bir çalışmanın var olmadığı anlamına gelmez. Sayılar kaynakların kendi kurulumlarında geçerlidir ve bu projedeki sayılarla doğrudan kıyaslanamaz. Köşeli ayraç okuma düzeyini gösterir: **[TAM]** tam metin, **[KISMİ]** metnin bir bölümü, **[ÖZET]** yalnız özet, **[KART]** model kartı (hakemli yayın değil). Ayrıntılı kartlar `benzer-calismalar.md` dosyasındadır.

**Geri getirmede uzman modeller ve yönlendirme.**
- *RouterRetriever* (Lee ve ark., arXiv 2409.02685) [TAM] [1]: donuk ortak kodlayıcı üzerinde alan başına LoRA uzman ve sorguyu benzerliğe göre uzmana yönlendirme. BEIR'in 7 test kümesinde ortalama nDCG@10: tek MS MARCO modeli 47,5; RouterRetriever 49,6; veri kümesi bilgisiyle "oracle" 50,9; sorgu bazında "oracle" 57,6. Alanlar ayrı veri kümeleridir.
- *DESIRE-ME* (Kasela ve ark., arXiv 2403.13468) [KISMİ] [2]: sorgu gömmesi üzerinde alan uzmanlarından oluşan karışım (MoE) katmanı; NQ, HotpotQA ve FEVER'da taban geri getiricilere göre nDCG@10 artışı bildirir (ör. NQ'da Contriever 0,498 → 0,559). Taban ve yöntemin eğitim ayarları aynı değildir.
- *SB-MoE* (Sokli ve ark., arXiv 2412.11864 [3] ve 2510.15683 [4]) [TAM]: tek bir MoE bloğu; küçük modellerde kazanç görülürken daha büyük modellerde azaldığını veya kaybolduğunu bildirir. İki makale aynı kurulum için farklı sayılar verir ve nedeni açıklanmaz.
- *EMAR* (Kasela ve ark., arXiv 2602.14960) [TAM] [5]: donuk geri getirici + alan adaptörleri + sınıflandırıcı yönlendirici; raporlanan tabloda EMAR, tek alan ince ayarıyla yaklaşık aynı, tüm veriyle eğitilen birleşik modelin biraz üzerindedir.

**Alan uyarlama ve eğitim verisinin alanı.**
- *GPL* (Wang ve ark., NAACL 2022) [KISMİ] [6]: etiketsiz hedef alanda soru üretimi, zor negatif madenciliği ve çapraz kodlayıcı etiketiyle uyarlama; BEIR'den 6 kümede ortalama nDCG@10 45,2 → 51,5.
- *Multi-CPR* (Long ve ark., SIGIR 2022) [KISMİ] [7]: üç Çince alanda, alan içi veriyle eğitilen geri getirici, başka bir genel alan verisiyle eğitilenden belirgin biçimde iyidir.

**Uzmanları ayrı eğitip birleştirme (dil modelleri, geri getirme değil).**
- *Branch-Train-Merge* [ÖZET] [8] ve *c-BTM* [ÖZET] [9]: alan ya da küme başına uzman dil modeli eğitip topluluk olarak birleştirir.
- *Branch-Train-MiX* [KISMİ] [10]: uzmanların ileri beslemeli katmanlarını MoE olarak birleştirir ve "genel" uzmanı da karışıma katar.

**Türkçe bağlam.**
- *TurkEmbed4Retrieval* (Ezerceli ve ark., SIU 2025) [TAM] [11]: Türkçe bir gömme modelinin MS-MARCO-TR ile geri getirme için ince ayarı.
- *TR-MTEB* (Baysan ve Güngör, EMNLP Findings 2025) [ÖZET] [12]: Türkçe gömme modelleri için kıyaslama.
- *`ytu-ce-cosmos/modernbert-tr-embed`* [KART] [13]: bu projede zorunlu model; 150M parametre, büyük bir öğretmen modelden damıtma ile eğitilmiştir; eğitim verileri arasında MS MARCO-TR vardır.

**Bu projeyle ilişki.** Okuduğumuz kaynaklar arasında, aynı veri tabanının konu dilimleriyle tam ince ayarlı uzmanlar eğitip bunları tüm veriyle eğitilen modelle ve topluluklarla karşılaştıran birebir bir tasarım bulamadık (bu bir arama bulgusudur, "yoktur" iddiası değildir). En yakın çalışmalar RouterRetriever ve EMAR'dır; ikisinde de uzmanlar küçük ek modüllerdir ve kurulum farklıdır.

**Kaynaklar**

1. <https://arxiv.org/abs/2409.02685>
2. <https://arxiv.org/abs/2403.13468>
3. <https://arxiv.org/abs/2412.11864>
4. <https://arxiv.org/abs/2510.15683>
5. <https://arxiv.org/abs/2602.14960>
6. <https://arxiv.org/abs/2112.07577>
7. <https://arxiv.org/abs/2203.03367>
8. <https://arxiv.org/abs/2208.03306>
9. <https://arxiv.org/abs/2303.14177>
10. <https://arxiv.org/abs/2403.07816>
11. <https://arxiv.org/abs/2511.07595>
12. <https://aclanthology.org/2025.findings-emnlp.471/>
13. <https://huggingface.co/ytu-ce-cosmos/modernbert-tr-embed>

---

## 2. Ortak yöntem (tüm deneyler)

**Sistemler.** `baseline` (eğitimsiz) · `general` (tüm konuların eğitim verisi) · konu başına bir `expert_<konu>` (yalnız kendi konusu; Deney 1–2'de 3, Deney 3'te 6 konu) · `control` (rastgele karışık, uzman boyutunda; veri miktarı karışıklığını ayırmak için) · `expert_oracle` (her soru kendi konusunun uzmanıyla; konu etiketi bilinir, üst sınır) · `ensemble_mean` (uzmanların kosinüs skoru ortalaması) · `ensemble_routed` (yönlendirici soru metninden uzman seçer).

**Yönlendirici.** Eğitim gerektirmez: *baz* modelle tüm *train* sorularının gömmesi alınır, konu başına ortalama (merkez) hesaplanır; soru, en yakın merkezin uzmanına gider. Val/test sorularını görmez.

**Ölçüm.** Ortak havuz = ilgili bölmenin tüm pasajları + 10.000 sabit çeldirici (val ve test çeldiricileri birbirinden ve train'den ayrık; sha256 ile doğrulanır). Her sorunun tek ilgili pasajı kendi pozitifidir. Sıra = 1 + (pozitiften yüksek skorlu pasaj sayısı), k = 10; Recall@10, MRR@10, nDCG@10 (ana ölçüt nDCG@10). Sorgu için sabit talimat öneki (`query_prompt`) kullanılır.

**Eğitim.** Deney 1 ve 2'de kayıp ve öğrenme hızı *tanı turuyla* val'de seçildi (kural: baseline'a göre kazanç ≥ +0,01; aday kümesi adım 0, düzenli adımlar ve son adım). Deney 3'te tanı turu yapılmadı, Deney 2'nin kazanan ayarı kullanıldı; öğrenme hızı/epoch taraması sonradan ayrı bir ön kayıtla yapıldı (§5.10–5.11). Checkpoint yalnız eğitilmiş adımlar (>0) arasından, ilgili val nDCG@10'una göre seçilir; adım 0 ve son adım kayıtlıdır. Colab A100.

**İstatistik.** Standart hata soru bazlı; sistemler arası fark: **eşli bootstrap** (10.000 yeniden örnekleme, tohum 42, %95 yüzdelik aralığı; fark = A − B, nDCG@10). Yorum kuralı: yalnız aralığı 0'ı dışlayan fark "fark var"; aksi halde "fark kanıtlanamadı". Deney 1–2'de yön hipotezi önceden yazılmadı ve çoklu karşılaştırma düzeltmesi **yoktur** → sonuçlar açıklayıcıdır. Deney 3'te H1–H3 sonuçtan önce yazıldı ve Holm düzeltmesi uygulandı (iki yönlü p; pratik marj 0,01); diğer karşılaştırmalar düzeltmesiz/betimseldir.

**Çalışma kuralları (önceden kayıt).**
1. Önce böl, sonra etiketle. Test; ayar, eşik, checkpoint seçimi için hiç kullanılmaz; yalnız en sonda, tek seferde, kullanıcı onayıyla açılır. Açıldıktan sonra hiçbir şey değiştirilmez.
2. Kurallar/eşikler/planlar sonuç görülmeden `config.yaml`'a yazılır (yalnız ekleme; her aşamadan önce config yedeği `results/config_*_oncesi.yaml`).
3. Sonuç uydurulmaz; kota dolmazsa sayılar sessizce düşürülmez; olumsuz sonuç olduğu gibi raporlanır.
4. Sağlık verisi (Deney 2 ve 3) için rapora/günlüğe soru-cevap **metni** konmaz, yalnız toplu sayılar.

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
Hiçbir aday kural eşiğini geçmediği için beş model, en az zarar veren ayarla eğitildi (zor negatifli ContrastiveLoss, lr 1e-6, 3 epoch). Val kazancı en iyi adımda +0,0013…+0,0050 (standart hata düzeyi), son adımda dört modelde düşüş (beşincisinde değişim yok). Ödev "test başarısı artmalı; olmazsa model/hiperparametre/veri değiştir" dediği ve model zorunlu olduğu için hiperparametre ve kayıp val'de tüketildikten sonra **veri değiştirildi → Deney 2**.
### 3.5 Test (tek sefer; 18 Aralık 2026; kullanıcı onayı: "Evet, Deney 1")
Plan `config.yaml → test_d1` içine testten önce yazıldı (Deney 2 ile aynı sistemler, K1–K8/T1–T4, eşli bootstrap; düzeltme yok, yön hipotezi yok). Betik `compare_test_d1.py` (Colab, 240 sn), çıktı `results/compare_test_d1.json`. Modeller: Seçenek B ile eğitilen 5 model (checkpoint val'e göre). Havuz 12.951 pasaj (1.500 test sorusu + 10.000 çeldirici; sha256 doğrulandı). Test sonucuna bakılarak hiçbir şey değiştirilmedi. Yönlendirici doğruluğu **0,967** (teknoloji 0,976 · yemek 0,964 · coğrafya 0,960).

| Sistem | nDCG@10 (SE) | Recall@10 | MRR@10 | teknoloji | yemek-beslenme | coğrafya-seyahat |
|---|---|---|---|---|---|---|
| baseline | 0,9196 (0,0054) | 0,977 | 0,901 | 0,933 | 0,900 | 0,925 |
| general | 0,9215 (0,0053) | 0,979 | 0,902 | 0,937 | 0,900 | 0,928 |
| control | 0,9216 (0,0053) | 0,979 | 0,902 | 0,937 | 0,899 | 0,929 |
| expert_oracle | 0,9200 (0,0054) | 0,979 | 0,901 | 0,934 | 0,897 | 0,929 |
| ensemble_mean | 0,9223 (0,0053) | 0,981 | 0,903 | 0,936 | 0,901 | 0,930 |
| ensemble_routed | 0,9203 (0,0054) | 0,979 | 0,901 | 0,935 | 0,897 | 0,929 |

**Eşli bootstrap farkları (nDCG@10, A − B, %95 aralık; düzeltmesiz, açıklayıcı).**

| # | Karşılaştırma | Fark | Aralık | Sonuç |
|---|---|---|---|---|
| T1=K5 | general − baseline | +0,0019 | [−0,0009, +0,0048] | kanıtlanamadı |
| T2 | control − baseline | +0,0019 | [−0,0008, +0,0048] | kanıtlanamadı |
| T3 | expert_oracle − baseline | +0,0004 | [−0,0028, +0,0037] | kanıtlanamadı |
| T4 | ensemble_routed − baseline | +0,0007 | [−0,0025, +0,0040] | kanıtlanamadı |
| K1 | expert_oracle − general | −0,0015 | [−0,0037, +0,0007] | kanıtlanamadı |
| K2 | expert_oracle − control | −0,0015 | [−0,0037, +0,0007] | kanıtlanamadı |
| K3 | ensemble_mean − general | +0,0008 | [−0,0007, +0,0023] | kanıtlanamadı |
| K4 | ensemble_routed − general | −0,0012 | [−0,0034, +0,0009] | kanıtlanamadı |
| K6 | general − control | −0,0000 | [−0,0008, +0,0007] | kanıtlanamadı |
| K7 | ensemble_mean − expert_oracle | +0,0023 | [+0,0001, +0,0045] | fark var (düzeltmesiz; çok küçük) |
| K8 | ensemble_routed − expert_oracle | +0,0002 | [+0,0000, +0,0007] | kanıtlanamadı |

Konu bazında (düzeltmesiz) hiçbir karşılaştırmada aralık 0'ı dışlamadı.

**Yorum.**
1. **Ödev şartı (test başarısı artışı) Deney 1'de sağlanmadı [ölçüldü].** Eğitilen hiçbir sistem baseline'dan ayrışmadı; en büyük nokta tahmini +0,0019 (yaklaşık 0,2 puan) ve aralık 0'ı içeriyor. Bu, val'de görülen kural-altı kazancın (+0,001…+0,005; en iyi adım seçimiyle iyimser) testte de doğrulanması anlamına gelir; Deney 2'ye geçiş kararı (§3.4) test açısından da yerindeymiş.
2. **Sistemler arasında pratik fark yok [ölçüldü].** Tüm sistemler 0,9196–0,9223 aralığında, yani ≈0,003 genişlikte ve standart hata (0,005) altında. Uzman−genel (−0,0015), yönlendirmeli−genel (−0,0012), genel−kontrol (≈0) kanıtlanamadı. Tek "fark var" çıkan K7 (+0,0023, alt sınır +0,0001) 11 düzeltmesiz karşılaştırmadan biridir (α = 0,05 ile ≈0,5 yanlış pozitif beklenir) ve pratik olarak anlamsızdır; yorumlanmamalı.
3. **Tavan etkisi [hipotez].** Baseline zaten 0,92 (Recall@10 0,977); iyileşecek alan çok dar. Val'deki 0,937'den testte 0,920'ye düşüş farklı soru kümelerinden kaynaklanır, bir kıyas değildir. Baz modelin eğitim verileri arasında MS MARCO-TR bulunması (model kartı) §3.6'daki açıklamayı destekler ama bu test edilmedi.
4. **Yönlendirici doğruluğu 0,967 iyimser olabilir [hipotez]:** konu etiketleri anahtar kelimeyle üretildi, yönlendirici de soru metnine bakıyor (§7). Bu yüzden Deney 1'in yönlendirmeli ensemble sonucu Deney 2–3'ün gerçekçi etiketleriyle kıyaslanmamalı.
5. **Kapsam:** Bu sonuç "bu veri, bu ayar (zor negatifli ContrastiveLoss, lr 1e-6; en az zarar veren seçenek) ve bu model" içindir; uzman/genel karşılaştırması burada tavan nedeniyle bilgilendirici değildir, bilgilendirici olanlar Deney 2–3'tür.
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

## 5. Deney 3 — Replikasyon ve sağlamlaştırma (doktorsitesi, yeni 6 konu, 3 tohum)

> **Durum: validation ve TEST tamamlandı.** §5.1–5.7 val sayılarıdır; **test sonuçları §5.8'dedir** (test 18 Aralık'ta kullanıcı onayıyla tek sefer açıldı; ön kayıtlı H1–H3 aynen uygulandı).

### 5.1 Neden ve kurgu
Deney 2'nin "uzman−genel kanıtlanamadı" sonucu üç zayıflıkla geliyordu: tek tohum, düzeltmesiz çoklu karşılaştırma, ve ensemble'ın nasıl kurulduğuna dair tek seçenek. Deney 3 bunları ikiye bölerek ele alır:
- **3A (eğitimsiz birleştirme, val):** D2'nin mevcut modelleriyle 10 birleştirme varyantı denendi (z-skor, yumuşak yönlendirme, top-2, genel modelle karışım, ağırlık ortalaması). Yeni eğitim yok.
- **3B (yeni veri + 3 tohum):** D2 konularından ayrık 6 konu; her konu için 2.000/300/500 (eğitim/val/test) soru; her model 3 tohumla (42, 43, 44) eğitildi → 24 model. Birincil hipotezler ve düzeltme **sonuçtan önce** `config.yaml → compare_d3` içine yazıldı.

### 5.2 Veri (3B)
- **Kaynak ve temizlik:** D2 ile aynı kaynak ve aynı temizlik kuralları; 187.632 ham satırdan 105.998 temiz satır. D2'nin dört konu ailesi (kadın-doğum, beyin-sinir, psikiyatri, psikoloji; 36.137 satır) tamamen çıkarıldı → 69.861 temiz satır kaldı.
- **Konu seçimi (kural: ≥ 3.500 temiz satır):** dahiliye (12.012), çocuk sağlığı (9.870), ortopedi (6.061), üroloji (5.897), genel cerrahi (5.362), fiziksel tıp (3.584). Eşiği geçen tam 6 aile vardı; KBB (2.987) ve diğerleri eşik altında kaldı. Konu listesi veri bölünmeden önce config'e yazıldı.
- **Bölme:** önce test → val → eğitim, cevap grubuna göre; sonra etiketleme. 13 sızıntı kontrolünün hepsi 0. Değerlendirme havuzu = bölmenin pasajları + 10.000 sabit çeldirici (val ve test için ayrı, ayrık kümeler; sha256 doğrulandı). Genel modelin eğitim verisi 12.000 soru (6 × 2.000).
- **Zor negatifler:** ilk madencilikte pencere (top-100) dar kaldı ve yedek yöntemle seçim %84,8'e çıktı (hedef ≤ %20); sonuç görülmeden, ön kayıtlı kural gereği pencere tüm derleme (20.000) olarak genişletildi ve belgelendi (`hardneg_d3_degisiklik1`): yedek oranı %0. Seçilen negatifler "pozitiften en az 0,05 düşük skorlu en yakın pasaj"dır; sıra medyanı 2.151 (yani en zor karıştırıcılar değil, kalibre edilmiş negatifler). Yanlış negatif riski D2'den düşük olabilir ama ölçülmedi.
- **Bilinen sınırlar:** dahiliye (8) ve çocuk sağlığı (12 alt uzmanlık) heterojen; bazı konular birbirine yakın; fiziksel tıpta ek derlem 783 pasajla sınırlı.

### 5.3 Baseline ve devam kararı
Val baseline nDCG@10 = **0,1759** (SE 0,0079; Recall@10 0,254; MRR@10 0,152). Kabul eşiği (≤ 0,85) baseline'dan önce yazılmıştı; geçildi, devam edildi. (D2 val baseline'ı 0,222'ydi; D3 havuzu daha zor, karşılaştırma yalnız betimsel.)

### 5.4 3A — eğitimsiz birleştirme (D2 modelleri, val 900 soru)
nDCG@10: genel 0,346 · oracle 0,3475 · skor-ortalaması 0,310 · yönlendirmeli 0,347 · z-skorlu ortalama 0,311 · yumuşak yönlendirme 0,332…0,347 · top-2 0,328 · ağırlık ortalaması 0,307 · **yönlendirmeli+genel (0,5/0,5) 0,3565**. Yönlendirici doğruluğu 0,927; ilk iki adayda doğru konu 0,990. Yönlendirmeli+genel, genelden +0,0105 [+0,0025, +0,0185] iyiydi. **Uyarı:** bu varyant 10 aday arasından val'de seçildi, sonuç iyimserdir; kanıt yeni veride aranacaktı ve 3B'de H3 olarak önceden kaydedildi. Ayrıca z-skor ve yumuşak yönlendirme skor-ortalamasının zayıflığını gidermedi (konu dışı uzmanların gürültü eklediği hipotezi korunuyor; test edilmedi).

### 5.5 Modeller (3B, val; kendi kümelerinde; en iyi adım, 3 tohum)
Ayar D2'nin kazanan ayarıyla aynı (MNRL, ölçek 20, lr 2e-5, 3 epoch, batch 32, zor negatif); tanı turu yapılmadı. İlk uygulamada tohumun eğitim sırasını değiştirmediği bir kütüphane sorunu bulundu (sampler tohumu iletilmiyordu: s42 ve s43 birebir aynı çıktı); düzeltildi (sampler tohumu = tohum − 42, böylece s42 sonuçları değişmeden geçerli kaldı) ve s43/s44 yeniden eğitildi. Hiçbir modelde en iyi adım 0 değil; hepsinde kazanç pozitif.

| Model | Adım 0 | s42 | s43 | s44 | Ortalama | SD |
|---|---|---|---|---|---|---|
| uzman: dahiliye | 0,201 | 0,308 | 0,307 | 0,318 | 0,311 | 0,0059 |
| uzman: çocuk sağlığı | 0,218 | 0,312 | 0,316 | 0,315 | 0,314 | 0,0020 |
| uzman: ortopedi | 0,156 | 0,241 | 0,239 | 0,232 | 0,237 | 0,0044 |
| uzman: üroloji | 0,223 | 0,282 | 0,286 | 0,287 | 0,285 | 0,0028 |
| uzman: genel cerrahi | 0,163 | 0,288 | 0,285 | 0,288 | 0,287 | 0,0016 |
| uzman: fiziksel tıp | 0,130 | 0,276 | 0,273 | 0,268 | 0,273 | 0,0042 |
| genel (12.000) | 0,182 | 0,310 | 0,308 | 0,313 | 0,310 | 0,0021 |
| kontrol (2.000, karışık) | 0,182 | 0,263 | 0,266 | 0,264 | 0,264 | 0,0015 |

Uzmanlar kendi konularının val'inde (300 soru), genel ve kontrol 6 konunun karışık val'inde (1.800 soru) ölçüldü; sütunlar birbiriyle doğrudan kıyaslanamaz. Tohumlar arası standart sapma ≈ 0,002–0,006.

### 5.6 Sistem karşılaştırması (val; ortak havuz 11.784 pasaj, 1.800 soru)
Soru başına nDCG@10 üç tohum üzerinden ortalandı; topluluklar tohum içinde kuruldu. Yönlendirici doğruluğu **0,756** (D2: 0,927; konu bazında 0,647 dahiliye … 0,883 çocuk sağlığı).

| Sistem | nDCG@10 (SE) | Recall@10 | MRR@10 |
|---|---|---|---|
| baseline | 0,1759 (0,0079) | 0,254 | 0,152 |
| kontrol | 0,2636 (0,0088) | 0,380 | 0,228 |
| ensemble: skor ortalaması | 0,2761 (0,0091) | 0,392 | 0,240 |
| ensemble: yönlendirmeli | 0,2780 (0,0090) | 0,394 | 0,242 |
| uzman (oracle) | 0,2843 (0,0091) | 0,404 | 0,248 |
| genel (12.000) | 0,3065 (0,0091) | 0,439 | 0,266 |
| yönlendirmeli + genel (0,5/0,5) | 0,3099 (0,0093) | 0,440 | 0,270 |

**Birincil hipotezler** (eşli bootstrap 10.000, iki yönlü p, Holm, α = 0,05; pratik marj 0,01):

| | Karşılaştırma | Fark (nDCG@10) | %95 aralık | p (Holm) | Sonuç |
|---|---|---|---|---|---|
| H1 | uzman(oracle) − genel | −0,0221 | [−0,0317, −0,0127] | 0,0003 | genel anlamlı üstün; 3/3 tohumda aynı yön |
| H2 | ensemble yönlendirmeli − genel | −0,0285 | [−0,0378, −0,0194] | 0,0003 | genel anlamlı üstün; 3/3 tohum |
| H3 | yönlendirmeli+genel − genel | +0,0035 | [−0,0021, +0,0089] | 0,224 | kanıtlanamadı (marj 0,01 aşılmadı) |

**Betimsel (düzeltmesiz):** uzman(oracle)−kontrol +0,0207 [+0,0131, +0,0285]; genel−kontrol +0,0429 [+0,0334, +0,0526]; genel−baseline +0,1305; yönlendirmeli+genel−yönlendirmeli +0,0320; yönlendirmeli+genel−oracle +0,0256; skor-ortalaması−genel −0,0304. Konu bazlı aralıklar betimseldir: H1'de 6 konunun 4'ünde aralık genel lehine (0'ın altında), 2'sinde (dahiliye, fiziksel tıp) 0'ı kapsıyor; H2'de 6 konunun hepsinde genel lehine.

![Şekil 5](figures_d3/f1_d3_val_sistemler.png)
*Şekil 5. Deney 3 val: sistem başına nDCG@10 (koyu nokta 3 tohum ortalaması, açık noktalar tek tohumlar).*

![Şekil 6](figures_d3/f2_d3_val_farklar.png)
*Şekil 6. Deney 3 val: birincil (H1–H3) ve seçili betimsel farklar, %95 eşli bootstrap aralığı.*

### 5.7 Yorum (kanıtlanmış ≠ hipotez)
**Kanıtlanmış (val, ön kayıtlı):** (1) Bu veri ve ayarda konu uzmanları, oracle yönlendirmeyle bile genel modelden daha kötü (−0,022); yönlendirmeli ensemble de (−0,029). (2) Genel modelle karışım genelden ayrışmıyor; 3A'daki val sinyali yeni veride tekrarlanmadı. (3) Tüm eğitilmiş sistemler baseline'ı +0,09…+0,13 geçiyor.
**Betimsel gözlem:** eşit veri miktarında (2.000) konu uzmanlığı karışık eğitimden iyi (+0,021); genel model kontrolden +0,043 iyi. Genel modelin avantajının ne kadarı 6 kat veriden, ne kadarı tüm konuların pasajlarını görmesinden geliyor, bu tasarımla ayrıştırılamaz.
**Hipotezler (test edilmedi):** (a) konu etiketi D3'te daha az tutarlı (dahiliye 8, çocuk sağlığı 12 alt uzmanlık; konular yakın; yönlendirici doğruluğu 0,756); (b) uzman yalnız kendi konusunun pasajlarını görerek eğitildi, havuzda altı konunun pasajı ve çeldiriciler var (dağılım kayması); (c) D3'ün kalibre edilmiş zor negatifleri D2'dekinden farklı bir öğrenme sinyali verdi; (d) D3 havuzu daha zor (baseline 0,176 / 0,222), mutlak sayılar D2 ile kıyaslanamaz.
**Olumsuz sonuç:** "Konu uzmanları genelden iyi" beklentisi D3'te desteklenmedi; sonuç olumsuz ve öyle raporlanıyor. D2 ile D3 arasındaki fark kontrollü bir karşılaştırma değildir (veri, konular, havuz, zor negatif yöntemi ve tohum sayısı birlikte değişti).
**Sonraki adım (güncel):** test yapıldı, bkz. §5.8. H1–H3 için val'de yeni ayar denenmedi. Sonradan yalnız genel model için öğrenme hızı/epoch taraması ve yeni bir test bölmesinde doğrulaması yapıldı (§5.10–5.11).

### 5.8 TEST sonuçları (tek sefer; 18 Aralık 2026; kullanıcı onayı: "D3 testini şimdi tek sefer açmanı onaylıyorum")
Test, `compare_d3` ön kaydının **değiştirilmeden** uygulanmasıdır (`config.yaml → test_d3`; onay metni testten önce yazıldı). Betik `compare_test_d3.py`, çıktı `results_d3/compare_test.json` (1.306 sn, Colab). Havuz: 12.990 benzersiz pasaj (3.000 test sorusu + 10.000 çeldirici; sha256 doğrulandı), 3 tohum × 8 model, soru başına nDCG@10 tohumlar üzerinden ortalandı. Test sonucuna bakılarak hiçbir ayar, hipotez, ağırlık ya da checkpoint değiştirilmedi. Yönlendirici doğruluğu **0,746** (val 0,756; konu bazında 0,660 dahiliye … 0,888 çocuk sağlığı).

| Sistem | nDCG@10 (SE) | Recall@10 | MRR@10 |
|---|---|---|---|
| baseline | 0,1702 (0,0060) | 0,246 | 0,147 |
| kontrol | 0,2594 (0,0067) | 0,377 | 0,223 |
| ensemble: skor ortalaması | 0,2681 (0,0069) | 0,390 | 0,231 |
| ensemble: yönlendirmeli | 0,2787 (0,0070) | 0,397 | 0,242 |
| uzman (oracle) | 0,2849 (0,0071) | 0,403 | 0,248 |
| genel (12.000) | 0,2947 (0,0069) | 0,425 | 0,254 |
| yönlendirmeli + genel (0,5/0,5) | 0,3041 (0,0071) | 0,431 | 0,265 |

**Birincil hipotezler** (eşli bootstrap 10.000, iki yönlü p, Holm, α = 0,05; pratik marj 0,01):

| | Karşılaştırma | Fark (nDCG@10) | %95 aralık | p (Holm) | Sonuç |
|---|---|---|---|---|---|
| H1 | uzman(oracle) − genel | −0,0098 | [−0,0170, −0,0028] | 0,0058 | genel anlamlı üstün; 3/3 tohumda aynı yön (−0,008…−0,013) |
| H2 | ensemble yönlendirmeli − genel | −0,0160 | [−0,0232, −0,0092] | 0,0003 | genel anlamlı üstün; 3/3 tohum (−0,013…−0,021) |
| H3 | yönlendirmeli+genel − genel | +0,0095 | [+0,0050, +0,0138] | 0,0003 | anlamlı (Holm) fakat fark 0,01 pratik marjının altında (nokta 0,0095; alt sınır 0,005); 3/3 tohumda aynı yön (+0,008…+0,012) |

**Betimsel (düzeltmesiz):** uzman(oracle)−kontrol +0,0255 [+0,0194, +0,0316]; genel−kontrol +0,0353 [+0,0280, +0,0428]; genel−baseline +0,1244 [+0,1125, +0,1362]; kontrol−baseline +0,0891 [+0,0792, +0,0993]; uzman(oracle)−baseline +0,1146 [+0,1032, +0,1262]; yönlendirmeli ens.−baseline +0,1084 [+0,0971, +0,1198]; yönlendirmeli+genel−baseline +0,1339 [+0,1223, +0,1454]; skor-ortalaması−genel −0,0266 [−0,0337, −0,0195]; yönlendirmeli+genel−yönlendirmeli +0,0255 [+0,0211, +0,0300]; yönlendirmeli+genel−oracle +0,0193 [+0,0142, +0,0244]; yönlendirmeli ens.−oracle −0,0062 [−0,0098, −0,0028].

**Konu bazında (düzeltmesiz, betimsel):** H1'de yalnız üroloji aralığı 0'ın altında (−0,020 [−0,036, −0,005]); fiziksel tıpta üst sınır +0,000. H2'de üroloji, genel cerrahi ve fiziksel tıp aralıkları 0'ın altında; diğer üçünde 0'ı içeriyor. H3'te yalnız dahiliye (+0,014 [+0,002, +0,025]) ve çocuk sağlığı (+0,018 [+0,007, +0,029]) aralıkları 0'ın üstünde; diğerlerinde 0'ı içeriyor.

![Şekil 7](figures_d3/f3_d3_test_sistemler.png)
*Şekil 7. Deney 3 TEST: sistem başına nDCG@10 (3 tohum ortalaması; açık noktalar tek tohumlar).*

![Şekil 8](figures_d3/f4_d3_test_farklar.png)
*Şekil 8. Deney 3 TEST: birincil (H1–H3) ve seçili betimsel farklar, %95 eşli bootstrap aralığı.*

**Kanıtlanmış (test, ön kayıtlı; kapsam: bu veri, bu 6 konu, bu ayar):**
1. **Eğitim kazancı (ödev şartı) D3 testinde de sağlandı:** her eğitilen sistem baseline'ı geçti (kontrol +0,089 … yönlendirmeli+genel +0,134; tüm aralıklar 0'ın üstünde).
2. **H1 ve H2 val'deki yönü doğruladı:** konu uzmanları (oracle yönlendirmeyle bile) ve yönlendirmeli ensemble genel modelin **altında** (−0,010 ve −0,016; Holm p = 0,006 ve 0,0003; 3/3 tohumda aynı yön). Fark val'dekinden küçük (val −0,022 / −0,029), yön aynı.
3. **H3 testte anlamlı çıktı, val'de değildi:** yönlendirmeli+genel, genelin +0,0095 üstünde (aralık [+0,0050, +0,0138], Holm p = 0,0003, 3/3 tohumda aynı yön). Ancak nokta tahmini ön kayıtlı pratik marjın (0,01) altında; yani "istatistiksel olarak ayrışıyor, etki küçük". Val'de aynı karşılaştırma +0,0035 ile kanıtlanamamıştı; test aralığı ([+0,005, +0,014]) val aralığıyla ([−0,002, +0,009]) kısmen örtüşüyor.
**Betimsel gözlem:** eşit veri miktarında (2.000) uzmanlık kontrolden iyi (+0,026); genel model kontrolden +0,035 iyi, yani veri miktarı etkisi (6×) uzmanlık etkisinden büyük görünüyor. Skor-ortalaması ensemble genelin −0,027 altında. Karışımın (yönlendirmeli+genel) tek başına yönlendirmeli ensemble'dan +0,026 iyi olması karışımdaki genel modelin katkısını gösteriyor.
**Hipotezler (test edilmedi):** (a) H3'teki küçük kazanç uzman ve genel modelin farklı hata yapmasından (tamamlayıcılık) kaynaklanıyor olabilir; (b) H1/H2 farkının val'e göre küçülmesi val'deki "en iyi adım" seçiminin genel model lehine iyimserliğinden ya da val–test örnekleme farkından gelebilir; bunlar ayrıştırılmadı; (c) §5.7'deki nedenler (veri miktarı, konu heterojenliği, yönlendirme hatası, dağılım kayması) test sonucuyla çözülmedi.
**Sınırlılıklar:** tohum varyansı aralığa girmiyor (tohum tablosu: genel .292/.294/.298; oracle .284/.285/.285; yönlendirmeli+genel .304/.303/.306); konu bazlı aralıklar ve betimsel çiftler düzeltmesiz; H3 pratik marjı aşmıyor; tek kaynak site, tek veri kümesi. Test bir kez açıldı ve bu sonuçla yeni ayar yapılmayacak; yeni deney yeni bölme ve yeni ön kayıt gerektirir.

### 5.9 Test sonuçlarının yorumu ve açıklamaları (Deney 3)
Bu bölüm sayıların ne anlama geldiğini açıklar. Her ifade **[ölçüldü]**, **[betimsel]** (ölçüldü ama düzeltmesiz/kontrolsüz) veya **[hipotez]** (test edilmedi) olarak işaretlidir.

**1. Genel tablo (sade anlatım).** Altı yeni konuda, modelin hiç eğitilmemiş hâli nDCG@10 = 0,170 verirken eğitilen her sistem 0,259–0,304 aralığına çıktı. Yani ince ayar, ödevin istediği test başarısı artışını sağladı **[ölçüldü]**. Asıl soru "uzmanlar genel modelden iyi mi?" idi. Cevap bu veri ve ayarda **hayır**: genel model, her soruyu doğru uzmana verseniz bile (oracle) uzmanlardan 0,010; gerçekçi yönlendirmeyle (ensemble) 0,016 puan daha iyi **[ölçüldü: H1, H2]**. Uzmanları genel modelle ortalamak ise genelden 0,0095 puan daha iyi **[ölçüldü: H3]**.

**2. H1 ve H2 — uzmanlar neden genelin altında? [hipotez]** Ölçtüğümüz şey farkın varlığıdır, nedeni değil. Olası nedenler (hiçbiri ayrıştırılmadı):
- *Veri miktarı:* her uzman 2.000, genel model 12.000 soruyla eğitildi (6 kat). Kontrol modeli (karışık 2.000) uzmanlardan 0,026 düşük, genel modelden 0,035 düşük **[betimsel]**. Yani aynı veri miktarında konuya özel eğitim yardımcı olmuş, ama 6 kat fazla veri bundan daha çok yardımcı olmuş görünüyor. Bu bir sıralama gözlemidir; "uzmanlık etkisi" ile "veri etkisi"nin kesin ayrımı değildir.
- *Konu sınırı bulanık:* dahiliye (8) ve çocuk sağlığı (12) çok alt uzmanlıklı; "konu" etiketi içerik olarak temiz bir bölme olmayabilir.
- *Yönlendirme hatası:* yönlendirici doğruluğu 0,746. Oracle ile yönlendirmeli ensemble arasındaki fark 0,006 puan **[ölçüldü]**; yani genel-uzman farkının asıl kısmı (0,010) yönlendirme hatasıyla açıklanamaz.
- *Dağılım kayması:* uzman yalnız kendi konusunun pasajlarını görerek eğitildi, değerlendirme havuzu altı konunun pasajlarını ve çeldiricileri içeriyor.
- *"Aşırı uyum" açıklaması desteklenmiyor:* uzmanların eğitim-doğrulama eğrilerinde val kazancı pozitifti ve en iyi checkpoint val ile seçildi; aşırı uyumu ayrıca ölçmedik. Bu yüzden "uzmanlar aşırı uyum yaptı" demiyoruz; yalnız "veri az olduğu için genel modelin gerisinde kaldı olabilir" diyebiliriz.

**3. H1/H2 farkı val'e göre neden küçüldü? [hipotez]** Val'de −0,022/−0,029, testte −0,010/−0,016. Genel modelin nDCG'si val'den teste 0,3065→0,2947 düşerken oracle 0,2843→0,2849 pratikte aynı kaldı **[ölçüldü]**. Olası bir neden, genel modelin val'de en iyi checkpoint seçiminden daha çok iyimserlik taşımasıdır; ama bu ayrıştırılmadı, val–test örnekleme farkı da olabilir. Yön ve anlamlılık her iki bölmede aynıdır **[ölçüldü]**.

**4. H3 — karışım neden genelden biraz iyi? [hipotez]** Ölçülen: yönlendirmeli+genel genelden +0,0095 [+0,0050, +0,0138], Holm p = 0,0003, üç tohumda da aynı yön (+0,0116, +0,0092, +0,0076) **[ölçüldü]**. Bu fark göreli olarak yaklaşık %3 (0,0095/0,2947) ve ön kayıtlı 0,01'lik pratik marjın altındadır: "gerçek ama küçük". Olası açıklama, iki modelin skorlarını ortalamanın hata türlerini dengelemesidir (tamamlayıcılık). **Bu açıklamayı destekleyen bir kontrol yapmadık:** kazanç uzmanlıktan mı, yoksa herhangi iki farklı modeli ortalamanın genel etkisinden mi geliyor, ayrıştırılmadı (ör. genel + kontrol ya da genel + ikinci tohumlu genel ortalaması ölçülmedi). Konu bazında (düzeltmesiz) kazanç yalnız dahiliye (+0,014) ve çocuk sağlığında (+0,018) 0'ın üstünde; üroloji (+0,001), genel cerrahi (+0,009) ve fiziksel tıp (+0,006) gibi uzmanın genelin daha çok gerisinde kaldığı konularda aralıklar 0'ı içeriyor, yani karışım genel modelden ayrışmıyor **[betimsel]**. Altı konu düzeltmesiz bakıldığı için bu konu bazlı örüntü kesin sayılmamalıdır.

**5. Val ile test arasında H3.** Val'de H3 kanıtlanamamıştı (+0,0035 [−0,0021, +0,0089]), testte anlamlı çıktı. İki aralık kısmen örtüşüyor; test n = 3.000 olduğu için daha dar. Değerlendirmemiz: H3 için kanıt **tutarlı ama zayıf**; yön her iki bölmede pozitif, büyüklük küçük, val tek başına sonucu doğrulamıyordu. H3 ön kayıtlı ve test tazeydi (3A'daki iyimser seçim D2 val'inde yapılmıştı; D3 testi bu seçimden bağımsızdır).

**6. Pratik anlam.** En yüksek nDCG@10, Recall@10 ve MRR@10 değerleri yönlendirmeli+genel sistemindedir **[ölçüldü]**. Ancak bu sistem sorgu tarafında üç kodlama (genel model, seçilen uzman, yönlendirici için baz model) ve belge tarafında yedi ayrı gömme indeksi (genel + altı uzman) gerektirir, genel model ise tek kodlama ve tek indeks ister **[hesap]**; kazanç %3 düzeyinde. Bu maliyet-kazanç dengesi ölçülmedi (gecikme/bellek analizi yapılmadı). Yalnız uzman kullanmak (oracle veya yönlendirmeli ensemble) baseline'ı büyük farkla geçer (+0,115 / +0,108) ama genel modelin altında kalır; "başarısız" değil, "genel modelden daha az iyi"dir.

**7. Ödev açısından sonuç.** (a) Eğitim ≥ 2.000 soru, test ≥ 500 soru (3.000) ve test başarısı artışı şartları D3'te sağlandı. (b) "Uzman + genel + ensemble karşılaştırması" yapıldı; uzmanların genelden iyi olduğu **desteklenmedi**, bu olumsuz sonuç ve bunun olası nedenleri açıkça raporlandı. (c) Model sabit kaldı.

**7b. Epoch sayısı değişirse kazanç olur mu? (val öğrenme eğrilerinden, yeni eğitim yapılmadan; 19 Aralık).** Kayıtlı D3 val geçmişine göre (adım adım nDCG@10, 3 tohum) genel modelin val nDCG'si yaklaşık 1,5. epoch'tan sonra düzleşiyor (≈0,303–0,313 aralığında dalgalanıyor; en iyi adım s42/s43'te son adım, s44'te adım 678/1125). Uzmanlar ve kontrol modeli en iyi değerlerine 1–1,5 epoch civarında ulaşıp sonra hafif düşüyor veya yatay gidiyor (ör. kontrol: 0,263–0,266 → 0,255–0,260). **[betimsel]** Yani 3 epoch'un ötesine geçmenin belirgin bir kazanç getireceğine dair işaret yok; fakat öğrenme hızı çizelgesi epoch sayısına bağlı olduğundan, bu eğriler farklı bir epoch sayısıyla (ör. 5–6) eğitimin sonucunu kesin öngörmez **[hipotez]**. Epoch taraması yapılırsa yeni, ön kayıtlı bir tasarım gerekir; D3 testi bu karar için kullanılamaz. **Güncelleme:** tarama yapıldı (§5.10); daha fazla epoch kazanç getirmedi, daha yüksek öğrenme hızı getirdi.

**8. Bu yorumlarda dikkat edilecek ifadeler.** "Net kazanç", "en güvenilir", "aşırı uyum", "uzman kaybı genel modelle absorbe edildi" gibi güçlü ifadeler elimizdeki ölçümle desteklenmiyor; yerine "küçük ama anlamlı", "tutarlı yönde", "olası neden" kullanılmalıdır. Tohum varyansı bootstrap aralığına girmez, konu bazlı sonuçlar düzeltmesizdir ve tek kaynak site/tek veri kümesi söz konusudur (§5.8 sınırlılıklar).

### 5.10 Epoch / öğrenme hızı taraması (Deney 3, yalnız genel model; 19 Aralık 2026; VAL — test kullanılmadı)

**Neden ve kural.** Kullanıcı isteği: "farklı epoch deneyelim, kazancı ölçelim." Tasarım eğitimden önce `config.yaml → epoch_lr_d3` altına yazıldı (ön kayıt; yalnız val; D3 testi harcandığı için bu karar için okunamaz). Referans: 3 epoch, lr 2e-5 (val en iyi nDCG@10: s42 0,3103 · s43 0,3083 · s44 0,3125; ortalama 0,3104). Aşama 1: tohum 42'de 5 aday; kazancı ≥ +0,005 olan en iyi 2 aday aşama 2'ye (tohum 43, 44) geçer. "Kazanç var" kuralı: 3 tohum ortalama farkı ≥ +0,005 **ve** üç tohumda da fark > 0; aksi halde "kanıtlanamadı".

**Aşama 1 (tohum 42; val nDCG@10 en iyi adım) [ölçüldü].**

| Aday | Ayar | En iyi val | Referansa göre | En iyi adım / toplam |
|---|---|---|---|---|
| A | 5 epoch, lr 2e-5 | 0,3128 | +0,0025 | 752 / 1875 |
| B | 8 epoch, lr 2e-5 | 0,3091 | −0,0012 | 900 / 3000 |
| C | 3 epoch, lr 1e-5 | 0,2961 | −0,0142 | 791 / 1125 |
| **D** | **3 epoch, lr 4e-5** | **0,3225** | **+0,0122** | 791 / 1125 |
| E | 6 epoch, lr 1e-5 | 0,3020 | −0,0083 | 1125 / 2250 |

Eşiği (+0,005) yalnız D geçti; ikinci aday yoktu (A eşiğin altında).

**Aşama 2 (D, tohum 43 ve 44) [ölçüldü].**

| Tohum | Referans (val en iyi) | D (val en iyi) | Fark | D en iyi adım / son adım değeri |
|---|---|---|---|---|
| 42 (seçim tohumu) | 0,3103 | 0,3225 | +0,0122 | 791 / 0,3175 |
| 43 | 0,3083 | 0,3154 | +0,0071 | 339 / 0,3134 |
| 44 | 0,3125 | 0,3172 | +0,0047 | 678 / 0,3127 |
| **Ortalama** | 0,3104 | 0,3184 | **+0,0080** | |

**Kural sonucu: "kazanç var" (val'de)** — ortalama +0,0080 ≥ +0,005 ve üç tohumda da fark pozitif.

**Yorum.**
1. **[ölçüldü] Val'de daha yüksek öğrenme hızı (4e-5) referanstan tutarlı biçimde iyi** (3/3 tohum pozitif). Daha fazla epoch (A, B) kazanç getirmedi; düşük lr (C, E) kötüydü. Yani bu taramada belirleyici olan epoch sayısı değil öğrenme hızı.
2. **[betimsel] Kazanç tohumlar arasında küçülüyor** (+0,0122 → +0,0071 → +0,0047). D, aşama 1'de tohum 42'de seçildiği için o tohumdaki fark "seçim yanlılığı" içerir (kazananın laneti); seçimden bağımsız tohumların (43, 44) ortalaması +0,0059'dur. Tohum 44'ün tek başına farkı +0,005 eşiğinin altındadır; kural ortalamaya baktığı için "kazanç var" kararı sınırda sayılmalıdır. Referans tohum SD'si ≈ 0,002 (val): +0,006–0,008 gürültüden büyük ama çok büyük değil.
3. **[ölçüldü] D'nin en iyi checkpoint'i erken** (adım 339–791 / 1125; yaklaşık 1–2 epoch) ve son adım değeri en iyiden düşük (0,3127–0,3175). Son adım değerlerinin ortalaması 0,3145; referansın en iyi-adım ortalamasına (0,3104) göre +0,0041. Kazancın bir kısmı en iyi adım seçiminden gelebilir; ancak referans da en iyi adımla ölçüldü, yani karşılaştırma iki tarafta aynı kuralı kullanıyor **[hipotez]**.
4. **[hipotez] Neden?** Bu eğitimde 12.000 soru / 1.125 adım var; küçük veri ve kısa çizelgede daha yüksek lr modeli alana daha hızlı uyarlıyor olabilir. Doğrulanmadı. D'nin lr'si denenen aralığın üst ucunda (4e-5); daha yüksek lr'nin daha iyi mi kararsız mı olduğu bilinmiyor (ön kayıt gereği aralık genişletilmedi).

**Sınırlılıklar (ön kayıtla yazılmıştı).** (a) 5 aday arasından val'de seçim → iyimser yanlılık. (b) Yalnız genel model tarandı: uzmanların ve kontrolün aynı ayarla ne yapacağı bilinmiyor; bu yüzden uzman−genel farkının (H1–H3) bu ayarla nasıl değişeceği **bilinmiyor** (genel daha çok kazanırsa fark büyüyebilir, uzmanlar da kazanırsa küçülebilir). (c) **Test ile doğrulanmadı** — D3 testi harcandı. §5.8 ve H1–H3 sonuçları bu tarama nedeniyle değişmez (2e-5 ayarıyla ölçüldü). Kazancın test setinde de geçerli olduğunu söylemek için yeni bir bölme ve yeni ön kayıt gerekir. **Güncelleme:** bu doğrulama yapıldı, bkz. §5.11.

### 5.11 lr 4e-5 doğrulama testi (yeni test bölmesi; tek sefer; 19 Aralık 2026; kullanıcı onayı: "Evet, doğrulama testi")

**Kurgu** (`config.yaml → confirm_d3`, bölme üretilmeden önce yazıldı). §5.10'daki val kazancı 5 aday arasından seçildiği için iyimserdi; eski D3 testi de harcanmıştı. D3'te hiçbir rolde kullanılmamış satırlardan 5 konu × 800 = 4.000 yeni soru ve 10.000 yeni çeldirici ayrıldı (sızıntı kontrolleri 0; havuz 14.000 pasaj). Fiziksel tıpta kullanılmamış satır kalmadığı için konu dışarıda. Yeni eğitim yok: referans genel model (lr 2e-5) ve aday (lr 4e-5), 3'er tohum, val ile seçilmiş checkpoint'ler. Tek birincil karşılaştırma: aday − referans (nDCG@10, soru başına 3 tohum ortalaması, eşli bootstrap 10.000).

**Sistemler (tohum ortalaması) [ölçüldü].**

| Sistem | nDCG@10 | Recall@10 | MRR@10 |
|---|---|---|---|
| Baseline (eğitimsiz) | 0,1766 | 0,2610 | 0,1505 |
| Genel, lr 2e-5 (referans) | 0,3004 | 0,4298 | 0,2601 |
| **Genel, lr 4e-5 (aday)** | **0,3117** | **0,4444** | **0,2704** |

**Birincil sonuç: aday − referans = +0,0113, %95 aralık [+0,0077, +0,0149], p = 0,0001 → "kazanç doğrulandı"** (ön kayıtlı kural: alt sınır > 0).

| Tohum | Referans | Aday | Fark |
|---|---|---|---|
| 42 | 0,2974 | 0,3068 | +0,0095 |
| 43 | 0,3004 | 0,3194 | +0,0190 |
| 44 | 0,3034 | 0,3088 | +0,0054 |

| Konu (800'er soru) | Fark [%95 aralık] (betimsel, düzeltmesiz) |
|---|---|
| Dahiliye | +0,0193 [+0,0106, +0,0281] |
| Çocuk sağlığı | +0,0145 [+0,0061, +0,0229] |
| Genel cerrahi | +0,0104 [+0,0029, +0,0179] |
| Üroloji | +0,0103 [+0,0026, +0,0178] |
| Ortopedi | +0,0020 [−0,0061, +0,0100] (aralık 0'ı içeriyor) |

Betimsel: referans − baseline +0,1238 [+0,1139, +0,1340]; aday − baseline +0,1351 [+0,1254, +0,1449].

**Yorum.**
1. **[ölçüldü] Val'de gözlenen kazanç yeni sorularda da görüldü.** Üç tohumda da fark pozitif. Test farkı (+0,0113) val farkından (+0,0080) küçük çıkmadı. Ön kayıttaki tahminim (+0,004…+0,008, yarı genişlik ±0,005–0,006) tutmadı: etki daha büyük, aralık daha dar (≈±0,0036).
2. **Büyüklük.** nDCG@10'da yaklaşık %3,8 göreli artış. Nokta tahmin 0,01 pratik marjının üstünde, ama aralığın alt sınırı (+0,0077) altında: "0,01'den büyük olduğu" kanıtlanmadı. Eğitimin kendisinin baseline'a kazancı (+0,12) yanında küçük bir iyileştirme.
3. **[betimsel] Tohuma bağlı yayılım büyük** (+0,0054 … +0,0190). Bootstrap aralığı yalnız soru örneklemesini yansıtır, eğitim tohumu değişkenliğini içermez; 3 tohumla bu yayılım iyi ölçülemez.
4. **[betimsel] Ortopedide kazanç görülmedi;** nedeni incelenmedi.
5. **Ne söylemez?** Uzmanlar, kontrol ve ensemble'lar lr 4e-5 ile eğitilmedi. §5.8'deki uzman−genel farkları (H1, H2) lr 2e-5 için geçerli; yeni lr'de ne olacağı **bilinmiyor**. 4e-5'in en iyi lr olduğu da söylenemez (denenen aralığın üst ucu). Bu testin 0,30 değerleri §5.8'deki 0,29 ile karşılaştırılamaz (konular, sorular ve havuz farklı).

### 5.12 Hata analizi: otomatik ölçümler (yalnız train ve val; 19 Aralık 2026; test okunmadı, eğitim yok)

Ön kayıt: `config.yaml` `hata_analizi`. Val: 1.800 soru. Train: konu başına 300, toplam 1.800 soru; havuz bu soruların pozitifleri + val çeldiricileri. Dosya: `results_d3/hata_analizi/otomatik.json`. Val genel model sayıları `compare_val.json` ile birebir aynıdır (0,3065).

| Model | Küme | Recall@1 | Recall@10 | Recall@100 | nDCG@10 | Medyan sıra |
|---|---|---|---|---|---|---|
| baseline | train | 0,123 | 0,271 | 0,475 | 0,190 | 124 |
| baseline | val | 0,112 | 0,254 | 0,468 | 0,176 | 135 |
| genel (3 tohum ort.) | train | 0,307 | 0,687 | 0,942 | 0,482 | 4–5 |
| genel (3 tohum ort.) | val | 0,198 | 0,439 | 0,743 | 0,306 | 16 |

**Ölçüldü**
- Genel model gördüğü sorularda belirgin biçimde daha iyi: nDCG@10 train 0,482, val 0,306. Baseline'da iki küme yakın (0,190 / 0,176), yani fark seçilen soruların kolaylığından değil eğitimden geliyor.
- Eğitim sorularında bile doğru cevap soruların yaklaşık %31'inde ilk 10'da değil, ilk sırada ise yalnız %31'inde.
- Val'de Recall@100 0,743. Tek doğru pasajlı ölçümde, ilk 100'ü kusursuz sıralayan bir ikinci aşamanın ulaşabileceği en yüksek nDCG@10 da budur.
- En zayıf konu ortopedi (genel s42 Recall@10 0,347); baseline'ın en zayıf konusu fiziksel tıp (0,193).
- Val'de ilk 10 dışında kalan soru (tohum 42): 1.003 / 1.800.

**Hipotez (sınanmadı)**
- Train–val farkı genelleme sınırını, eğitim sorularındaki kaçırmalar ise veri belirsizliğini ya da 3 epoch'luk eğitimin yetersizliğini gösteriyor olabilir. §5.10'da 5 ve 8 epoch val kazancı getirmedi.
- 0,7 nDCG@10'a yalnız gömme modelinin ayarlarıyla ulaşmak olası görünmüyor; yeniden sıralayıcıyla bile neredeyse kusursuz bir sıralama gerekir.

**Etiketleme (19 Aralık 2026; 75 hatalı + 25 doğru val sorusu)**

Etiketleyici: yapay zekâ (Claude), 100 satırın tamamı, anahtar dosyası açılmadan. Kullanıcının dosyasında 8 satır doluydu; birleşik sayımda bu 8 satırda kullanıcının etiketi kullanıldı. Kullanıcının üç hücresindeki parantezli açıklama atıldı, parantez öncesi ana cevap alındı (etiketler görüldükten sonra verilmiş bir karar). Dosyalar: `results_d3/hata_analizi/claude_etiket.json`, `etiket_sonuc_claude.json`.

| Hatalı grup (n=75) | Birleşik | %95 aralık | Yalnız Claude |
|---|---|---|---|
| Soru belirsiz | 2 | 1–9 | 3 |
| Altın cevap şablon | 16 (%21) | 14–32 | 17 |
| Altın cevap uygun değil | 2 | 1–9 | 1 |
| Başka cevap da uygun | 40 (%53) | 42–64 | 40 |
| Model hatası | 15 (%20) | 13–30 | 14 |

Doğru grupta (n=25): başka cevap da uygun 19, model hatası sütununa düşen (yalnız altın uygun) 4, altın cevap uygun değil 2.

**Ölçüldü**
- Ön kayıtlı kurala göre: veri 20/75, ölçüm 40/75, model 15/75 → **baskın: ölçüm**. Pay %53, aralık %42–64; %50 eşiği aralığın içinde, yani sonuç sınırdadır.
- Uyum (kullanıcının 8 satırı): kategori 4/8, uygun cevap kümesi birebir 1/8, şık bazında 24/32, NET/BELİRSİZ 7/8.

**Betimsel**
- "Hatalı" sayılan soruların yarısından fazlasında modelin öne çıkardığı başka bir cevap da kabul edilebilir bulundu. Tek doğru pasajlı nDCG@10 bu durumları hata sayıyor, dolayısıyla modelin işe yararlığını olduğundan düşük gösteriyor olabilir.
- Yaklaşık beşte birinde "doğru" sayılan cevap içeriksiz (muayene, randevu, iletişim yönlendirmesi). Bu, veriden kaynaklanan ayrı bir sorundur.

**Sınırlamalar**
- Etiketler büyük ölçüde yapay zekâya ait ve insan kontrolü çok sınırlı (8 satır, uyum düşük). Etiketleyici hekim değildir.
- Adaylar yalnız altın cevap + modelin en yüksek puanlı 3 diğer cevabıdır; havuzun tamamı hakkında bir şey söylemez.
- nDCG@10 için "düzeltilmiş" bir değer hesaplanmadı.

**Hipotez (sınanmadı)**
- Şablon cevapları eğitim ve değerlendirmeden ayıklamak ve birden çok doğru cevaba izin veren bir değerlendirme kullanmak skoru yükseltebilir. İkincisi modeli değil ölçümü değiştirir; ayrı adla, yeni veri bölmesinde ve ön kayıtla raporlanmalıdır.

---

## 6. Deneyler arası karşılaştırma: Deney 1 ↔ 2 ve Deney 2 ↔ 3 (tanımlayıcı, kontrollü değil)

Veri, görev zorluğu ve baseline farklı olduğu için sayılar doğrudan karşılaştırılamaz; yalnız örüntü anlatılır.

| | Deney 1 (MS MARCO-TR) | Deney 2 (doktorsitesi) |
|---|---|---|
| Baseline val nDCG@10 | 0,937 (tavana yakın) | 0,222 (geniş kazanç alanı) |
| Seçilen ayar | Contrastive lr 1e-6 (kural eşiği geçilmedi; en az zarar) | MNRL lr 2e-5 (kural eşiği geçildi) |
| Val kazancı (en iyi adım) | +0,001…+0,005 | +0,09…+0,17 |
| Test | tek sefer açıldı: baseline'a göre +0,000…+0,002 (hepsi kanıtlanamadı) | tek sefer açıldı: +0,086…+0,116 |
| Uzman vs genel | test: −0,0015 [−0,0037, +0,0007], kanıtlanamadı (tavan etkisi: hipotez) | test: +0,0062 [−0,003, +0,015], kanıtlanamadı |

Örüntü: baz model Deney 1 verisinin kaynağını zaten görmüştü; Deney 2 verisi baseline için zordu ve ince ayar büyük kazanç getirdi. Bu açıklama hipotezdir.

**Deney 2 ↔ Deney 3 (tanımlayıcı, kontrollü değil): val sütunları ve D3 test:**

| | Deney 2 val (900 soru, 1 tohum) | Deney 3 val (1.800 soru, 3 tohum) |
|---|---|---|
| Baseline nDCG@10 | 0,2225 | 0,1759 |
| Genel | 0,3460 | 0,3065 |
| Uzman (oracle) − genel | +0,0015 (kanıtlanamadı) | **−0,0221** (anlamlı, Holm) |
| Yönlendirmeli ensemble − genel | +0,0006 (kanıtlanamadı) | **−0,0285** (anlamlı, Holm) |
| Yönlendirmeli+genel − genel | +0,0105 [+0,0025, +0,0185] (10 aday arasından seçildi) | +0,0035 [−0,0021, +0,0089] (önceden kayıtlı) |
| Yönlendirici doğruluğu | 0,927 | 0,756 |

**Test (D2 test 1.500 soru, 1 tohum; D3 test 3.000 soru, 3 tohum):**

| | Deney 2 test | Deney 3 test |
|---|---|---|
| Baseline nDCG@10 | 0,190 | 0,1702 |
| Genel | 0,300 | 0,2947 |
| Uzman (oracle) − genel | +0,006 [−0,003, +0,015] (kanıtlanamadı) | **−0,0098** [−0,0170, −0,0028] (anlamlı, Holm) |
| Yönlendirmeli ensemble − genel | −0,001 (kanıtlanamadı) | **−0,0160** [−0,0232, −0,0092] (anlamlı, Holm) |
| Yönlendirmeli+genel − genel | D2 testinde ölçülmedi | **+0,0095** [+0,0050, +0,0138] (anlamlı, Holm; marj 0,01 altında) |
| Yönlendirici doğruluğu | 0,941 | 0,746 |

D2 testi harcandı ve hiçbir karar için kullanılmadı. Bu iki test farklı konular, veri miktarı, zor negatif yöntemi, tohum sayısı ve havuzla yapıldı; aradaki farkın nedeni belirlenemez.

---

## 7. Sınırlılıklar

**Ortak**
- Deney 1–2 tek tohumlu; farklı tohumlarla ±0,01 oynama beklenebilir (Deney 3 3 tohumlu, SD ≈ 0,002–0,006).
- Deney 1–2: 11 karşılaştırma (K1–K8, T2–T4), çoklu karşılaştırma düzeltmesi yok → açıklayıcı (Deney 3'te yalnız H1–H3 Holm'lu).
- Val'de en iyi adım seçimi val sayılarını iyimser yapar; adil kıyas yalnız testtedir.
- Genel model ile uzmanların veri boyutu farkı (Deney 1–2: 3×, Deney 3: 6×); kontrol modeli bunu ayırmak için eklendi ama Deney 1–2'de kontrol de tek tohum.
- Deney 2'de general'in en iyi adımı son adımdı; D2 için daha fazla epoch denenmedi. D3'te yapılan taramada (§5.10) epoch artırmak kazanç getirmedi, lr 4e-5 getirdi.
- Tek pozitif/soru ve küçük havuz (≈11–14 bin pasaj) → gerçek bir arama sistemi ölçeğini temsil etmez.
- Baz modelin eğitim verileri (MS MARCO-TR, SQuAD-TR, NLI, STS-B…) ve damıtma geçmişi, ince ayarın katkısını sınırlamış olabilir.

**Deney 1**
- Çeviri kalitesi ve yer adı hataları; anahtar kelimeyle etiketleme hataları (elle kontrol sayıları bekleniyor, `etiket_kontrol_ornegi.md`).
- Şablon baskınlığı (%15 sınırla azaltıldı).
- Yönlendirmeli ensemble'da anahtar kelime yönlendirmesi iyimser olabilir (etiketler aynı kelimelerle üretildi).
- Zor negatiflerde yanlış negatif riski tamamen elenemedi.

**Deney 3 (val ve test)**
- Deney 3: test 18 Aralık'ta tek sefer açıldı (§5.8). §5.1–5.7 sonuçları val'dendir ve val'de en iyi adım seçimi iyimserlik taşır; test sonuçları bu iyimserliği taşımaz ama tohum varyansı ve konu bazlı aralıklar aynı sınırlamalara tabidir.
- Tohum varyansı bootstrap aralığına girmez (aralıklar yalnız soru örneklemesini yansıtır); tohum tablosu ve tohum başına farklar ayrıca verilir (aynı yön, küçük SD).
- Konu bazlı aralıklar ve 13 betimsel çift düzeltmesizdir; yalnız H1–H3 Holm ile düzeltildi.
- Zor negatifler "kalibre" (rank medyanı 2.151), en zor karıştırıcılar değil; yanlış negatif riski ölçülmedi.
- Konu heterojenliği (dahiliye 8, çocuk sağlığı 12 alt uzmanlık), yönlendirici doğruluğu val 0,756, test 0,746.
- Uzmanlar 2.000, genel 12.000 soruyla eğitildi (6 kat); kontrol bu farkı kısmen ayırır ama tam ayrıştırmaz.
- D2 ve D3-s42 modelleri kütüphane varsayılanı sampler tohumu 0 ile eğitildi; D3 s43/s44 sampler tohumları 1 ve 2. D2 tek tohumlu olduğu için D2'nin tohum varyansı bilinmiyor; D3'ün SD'si 0,002–0,006.
- Tohum başına tek bir en iyi checkpoint; 3A'daki varyant seçimi D2 val'inde yapılmıştı (iyimser).
- lr 4e-5 doğrulaması (§5.11) yalnız genel model ve 5 konu içindir; uzmanlar, kontrol ve ensemble bu lr ile eğitilmedi. Fiziksel tıpta kullanılmamış satır kalmadı; genel cerrahide yaklaşık 70 satır kaldı.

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
| 1 | **Deney 1 test aşaması** | ✅ 18 Aralık | `compare_test_d1.py`, `results/compare_test_d1.json`; sonuç §3.5; test bir daha açılmaz |
| 2 | Deney 1 elle kontrol sayıları (50 soru/konu) | ⬜ kullanıcıdan bekleniyor | Etiket doğruluğu ve çeviri kalitesi §7'ye işlenecek |
| 3 | Grafikler (sistem karşılaştırması, güven aralıkları) | ✅ 17–18 Aralık | `make_figures.py`, `figures_d2/` (Şekil 1–4); `make_figures_d3.py`, `figures_d3/` (Şekil 5–8) |
| 4 | §6 tablosunun `compare_*.json`'lardan otomatik üretimi | ⬜ | Yeni deney eklenirse faydalı |
| 5 | Veri lisansı ve gizlilik kontrolü (Deney 2) | ⬜ | cc-by-4.0 doğrulaması |
| 6 | Raporun son okuması ve sürüm kapanışı | ⏳ | 19 Aralık: sayılar sonuç dosyalarıyla karşılaştırıldı; kullanıcının elle kontrolü bekliyor |
| 7 | **Deney 3 test aşaması** (yeni kapı + `compare_test_d3.py`; H1–H3 tek sefer) | ✅ 18 Aralık | Onay config'e testten önce yazıldı; sonuç §5.8, `results_d3/compare_test.json`; test bir daha açılmaz |
| 8 | Deney 3 test sonrası: test tablosu (§5.8), §6/§7 güncellemesi, grafikler (Şekil 7–8) | ✅ 18 Aralık | Test sonucuyla ayar yapılmaz; yorum §5.9'da. (`benzer-calismalar.md` yalnız başka çalışmalar içindir, bizim test sonuçları oraya işlenmez.) |
| 9 | D3 epoch/lr taraması: val bulgusunun doğrulanması | ✅ 19 Aralık | §5.11: +0,0113 [+0,0077, +0,0149], yalnız genel model; `results_d3/compare_confirm_d3.json`; bu test bir daha açılmaz |
| 10 | İlgili çalışmalar özetinin rapora eklenmesi | ✅ 19 Aralık | "İlgili çalışmalar" bölümü; kaynak bağlantıları teslimden önce elle doğrulanmalı |

---

## Ek A — Dosya haritası

| Konu | Dosya |
|---|---|
| Şartname ve risk analizi | `PROJE_ANALIZI.md` |
| Tüm ayarlar/kurallar (önceden kayıtlı) | `config.yaml` (yedekler: `results/config_*_oncesi.yaml`) |
| Kronolojik işlem günlüğü / aşama tablosu | `yapilan-islemler.md` / `proje-plani-asamalari.md` |
| Ortak kod | `evaluate.py` (ölçüm; test yalnız onay anahtarıyla açılır), `train.py`, `mine_hardneg.py` |
| Deney 1 kodu/verisi | `prepare_data.py`, `keywords.py`, `train_difficulty.py`, `compare_test_d1.py` (test; yalnız `test_d1.approved_by_user` ile), `data/processed/`, `results/` (`compare_test_d1.json` test sonucu) |
| Deney 2 kodu | `prepare_data_d2.py`, `run_d2.py`, `run_d2_train.py`, `compare.py` (val), `compare_test.py` (test) |
| Deney 2 verisi | `data/processed_d2/` (train/val/test + çeldiriciler + `distractors_report.json`, `selection_report_d2.json`) |
| İlgili çalışmalar, değerlendirme ve Deney 3 yol haritası | `benzer-calismalar.md` |
| Grafikler | `make_figures.py <deney>` → `figures_<deney>/` (Deney 2: f1 sistemler, f2 farklar, f3 val-test, f4 uzman×konu) |
| Deney 3 kodu | `count_specialties_d3.py`, `prepare_data_d3.py`, `mine_hardneg.py` (D3 dalı), `run_d3_train.py`, `fusion_3a.py` (3A), `compare_d3.py` (val), `compare_test_d3.py` (test; yalnız `test_d3.approved_by_user` ile), `make_figures_d3.py` (`test` argümanı test grafikleri) |
| D3 lr/epoch taraması ve doğrulaması | `run_d3_epoch.py`, `prepare_confirm_d3.py`, `compare_confirm_d3.py`; `data/processed_confirm_d3/`; `results_d3/epoch_lr_d3.json`, `compare_confirm_d3.json`, `train_gen_*.json` |
| Deney 3 verisi/sonuçları | `data/processed_d3/` · `results_d3/` (`fusion_val.json`, `baseline_val_cekidiricili.json`, `compare_val.json`, `compare_test.json`, `train_<model>_s<tohum>.json`, `uzmanlik_sayilari.json`) · modeller `models_d3/` (Drive) · `figures_d3/` |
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
| 2026-12-19 | **"İlgili çalışmalar" bölümü** eklendi (`benzer-calismalar.md` §1–§3 özeti; yalnız başka çalışmalar); yeni kaynak okunmadı |
| 2026-12-19 | **Son kontrol:** başlık, §0 alan adları, §1, §2 eğitim ifadesi, §3.4 (son adımda düşen model sayısı 3→4), §5.7, §5.9 (indeks sayısı), §6 (D2 test yönlendirici doğruluğu 0,927→0,941), §7, §8, Ek A güncellendi |
| 2026-12-19 | **§5.11 lr 4e-5 doğrulama testi** (yeni bölme, 4.000 soru; onayla tek sefer): kazanç doğrulandı (+0,0113); §1, §5.10, §8 güncellendi |
| 2026-12-19 | **§5.10 Epoch/lr taraması** (D3, yalnız genel model, val): aşama 1–2 sonuçları; D (ep3, lr 4e-5) val'de +0,0080 (3/3 tohum pozitif); test ile doğrulanmadı |
| 2026-12-18 | **Deney 1 TEST sonuçları** §3.5'e eklendi; §1 özet, ödev şartları tablosu, §6, §8, Ek A güncellendi; test onayla tek sefer açıldı |
| 2026-12-18 | **Y6 baştan sona kontrol:** §2 (sistem/istatistik/kural ifadeleri D3'e göre), §6 başlığı, §7 ortak sınırlılıklar, §8 madde 3 ve minus işaretleri düzeltildi; §5.8–5.9'daki konu bazlı H1–H3 değerleri `compare_test.json` ile yeniden karşılaştırıldı (tutarlı) |
| 2026-12-18 | **§5.9 Deney 3 test yorumu** eklendi (ölçüldü/betimsel/hipotez ayrımı, val–test karşılaştırması, ifade notları) |
| 2026-12-18 | **Deney 3 TEST sonuçları** §5.8'e eklendi (Şekil 7–8), §1 özet maddesi, §6 test tablosu, §7 ve §8 güncellendi; test onayla tek sefer açıldı |
| 2026-12-18 | Deney 3 (3A + 3B) validation sonuçları §5'e eklendi (Şekil 5–6), §6'ya D2↔D3 val tablosu, §7'ye D3 sınırlılıkları, §8'e test işleri; test açılmadı |
| 2026-12-17 | Grafikler eklendi (Şekil 1–4, `make_figures.py`) |
| 2026-12-17 | İlk taslak: ortak yöntem, Deney 1 özeti, Deney 2 (val + test) eksiksiz, karşılaştırma, sınırlılıklar, açık işler |
