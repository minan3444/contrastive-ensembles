# Contrastive Ensembles — Proje Planı ve Aşamalar

Durum işaretleri: ✅ yapıldı · ⏳ şu an sürüyor · ⬜ yapılacak · ⛔ koşula bağlı

Ayrıntılı kronolojik kayıt: `yapilan-islemler.md`. Proje şartnamesi: `PROJE_ANALIZI.md`. Tüm sayılar ve seed: `config.yaml`.

## Kurallar (başından beri geçerli)
- Önce böl, sonra etiketle; **test kümesi hiçbir ayar, eşik veya checkpoint seçiminde kullanılmaz**, yalnız en sonda bir kez açılır.
- Sonuç uydurulmaz; adım başarısız olursa açıkça söylenir. Kota dolmazsa sayılar sessizce düşürülmez.
- Kurallar (eşik, aday, seçim ölçütü) sonuç görülmeden `config.yaml`'a yazılır.

## Aşamalar — DENEY 1 (MS MARCO-TR, `newmindai/ms-marco-turkish-triplets`)
Baz model zaten msmarco-tr ile eğitilmiş olduğu için val'da anlamlı kazanç çıkmadı. Aşama 23–25 (test) kullanıcı kararıyla beklemede (bkz. Yapılacaklar Y1).

| # | Aşama | Durum | Çıktı / dosya | Not |
|---|---|---|---|---|
| 1 | Proje şartnamesini okuma, riskleri çıkarma | ✅ | `PROJE_ANALIZI.md` | Kod yazmadan önce onay alındı |
| 2 | Veri setini indirme (920 bin satır, ~280 MB) | ✅ | `data/raw/` | Revizyon `config.yaml`'da sabit |
| 3 | Havuz bölme (train/val/test, soru bazında 70/10/20) | ✅ | `rows_with_pool.parquet` | Önce böl, sonra etiketle; pasaj çakışması sıralı seçimle engellendi |
| 4 | Çeviri/kalite filtresi, telefon-numara sorularını çıkarma | ✅ | `prepare_data.py` | Numara sorguları dışlandı (2.016 soru) |
| 5 | Anahtar kelime listesi (yalnız train havuzuna bakarak) ve konu etiketleme | ✅ | `keywords.py` (donduruldu) | Çoklu eşleşme atıldı (121 soru) |
| 6 | Kalıp sınırı (%15: ilçe / kalori / bilgisayar) | ✅ | `config.yaml` → `template_cap` | Kural train'e bakılarak belirlendi, üçüne de uygulandı |
| 7 | Son veri: 3 konu × (2.500 train / 300 val / 500 test) | ✅ | `train/val/test.parquet`, `selection_report.json` | Kota dolduruldu, sayı düşürülmedi |
| 8 | Sızıntı kontrolleri (pasaj, soru, havuz çakışması) | ✅ | `selection_report.json` | Tüm çakışmalar 0 (bağımsız kontrol dahil) |
| 9 | Elle kontrol örneği (50 soru/konu, train+val) | ✅ | `etiket_kontrol_ornegi.md` | Sayıları kullanıcı yazacak, kurallar değişmeyecek |
| 10 | Elle kontrol sonuçlarının işlenmesi (etiket doğruluğu, çeviri kalitesi) | ⬜ | rapor sınırlılıklar bölümü | Kullanıcının sayıları bekleniyor |
| 11 | Değerlendirme hattı (Recall@10, MRR@10, nDCG@10; ortak havuz) | ✅ | `evaluate.py` | Tek pozitif/soru, genel ve konu bazında |
| 12 | Prompt hatası bulundu ve düzeltildi (`{text}` literal) | ✅ | `config.yaml` → `model.query_prompt` | Val nDCG@10: 0,9520 → 0,9542 (çeldiricisiz havuz) |
| 13 | Baseline (eğitimsiz) ölçümü, çeldirici öncesi | ✅ | `results/baseline_val_cekidirisiz.json` | nDCG@10 ≈ 0,95: tavana yakın, eğitim etkisi ölçülemezdi |
| 14 | Havuzu zorlaştırma: 10.000 sabit çeldirici (val + test) | ✅ | `distractors_*.parquet`, `distractors_report.json` | Hash'li, tüm modellerde aynı; test havuzu yalnız kuruldu, sonucuna bakılmadı |
| 15 | Baseline, çeldiricili val havuzunda (Colab A100) | ✅ | `results/baseline_val_cekidiricili.json` | Genel nDCG@10 **0,9373**; teknoloji 0,945 / yemek 0,924 / coğrafya 0,943 |
| 16 | Eğitim kodu (`train.py`) + Colab defteri | ✅ | `train.py`, `colab_runner.ipynb` | Drive'a kayıt, kaldığı yerden devam |
| 17 | Deneme eğitimi (zaman/bellek tahmini) | ✅ | `results/train_trial.json`, `ilk_deneme_dusus.json` | ContrastiveLoss lr 2e-5: val nDCG@10 0,9450 → 0,9002 (**düştü**) |
| 18 | Tur 1 tanı (val): ContrastiveLoss lr 5e-6 / 1e-6, MNRL lr 2e-5 | ✅ | `train_diag_*.json`, `diag_karar.json` | Kural: kazanç ≥ +0,01. En iyi kazançlar 0,0000 / +0,0035 / +0,0036 → **kabul yok** |
| 19 | Tur 2 tanı (val): zor negatif madenciliği (yalnız train) | ✅ | `mine_hardneg.py`, `train_hn_*.json`, `diag_karar_hardneg.json` | Kazançlar +0,0010 / 0,0000 / +0,0050 → **kabul yok** |
| 20 | Karar: seçenek B (beş modeli en az zarar veren ayarla eğit) | ✅ | `config.yaml` → `option_b` | Zor negatifli ContrastiveLoss, lr 1e-6, 3 epoch; kazanç iddiası yok |
| 21 | Beş modelin tam eğitimi (3 uzman, genel, kontrol) — Colab | ✅ | `models/<ad>/best`, `results/train_<ad>.json` | Checkpoint yalnız adım>0 arasından, val ile seçilir |
| 22 | Eğitim sonuçlarının okunması ve kontrolü (val tablosu, adım 0 karşılaştırması) | ✅ | `results/train_*.json` | En iyi adımda val kazancı +0,0013…+0,0050 (gürültü düzeyi); son adımda 3 modelde düşüş |
| 23 | Final test değerlendirmesinin yazılması (7 sistem + 2 ensemble) | ⬜ (askıda) | `evaluate.py` (genişletilecek) | Baseline, genel, 3 uzman, kontrol, ensemble-ortalama, ensemble-yönlendirmeli |
| 24 | Test'in tek seferlik açılması | ⛔ | `results/test_*.json` | Yalnız kullanıcı onayıyla; açıldıktan sonra hiçbir ayar değişmez |
| 25 | Güven aralıkları (eşli bootstrap) ve tablolar/grafikler | ⬜ | `results/`, grafikler | Genel ve konu bazında, tüm sistemler |
| 26 | Rapor (`RAPOR.md`) | ⬜ | `RAPOR.md` | Dürüst yorum: eğitim kazancı bulunamadıysa açıkça yazılır |
| 27 | Sınırlılıklar bölümü | ⬜ | `RAPOR.md` | Aşağıdaki listeye bakın |

## DENEY 2 (veri değişikliği; model sabit: `ytu-ce-cosmos/modernbert-tr-embed`)
Neden: ödev "test başarısı artmalı, olmazsa model/hiperparametre/veri değiştir" diyor; model zorunlu, hiperparametre ve kayıp Deney 1'de val'de tüketildi, geriye veri kaldı. Karşılaştırma Deney 1 ↔ Deney 2 tanımlayıcıdır (farklı veri ve baseline; kontrollü değil).

| # | Aşama | Durum | Çıktı / dosya | Not |
|---|---|---|---|---|
| D2-1 | Veri araştırması: model kartı ve aday veri kartları (birincil kaynaklar) | ✅ | `yapilan-islemler.md` adım 36 | Baseline'ın gördüğü veriler çıkarıldı |
| D2-2 | 8 `trmteb` adayı + 61M veri seti + trmteb dışı adaylar incelendi | ✅ | adım 37, 38 | Hiçbiri şartı (konuya ayrılmış, ≥2.000 eğitim, ≥500 test, soru-pasaj) karşılamadı |
| D2-3 | Tur 3 (seçenek B): MS MARCO-TR içinde zor örneklerle eğitim, val'de bir tur | ✅ | `train_hx_*.json`, `diag_karar_hardex.json` | Kazançlar +0,0050 / +0,0049 / +0,0018 → kabul yok (kural +0,01) |
| D2-4 | Kullanıcının önerdiği 3 veri seti incelendi (TRNews, MLSUM, doktorsitesi) | ✅ | adım 41 | Haber setleri zayıf; doktorsitesi seçildi |
| D2-5 | doktorsitesi verisi incelendi (sütunlar, uzmanlık dağılımı, yinelenenler, şablon cevaplar, kimlik desenleri) | ✅ | adım 42 | 187.632 satır; %14 yinelenen soru; train∩test 8.209 aynı soru |
| D2-6 | Kurallar baseline ölçülmeden önce `config.yaml`'a yazıldı: konu seti T3, temizlik, kotalar, kabul eşiği | ✅ | `config.yaml` → `d2` (yedek `results/config_d2_oncesi.yaml`) | Kabul eşiği: baseline val nDCG@10 ≤ 0,85 |
| D2-7 | Veri hazırlama: temizlik, grup bazlı bölme, çeldirici, sızıntı kontrolleri | ✅ | `prepare_data_d2.py`, `data/processed_d2/`, adım 43 | 2.000/300/500 × 3 konu; 105.998 temiz satır; tüm çakışmalar 0 |
| D2-8 | Kodu Deney 2 veri yoluna uyarlama (`EXPERIMENT=d2` anahtarı; `evaluate.py`, `train.py`, `mine_hardneg.py`, tek komut `run_d2.py`) | ✅ | `config.yaml` anahtarı | Deney 1 sonuçları etkilenmeyecek |
| D2-9 | Baseline val ölçümü (Colab) ve eşik kararı (≤ 0,85 → devam; değilse dur) — `run_d2.py` ilk aşaması | ✅ (nDCG@10 0,2225 → devam) | `results/d2_baseline_val.json` | |
| D2-10 | Zor negatif madenciliği (yalnız train), tanı turu (5 aday, val, kural +0,01), kazanan ikinci konuda doğrulama — `run_d2.py` devamı | ✅ Kazanan: MNRL lr2e-5 (+0,101 / +0,169 doğrulama) | | Deney 1 hattı yeniden kullanılır |
| D2-11 | Beş model, 2 ensemble, test (tek sefer, kullanıcı onayıyla) | ✅ beş model ✅; val ✅ (adım 50); TEST ✅ (adım 52, tek sefer): her eğitilen sistem baseline'ı geçti (+0,086…+0,116 nDCG@10); uzman/yönlendirmeli ensemble ≈ general | | Yönlendirici: sorgu metninden (oracle ayrıca) |
| D2-12 | Deney 1 ↔ Deney 2 karşılaştırması ve rapor | ⏳ taslak yazıldı (adım 53) | `RAPOR.md` | Deney 1 test aşaması Y1'de (beklemede) |

## Rapora girecek sınırlılıklar (şimdiden bilinenler)
- Baz model zaten MS MARCO-TR ile eğitilmiş (model kartı: msmarco-tr, SQuAD-TR, nli_tr, STS-B, sınıflandırma metinleri; öğretmen Qwen3-Embedding-8B ile damıtma); küçük veriyle eğitimin eklediği bilgi az.
- Çeviri kalitesi ve yer adlarının yanlış çevrilmesi (ör. "Oak Grove" → "Meşeköy"); anahtar kelimeyle etiketleme hataları (elle kontrol oranları gelince eklenecek).
- Şablon baskınlığı (ilçe / kalori / bilgisayar), %15 sınırıyla azaltıldı.
- Tek seed, 300 val sorusu/konu (standart hata ≈ 0,010); val'daki en iyi adım seçimi iyimser.
- Genel model ile uzman modellerin veri boyutu farkı (7.500 / 2.500); kontrol modeli bunu ayırmak için eklendi.
- Yönlendirmeli ensemble'da anahtar kelime yönlendirmesi iyimser olabilir (aynı kelimelerle etiketlendi).
- Zor negatiflerde yanlış negatif riski tamamen elenemedi (fallback %2,8).
- Küçük havuz (11.786 / 12.951 pasaj).

## Yapılacaklar (iş listesi)
| # | İş | Durum | Not |
|---|---|---|---|
| Y1 | **Deney 1 test aşaması** (aşama 23–25: test için kod, tek seferlik açış, eşli bootstrap, tablolar) | ✅ 18 Aralık (adım 81): test açıldı, artış kanıtlanamadı; test bir daha açılmaz | Açılış için ayrı, açık onay gerekir; `compare_test.py` yapısı yeniden kullanılabilir |
| Y2 | Deney 1 elle kontrol sayıları (50 soru/konu) | ⬜ kullanıcıdan bekleniyor | Etiket doğruluğu/çeviri kalitesi `RAPOR.md` §7'ye işlenecek |
| Y3 | Grafikler (sistem karşılaştırması, güven aralıkları) | ✅ 17 Aralık | `make_figures.py`, `figures_d2/` |
| Y4 | `RAPOR.md` §6 tablosunun `compare_*.json`'lardan otomatik üretimi | ⬜ | Yeni deney eklenirse |
| Y5 | Deney 2 veri lisansı (cc-by-4.0) ve gizlilik kontrolü | ⬜ | |
| Y6 | Raporun son okuması, sürüm kapanışı | ⬜ | |
| Y8 | **Deney 3** (replikasyon ve sağlamlaştırma). Kullanıcı kararı 17 Aralık: **önce 3A**, 3B için 3A sonrası ayrıca karar | ✅ 3A tamamlandı (val, adım 57); 3B: D3-1 ✅ temiz satır sayıları çıkarıldı (adım 58), D3-2 ✅ konu listesi ön kaydı yazıldı (adım 59); D3-3 ✅ hipotez/Holm/eğitim/zor negatif/test kapısı ön kaydı yazıldı (adım 60); D3-5 ✅ veri hazırlandı, sızıntı 0 (adım 61); D3-6 ✅ baseline val nDCG@10 0,1759 ≤ 0,85 → devam (adım 62); D3-7: madencilik çalıştı (adım 64) ama **fallback %84,8, hedef ≤ %20 KARŞILANMADI**; D3-7 ✅ Değişiklik 1 ile fallback %0 (hedef ≤ %20 karşılandı; adım 66); D3-9: `train.py`/`run_d3_train.py` D3'e uyarlandı, yerel smoke geçti (adım 67); 24 modelin eğitimi Colab'da: 24/24 model eğitildi ve val sağlık kontrolü geçti (adım 70) ✅; D3-10 val karşılaştırması tamamlandı (adım 72): H1/H2'de general üstün, H3 kanıtlanamadı ✅; D3 val sonuçları RAPOR.md §5'e işlendi (adım 73) ✅; `benzer-calismalar.md` D3 val ile güncellendi (adım 74) ✅; D3-11 test açılış hazırlığı yapıldı (adım 75: `test_d3` ön kaydı, kapı, `compare_test_d3.py`, Drive'a kopyalandı) ✅, **test AÇILMADI**, `approved_by_user` yok; D3-11: kullanıcı onayı 18 Aralık alındı ve config'e yazıldı (adım 76) ✅; **D3 TEST ✅ tek sefer çalıştı (adım 77)**: H1/H2'de general anlamlı üstün (−0,0098 / −0,0160), H3 anlamlı ama küçük (+0,0095, marj 0,01 altında); RAPOR.md §5.8'e işlendi ✅; yorum RAPOR.md §5.9'a işlendi (adım 78) ✅; `benzer-calismalar.md`'ye bizim test sonucu işlenmeyecek (kullanıcı kararı: o dosya başka çalışmalar içindir) | Yol haritası: `benzer-calismalar.md` §5; 3A: `config.yaml → compare_d3a`, `fusion_3a.py`, çıktı `results_d3/fusion_val.json` |
| Y9 | İlgili çalışmalar bölümünün `RAPOR.md`'ye özetlenmesi | ✅ 19 Aralık (adım 90) | Kaynak: `benzer-calismalar.md`; yalnız başka çalışmalar |
| Y10 | D3 epoch/lr taraması (yalnız genel model, val, ön kayıtlı) | ✅ 19 Aralık (adım 83–85) | D (ep3, lr 4e-5) val'de +0,0080, 3/3 tohum pozitif; test ile doğrulanmadı (`RAPOR.md` §5.10). Doğrulama için yeni bölme + ön kayıt gerekir (isteğe bağlı) |
| Y11 | D3 lr 4e-5 doğrulaması (yeni test: 5 konu × 800; ön kayıt `confirm_d3`) | ✅ 19 Aralık (adım 88): kazanç doğrulandı, +0,0113; test harcandı | `results_d3/compare_confirm_d3.json`, `RAPOR.md` §5.11 |
| Y12 | D3 hata analizi (val): otomatik ölçümler + kör etiketleme | ✅ |  |
| Y7 | Yeni deney gelirse: `RAPOR.md` Ek B şablonu + `EXPERIMENT=<ad>` anahtarı | ⬜ | Modüler yapı hazır |

## Şu an
- **Deney 2 tamamlandı** (beş model, val ve test; adım 50–52). `RAPOR.md` ilk taslağı yazıldı (adım 53), canlı belge olarak güncellenecek.
- Deney 1 test aşamaları (23–25) beklemede (Y1).
- **Deney 3 TEST tamamlandı (adım 77, 18 Aralık; tek sefer, bir daha açılmaz).**
- **Deney 3A tamamlandı** (adım 56–57; eğitimsiz, yalnız val, test açılmadı): birincil varyant `routed_plus_general` val'de general'den +0,0105 [+0,0025, +0,0185] (iyimser, 10 adaydan seçildi). 3B için karar bekleniyor.
