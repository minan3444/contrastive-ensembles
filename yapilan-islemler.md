# Yapılan İşlemler

Bu dosya adım adım güncellenir. Saatler yerel saattir. Dosya zaman damgasından okunanlar kesin, diğerleri "yaklaşık" olarak işaretlidir.

## 2026-12-16

### 1. Belgenin okunması (yaklaşık 13:20)
- `PROJE_ANALIZI.md` okundu. Kod yazılmadı.

### 2. Model ve veri seti kartlarının okunması (13:23)
- Okunanlar: `newmindai/ms-marco-turkish-triplets` kartı, `ytu-ce-cosmos/modernbert-tr-embed` kartı ve `config.json`, `config_sentence_transformers.json`, `sentence_bert_config.json`, kaynak set `parsak/msmarco-tr` kartı.
- Dosyalar geçici klasöre indirildi, projeye eklenmedi.
- Bulgular:
  - Model kartı eğitim verisi olarak msmarco-tr yazıyor. Baseline bu veriyle önceden eğitilmiş olabilir.
  - Veri seti kartındaki "1K–10K" boyut bilgisi yanlış. Gerçek boyut 920.106 satır.
  - Kartın örnek kodu etiket 0 olan negatifleri MNRL ile pozitif gibi kullanıyor. Kopyalanmayacak.
  - `query` prompt'u mevcut. Modelin varsayılan `max_seq_length` değeri 2048.
  - `parsak/msmarco-tr` kartı boş, çeviri yöntemi belgelenmemiş.

### 3. İlk kaba örnekleme (13:23–13:25, yaklaşık)
- Hugging Face API ile yaklaşık 1.100 satır okundu.
- 12 sorunun en az 4'ünde çeviri bozukluğu görüldü (özel isimler çevrilmiş, anlamsız sorular).
- 1.000 satırda anahtar kelime isabeti: yemek %4,1, teknoloji %2,4, coğrafya %1,4.
- `ada` ve `dağ` kelime başı eşleşmesi yanlış pozitif veriyor ("Adam", "dağılım").

### 4. Plan özeti ve riskler kullanıcıya sunuldu (yaklaşık 13:27)
- Kullanıcı varsayılanları onayladı: önce böl sonra etiketle, grup tabanlı bölme, tüm veri, test 500/konu ve test yalnızca sonda, kontrol modeli (2.500 rastgele soru), ana kayıp `ContrastiveLoss`, `config.yaml` ile Colab not defteri.

### 5. Veri setinin indirilmesi (13:31)
- Kaynak: `newmindai/ms-marco-turkish-triplets`, revizyon `9aa65a04726340ce63be1624588dfe23187b2aea` (sabitlendi).
- Hedef: `data/raw/train-00000-of-00002.parquet` (~140 MB) ve `data/raw/train-00001-of-00002.parquet` (~139 MB), toplam ~279 MB.

### 6. Veri setinin temel istatistikleri (13:32)
- 920.106 satır, 3 sütun, boş değer yok.
- Benzersiz soru 290.506, benzersiz pozitif pasaj 296.015, benzersiz negatif pasaj 206.038.
- Negatif pasajı birden fazla satırda geçen satır sayısı 876.226. Pozitifte bu sayı 869.108.
- 10.067 pasaj bir yerde pozitif, başka yerde negatif.
- En çok tekrar eden negatif pasaj 625 satırda geçiyor.
- Sonuç: birim satır değil soru olmalı. Bölme soru–pasaj grupları üzerinden yapılmalı.

### 7. Konu başına soru sayımı (13:32–13:33)
- Yöntem: soru normalize edildi (Türkçe küçük harf, noktalama temizliği), tekrarlar atıldı (289.658 benzersiz soru). Belgedeki anahtar kelimelerle kelime başı eşleşmesi uygulandı.
- Sayılar, bölme ve kalite filtresi öncesi, birden fazla konuya düşenler çıkarılmış:

| Konu | Belge listesi aynen | `ada` ve `dağ` çıkarılınca |
|---|---|---|
| Yemek ve beslenme | 7.733 | 7.740 |
| Teknoloji | 5.298 | 5.312 |
| Coğrafya ve seyahat | 9.242 | 6.926 |
| Birden fazla konu | 79 | 58 |
| Hiçbiri | 267.306 | 269.622 |

- Teknoloji konusunda `telefon` kelimesi 2.122 soruda geçiyor, bunların 1.781'i "telefon numarası" sorgusu (şirket telefonu arama). Bunlar çıkarılırsa teknoloji 3.560 soruya düşüyor. Hedef 3.300, yani grup bölmesi ve kalite filtresinden sonra yetersiz kalma riski var.
- Uyarı: ilk `exec` ile yapılan tekrar çalıştırmada Windows kodlaması (cp1252) yüzünden sayı farklı çıktı (289.676). Bu sonuç geçersiz sayıldı, UTF-8 ile tekrar edildi (289.658).
- Bu sayımlar yalnızca toplam sayı kontrolüdür. Anahtar kelimeler henüz train havuzu üzerinde ayarlanmadı.

### 8. Kullanıcı kararı (13:36)
- "telefon numarası" sorguları teknolojiden çıkarılacak, anahtar kelime listesi genişletilecek, gerekirse konu değiştirilecek.

### 9. `config.yaml` ve `prepare_data.py` (aşama 1) yazıldı (13:38)
- `config.yaml`: seed 42, yollar, veri seti revizyonu, havuz oranları (train 0,70 / val 0,10 / test 0,20), son küme boyutları (2.500 / 300 / 500), konu adları.
- `prepare_data.py pools`: boş satırları atar, soruyu normalize eder (Türkçe küçük harf, noktalama temizliği), benzersiz soruları sıralayıp seed 42 ile sorgu düzeyinde havuzlara böler. Etiketleme yok.
- Havuz oranları test (konu başına 500) gereği teknoloji konusunun küçüklüğüne göre seçildi. Anahtar kelime genişlemesinden sonra gerekirse yeniden bakılır.

### 10. Aşama 1 çalıştırıldı (13:40)
- Ham satır 920.106, temiz 920.097 (9 satır boş metinli). Benzersiz normalize soru 289.657.
- Havuzlar (benzersiz soru): train 202.760, val 28.966, test 57.931. Çıktı: `data/processed/rows_with_pool.parquet` (~322 MB).
- Pasaj çakışma tanısı (etiketten bağımsız, 7.500 rastgele train sorusu vekil alınarak):
  - Val ve test sorularının yaklaşık %94'ünün train pasajlarıyla çakışmayan en az bir satırı var.
  - Satırların %0,5–0,6'sında pozitif, %19'unda negatif pasaj train'de de geçiyor (negatifler birkaç tekrar eden pasajdan geliyor).
- Sonuç: Bölme yaklaşımı değişti. Plandaki "bağlı bileşenler" yerine şu yöntem kullanılacak: son train kümesi seçilir, val/test adayları train pasajlarıyla çakışıyorsa elenir, sonra test seçilir, val test pasajlarıyla çakışanlardan temizlenir. Sebep: negatif pasajlar çok yaygın tekrar ettiği için bağlı bileşenler büyük olasılıkla tek dev kümeye dönüşür. Bunu ölçmedim, yöntem bu gerekçeyle seçildi; çakışma tanısı seçimin yaklaşık %6 kayıpla mümkün olduğunu gösteriyor.

### 11. Anahtar kelime genişletmesi, yalnızca train havuzunda (yaklaşık 13:42–13:50)
- Train havuzundaki (202.760 soru) en sık 700 kelime incelendi. Val ve test sorularının içeriğine bakılmadı.
- `keywords.py` yazıldı: konu başına `prefix` (kelime başı) ve `exact` (tam kelime) listeleri. `ada`, `dağ`, `göl`, `çöl`, `hindi`, `çay` tam kelime kalıbına alındı.
- "Telefon/iletişim/müşteri hizmetleri numarası" sorguları hiçbir konuya atanmaz (dışlama kuralı).
- Sürüm 1, train havuzundan 40'ar soruluk örnekle elle kontrol edildi. Hata kaynakları: `protein`, `besin`, `karbonhidrat` (biyoloji/tıp) ve `uygulama` ("tıbbi uygulama", "genel kabul görmüş uygulama standartları"). Bunlar listeden çıkarıldı. `müşteri hizmet` sorguları için ayrıca dışlama kuralı eklendi.
- Sürüm 2, train havuzundan yeni 20'şer soruluk örnekle elle kontrol edildi (kaba tahmin): açık hata teknoloji 3/20, yemek 4/20, coğrafya 1/20. Liste bu sürümde donduruldu. Test etiketlerinden örnek okunmadı.

### 12. Etiketleme, son küme seçimi, sızıntı kontrolü (13:52)
- `python prepare_data.py select`: havuzlar dondurulmuş kuralla etiketlendi. Sıra: train, sonra test, sonra val. Val/test adayında satırın pozitif veya negatif pasajı daha önce seçilmiş kümelerde varsa o satır elenir, başka temiz satır varsa o alınır, yoksa soru elenir.
- Kotalar tam doldu: her konu train 2.500, val 300, test 500 (toplam 7.500 / 900 / 1.500).
- `assert` kontrolü geçti: train/val/test arasında ortak soru, `query_text`, pozitif veya negatif pasaj yok.
- Çıktılar: `data/processed/train.parquet`, `val.parquet`, `test.parquet`, `selection_report.json`.

### 13. Kullanıcı kararı (13:56)
- Şablon sınırı: "ilçe" (coğrafya), "kalori" (yemek) ve "bilgisayar" (teknoloji) kalıplarının payı kotanın en fazla %15'i. Kural train'e bakılarak belirlendi, aynı kural train, val ve test'e uygulanacak. Çeviri filtresiyle birlikte seçim bir kez yeniden çalıştırılacak. Kota dolmazsa sayılar düşürülmeyecek, durup söylenecek.

### 14. Çeviri/metin kalite filtresi ve şablon sınırı eklendi, seçim yeniden çalıştırıldı (14:01)
- Kurallar yalnızca train havuzuna bakılarak belirlendi (soru uzunluğu ve pasaj uzunluğu dağılımı, URL'li pasajlar, tekrar eden çeviri döngüleri, boşluk doldurma soruları). Tüm eşikler `config.yaml` içindeki `quality` bölümünde.
- Elenen (tüm havuzlar, kural başına): URL'li pasaj satırı pos 15.773 / neg 19.985, tekrar döngülü pasaj satırı pos 9.180 / neg 29.475, tekrar döngülü sorgu 66, harf oranı düşük sorgu 388, kelime sayısı dışı sorgu 60, URL'li sorgu 94. Bir satır birden çok kurala takılabilir.
- Kalite filtresiyle tamamen elenen benzersiz soru: train 7.574 / val 1.058 / test 2.217.
- Şablon sınırı `config.yaml` içindeki `template_cap` bölümünde: kota × 0,15 aşağı yuvarlanarak train 375, val 45, test 75.
- Yeniden çalıştırma tek seferde yapıldı, kotalar doldu, `assert` geçti. Bağımsız ikinci bir betikle de doğrulandı (ortak soru, query_text, pos, neg, pos/neg çapraz: hepsi 0).
- Çeviri hataları kuralla yakalanamadı: yer adları çevrilmiş ("Oak Grove" → "Meşeköy", "Columbia" → "Kolombia"). Raporda sınırlılık olarak yazılacak.

### 15. Kullanıcı kararı (14:03)
- Baseline validation'da ölçülecek, test'e dokunulmayacak. Havuz: 900 validation sorusunun tüm pozitif ve negatif pasajları, tek ortak havuz. Metrikler genel ve konu bazında. Ayrıca train ve val'dan konu başına 50 rastgele soru elle kontrol için çıkarılacak, kurallar bu örnekten sonra değiştirilmeyecek.

### 16. Elle kontrol örneği (14:08)
- `python prepare_data.py check_sample`: nihai train ve val kümelerinden (8.400 satır) konu başına 50, toplam 150 rastgele soru. Test kullanılmadı (kodda `assert`, çıktıda `test` etiketi yok).
- Çıktı: `etiket_kontrol_ornegi.md` (soru, pozitif pasaj, etiketlenen konu, işaretleme kutuları). Kullanıcı elle sayacak, oranlar rapora yazılacak, kurallar değişmeyecek.

### 17. Ortam ve baseline validation ölçümü (14:14)
- `pip install --user sentence-transformers` kuruldu (sentence-transformers 5.5.1, transformers 5.5.4, torch 2.6.0+cpu). Yerelde GPU yok (CPU).
- Model: `ytu-ce-cosmos/modernbert-tr-embed`, revizyon `855820e0079102805908d60d32cd9fd59c970b80` (config.yaml'a sabitlendi), indirildi.
- `evaluate.py` yazıldı. `baseline-val` aşaması yalnız validation okur, `test` kodda reddedilir.
- Havuz: 900 soru, 1.786 benzersiz pasaj (898 benzersiz pozitif, 888 benzersiz negatif). `max_seq_length` 256: en uzun pasaj 133 token, en uzun sorgu (prompt dahil) 61 token, kırpılma yok.
- Sonuç (genel, 900 soru): Recall@10 0,989; MRR@10 0,940; nDCG@10 0,952. Süre: 235 sn (CPU). Ayrıntı: `results/baseline_val.json`.
- Yorum: baseline tavana yakın, eğitimle artış payı çok dar.

### 18. Kullanıcı kararı (yaklaşık 14:30)
- Baseline Recall@10 0,989 ile tavana yakın, bu haliyle eğitimin etkisi ölçülemez. Validation havuzuna, seçim dışında kalan ve train pasajlarıyla çakışmayan satırlardan 10.000 çeldirici eklenecek. Aynı kural test havuzuna da uygulanacak ama test sonucuna bakılmayacak, yalnız havuz kurulacak. Çeldiriciler tüm modellerde aynı, seed config'te. Baseline Colab'da yeniden ölçülecek. Elle kontrol dosyasını kullanıcı okuyup sayıları yazacak.

### 19. Çeldirici havuzu kuruldu (15:02)
- `config.yaml` içine `distractors` bölümü eklendi: 10.000 çeldirici/küme, seed 42, kümeler val ve test.
- `python prepare_data.py distractors`: kaynak, o kümenin soru havuzunda olup SEÇİLMEMİŞ sorulara ait satırlar. Seçilmiş herhangi bir sorunun (train/val/test) tüm satırları dışarıda tutuldu, çünkü aynı sorunun başka bir pozitifi çeldirici olarak girerse yanlış negatif olur. Aynı metin kalite filtresi uygulandı.
- Çeldirici nihai train, val ve test pasajlarının hiçbiriyle çakışmıyor; val ve test çeldiricileri birbirinden ayrık. `assert` geçti, bağımsız betikle de doğrulandı (tüm çakışmalar 0).
- Havuz boyutları: val 11.786 (1.786 soru pasajı + 10.000 çeldirici), test 12.951 (2.951 + 10.000). Test için yalnız havuz kuruldu, hiçbir ölçüm yapılmadı.
- Çıktılar: `data/processed/distractors_val.parquet`, `distractors_test.parquet`, `distractors_report.json` (sha256 değerleri). `evaluate.py` çeldirici dosyasını sha256 ile doğrular, değişirse durur.
- Çeldirici seçimi rastgele (konuya göre değil). Çeldiricilerin kaynak sorgusu parquet'te saklı.
- Eski çeldiricisiz sonuç `results/baseline_val_cekidirisiz.json` olarak saklandı.

### 20. Colab not defteri (15:02)
- `colab_runner.ipynb`: Drive bağlama, sürüm kurulumu (sentence-transformers 5.5.1, transformers 5.5.4), GPU kontrolü, baseline validation ölçümü. Henüz Colab'da çalıştırılmadı.

### 21. Remote Control (yaklaşık 14:55)
- Kullanıcı mobilden erişmek için Remote Control istedi. Açma denemesi başarısız: uygulama onay kutusunu gösteremedi (Claude bilgisayarda ön planda değildi). Kullanıcı kendisi açabilir. Açılmadı.

### 22. Kullanıcı kararı (yaklaşık 15:15)
- Plan onaylandı, kontrol modeli kalsın. Baseline val nDCG@10 >= 0,97 ise çeldiriciler aynı üç konudan yeniden kurulacak ve tekrar ölçülecek (test'e dokunulmayacak). Deneme eğitimi baseline sonucundan sonra başlayacak. Sonunda adım süresi, GPU belleği, pozitif/negatif kosinüs dağılımı ve toplam süre tahmini gösterilecek. Remote Control açılacak, sohbet mobilden de izlenecek.
- Kural `config.yaml` içinde `distractor_rebuild.trigger_baseline_val_ndcg_at_least: 0.97` olarak sonuç görülmeden yazıldı.

### 23. Remote Control (15:17–15:44)
- İkinci denemede açıldı. `get_session` ile doğrulandı: `remoteControlState: on`.

### 24. Prompt hatası bulundu ve düzeltildi (15:30–15:40)
- Modelin `query` prompt'u `...Query:{text}` yer tutucusu içeriyor. `sentence-transformers` prompt'u biçimlendirmez, öne ekler. Önceki baseline ölçümünde ve eski kodda her sorunun önüne "…Query:{text}" yazısı harfi harfine eklenmişti (doğrulandı: kodlanan metin "…Query:{text}Kablosuz kulaklıkların…").
- Validation'da çeldiricisiz küçük havuzda karşılaştırma (nDCG@10): yazılı hâli 0,9520; düzgün şablon (boşluklu `Query: `) 0,9542; prompt'suz 0,9000. Fark küçük ama doğru biçim tercih edildi.
- Düzeltme: `config.yaml` içinde açık `model.query_prompt` ("Instruct: ...\nQuery:" önek, boşluksuz, modelin amaçladığı biçim). `evaluate.py` ve `train.py` bunu kullanıyor. Bu varyant henüz ölçülmedi, ölçüm Colab'daki baseline ile gelecek.
- Eski Colab çalıştırması (varsa) eski prompt ve eski dosyalarla yapılmış olur, geçersiz sayılmalı.

### 25. `train.py` ve Colab hücreleri (15:44)
- `train.py` yazıldı: `trial`, `smoke`, 5 model adı ve `all`. `ContrastiveLoss` (kosinüs mesafesi, margin 0.5), `SentenceTransformerTrainer`, soruya prompt, pasaja önek yok, bf16, her 100 adımda validation nDCG@10 (uzmanlar kendi konusunun 300 sorusu, genel ve kontrol 900 soru, hepsi 11.786 pasajlık havuzda), en iyi checkpoint seçimi yalnız val ile, kaldığı yerden devam.
- Eğitim ayarları `config.yaml` içinde `train` bölümünde: lr 2e-5, batch 32, 3 epoch, warmup %10, margin 0.5, seed 42.
- CPU'da 2 adımlık duman testi geçti (eğitim, değerlendirme, checkpoint anahtarı, kosinüs ölçümü çalışıyor). Geçici çıktılar silindi. Gerçek eğitim henüz çalıştırılmadı.
- Duman testinde (yalnız ilk 30 val satırı, baseline) pozitif kosinüs ort. 0,75, negatif ort. 0,56. Küçük örnek, sonuç değil, kod kontrolü.
- `colab_runner.ipynb`: baseline, karar kuralı hücresi, deneme, tam eğitim hücreleri eklendi. Kurulum `sentence-transformers[train]==5.5.1`.

### 26. Colab: baseline ve deneme eğitimi (kullanıcı çalıştırdı, 17:40–17:59 yerel saat)
- İlk baseline denemesi `val.parquet` bulunamadığı için hata verdi (Drive'da dosya yok/yanlış yer). `evaluate.py`'a eksik dosya ön kontrolü eklendi, dosyalar düzeltilip baseline çalıştı. Karar hücresi: baseline val nDCG@10 < 0,97, "çeldirici kalsın". Baseline'ın tam sayıları henüz tarafıma iletilmedi (Drive'da `results/baseline_val_cekidiricili.json`).
- Deneme eğitimi (A100-SXM4-40GB, torch 2.14.1+cu130, teknoloji verisi, 5.000 çift, 1 epoch, 157 adım) çalıştı. Sonuç `results/train_trial.json` olarak kaydedildi.
- Ölçümler: adım süresi 0,21 sn, 151,5 çift/sn, eğitim 33 sn, GPU bellek tepe 8,59 GB, bir val değerlendirmesi 22,5 sn.
- Teknoloji val sorularında (11.786 pasaj havuzu): nDCG@10 0,9450 → 0,9002, Recall@10 0,983 → 0,957, MRR@10 0,932 → 0,882. Eğitim sonucu AZALTTI.
- Kosinüs (teknoloji val, soru–pasaj çiftleri): pozitif ort. 0,718 → 0,820; negatif ort. 0,539 → 0,608; negatifin 1−margin (0,5) üstünde kalan oranı 0,68 → 0,85; pozitif > negatif doğruluğu 0,967 → 0,960. Pozitifler 1'e çekilirken negatifler de yükseldi.
- Not: `train.py` her 100 adımda değerlendirir, ama uzman eğitimi 471 adım olduğundan son adım (471) aday olmaz; ayrıca adım-0 modeli aday değil. Tam eğitime geçmeden bu değerlendirilmeli.
- Süre tahmini (tam eğitim, 5 model): saf eğitim ~11,5 dk (3.291 adım × 0,21 sn), değerlendirmeler ~16 dk (tahmin, 22,5 sn × yaklaşık 40), Drive'a checkpoint yazma süresi ölçülmedi. Toplam ~27 dk + checkpoint G/Ç.

### 27. Baseline sonuçları alındı (18:05–18:10 yerel saat)
- Dosya: `drive-results/baseline_val_cekidiricili.json` (kullanıcı koydu), `results/` altına da kopyalandı.
- Ortam: A100, torch 2.14.1+cu130; havuz 11.786 pasaj (1.786 soru pasajı + 10.000 çeldirici); düzeltilmiş prompt; 1 pasaj (çeldirici) 256 token üstünde kırpıldı.
- Genel (900 soru): Recall@10 0,9789, MRR@10 0,9235, nDCG@10 0,9373. Teknoloji 0,9833 / 0,9322 / 0,9451. Yemek 0,9800 / 0,9053 / 0,9238. Coğrafya 0,9733 / 0,9330 / 0,9431. nDCG@10 standart hatası yaklaşık 0,006 (genel), 0,010–0,012 (konu).
- Genel nDCG@10 0,9373 < 0,97: çeldirici havuzu yeniden kurulmayacak (kural `distractor_rebuild`).

### 28. İlk denemenin düşüşü kaydedildi (18:17)
- `results/ilk_deneme_dusus.json`: ContrastiveLoss lr 2e-5, 1 epoch, teknoloji. nDCG@10 0,9450 → 0,9002 (−0,0448), Recall@10 −0,0267, MRR@10 −0,0504; kosinüs dağılımı önce/sonra, koşullar ve loss eğrisi. Rapor için kullanılacak.

### 29. Kullanıcı kararı ve kural yazıldı (18:10–18:17)
- Kullanıcı: validation'da tanı denemesi; adaylar ContrastiveLoss lr 5e-6, lr 1e-6 ve üçlülerle MNRL; seçim ölçütü val nDCG@10; baseline'ı en az 1–2 puan geçmeyen aday kabul edilmesin; kural denemeden önce `config.yaml`'a yazılsın; checkpoint seçiminde adım 0 ve son adım aday olsun; kazanan yemek uzmanında da doğrulansın, sonra beş modele geçilsin; test'e dokunulmasın.
- Kural `config.yaml` → `diagnostic` bölümüne denemeler çalıştırılmadan önce yazıldı: kabul = en iyi adım > 0 ve kazanç ≥ 0,01 (kullanıcının "1–2 puan" ifadesinin alt sınırı; 0,02 ve üstü "güçlü", arası "zayıf" olarak raporlanır). Birden çok kabul varsa en yüksek en-iyi nDCG@10 kazanır. Hiçbiri kabul edilmezse veya doğrulama başarısız olursa durulur ve kullanıcıya bildirilir. MNRL adayı lr 2e-5 (ana ayarla aynı) olarak yazıldı; düşük lr'li MNRL varyantı listede yok.
- `train.py` yeniden yazıldı: `loss` seçeneği (contrastive, mnrl), adım 0 ve son adım aday, eşitlikte erken adım korunur, `eval_points: 10` ile ~10 değerlendirme, `diag`, `confirm`, `decide` komutları. CPU'da iki kaybın duman testi geçti; kabul kuralı sahte sonuçlarla 5 senaryoda doğrulandı. Gerçek tanı denemesi henüz çalıştırılmadı.
- `colab_runner.ipynb`: eski deneme hücreleri kaldırıldı; tanı, doğrulama ve karar hücreleri eklendi.

### 30. Tanı denemesi sonuçları (kullanıcı Colab'da çalıştırdı, dosyalar 18:40–18:56 arası alındı)
- Dosyalar `drive-results/` altına çıkarıldı ve `results/` içine kopyalandı. Kabul kuralı yerelde yeniden uygulandı, Colab'ın `diag_karar.json` ile aynı çıktı (`results/diag_karar_colab.json` ile karşılaştırıldı).
- Teknoloji uzmanı, 3 epoch, val nDCG@10 (11.786 pasaj havuzu, 300 soru), adım 0 = 0,9450:

| Aday | En iyi adım | En iyi nDCG@10 | Kazanç | Son adım nDCG@10 | Kabul |
|---|---|---|---|---|---|
| ContrastiveLoss lr 5e-6 | 0 | 0,9450 | 0,0000 | 0,9185 | Hayır |
| ContrastiveLoss lr 1e-6 | 96 | 0,9486 | +0,0035 | 0,9441 | Hayır |
| MNRL (üçlü) lr 2e-5 | 24 | 0,9487 | +0,0036 | 0,9338 | Hayır |

- Kabul kuralı (kazanç ≥ 0,01) sonucu: HİÇBİR ADAY KABUL EDİLMEDİ, kural gereği durulur, beş modele geçilmez, yemek doğrulaması yapılmaz.
- Gözlemler: lr 5e-6'da nDCG@10 adım 48'den itibaren tek yönlü düşüyor (0,9423 → 0,9185). lr 1e-6'da en iyi adımdaki fark yaklaşık 0,0035 (standart hata ~0,010), gürültü düzeyinde. MNRL ilk 24 adımda +0,0037 sonra 0,9321–0,9409 aralığına düşüyor, train loss 0,396 → 0,027 (eğitim verisine çok hızlı uyuyor, val'da karşılığı yok).
- Süreler (Colab, eğitim süresi içine değerlendirmeler dahil): ContrastiveLoss 151–175 sn (0,32–0,37 sn/adım), MNRL 148 sn (0,63 sn/adım), GPU belleği ContrastiveLoss 8,61 GB, MNRL 11,06 GB.
- Sınırlılık: en iyi adım, adım 0 ve ~10 adaydan seçildiği için val kazancı iyimser; tek seed, 300 soru.

## Açık kalanlar
- Tanı sonucu: kabul edilen aday yok. Sonraki adım için kullanıcı kararı bekleniyor (bölüm 7 sırası: veriyi iyileştirme/artırma, sonra başka veri/model; ya da mevcut sonucu raporlayarak 5 modeli yine de eğitmek).
- Elle kontrol sonuçları (etiket ve çeviri oranı) kullanıcıdan bekleniyor.
- Tam eğitim (5 model) henüz başlatılmadı; tanı ve doğrulama sonucuna bağlı.

### 31. Tur 2 (zor negatif) hazırlandı (kullanıcı onayı: seçenek A, bir tur)
- Kullanıcı kararı: madencilik yalnız train soruları + train pasajlarıyla; üstteki 1–2 pasaj atlanacak, pozitiften belirgin düşük puanlılar seçilecek; kural önceden config'e yazılacak (eşik +0,01, adım 0 ve son adım aday); kazanan yemekte doğrulanacak; bu tek tur, olmazsa seçenek B (5 model en az zarar veren ayarla, dürüst rapor). Önceki üç denemenin sonuçları dosyalarda kalacak.
- `config.yaml` sonuna `hardneg` (skip_top 2, min_gap 0,05 kosinüs, 1 negatif, ilk 100 aday, bulunamazsa orijinal negatife dönüş ve sayısı raporlanır) ve `diagnostic_hardneg` (eşik 0,01, 3 aday: MNRL lr 5e-6, MNRL lr 2e-5, ContrastiveLoss lr 1e-6, hepsi minelenmiş negatifle) yazıldı. Tur 1 öncesi config yedeği: `results/config_tur1_oncesi.yaml`. Yazım, sonuçlar görülmeden önce yapıldı.
- `mine_hardneg.py` (yeni): train.parquet pozitif+negatif pasajları (14.013 benzersiz) korpus, baz model + aynı prompt ile skorlar; pozitifin kendisi dışlanır; en üst 2 aday atlanır; pozitiften ≥0,05 düşük olanlar arasından en yüksek skorlu seçilir; `data/processed/hardneg_train.parquet` ve `hardneg_report.json` yazar. Val/test okunmaz. Sentetik testte seçim sırası, boşluk koşulu ve fallback doğrulandı.
- `train.py`: `hn`, `hnconfirm`, `hndecide` komutları; hardneg satırları train ile birebir hizalı (assert). CPU duman testi geçti. Gerçek koşu Colab'da.
- Tur 1 dosyaları (`train_diag_*.json`, `diag_karar.json`) değiştirilmedi.

### 32. Tur 2 sonucu ve seçenek B'ye geçiş (kullanıcı çıktıları yapıştırdı)
- Madencilik (7.500 train sorusu, 14.013 train pasajı): fallback 208 (%2,8; coğrafya 75, teknoloji 58, yemek 75). Medyan seçilen sıra 3; pozitif skor ort. 0,724, orijinal negatif 0,537, minelenmiş 0,623 (pozitiften ortalama fark 0,106). Seçilenlerin %95,5'i orijinal negatiften farklı. Örneklerde yanlış negatif görünmedi ama bazıları konu olarak çok yakın (ör. "Doritos Nacho Cheese kalori" pozitife yakın); aynı soruya cevap verebilen negatif ihtimali tamamen elenemedi.
- `hndecide` (teknoloji val, adım 0 = 0,9450): hn_mnrl_lr5e-6 en iyi 0,9460 (adım 96, +0,0010), son 0,9399; hn_mnrl_lr2e-5 en iyi adım 0 (0,0000), son 0,9283; hn_contrastive_lr1e-6 en iyi 0,9500 (adım 48, +0,0050), son 0,9450. Kabul edilen aday yok, kural gereği doğrulama yapılmadı.
- Kullanıcının önceden verdiği karar uyarınca seçenek B'ye geçildi. Ayar `config.yaml` → `option_b` bölümüne yazıldı: 6 adayın (Tur 1 + Tur 2) arasından son adım farkı en küçük olan hn_contrastive_lr1e-6 (son − adım0 = 0,0000). `train` bölümü: loss contrastive, lr 1e-6, hardneg true, select_trained_only true. Yedek: `results/config_tur2_sonrasi.yaml` (B yazılmadan önceki hali).
- Karar notu: adım 0 en iyi checkpoint adayı olursa "uzman" = eğitimsiz baseline olur ve karşılaştırma anlamsızlaşır. Bu yüzden tam eğitimde saklanan model yalnız adım>0 arasından seçilir; adım 0 ve `adim0_en_iyi_olurdu` bayrağı sonuç dosyasında kayıtlı. Eğitim kazancı iddia edilmeyecek.
- `train.py`: `select_trained_only` ve hardneg ile tam eğitim eklendi. Tur 2 sonuç JSON dosyaları kullanıcıdan henüz alınmadı (yalnız yapıştırılan çıktı var).

### 33. Tur 2 dosyaları Drive'dan okundu (19:4x)
- `H:\My Drive\contrastive-ensembles` altından `train_hn_*.json`, `diag_karar_hardneg.json`, `hardneg_report.json` yerel `results/` içine kopyalandı (Drive'a yazılmadı). Yapıştırılan çıktıyla uyumlu: `hndecide` sonucu aynı.
- Ek ayrıntılar: hn_mnrl_lr5e-6 loss 0,492 → 0,141, GPU 8,88 GB, 0,63 sn/adım; hn_mnrl_lr2e-5 loss 0,471 → 0,033 (eğitim verisine hızla uyum, val'da karşılık yok); hn_contrastive_lr1e-6 6,35 GB, 0,35 sn/adım, Recall@10 0,9833 → 0,99 (adım 96'dan sonra), MRR en iyi adım 48'de 0,9388, nDCG adım 48'den sonra 0,9450'ye geri geliyor. Not: `en_iyi_kosinus` en iyi checkpoint'in kosinüsüdür; hn_mnrl_lr2e-5'te en iyi adım 0 olduğu için önce/sonra aynı çıkıyor.
- Drive'daki `config.yaml` ve `train.py` Tur 2 sürümü (19:08); seçenek B değişiklikleri henüz yüklenmedi. Kullanıcı Colab adımlarını henüz yapmadı.

### 34. Drive dosyaları doğrulandı, eğitim başladı, plan dosyası (19:5x)
- Drive'daki `config.yaml`, `train.py`, `mine_hardneg.py`, `evaluate.py` yerel sürümlerle aynı bulundu; B ayarı yüklenmiş. Kullanıcı beş modelin eğitimini Colab'da başlattı (sürüyor).
- `proje-plani-asamalari.md` oluşturuldu: 27 aşama tablosu (✅/⏳/⬜/⛔), kurallar ve rapora girecek sınırlılıklar.

### 35. Beş modelin eğitimi bitti, val sonuçları okundu (Colab, 19:4x–20:19; dosyalar Drive'dan okundu)
- Ayar: ContrastiveLoss, lr 1e-6, zor negatif, 3 epoch, checkpoint yalnız adım>0. Hepsi kesintisiz (devam:false). `models/<ad>/best` beş klasörde yerinde. JSON'lar yerel `results/` içine kopyalandı.
- Val nDCG@10, adım 0 → en iyi adım (kazanç) → son adım:
  - expert_teknoloji (300 soru): 0,9450 → 0,9500 (adım 48, +0,0050) → 0,9450
  - expert_yemek_beslenme: 0,9204 → 0,9239 (adım 144, +0,0035) → 0,9168
  - expert_cografya_seyahat: 0,9404 → 0,9417 (adım 96, +0,0013) → 0,9334
  - general (900 soru): 0,9353 → 0,9376 (adım 141, +0,0023) → 0,9173
  - control (900 soru): 0,9353 → 0,9374 (adım 96, +0,0021) → 0,9335
- Hiçbirinde adım 0 en iyi değil, ama kazançlar standart hatanın (≈0,010 konu, ≈0,006 genel) altında; seçilen en iyi adım val'da seçildiği için iyimser. Son adımda coğrafya, yemek, general düşüşte (en çok general −0,018, 1.407 adım).
- Not: general/control adım-0 nDCG@10 0,9353, `evaluate.py` baseline'ı 0,9373 (genel). Fark ölçüm yöntemi (InformationRetrievalEvaluator ile kendi sıralamam, eşit skor/yinelenen pasaj ele alışı); karşılaştırmalar kendi içinde tutarlı. Final tabloda tüm sistemler aynı `evaluate.py` koduyla ölçülecek. En iyi checkpoint'i yeniden yüklediğimde değerler 0,0004 oynadı (bf16/encode gürültüsü).
- Süreler (Colab): uzman 240–249 sn (0,51–0,53 sn/adım), general 389 sn, control 253 sn. GPU ≤ 8,6 GB.
- `proje-plani-asamalari.md` aşama 21 ve 22 işaretlendi.

### 36. Model sabit kararı ve Deney 2 için veri araştırması (20:4x)
- Kullanıcı: `ytu-ce-cosmos/modernbert-tr-embed` ödev gereği zorunlu, değiştirilemez. Ödev: "eğitimlerde test başarısı artışı sağlanmalı; olmuyorsa model, hiperparametre, veri kümesi değişimine gidilmeli". Test'e ayar için bakılmayacak; değişiklikler val'de denenir, seçilen hat test'te bir kez ölçülür.
- Karar: Deney 1 (MS MARCO-TR) sonuçları saklanır; Deney 2 baseline'ın görmediği bir veriyle yapılacak; iki deney tanımlayıcı olarak karşılaştırılacak (kontrollü değil: farklı veri ve baseline).
- Model kartı (birincil kaynak, alt ajan okudu): öğretmen Qwen3-Embedding-8B, ~7,9M Türkçe pasaj damıtma; retrieval aşaması InfoNCE (batch içi + zor negatif) + öğretmen sıralamasına KL; veriler: msmarco-tr, SQuAD-TR (train/dev), boun-tabi/nli_tr, STS-B, sınıflandırma alanı metinleri (yorum, haber, sosyal medya). Kartta kendi bildirdiği nDCG@10: MSMarcoTR 57,87; NFCorpusTR 9,47; SCIDOCS-TR 3,37; FiQA-TR 46,20; ArguAna-TR 50,01; CQADupstack-Gaming-TR 56,37; Quora-TR 95,18 (bizim havuzla doğrudan karşılaştırılamaz: tam korpus, çok daha zor).
- Not: model kartındaki kullanım örnekleri `mrbesher/modernbert-tr-embed` yüklüyor; biz `ytu-ce-cosmos/modernbert-tr-embed` revizyon 855820e0'ı sabitleyerek kullanıyoruz.
- `newmindai/ms-marco-turkish-triplets`, `parsak/msmarco-tr`'den biçimlendirilmiş (920.106 satır, yalnız train): baseline'ın gördüğü veriyle büyük olasılıkla aynı çeviri/metinler (kart hangi msmarco-tr deposunu kullandığını belirtmiyor).
- TR-MTEB org'unda (`trmteb`, 37 veri seti) retrieval veri setleri: nfcorpus-tr (beslenme/sağlık), fiqa-tr, scidocs-tr, arguana-tr, scifact-tr, quora-tr, cqadupstack-gaming-tr, tquad, squad-tr, msmarco-tr; ayrıca `*_fine_tuning_dataset` sürümleri ve haber kategori veri setleri (75haber, news-cat, ts_timeline_news_category). TurHistQuadRetrieval yalnız test bölümü (Osmanlı tarihi), ince ayara uygun değil. Üç konumuza (teknoloji, yemek, coğrafya/seyahat) doğrudan karşılık gelen veri seti bulunamadı; ayrıntı doğrulanmadı.
- Dikkat: alt ajan raporunun bir kısmı (ms-marco-triplets sayfası) kendi özetidir, kelimesi kelimesine değil. Hiçbir veri indirilmedi, hiçbir şey çalıştırılmadı.
- `proje-plani-asamalari.md`: Deney 2 tablosu (D2-1…D2-7) eklendi, Deney 1 test aşamaları askıya alındı.

### 37. Aday veri setleri kartlarıyla ve veri sunucusuyla doğrulandı (20:5x)
- Proje şartı (kullanıcı hatırlattı): eğitim ≥ 2.000 soru, test ≥ 500 soru, aynı pozitif-negatif çift veri tabanının konuya göre ayrılmış alt kümeleriyle uzmanlar + tüm veriyle bir model, model `cosmos/modernbert-tr-embed`; eğitimde test başarısı artmalı, olmazsa model/hiperparametre/veri değişir.
- Alt ajan, 8 `trmteb` veri setini veri sunucusu (datasets-server) ve sayfalardan okudu (hepsi indirmesiz). Bulgular:
  - `nfcorpus-tr`: qrels (train 110.575 / dev 11.385 / test 12.334 satır) + ayrı `queries` (3.237) ve `corpus` (3.633). Konu etiketi yok, negatif yok, tek alan (beslenme/sağlık). Toplam sorgu 3.237 olduğu için üç uzmana ≥2.000 soru ayrılamaz.
  - `nfcorpus-tr_fine_tuning_dataset`: (anchor, positive) çiftleri, 110.575 satır, anchor tekrar ediyor (benzersiz soru sayısı doğrulanmadı), etiket/negatif yok, lisans/kaynak kartta yok.
  - `cqadupstack-gaming-tr`: yalnız test qrels (2.263), 1.595 sorgu, 45.301 pasaj: ≥2.000 eğitim sorusu şartını karşılamaz. Apache-2.0, makine çevirisi.
  - `75haber` (75 satır, 5 kategori), `news-cat` (1.150 satır, 5 kategori: sağlık, spor, ekonomi, siyaset, magazin), `ts_timeline_news_category` (4.080 cümle, 12 kategori): tek metin + etiket, soru/pozitif yok, retrieval çifti değil; lisans belirsiz.
  - `fiqa-tr_fine_tuning_dataset`: (anchor, positive), train 14.166, dev 1.238, test 1.706; finans; etiket/negatif yok; anchor tekrarı var.
  - `turkish_weakly_supervised_contrastive_learning_dataset_filtered`: 2.988 cümle çifti + benzerlik skoru; konu yok.
- Sonuç: 8 adayın hiçbirinde konu etiketli (sorgu, pozitif, negatif) üçlü yok. Etiketli konu bölmesi ya da ≥2.000 soru/uzman şartı hiçbiriyle sağlanmıyor. Tüm veri setlerinde "baseline görmedi" kanıtlanmadı (model kartı yalnız bazı veri setlerini sayıyor).
- Henüz bakılmayanlar: `trmteb/turkish_embedding_model_training_data` (61M satır) ve `cleaned_...colab` sürümü, trmteb dışı Türkçe üçlü/çift veri setleri.

### 38. Seçenek A tamamlandı: kalan adaylar da uygun değil (21:0x)
- `trmteb/turkish_embedding_model_training_data`: 60.957.344 satır (train 57,9M, val 3,0M), sütunlar `sentence1, sentence2, label` (label hep 1), yalnız zayıf denetimli cümle çifti, negatif yok, konu/kaynak sütunu yok, ~50 kaynak karışık, lisans "mixed-sources / yalnız akademik araştırma". Kartta msmarco-tr/squad-tr anılmıyor, hangi modellerin eğitildiği belirtilmiyor.
- `trmteb/cleaned_turkish_embedding_model_training_data_colab`: 102 config (kaynak config adında: news-tr, wikipedia, zynp_technopat (7,0M çift, teknoloji forumu), onedio, ccnews, nli, instruction setleri…), `default` 32,5M train; sütunlar `sentence1, sentence2, similarity (≥0,40, e5 ile filtrelenmiş)`; üçlü ve negatif yok; kart "TR-MTEB'in gömme modellerini eğitmek için" diyor, ytu-ce-cosmos'tan bahsetmiyor (kart özeti kısmen model özeti).
- trmteb dışı (arama sonuçları, doğrulanmadı): `mertcobanov/all-nli-triplets-turkish` (~291k NLI üçlüsü; baz model nli_tr ile eğitilmiş, konu yok), ImplicaTR (NLI), `emrecan/nli_tr_for_simcse` (NLI), `Metin/WikiRAG-TR` (~6 bin sentetik soru-cevap, tohum kategorileri bilim/teknoloji/mühendislik/matematik/tarih/sosyal: şart için çok küçük, 3×2.000 + test 500 sığmaz), `avometre/turkish-wikipedia-qa` (100K–1M, kategori doğrulanmadı), MedTurkQuAD (tıbbi tek alan).
- Sonuç: şartı (konuya ayrılmış üçlü/çift veri tabanı, ≥2.000 eğitim sorusu/uzman, ≥500 test sorusu, soru-pasaj retrieval) karşılayan, baseline'ın görmediği veri seti bulunamadı. Kullanıcının önceden verdiği karar: uygun yoksa seçenek B'ye geç.

### 39. Tur 3 (zor örneklerle eğitim) hazırlandı (21:1x)
- Kural `config.yaml` → `hardex` ve `diagnostic_hardex` (denemeden önce yazıldı; yedek: `results/config_hardex_oncesi.yaml`): zorluk = eğitimsiz baz modelde (train korpusu, 14.013 pasaj) pozitif skor − pozitif dışı en yüksek skor; yalnız train. 3 aday: (1) hardest2000 + ContrastiveLoss lr 1e-6, (2) oversample4 (marj<0 sorular 4 kez) + ContrastiveLoss lr 1e-6, (3) hardest2000 + MNRL lr 5e-6; hepsi zor negatifli, hepsi ≥2.000 benzersiz soru. Kabul: val nDCG@10 kazancı ≥ +0,01, adım 0 ve son adım aday; kazanan yemekte doğrulanır; kabul yoksa durulur.
- Kod: `train_difficulty.py` (yeni), `train.py` (`hx`, `hxconfirm`, `hxdecide`; `apply_subset`; eğitim soru sayısı <2.000 ise hata). Sentetik testler: zorluk hesabı bağımsız doğrulandı, en zor 2.000 doğru seçildi, oversample sayıları beklenenle eşit, CPU duman testi geçti.
- Not defteri: Tur 3 hücreleri eklendi. Gerçek koşu henüz yapılmadı.
- Beklenti (hipotez, kanıt değil): zor örnek odaklı eğitim kayıp çarpılmasını azaltabilir, ama baseline'ın geçmiş verisi aynı dağılımdan olduğu için büyük kazanç beklenmiyor.

### 40. Tur 3 sonuçları (Drive'dan okundu, 22:0x–22:21 koşuları)
- `train_difficulty_report.json`: 7.500 train sorusu, marj ort. 0,051; pozitif 1. sırada olan %74,8; marj<0 (baz model pozitifi 1. sıraya koymayan) 1.892 soru (teknoloji 647, yemek 836, coğrafya 409). Not: train korpusundaki negatifler veri setinin kendi zor negatifleri olduğu için val havuzundaki rastgele çeldiricilerden daha zor; "zor" kısmen bu korpus bileşiminden. Marj<0 olanlar arasında etiketlenmemiş başka doğru pasajlar da olabilir (hipotez, ölçülmedi).
- Teknoloji val nDCG@10 (adım 0 = 0,9450):
  - hx_hardest2000_contrastive_lr1e-6 (2.000 soru, 375 adım): en iyi 0,9501 (adım 114, +0,0050), son 0,9453.
  - hx_oversample4_contrastive_lr1e-6 (2.500 benzersiz soru, 8.882 örnek, 834 adım): en iyi 0,9499 (adım 168, +0,0049), son 0,9452.
  - hx_hardest2000_mnrl_lr5e-6 (189 adım): en iyi 0,9468 (adım 19, +0,0018), son 0,9379.
- `hxdecide`: kural kazanç ≥ +0,01; hiçbiri kabul edilmedi. Kural gereği duruldu, doğrulama (yemek) yapılmadı.
- Toplam: val'de 3 tur + deneme, 10 farklı ayar denendi; en büyük kazanç +0,0050 (teknoloji, en iyi adım, iyimser). Desen aynı: erken adımlarda +0,003…+0,005 tepe, son adımda adım 0 düzeyine dönüş (ContrastiveLoss lr 1e-6) ya da düşüş (MNRL, büyük lr).
- Dosyalar yerel `results/` altına kopyalandı. `proje-plani-asamalari.md` güncellendi.

### 41. Kullanıcının önerdiği üç veri seti incelendi (22:5x)
- `Holmeister/TRNews-single`: train 15.000 / val 750 / test 5.000; satır = talimat + "Haber metni: <makale>" → başlık; makale medyan 1.228 karakter (ort. 1.899, max 68 bin); başlık medyan 39 karakter; konu/kategori sütunu yok; lisans belirtilmemiş; kaynak Baykara & Güngör (2022); bazı makaleler yarıda kesik/boşluklu. Retrieval çifti: başlık → makale (zayıf, telgraf gibi sorgu).
- `Holmeister/MLSUM-single`: train 20.000 / val 1.000 / test 5.000; satır = talimat + "Metin: <makale>" → özet; makale medyan 1.457 karakter, özet medyan 136; konu sütunu yok; lisans belirtilmemiş; MLSUM (Scialom 2020); bazı özetler "..." ile kesik. Retrieval çifti: özet → makale. TR-MTEB eğitim kaynak listesinde `mlsum` ve haber kaynakları var (baseline'ın aynı veriyi görüp görmediği bilinmiyor).
- `alibayram/doktorsitesi`: erişim kapılı (gated; veri sunucusu 401), yalnız kart metni okunabildi: 167.732 hasta sorusu + doktor cevabı (doktorsitesi.com), sütunlar `doctor_title, doctor_speciality, question_content, question_answer`; lisans çelişkili (kart CC BY-NC 4.0, meta cc-by-4.0); kişisel veri notu yok; kategori sayıları görülemedi. Soru → cevap retrieval çifti ve konu bölmesi (`doctor_speciality`) mümkün görünüyor, doğrulanmadı.
- Değerlendirme: haber setlerinde konu yok (anahtar kelimeyle etiketleme gerekir), sorgu zayıf, pasajlar uzun (256 token kırpılır), baseline haber verisi görmüş olabilir; doktorsitesi şartı (gerçek konu etiketi, çok büyük, orijinal Türkçe/çeviri değil, soru-cevap) en iyi karşılayan aday. Riskler: sağlık verisi/kişisel veri, şablon cevaplar (yanlış negatif), lisans, erişim.

### 42. doktorsitesi verisi incelendi (kullanıcı `git clone` ile Drive'a indirdi; 22:4x)
- Konum: `H:\My Drive\contrastive-ensembles\data\raw_d2\doktorsitesi\data\` (gerçek parquet dosyaları, LFS işaretçisi değil). Yalnız okundu; yerel proje klasörüne henüz kopyalanmadı. İşlem toplu istatistikle yapıldı, soru metinleri rapora/günlüğe yazılmadı.
- Bölümler: train 150.105, test 37.527, `title_spec_combined` 187.632 (= train+test), `balanced_2_*` (8.000 / 800). Sütunlar: `doctor_title, doctor_speciality, question_content, question_answer`; boş değer yok.
- Konu: 116 farklı `doctor_speciality`; en büyükler: kadın hastalıkları ve doğum 35.897 (alt dallarla ~48,6 bin), beyin ve sinir cerrahisi 13.912, üroloji 11.620, ortopedi 7.900, genel cerrahi 7.313, dahiliye-nefroloji 7.100, psikiyatri 3.557, psikoloji 2.920.
- Uzunluk: soru medyan 374 karakter (52 kelime), cevap medyan 141 karakter (18 kelime, ~28 token; p95 ~118 token); %26,6 cevap <80 karakter.
- Kalite sorunları: yinelenen soru metni 26.582 (%14), yinelenen cevap metni 33.643, yinelenen (soru,cevap) 23.193; orijinal train ile test'te 8.209 aynı soru (özgün bölme sızıntılı, kendi bölmemizi yapacağız); en sık cevaplar şablon/URL ("www.<doktor>.com" ~1.313 kez; "mr raporunuza göre acil..." ~765); cevapların %20,4'ü "merhaba" ile başlıyor.
- Kimlik desenleri (yalnız sayı): e-posta soruda 319, cevapta 1.106; URL soruda 629, cevapta 6.525; telefon deseni 1; 11 haneli no 0. İsimler taranmadı.
- Lisans: README üst bilgisi `cc-by-4.0`; kart metnindeki ticari olmayan notu bu taramada doğrulanmadı (bkz. önceki kayıt: çelişkili).
- Değerlendirme: soru→cevap retrieval ve gerçek konu etiketi mümkün; cevaplar kısa ve genel olduğu için yanlış negatif/belirsiz eşleşme riski yüksek, temizlik şart.

### 43. Deney 2 kuralları yazıldı ve veri hazırlandı (22:4x–22:5x, yerelde; soru/cevap metni hiçbir yere yazılmadı)
- `config.yaml` → `d2` bölümü baseline ölçülmeden önce yazıldı (yedek: `results/config_d2_oncesi.yaml`): konu seti T3 (kadın hastalıkları ve doğum; beyin ve sinir cerrahisi; psikiyatri+psikoloji; slug önekleriyle), temizlik kuralları, kotalar 2.000/300/500 (konu başına), kabul eşiği baseline val nDCG@10 ≤ 0,85. Ek kural (kullanıcıya bildirilecek): soru en az 20 karakter (16 satır atıldı).
- Ham parquet (train+test) yerel `data/raw_d2/`'ye kopyalandı (Drive'daki klonun kopyası; `.git` kopyalanmadı).
- `prepare_data_d2.py`: huni (187.632 ham): soru ≥20 karakter −16 → url/e-posta/telefon −8.580 → cevap ≥80 karakter −49.356 → yinelenen soru −19.268 → cevap >3 kez yinelenen −4.414 → **105.998 temiz satır**. Konu başına temiz satır: kadın-doğum 26.494, beyin-sinir 5.208, ruh sağlığı 4.435 (benzersiz cevap 26.469 / 4.970 / 4.429).
- Bölme birimi: aynı normalize cevap grubu (tek bölmeye gider), sıra test → val → train. Kotalar dolduruldu, sayı düşürülmedi: train 2.000, val 300, test 500 her konuda (toplam 6.000/900/1.500). Eğitim ≥2.000 soru ve test ≥500 soru şartları sağlandı.
- Çeldirici: seçilmemiş, kullanılan cevap gruplarının dışındaki benzersiz cevaplardan (97.212 aday, tüm uzmanlıklardan) val için 10.000, test için 10.000 (ayrık). Hash `data/processed_d2/distractors_report.json`'da. Test havuzu yalnız kuruldu, sonucuna bakılmadı.
- Sızıntı kontrolleri (sorgu train/val/test, pozitif pasaj, çeldiriciler ↔ tüm pozitifler, val ↔ test çeldiricileri): hepsi 0.
- Seçilen veri istatistikleri: soru medyan 57 kelime (p95 139), cevap medyan 26 kelime (p95 97); cevapların %29,4'ü "merhaba" ile başlıyor; "Dr./Prof./Op. <İsim>" deseni soruda 23, cevapta 891 satır (doktor imzaları; temizlikte atılmadı, kurala dahil değildi; sınırlılık olarak rapora). Train uzmanlık dağılımı: kadın-doğum 1.449 ana dal + 551 alt dal, ruh sağlığı 1.208 psikiyatri + 766 psikoloji + 26 diğer, beyin-sinir tek dal.
- Sıradaki: kodu Deney 2 veri yoluna uyarlama (küçük anahtar), baseline val ölçümü Colab'da (eşik ≤ 0,85).

### 44. Deney 2 kodu ve tek komut hazırlandı (23:0x)
- `config.yaml` sonuna `diagnostic_d2` yazıldı (baseline ölçülmeden önce; yedek `results/config_d2_tani_oncesi.yaml`): tanı konusu beyin_sinir_cerrahisi, doğrulama konusu ruh_sagligi; 5 aday, hepsi zor negatifli: ContrastiveLoss lr 1e-6 / 5e-6 / 2e-5, MNRL lr 5e-6 / 2e-5; kabul kazanç ≥ +0,01, adım 0 ve son adım aday. Zor negatif yedeği (uygun aday yoksa): train korpusundan farklı konulu rastgele pasaj.
- Kod: `EXPERIMENT=d2` ortam anahtarı (`evaluate.load_config` yolları/konuları değiştirir; Deney 1 dosyalarına dokunulmaz; çıktılar `results_d2/`, `models_d2/`), negatifsiz veri desteği (havuz, kosinüs istatistiği, madencilik), `train.py dx|dxconfirm|dxdecide`, yeni `run_d2.py` (baseline → eşik → madencilik → 5 aday → karar → doğrulama → özet; bitmiş aşamaları atlar; test ve beş modelin tam eğitimi yok).
- Yerel testler (CPU): d2 yolları ve konuları doğru; val havuzu 900 soru + 10.000 çeldirici = 10.885 pasaj (çeldirici hash doğrulandı); `load_split('test')` reddediliyor; yedek negatifler hep farklı konudan; CPU duman eğitimi geçti; karar kuralı sahte sonuçlarla doğru (kazanan: kazancı ≥0,01 olan en iyi aday); eşik durdurma sahte baseline (0,91 > 0,85) ile doğrulandı. Sahte dosyalar silindi.
- Düzeltilen küçük hata: karar mesajında konu adı sabit "teknoloji" yazıyordu, artık yapılandırmadaki konuyu yazıyor.
- Colab'a yüklenecek: `config.yaml`, `evaluate.py`, `train.py`, `mine_hardneg.py`, `run_d2.py` (proje klasörü) ve `data/processed_d2/` içinden yalnız `train.parquet`, `val.parquet`, `distractors_val.parquet`, `distractors_report.json`. `test.parquet` ve `distractors_test.parquet` Colab'a yüklenmedi (test kapalı kalır).

### 45. Deney 2 Colab'da başlatıldı (A100) — baseline val sonucu
- Drive'a kod + `data/processed_d2/` (test hariç) yüklendi, içerik doğrulandı; eski Drive kodu `results/yedek_kod_drive_once/` altına yedeklendi. Colab yeniden bağlandı (NVIDIA A100-SXM4-40GB), kurulum hücresi çalıştı, `!python run_d2.py` başlatıldı.
- **Baseline val (900 soru, havuz 10.885 pasaj):** genel Recall@10 0,3067 | MRR@10 0,1964 | nDCG@10 **0,2225** (SE 0,012). Konu bazında nDCG@10: kadın-doğum 0,1998; beyin-sinir 0,1218; ruh sağlığı 0,3459.
- Eşik kuralı (≤ 0,85) → **devam** (kazanç alanı büyük; Deney 1'de 0,937 idi). Hat sırada: zor negatif madenciliği, 5 aday, karar, doğrulama.
- Not: bu düşük baseline, doktorsitesi verisinin zorluğunu (cevap soruyla zayıf eşleşiyor, çeldiriciler aynı alandan) gösterir; yorum sonuçlar gelince.

### 46. Deney 2 tanı + doğrulama sonuçları (Colab bitti, 16 Aralık ~23:50)
Sonuçlar Drive `results_d2/` altında okundu (diag_karar_d2.json). Tanı konusu beyin_sinir_cerrahisi (val nDCG@10, adım 0 = 0,1188), kural kazanç ≥ +0,01:
- contrastive lr1e-6: +0,0039 (red) | lr5e-6: 0,0000 (adım 0, son 0,0822; red) | lr2e-5: 0,0000 (adım 0, son 0,0888; red)
- MNRL lr5e-6: +0,0694 (adım 171; kabul, güçlü) | **MNRL lr2e-5: +0,1012 (0,1188 → 0,2200; adım 171; son 0,2139; kabul, güçlü) → kazanan**
- Doğrulama (ruh_sagligi, MNRL lr2e-5): 0,3469 → 0,5155 (+0,1686; adım 152; son 0,5114) → **DOĞRULANDI**, güçlü.
Not: 300 soruluk val SE ≈ 0,017–0,024; kazançlar bunun çok üstünde. Test açılmadı; beş model eğitilmedi.

### 47. Deney 2 — beş model eğitimi hazırlandı (17 Aralık)
- `config.yaml` sonuna `train_d2` (MNRL, lr 2e-5, zor negatif) eğitimden önce yazıldı (yedek `results/config_d2_bes_model_oncesi.yaml`). `evaluate.load_config` d2 modunda bunu `train` bölümüne uygular (Deney 1 ayarı değişmez: contrastive 1e-6).
- Yeni `run_d2_train.py`: expert×3, general, control sırayla eğitir (bitenleri atlar), sonda val özet tablosu basar. Test yok.
- Yerel doğrulama: uzmanlar 2.000/2.000/2.000 benzersiz soru; general 6.000 (konu başına 2.000); control 2.000 (704/653/643, seed 42). Hepsi ≥ 2.000 şartını sağlıyor.
- Drive'a yüklendi: config.yaml, evaluate.py, run_d2_train.py (içerik doğrulandı).

### 48. Deney 2 — beş model eğitildi (17 Aralık 00:35–00:58, Colab A100; hepsi kesintisiz)
Val nDCG@10 (IR değerlendiricisi; uzmanlar kendi konusunun 300 sorusu, general/kontrol 900 soru), adım 0 → en iyi (adım) → son:
- expert_kadin_dogum 0,2028 → 0,3130 (152; +0,1102) → 0,3059
- expert_beyin_sinir_cerrahisi 0,1188 → 0,2200 (171; +0,1012) → 0,2139
- expert_ruh_sagligi 0,3469 → 0,5155 (152; +0,1686) → 0,5114
- general (6.000 soru) 0,2228 → 0,3544 (564; +0,1315) → 0,3544
- control (2.000 karışık) 0,2228 → 0,3137 (114; +0,0909) → 0,3032
Hepsi baseline'ın çok üstünde. Uzman-genel kıyası için konu bazında aynı havuzda ölçüm gerekir (henüz yapılmadı). Test açılmadı.

### 49. Deney 2 — karşılaştırma planı yazıldı ve val ölçümü hazırlandı (17 Aralık)
- `config.yaml` sonuna `compare_d2` (val/test'ten ÖNCE; yedek `results/config_d2_karsilastirma_oncesi.yaml`): sistemler (baseline, general, control, uzman_oracle, ensemble_mean, ensemble_routed), yönlendirici (baz model gömmeleriyle train konu merkezleri, en yakın merkez), eşli bootstrap (10.000, tohum 42, %95), ana karşılaştırmalar K1–K8, yorum kuralı (aralık 0'ı dışlamıyorsa "fark kanıtlanamadı"; yön hipotezi yok; çoklu karşılaştırma düzeltmesi yok → açıklayıcı).
- Yeni `compare.py` (yalnız val; test reddedilir). Yerelde bootstrap mantığı sentetik veriyle test edildi. Drive'a yüklendi.
- Colab'da çalıştırma başlatıldı; runtime boşta kalmaktan kopmuştu, yeniden ayrılıyor.

### 50. Deney 2 — val karşılaştırması çalıştı (17 Aralık, Colab A100, 234 sn; test açılmadı)
`compare.py` → `results_d2/compare_val.json` (aynı 900 soru, aynı havuz: 10.885 pasaj; sha256 eşleşti). Drive bağlantısı ilk denemede "mount failed" verdi (izin penceresi zamanında onaylanmadı), ikinci denemede sorunsuz bağlandı.
Genel nDCG@10 (val): baseline 0,2225 | general 0,3460 | control 0,3125 | expert_oracle 0,3475 | ensemble_mean 0,3096 | ensemble_routed 0,3466. Konu bazında (kadın-doğum / beyin-sinir / ruh sağlığı) general 0,3145/0,2224/0,5011; expert_oracle 0,3109/0,2186/0,5131.
Yönlendirici doğruluğu 0,927 (kadın-doğum 0,953; beyin-sinir 0,883; ruh sağlığı 0,943).
Eşli bootstrap farkları (nDCG@10, %95 aralık; yalnız aralık 0'ı dışlarsa "fark var"):
- K1 expert_oracle−general +0,0015 [−0,011; +0,014] → kanıtlanamadı
- K2 expert_oracle−control +0,0351 [+0,022; +0,048] → fark var
- K3 ensemble_mean−general −0,0364 [−0,051; −0,023] → fark var (ensemble ortalaması genelden KÖTÜ)
- K4 ensemble_routed−general +0,0006 [−0,012; +0,012] → kanıtlanamadı
- K5 general−baseline +0,1235 [+0,101; +0,145] → fark var
- K6 general−control +0,0335 [+0,019; +0,048] → fark var
- K7 ensemble_mean−expert_oracle −0,0380 [−0,052; −0,025] → fark var
- K8 ensemble_routed−expert_oracle −0,0010 [−0,005; +0,003] → kanıtlanamadı
Yorum: Eğitim baseline'ı belirgin artırdı. Uzmanlar ve yönlendirmeli ensemble, tüm veriyle eğitilen genel modele eşit; üstünlük kanıtlanamadı. Uzman, aynı boyutlu karışık veriyle eğitilen kontrolden iyi (konu uzmanlığının, veri boyutundan bağımsız bir etkisi olabilir), ama genel model (3 kat veri) uzmanı yakalıyor. Skor-ortalaması ensemble'ı zayıf: konu dışı uzmanların skorları gürültü katıyor. Not: val sayıları en iyi adım seçiminden dolayı iyimser; adil kıyas yalnız test'te.

### 51. Deney 2 — TEST açılışı için onay ve plan (17 Aralık)
Val karşılaştırması (adım 50) yorumlandıktan sonra kullanıcı onayı: "Onaylıyorum, testi aç". Test yalnız bir kez açılacak.
- `config.yaml` sonuna `test_d2` (test'ten ÖNCE; yedek `results/config_d2_test_oncesi.yaml`): sistemler, checkpoint'ler, yönlendirici, K1–K8, bootstrap ve yorum kuralı val ile BİREBİR aynı; ek olarak her eğitilmiş sistemin baseline'a farkı (T1–T4) raporlanacak. Sonuca bakıp hiçbir şey değiştirilmeyecek.
- `evaluate.py`: `load_split("test")` artık yalnız ortam değişkeni `TEST_APPROVED=2026-12-17` ile açılır (yedek `results/evaluate_test_oncesi.py`); başka hiçbir betik testi okuyamaz. Yeni `compare_test.py` = `compare.py` mantığı birebir, yalnız split=test; çıktı dosyası varsa çalışmaz ve dosya "x" kipinde açılır (test ikinci kez açılmaz).
- Drive'a yüklendi (`cmp` ile doğrulandı): config.yaml, evaluate.py, compare_test.py, data/processed_d2/{test.parquet, distractors_test.parquet, distractors_report.json}. Test dosyaları Drive'a İLK KEZ bu adımda konuldu. Colab'da `!python compare_test.py` çalıştırılıyor.

### 52. Deney 2 — TEST sonuçları (17 Aralık; test TEK KEZ açıldı, Colab A100, 179 sn)
`compare_test.py` → `results_d2/compare_test.json`. Test: 1.500 soru (konu başına 500), havuz 11.475 pasaj (çeldirici sha256 e2939740… eşleşti). Hiçbir ayar/yeniden eğitim yapılmadı; plan (`compare_d2`+`test_d2`) sonuçtan önce yazılıydı. Bu sonuçlara bakarak değişiklik yapılmayacak.
nDCG@10 (genel | kadın-doğum | beyin-sinir | ruh sağlığı): baseline 0,1900 | 0,168 | 0,090 | 0,312; general 0,2999 | 0,267 | 0,196 | 0,437; control 0,2762 | 0,253 | 0,171 | 0,405; expert_oracle 0,3060 | 0,274 | 0,201 | 0,444; ensemble_mean 0,2764 | 0,261 | 0,159 | 0,410; ensemble_routed 0,2991 | 0,267 | 0,194 | 0,436. (SE ≈ 0,009–0,010 her biri.) Recall@10 baseline 0,259 → general 0,415, uzman_oracle 0,413. Yönlendirici doğruluğu 0,941 (0,954 / 0,910 / 0,958).
Eşli bootstrap (nDCG@10, A−B, %95): 
- T1=K5 general−baseline +0,1098 [+0,093; +0,126] fark var (3 konuda da)
- T2 control−baseline +0,0861 [+0,071; +0,101] fark var
- T3 expert_oracle−baseline +0,1160 [+0,100; +0,132] fark var (3 konuda da)
- T4 ensemble_routed−baseline +0,1091 [+0,093; +0,126] fark var
- K1 expert_oracle−general +0,0062 [−0,003; +0,015] kanıtlanamadı
- K2 expert_oracle−control +0,0299 [+0,020; +0,039] fark var (3 konuda da)
- K3 ensemble_mean−general −0,0235 [−0,034; −0,013] fark var (genelden kötü)
- K4 ensemble_routed−general −0,0008 [−0,010; +0,009] kanıtlanamadı
- K6 general−control +0,0237 [+0,014; +0,034] fark var
- K7 ensemble_mean−expert_oracle −0,0297 [−0,040; −0,020] fark var
- K8 ensemble_routed−expert_oracle −0,0069 [−0,011; −0,004] fark var (küçük ama aralık 0'ı dışlıyor: yönlendirme hataları hafif bedel ödetiyor)
Yorum: Ödev şartı (test başarısı artışı) SAĞLANDI: eğitilen her sistem baseline'ı testte anlamlı biçimde geçiyor (+0,086…+0,116 nDCG@10, 3 konunun hepsinde). Uzman/yönlendirmeli ensemble ile general arasında fark kanıtlanamadı (val ile tutarlı); uzman, aynı boyutlu kontrolü anlamlı geçiyor; skor-ortalaması ensemble genelden kötü. Test değerleri val'in biraz altında (val iyimserliği beklenen). Tek tohum; 12 karşılaştırma, düzeltme yok → açıklayıcı. Test tekrar açılmaz.

### 53. `RAPOR.md` ilk taslağı ve iş listesi (17 Aralık)
- Kullanıcı isteği: raporu yaz, güncellemelere ve yeni deneylere açık, modüler olsun; Deney 1 test aşaması beklemede kalsın ve iş listesine alınsın.
- `RAPOR.md` yazıldı: modül kuralları (§0) ve sonuç dosyası sözleşmesi (`results_<deney>/compare_<split>.json` vb.), özet + ödev şartları tablosu, ortak yöntem, Deney 1 (§3), Deney 2 (§4: veri, baseline, tanı, beş model, test tabloları, K/T farkları, yorum), yeni deney yeri (§5), Deney 1↔2 karşılaştırması (§6), sınırlılıklar (§7), açık işler (§8), Ek A dosya haritası, Ek B yeni deney şablonu, Ek C sürüm geçmişi. Tüm sayılar `compare_val.json`, `compare_test.json` ve günlükten alındı; soru-cevap metni yok.
- `proje-plani-asamalari.md`: "Yapılacaklar" bölümü eklendi (Y1 = Deney 1 test aşaması, beklemede; Y2–Y7), "Şu an" bölümü güncellendi, D2-12 satırı güncellendi.

### 54. Rapor grafikleri (17 Aralık)
- Yeni `make_figures.py <deney>`: `results_<deney>/compare_test.json` (+ varsa `compare_val.json`) → `figures_<deney>/` (modüler; yeni deney aynı alan adlarıyla çalışır). Yalnız toplu sayılar çizildi.
- Deney 2 için 4 şekil: f1 sistem başına test nDCG@10 (genel + konu, ±1,96 SE), f2 eşli bootstrap farkları (dolu = aralık 0'ı dışlıyor), f3 val↔test (val iyimserliği), f4 uzman × soru konusu matrisi. Görsel olarak kontrol edildi, etiket çakışmaları düzeltildi; sayılar JSON'dan geliyor.
- `RAPOR.md`'ye Şekil 1–4 eklendi; Ek A ve Ek C ve plandaki Y3 güncellendi.

### 54. Rapor grafikleri (17 Aralık)
- Yeni `make_figures.py <deney>`: `results_<deney>/compare_test.json` (+ varsa `compare_val.json`) → `figures_<deney>/` (modüler; yeni deney aynı alan adlarıyla çalışır). Yalnız toplu sayılar çizildi.
- Deney 2 için 4 şekil: f1 sistem başına test nDCG@10 (genel + konu, ±1,96 SE), f2 eşli bootstrap farkları (dolu = aralık 0'ı dışlıyor), f3 val↔test (val iyimserliği), f4 uzman × soru konusu matrisi. Görsel olarak kontrol edildi, etiket çakışmaları düzeltildi; sayılar JSON'dan geliyor.
- `RAPOR.md`'ye Şekil 1–4 eklendi; Ek A, Ek C, §8 ve plandaki Y3 güncellendi.

### 55. Benzer çalışmalar taraması ve `benzer-calismalar.md` (17 Aralık)
- Kullanıcı isteği: benzer çalışmaları tablo (özet, sonuç, işlemler, iyileştirilecekler, iyi/zayıf yönler) halinde, dürüst ve halüsinasyonsuz ver; sonra ayrıntılı dosyaya yaz, bizim sonuçların iyi yönleri/iyileştirmeleri/çözümleri ile Deney 3 yol haritasını ekle.
- Yöntem: ~10 web araması; bulunan makalelerin birincil sayfaları (arXiv HTML/abs, ACL Anthology, HF model kartı) üç alt ajanla okundu; yalnız sayfada yazanlar raporlandı. Her çalışma için okuma düzeyi etiketi ([TAM]/[KISMİ]/[ÖZET]/[KART]) ve yazar (Y) ↔ bizim değerlendirmemiz (B) ayrımı yapıldı.
- Bulgular: RouterRetriever, DESIRE-ME, SB-MoE (iki makale), EMAR (arama sonucu yanlışlıkla "DRAMA" demişti, birincil sayfa EMAR gösteriyor), GPL, Multi-CPR, BTM/c-BTM/BTX, TurkEmbed4Retrieval, TR-MTEB, model kartı. Bizim tasarımın birebir aynısını yapan çalışma bulunamadı (kapsamlı tarama değil). Okunamayanlar: c-BTM ve TR-MTEB tam metni; GPL/Multi-CPR/BTX'in bir kısmı özet kaynaklı (işaretli). Doğrulanamayan adaylar tabloya alınmadı (§3).
- Tutarsızlıklar not edildi: SB-MoE iki makalesinde aynı kurulum farklı sayılar; TurkEmbed4Retrieval özeti ile tablosu; EMAR depolama sayıları; model kartı örnek kodunda farklı depo adı.
- `benzer-calismalar.md`: özet tablolar, ayrıntılı kartlar, bizim sonuçlar (10 iyi yön, 14 geliştirme + çözüm önerisi), Deney 3 yol haritası (D3-0…D3-14, güç analizi tahmini, riskler, kullanıcı kararları). Deney 3 yeni test bölmesi gerektirir (D2 testi bir kez açıldı). Hiçbir öneri uygulanmadı; plana Y8–Y9 olarak yazıldı, `RAPOR.md` Ek A'ya dosya eklendi.

### 56. Deney 3A ön kayıt ve betik (17 Aralık)
- Kullanıcı kararı: "önerinle başlayalım" → Deney 3 = önce 3A (eğitimsiz birleştirme, yalnız val), 3B (yeni konular/3 tohum/yeni test) için 3A sonrası ayrı karar. Zaman kısıtı yok.
- `config.yaml`'a `compare_d3a` ölçümden ÖNCE eklendi (yedek `results/config_d3a_oncesi.yaml`): 10 varyant (mean_z, soft_raw/soft_z × T∈{0,02; 0,05; 0,1}, top2_mean_raw, routed_plus_general (0,5), weight_avg), birincil varyant = val nDCG@10 en yüksek, eşli bootstrap (10.000, tohum 42), yorum kuralı ve "val seçimi iyimser; kanıt yeni testte" uyarısı.
- `fusion_3a.py` yazıldı (D2'nin 5 modeli + val; yeni eğitim yok; D2 testi kullanılmaz). Sözdizimi kontrol edildi; henüz çalıştırılmadı, sonuç yok.

### 57. Deney 3A çalıştırıldı ve sonuçlar (17 Aralık)
- Colab (A100 80GB) `fusion_3a.py`, 300 sn; çıktı `results_d3/fusion_val.json` (Drive'dan yerel kopyaya alındı). Test açılmadı, yeni eğitim yok. Referans sayılar D2 val'iyle birebir aynı çıktı (baseline 0,2225; general 0,3460; oracle 0,3475; mean 0,3096; routed 0,3466) = tutarlılık kontrolü.
- Yönlendirici doğruluğu 0,927; doğru konu en yakın 2 konu içinde 0,990.
- Val nDCG@10 (genel): mean_z 0,3110 | soft_raw T=0,02/0,05/0,1: 0,3471 / 0,3405 / 0,3322 | soft_z: 0,3468 / 0,3408 / 0,3330 | top2_mean_raw 0,3284 | **routed_plus_general 0,3565** | weight_avg 0,3071.
- Kurala göre birincil varyant: routed_plus_general. Farklar (eşli bootstrap, %95): − general +0,0105 [+0,0025, +0,0185] fark var; − expert_oracle +0,0089 [+0,0003, +0,0180] fark var; − ensemble_routed +0,0099 [+0,0019, +0,0181] fark var; − ensemble_mean +0,0469 fark var. Konu bazında genel farkın aralıkları 0'ı içeriyor (+0,009/+0,010/+0,011 civarı).
- Yorum: (1) z-skor normalizasyonu ensemble_mean'i düzeltmedi (0,3096→0,3110): düşüşün nedeni yalnız skor ölçeği değil, kendi konusu dışındaki uzmanların gürültü eklemesi görünüyor (yorum, kanıtlanmadı). (2) Yumuşak yönlendirme: T küçüldükçe iyileşti, en iyisi T=0,02 ≈ sert yönlendirme (0,3471 vs 0,3466) → kazanç yok. (3) top-2 ve ağırlık ortalaması kazanç getirmedi; weight_avg en kötü. (4) Tek kazanç sinyali: yönlendirilmiş uzman + genel modelin 0,5/0,5 karışımı. Val'de 10 adaydan seçildiği için iyimser; "umut verici", kanıt yeni testte (3B) aranacak. Bu varyant sorgu başına iki model çalıştırır (maliyet).

### 58. Deney 3B hazırlık: uzmanlık başına temiz satır sayıları (D3-1, 17 Aralık)
- Kullanıcı onayı: "temiz satır sayılarına bak". Yeni betik `count_specialties_d3.py` (veri bölmesi/eğitim/test yok; yalnız toplu sayılar, soru-cevap metni yazılmadı). Temizlik D2 ile birebir aynı kurallar (`config.yaml d2.clean`); çıktı `results_d3/uzmanlik_sayilari.json`.
- Tutarlılık kontrolü: D2 konularının temiz sayıları `selection_report_d2.json` ile aynı (beyin-sinir 5.208; kadın-doğum önek ailesi 26.494).
- Ham 187.632 satır → temiz 105.998; 116 uzmanlık. Tekil uzmanlıkta temiz ≥ 3.500 olan yalnız 7 tane.
- Önek ailesi (D2'deki gibi alt uzmanlıklar birleştirilir) temiz satır: dahiliye 12.012 (8 alt) | çocuk sağlığı 9.870 (13 alt) | ortopedi 6.061 | üroloji 5.897 | genel cerrahi 5.362 (6 alt) | fiziksel tıp 3.584 | KBB 2.987 | plastik 2.543 | nöroloji 2.043 | dermatoloji 2.009 | kardiyoloji 1.590 | göz 1.399. D2 konuları (kadın-doğum, beyin-sinir, ruh sağlığı) yeni teste uygun değil: D2 testi harcandı.
- Sonuç: D2 konuları hariç, ≥3.500 temiz satır ölçütünü karşılayan tam 6 aile var: dahiliye, çocuk sağlığı, ortopedi, üroloji, genel cerrahi, fiziksel tıp. Kota ihtiyacı konu başına 2.800 (2.000+300+500). Yeni konular D2 verisiyle çakışmaz (ayrı uzmanlıklar). Uyarı: dahiliye ve çocuk sağlığı çok alt uzmanlıklı (içerik homojen değil); ortopedi–fiziksel tıp ve üroloji–genel cerrahi–dahiliye(nefroloji) içerik olarak yakın olabilir. Konu listesi henüz config'e yazılmadı.

### 59. Deney 3B konu listesi ön kaydı (D3-2, 17 Aralık)
- Kullanıcı onayı: "Olur". `config.yaml`'a `d3` bölümü eklendi (yedek `results/config_d3_oncesi.yaml`): 6 konu (dahiliye, çocuk sağlığı, ortopedi, üroloji, genel cerrahi, fiziksel tıp), D2 konuları hariç, temiz ≥ 3.500 ölçütü, kotalar 2.000/300/500, çeldirici 10.000'er, eğitim tohumları 42/43/44, temizlik kuralları D2 ile aynı. Hiçbir 3B bölmesi, baseline veya skor görülmeden yazıldı.
- Bilinen sınırlamalar (dahiliye/çocuk çok alt uzmanlıklı; bazı konular birbirine yakın olabilir) config yorumuna ve rapora işlendi. İçerik uzaklığı ölçütü kullanılmadı (6 aile zaten ölçütü karşıladı).
- Yazılmayanlar (D3-3): birincil hipotezler, Holm, birincil birleştirme varyantı (3A: routed_plus_general), eğitim ayarı, zor negatif kuralı, test kapısı. Veri hazırlama ve eğitim yapılmadı.

### 60. Deney 3B hipotez/istatistik/eğitim ön kaydı (D3-3, 17 Aralık)
- Kullanıcı onayı: "Evet, D3-3 ön kaydını yaz". `config.yaml`'a `compare_d3` bölümü eklendi (yedek `results/config_d3_hipotez_oncesi.yaml`); hiçbir D3 bölmesi/baseline/skor görülmeden.
- Birincil aile (test, 6 konu, n=3.000, iki yönlü, Holm, α=0,05): H1 expert_oracle − general; H2 ensemble_routed − general; H3 routed_plus_general (0,5/0,5 sabit) − general. Bootstrap iki yönlü p; karar = Holm düzeltmeli p < 0,05. Sorgu birimi: 3 tohumun nDCG@10 ortalaması; ayrıca tohum bazında fark tablosu (tohum varyansı aralığa girmediği sınırlaması yazıldı). Pratik önem payı ±0,01 (açıklayıcı). Güç tahmini ≈ ±0,0064.
- Eğitim: D2 kazananı aynen (MNRL, lr 2e-5, 3 epoch, batch 32, tanı turu yok); 8 model × 3 tohum = 24 model. Öğrenme eğrisi/ağırlık ortalaması/epoch-lr genişletmesi bu ön kayıtta YOK.
- Zor negatif: D2 kuralları + genişletilmiş derlem (train pozitifleri + konu başına ≤1.000 seçilmemiş temiz satır, çeldiricilerden ayrık); fallback hedefi ≤ %20, aşılırsa raporlanır, kural değişmez.
- Durma kuralları (baseline val ≤ 0,85, kota dolmazsa, sızıntı ≠ 0) ve test kapısı (yalnız açık onayla, tek sefer, ayrı betik, çıktı varsa reddeder) yazıldı. Veri hazırlama ve eğitim yapılmadı.

### 61. Deney 3B veri hazırlığı (D3-5, 17 Aralık)
- Kullanıcı onayı: "Olur". `prepare_data_d3.py` yazıldı (D2 temizliğiyle aynı kurallar; D2 konuları tamamen dışarıda) ve yerelde çalıştırıldı; yalnız toplu sayılar, metin yazılmadı. Betik ilk çalıştırmada `global df` hatası verdi (kapsam hatası), `nonlocal` ile düzeltildi; veri yazılmadan hata aldığı için çıktı etkilenmedi.
- Sonuç: temiz toplam 105.998 (D2 konuları 36.137 çıkarıldı → 69.861); 6 konunun temiz sayıları önceki sayımla aynı. Bölme: test 500, val 300, train 2.000 / konu (assert ile doğrulandı), kota doldu.
- Ek madencilik derlemi 5.783 pasaj (5 konu 1.000; fiziksel tıp artığı yalnız 783 — beklenen: 3.584 − 2.800 − grup payı). Çeldirici adayı 47.121; val/test 10.000'er; çeldiricilerin %43'ü D3 konularından (D2'den daha zor havuz olabilir; ölçülmedi), %57 diğer uzmanlıklardan.
- 13 sızıntı kontrolünün hepsi 0 (sorgu/pozitif train-val-test, çeldirici-pozitif, çeldirici val-test, ek derlem-pozitif/çeldirici/soru, D2 satırı). Alt uzmanlık sayıları: dahiliye 8, çocuk 12, genel cerrahi 6, fiziksel tıp 3, ortopedi 2, üroloji 2.
- Betik/veri Drive'a yüklendi (`data/processed_d3/*`, cmp doğrulandı). Test dosyası üretildi ama AÇILMADI; baseline henüz ölçülmedi.

### 62. Deney 3B baseline val ölçümü (D3-6, 17 Aralık)
- `evaluate.py`'ye `EXPERIMENT=d3` dalı eklendi (yedek `results/evaluate_d3_oncesi.py`; D3 test kapısı açılmaz). Yerelde doğrulandı (yollar, çeldirici sha256, test reddi), Drive'a yüklendi.
- Ölçümü kullanıcı kendisi Colab'da çalıştırdı (A100, 36 sn): `EXPERIMENT=d3 python evaluate.py baseline-val`; çıktı `results_d3/baseline_val_cekidiricili.json`. Yalnız val, eğitim/test yok.
- Havuz: 1.800 soru, 11.784 pasaj (10.000 çeldirici, sha256 `1a5add46…`), benzersiz pozitif 1.784 (16 soru aynı cevabı paylaşıyor; kurala göre aynı cevap ≤3 kez, aynı bölmeye gider).
- Baseline val GENEL: Recall@10 0,2544 | MRR@10 0,1517 | nDCG@10 0,1759 (SE 0,0079). Konu nDCG@10: üroloji 0,2178 | çocuk 0,2061 | dahiliye 0,1965 | genel cerrahi 0,1586 | ortopedi 0,1480 | fiziksel tıp 0,1285. Pasaj >max_seq oranı %0,76.
- Eşik kuralı: 0,1759 ≤ 0,85 → DEVAM (kazanç alanı var). Karşılaştırma için D2 val baseline 0,2225 idi (D3 havuzu daha zor görünüyor; tanımlayıcı, kontrollü değil).

### 63. `mine_hardneg.py` Deney 3'e uyarlandı (D3-7 hazırlık, 17 Aralık)
- Kullanıcı onayı: "Evet, mine_hardneg.py'yi uyarla". Yedek `results/mine_hardneg_d3_oncesi.py`. D1/D2 davranışı değişmedi; `EXPERIMENT=d3` dalı eklendi.
- Değişiklikler: (1) derlem = train pozitifleri + `mining_extra.parquet` (assert: ek derlem train pozitifleriyle çakışmaz, benzersiz); (2) fallback = derlemdeki (ek derlem dahil) FARKLI konulu rastgele pasaj; (3) raporda ek derlem kullanım oranı, fallback oranı, hedef (≤ %20) ve karşılandı mı bayrağı, konu bazında fallback oranı; (4) D3'te soru/cevap örnekleri ekrana yazılmaz (sağlık verisi; D2 betiği yazıyordu).
- Madencilik kuralları değişmedi (`hardneg`: skip_top 2, min_gap 0,05, top_k 100, baz model, aynı sorgu istemi); eşik aşılırsa kural sonuca göre değiştirilmez, yalnız raporlanır (ön kayıt).
- Yerel kontrol (model olmadan): derleme toplamı, fallback'in farklı konudan seçimi, `mine()` rastgele gömmelerle çalışıyor. Gerçek madencilik çalıştırılmadı (GPU/Colab gerekir); `mine_hardneg.py` Drive'a yüklendi (cmp doğrulandı).

### 64. Deney 3B zor negatif madenciliği sonucu (D3-7, 18 Aralık)
- Kullanıcı Colab'da `EXPERIMENT=d3 python mine_hardneg.py` çalıştırdı; çıktılar Drive'dan yerele kopyalandı (`data/processed_d3/hardneg_train.parquet`, `hardneg_report.json`). Yalnız train soruları + ek derlem kullanıldı; val/test okunmadı. Yerel kontrol: 12.000 satır, sorgu/pozitif sırası train.parquet ile aynı, hn ≠ pozitif, boş yok.
- Derlem 17.742 pasaj (11.959 train pozitifi + 5.783 ek). **Fallback sayısı 10.175 / 12.000 = %84,8; ön kayıt hedefi ≤ %20 KARŞILANMADI** (D2'de %81'di; düzelme yok). Konu bazında fallback: çocuk %81,0 | dahiliye %78,6 | uroloji %85,0 | genel cerrahi %83,6 | ortopedi %87,1 | fiziksel tıp %93,6.
- Madenciliğin bulduğu 1.825 negatifte: medyan sıra 27; seçilen negatiflerin %33,1'i ek derlemden; poz-neg skor farkı ort. 0,054; orijinalden (fallback) farklı oran %15,2.
- Ön kayıt kuralı: hedef aşılırsa kural sonuca göre değiştirilmez, rapor edilir ve kullanıcıya bildirilir. Karar kullanıcıda; değişiklik yapılmadı, eğitim başlatılmadı.
- Olası neden (HİPOTEZ, doğrulanmadı): `top_k_search = 100` penceresi dar. Baz modelde pozitifin sırası çoğu soruda 100'ün dışında (val nDCG@10 0,18), ilk 100 adayın çoğu skor olarak pozitiften yüksek/yakın olduğu için `skor <= pozitif - 0,05` koşulunu sağlayan aday çıkmıyor; ek derlem eklemek pencere darlığını çözmez.

### 65. Zor negatif: Değişiklik 1 ön kaydı (18 Aralık)
- Kullanıcı kararı: "Pencereyi genişlet". `config.yaml`'a append-only `hardneg_d3_degisiklik1` eklendi (yedek `results/config_d3_degisiklik1_oncesi.yaml`): yalnız `top_k_search` 100 → 20000 (tüm derlem, 17.742 pasaj); skip_top 2, min_gap 0,05, derlem, fallback kuralı aynı. Gerekçe ve "görülen yalnız veri hazırlama istatistiği, model sonucu yok" notu config'te. Kural: yine ≤ %20 çıkmazsa sonuç değiştirilmez, raporlanır, eğitime geçilir, başka ayar denenmez.
- `mine_hardneg.py`'de D3 dalı bu değeri okur (yedek `results/mine_hardneg_d3_degisiklik1_oncesi.py`). İlk madencilik çıktıları kayıt için yeniden adlandırıldı (`hardneg_train_k100.parquet`, `hardneg_report_k100.json`; yerel ve Drive). config ve betik Drive'a yüklendi (cmp doğrulandı). Yeniden madencilik henüz çalıştırılmadı.

### 66. Zor negatif yeniden madencilik sonucu (Değişiklik 1, 18 Aralık)
- Kullanıcı Colab'da `EXPERIMENT=d3 python mine_hardneg.py` çalıştırdı (top_k_search 20000). Çıktılar yerele kopyalandı; k=100 sonucu ayrı dosyada duruyor. Kontrol: 12.000 satır, sorgu/pozitif sırası train.parquet ile aynı, hn ≠ pozitif, boş yok.
- **Fallback 0 / 12.000 (%0); hedef ≤ %20 karşılandı** (ilk madencilikte %84,8). Pencere darlığı hipotezi bu anlamda doğrulandı. Negatiflerin %33,0'ı ek derlemden; poz–neg skor farkı ort. 0,0506 (min_gap 0,05 ile tutarlı); orijinal (rastgele) negatiften farklı oran ≈ %100.
- DİKKAT (zorluk niteliği): seçilen negatifin derlemdeki sırası (pozitif hariç) medyan 2.151, ortalama 4.353, %25–75 aralığı 310–7.351 (min 3, max 17.740). Yani negatifler "pozitiften en az 0,05 düşük skorlu en yakın pasaj"dır, "en üstteki karıştırıcılar" değildir; çoğu sırada ilk yüzlerde değil. Baz model pozitifi çoğu soruda düşük sıralandırdığından bu kuralın doğal sonucu. Bu negatifler rastgele negatiften çok daha zordur (skor farkı küçük) ama "çok zor" değildir; yorumda anılacak. Yanlış negatif riski k=100 sürümünden düşüktür ama sıfır değil (ölçülmedi).
- Eğitimde kullanılacak dosya: `data/processed_d3/hardneg_train.parquet`. Eğitim başlatılmadı.

### 67. Eğitim kodu Deney 3'e uyarlandı (D3-9 hazırlık, 18 Aralık)
- Kullanıcı onayı: "Evet uyarla". Yedekler: `results/train_d3_oncesi.py`, `results/evaluate_d3_train_oncesi.py`. D1/D2 yolları değişmedi.
- `evaluate.py` (D3 dalı): eğitim ayarı `compare_d3.train_d3`'ten (MNRL, scale 20, lr 2e-5, 3 epoch, batch 32, zor negatif; `select_trained_only` taban config'ten = adım 0 aday değil).
- `train.py`: D3'te tohum ortam değişkeninden (`TRAIN_SEED`, yalnız 42/43/44 kabul); model adı/klasör/değerlendirici/sonuç dosyası `_s<tohum>` soneki alır; kontrol modelinin soru örneklemesi tohumla değişir (config control.seed yerine tohum — benim tasarım seçimim, ön kayıttaki "rastgele 2.000 karışık" ile uyumlu); sonuçta `tohum` alanı; smoke D3'te yalnız MNRL + zor negatif.
- Yeni `run_d3_train.py`: tohum 42→43→44, her tohumda 6 uzman + general + control, bitmiş olanları atlar, yarıda kalanı kaldığı yerden sürdürür; sonunda val özet tablosu. Ayar ve hardneg dosyası yoksa durur (assert). Test okunmaz.
- Yerel doğrulama: model adları/ayar değerleri doğru; her uzman 2.000 benzersiz soru, kontrol 2.000 (6 konu karışık), general 12.000; kontrol örneklemi tohumla değişiyor; CPU smoke eğitimi uçtan uca çalıştı (sonuç dosyasında `_s42` soneki; smoke artıkları silindi). Gerçek eğitim çalıştırılmadı. Dosyalar Drive'a yüklendi (cmp doğrulandı).
- Süre tahmini (Deney 2 ölçümlerinden ölçeklenmiş, tahmin): tohum başına yaklaşık 45–60 dk, toplam 2,5–3,5 saat A100.

## Adım 68 — D3 eğitimi ara kontrolü (18 Aralık, kullanıcı "bitmiş mi" dedi)
- Drive `results_d3/`: 24 beklenen sonuç dosyasından **9** var (tohum 42: 8 model tamam; tohum 43: yalnız expert_dahiliye). Son dosya yazımı ~7,5 saat önce → eğitim büyük olasılıkla Colab oturumu kopması nedeniyle durmuş (hücre çıktısı görülmedi, teyit edilmedi). `expert_cocuk_sagligi_s43` klasörü yarım (checkpoint var, sonuç dosyası yok); resume ile devam edebilir.
- Tohum 42 val nDCG@10 (adım0 → en iyi): kontrol .182→.263; çocuk .218→.312; dahiliye .201→.309; fiziksel tıp .130→.276; genel cerrahi .163→.288; ortopedi .156→.241; üroloji .223→.282; general .182→.310. Hepsi adım 0'dan yüksek, en iyi adım >0.
- **BULGU (hata):** `expert_dahiliye_s43` ile `_s42` kayıp eğrisi ve val geçmişi **birebir aynı** (tüm adımlarda loss eşit). Tohum, eğitim sırasını/sonucunu değiştirmiyor (trainer'a seed/data_seed veriliyor ama etki yok; olası neden: no_duplicates sampler veya sabit tohum). Bu hâliyle 3 tohum 3 kopya olur, tohum varyansı ölçülemez (kontrol hariç, onun örneklemi tohumla değişiyor). Düzeltme yapılmadı; kullanıcıya soruldu.

## Adım 69 — Tohum hatasının düzeltilmesi (D3 eğitimi)
- **Neden:** sentence-transformers 5.5.1 `get_batch_sampler`, tek veri kümesinde sampler'a tohum iletmiyor (varsayılan `seed=0`); `NoDuplicatesBatchSampler.__iter__` jeneratörü `seed+epoch` ile yeniden tohumluyor. Trainer'a verilen `seed/data_seed` bu yüzden eğitim sırasını etkilemiyordu → s42 ve s43 birebir aynı.
- **Düzeltme (`train.py`, yalnız D3; yedek `results/train_d3_tohum_oncesi.py`):** `get_batch_sampler`'ı geçersiz kılan alt sınıf; sampler tohumu = TRAIN_SEED − 42 (s42→0, s43→1, s44→2). Böylece mevcut 8 tohum-42 sonucu birebir geçerli kalır, yeniden eğitim gerekmez. D2 koduna dokunulmadı.
- Doğrulama: sampler tek başına testte tohum 0 tekrarlanabilir, 0/1/2 farklı sıra veriyor; CPU smoke (TRAIN_SEED=43) uçtan uca çalıştı, artıklar silindi. Gerçek eğitimde s43 ≠ s42 olması Colab'da henüz doğrulanmadı.
- Drive: geçersiz `expert_dahiliye_s43` (sonuç+model) ve yarım `expert_cocuk_sagligi_s43` silindi; kalan 8 tohum-42 sonucu duruyor; `train.py` Drive'a kopyalandı (cmp ok).
- Eğitim ayarları (lr, epoch, batch, hardneg) değişmedi.

## Adım 70 — D3 eğitimi tamamlandı (24/24), val kontrolü
- Drive'da 24 sonuç dosyası (3 tohum × [6 uzman + general + kontrol]); son iki dosya (general_s44, control_s44) Drive senkronuyla geç göründü. Yerel `results_d3/`e kopyalandı. Colab'da toplam çalıştırma ~92 dk (tohum 43–44 + tohum 42 devamı).
- Kontroller: ayarlar tüm modellerde aynı (mnrl, lr 2e-5, 3 epoch, batch 32, hardneg); hiçbirinde en iyi adım 0 değil; hepsinde kazanç > 0; tohum başına ilk kayıp değerleri farklı (tohum düzeltmesi çalışıyor). Test okunmadı.
- Val nDCG@10, en iyi adım, 3 tohum ortalaması (std): kontrol .264 (.0015); çocuk .314 (.0020); dahiliye .311 (.0059); fiziksel tıp .273 (.0042); genel cerrahi .287 (.0016); ortopedi .237 (.0044); üroloji .285 (.0028); general .310 (.0021). Adım 0: kontrol/general .182.
- Not: bunlar konu-içi val (uzman kendi konusunda) ve kontrol/general karma val; sistemler arası karşılaştırma (oracle, ensemble, Holm) henüz yapılmadı (D3-10).

## Adım 71 — `compare_d3.py` yazıldı ve yerel smoke ile doğrulandı (val; test açılmadı)
- Ön kayıt (`config.yaml` `compare_d3`) birebir uygulandı: her tohum (42/43/44) için 8 model; topluluklar (oracle, mean, routed, routed_plus_general = 0,5·routed + 0,5·general) tohum İÇİNDE; soru başına nDCG@10 tohumlar üzerinden ortalanır; birincil H1–H3 eşli bootstrap (10.000, tohum 42), iki yönlü p = 2·min(P(≤0),P(≥0)) (çözünürlük tabanı 1/10.000), Holm, α 0,05; pratik marj 0,01; 13 betimsel çift düzeltmesiz; tohum tablosu ve tohum başına fark; konu bazında CI (betimsel). Çıktı `results_d3/compare_val.json`. Tohum varyansı bootstrap GA'sına girmez (not düşüldü).
- Yerel smoke (`CMP_SMOKE=1`: 40 val sorusu, 200 çeldirici, tek tohum): uçtan uca çalıştı, JSON yazıldı; ilk çalıştırmada `dist.head` (liste) hatası düzeltildi; yazdırmada Windows konsolunda `α` karakteri hatası → "alfa" yapıldı (JSON hatadan önce yazılmıştı). Smoke çıktıları silindi; smoke değerleri anlamsız (40 soru, tek konu).
- Yerel CPU'da tam çalıştırma pratik değil (Drive'dan model okuma + CPU: tek tohum smoke ~50 dk) → tam val karşılaştırması Colab A100'de. Dosya Drive'a kopyalandı (cmp ok).

## Adım 72 — D3 val karşılaştırması çalıştırıldı (Colab, 1.205 sn; test açılmadı)
- Havuz 11.784 pasaj, 1.800 val sorusu, 3 tohum; `results_d3/compare_val.json` (Drive'dan yerele kopyalandı). Yönlendirici doğruluğu 0,756 (D2: 0,927).
- nDCG@10 (tohum ort.): baseline .1759; general .3065; control .2636; oracle .2843; mean .2761; routed .2780; routed_plus_general .3099.
- **Birincil (Holm, α 0,05, marj 0,01):** H1 oracle−general −0,0221 [−0,032,−0,013] p_holm .0003 → general anlamlı ÜSTÜN (3/3 tohumda aynı yön); H2 routed−general −0,0285 [−0,038,−0,019] p_holm .0003 → general üstün; H3 routed_plus_general−general +0,0035 [−0,002,+0,009] p_holm .224 → kanıtlanamadı (3A'daki +0,0105 val sinyali D3'te tekrarlanmadı).
- Betimsel: oracle−control +0,0207 [+0,013,+0,029] (aynı veri miktarında konu uzmanlığı kontrolden iyi); general−control +0,0429; general−baseline +0,1305; routed_plus_general−routed +0,032, −oracle +0,0256.
- Yorum notları: uzmanlar 2.000, general 12.000 soruyla eğitildi (veri miktarı farkı karıştırıcı); tohum varyansı bootstrap GA'sına girmedi ama tohum farkları aynı yönde; konu bazlı GA'lar betimsel. Test hâlâ kapalı.

## Adım 73 — RAPOR.md'ye Deney 3 val sonuçları işlendi (test açılmadı)
- `make_figures_d3.py` yazıldı; `figures_d3/f1_d3_val_sistemler.png` (sistem başına nDCG@10, tohum noktalarıyla) ve `f2_d3_val_farklar.png` (H1–H3 + K2, K6, D1 farkları, %95 aralık) üretildi ve görsel olarak kontrol edildi (başlık kırpılması düzeltildi).
- `RAPOR.md` (yedek `results/RAPOR_d3val_oncesi.md`): durum satırı, §1 özet maddesi, **§5 Deney 3** (5.1 kurgu, 5.2 veri, 5.3 baseline, 5.4 3A, 5.5 24 model tablosu + tohum hatası notu, 5.6 val karşılaştırması + Şekil 5–6, 5.7 yorum), §6 D2↔D3 val tablosu, §7 D3 sınırlılıkları, §8 test işleri (7–8), Ek A dosyalar, Ek C sürüm satırı.
- Rapordaki sayılar `results_d3/compare_val.json`, `train_*_s*.json`, `selection_report_d3.json` ve `fusion_val.json` ile eşleştirildi. Soru/cevap metni konmadı. `benzer-calismalar.md` henüz güncellenmedi.

## Adım 74 — `benzer-calismalar.md` güncellendi (D3 val; yeni kaynak okunmadı)
- Yedek: `results/benzer-calismalar_d3val_oncesi.md`. Üst bilgiye durum notu; §4.2'ye "D3'te ne adreslendi / adreslenmedi" notu; §5.4 aşama tablosu satır satır güncellendi (D3-8, D3-13, D3-14 **yapılmadı**, D3-11 test ⛔); yeni **§6** (6.1 kurgu, 6.2 val sonuçları ve H1–H3 tablosu, 6.3 literatürle ilişki tablosu, 6.4 olası nedenler (hipotez), 6.5 D2 ile betimsel kıyas, 6.6 §4.2 önerilerine etkisi); sürüm geçmişine 18 Aralık satırı.
- Literatür karşılaştırmasında "RouterRetriever ve EMAR bulgularına göre bizim sonuç zıt yönde" yazıldı; kurulum farkları (LoRA/adaptör, farklı veri) nedeniyle genel sonuç çıkarılmadığı belirtildi. 3A'nın D2 modelleri ve D2 val üzerinde yapıldığı (D3 verisi değil) satırda düzeltildi.
- Not: çocuk sağlığı alt uzmanlık sayısı temizlik sonrası tüm havuzda 13, seçilen verilerde 12 (RAPOR.md 12 diyor; fark seçim örnekleminden) — belgede açıklandı.

## Adım 75 — D3 test açılış HAZIRLIĞI (test AÇILMADI, onay yazılmadı)
- Yedekler: `results/config_d3_test_hazirlik_oncesi.yaml`, `results/evaluate_d3_test_hazirlik_oncesi.py`.
- `config.yaml`: append-only `test_d3` bölümü (bootstrap, çıktı dosyası, beklenen boyut 3.000 soru / 10.000 çeldirici, `compare_d3` birincil/betimsel/sistemler aynen). **`approved_by_user` alanı bilerek YOK**; val sonucuna bakılarak hiçbir kural değiştirilmedi.
- `evaluate.py`: `load_split("test")` D3 için config'te `approved_by_user` dolu VE `TEST_APPROVED_D3` = onay metninin ilk 10 karakteri (tarih) ister. D2/D1 davranışı değişmedi. Sahte dizinle kapı testi: onaysız ✗, yanlış tarih ✗, D3'te D2 anahtarı ✗, doğru onay ✓, D2 kapısı eskisi gibi ✓ (gerçek test dosyası okunmadı).
- `compare_test_d3.py`: `compare_d3.py`'nin val→test uyarlaması; fark listesi doğrulandı (yalnız split, kapı, boyut denetimi, "x" modunda tek sefer yazım, smoke yok). Onaysız çalıştırma `AssertionError` ile durdu (test okunmadı).
- Drive'a kopyalandı (cmp ok): `evaluate.py`, `compare_test_d3.py`, `config.yaml`, `benzer-calismalar.md`.
- Test açılışı için bekleyen: kullanıcının AÇIK onayı → config'e `test_d3.approved_by_user` → Colab'da tek komut.

## Adım 76 — D3 test onayı alındı ve config'e yazıldı (test henüz ÇALIŞTIRILMADI)
- Kullanıcı (18 Aralık): "D3 testini şimdi tek sefer açmanı onaylıyorum". Metin `config.yaml → test_d3.approved_by_user` alanına testten ÖNCE yazıldı (yedek `results/config_d3_test_onay_oncesi.yaml`); Drive'a kopyalandı (cmp ok). `results_d3/compare_test.json` yok (test daha açılmadı).
- Colab'da çalıştırılacak: `EXPERIMENT=d3 TEST_APPROVED_D3=2026-12-18 python compare_test_d3.py` (tek sefer; dosya oluşursa betik tekrar çalışmaz).

## Adım 77 — D3 TEST çalıştı ve sonuçlar rapora işlendi (tek sefer; 18 Aralık)
- Colab'da `compare_test_d3.py` çalıştı (1.306 sn); `results_d3/compare_test.json` Drive'da 19:48'de oluştu, yerele kopyalandı (cmp ok). Havuz 12.990 pasaj (3.000 soru + 10.000 çeldirici), 3 tohum, yönlendirici doğruluğu 0,746 (konu bazında .660 dahiliye … .888 çocuk). Test bir daha açılmayacak (betik dosya varsa çalışmaz).
- nDCG@10 (tohum ort.): baseline .1702; kontrol .2594; ens.-skor ort. .2681; ens.-yönlendirmeli .2787; oracle .2849; general .2947; yönlendirmeli+genel .3041.
- **Birincil (Holm, α .05, marj .01):** H1 oracle−general −0,0098 [−0,0170, −0,0028] p_holm .0058 (general anlamlı üstün; 3/3 tohum aynı yön); H2 routed−general −0,0160 [−0,0232, −0,0092] p_holm .0003 (general üstün; 3/3 tohum); **H3 routed_plus_general−general +0,0095 [+0,0050, +0,0138] p_holm .0003 → anlamlı, ama nokta tahmin pratik marjın (0,01) altında; 3/3 tohum aynı yön.** Val'de H3 kanıtlanamamıştı (+0,0035), H1/H2 val'de daha büyüktü (−0,022/−0,029).
- Betimsel: oracle−control +0,0255; general−control +0,0353; general−baseline +0,1244; her eğitilen sistem baseline'ı geçti (+0,089…+0,134) → ödev şartı D3 testinde de sağlandı. Konu bazında (düzeltmesiz): H3 yalnız dahiliye ve çocuk sağlığında 0'ın üstünde; H1 yalnız üroloji.
- `make_figures_d3.py` `test` argümanı eklendi (yedek `results/make_figures_d3_testoncesi.py`); `figures_d3/f3_d3_test_sistemler.png`, `f4_d3_test_farklar.png` üretildi ve görsel kontrol edildi.
- `RAPOR.md` (yedek `results/RAPOR_d3test_oncesi.md`): durum satırı, §1 D3 maddesi, §5 durum kutusu, **yeni §5.8 (test tablosu, H1–H3, betimsel, konu bazında, Şekil 7–8, kanıtlanmış/betimsel/hipotez/sınırlılık)**, §6 D2↔D3 test tablosu, §7, §8 madde 7–8 ✅, Ek A, Ek C. Test sonucuyla hiçbir ayar yapılmadı. Yorumlar hipotez olarak işaretlendi (H3'teki küçük kazancın tamamlayıcılıktan geldiği, H1/H2 farkının val'e göre küçülmesinin nedeni ayrıştırılmadı).
- Henüz yapılmadı: `benzer-calismalar.md`'ye D3 test sonucu işlenmesi.

## Adım 78 — D3 test sonuçlarının yorumu rapora işlendi; dış yorum değerlendirildi (kullanıcı talebi, 18 Aralık)
- Kullanıcı: `benzer-calismalar.md`'ye test sonucu **işlenmesin** (o dosya başka çalışmalar içindir, bizimkiler değil); yorumlar rapora ve günlüğe eklensin; yapıştırdığı dış yorum değerlendirilsin. Yapılmadı: `benzer-calismalar.md`'ye test sonucu (adım 77'deki "henüz yapılmadı" notu geçersiz; istenmiyor). Not: o dosyada daha önce (adım 74) yazılan §6 val bölümü duruyor; kaldırılması istenirse silinebilir.
- `RAPOR.md` (yedek `results/RAPOR_d3yorum_oncesi.md`): **yeni §5.9 "Test sonuçlarının yorumu ve açıklamaları"**: sade anlatım; H1/H2 olası nedenleri (veri miktarı, konu bulanıklığı, yönlendirme hatası, dağılım kayması) hipotez olarak; val→test küçülme gözlemi (general .3065→.2947, oracle .2843→.2849) hipotez olarak; H3 yorumu ("gerçek ama küçük", ≈ %3, marjın altında; tutarlı ama zayıf kanıt); pratik maliyet notu; ödev açısından sonuç; ifade notları.
- **Dış yorumun değerlendirmesi (dürüst):**
  - *Katılınan (ölçümle desteklenen):* en yüksek nDCG@10/Recall/MRR routed_plus_general'de; baseline'a göre +0,1339 (T5, aralık [+0,122, +0,145]); H3 +0,0095, Holm anlamlı, 3/3 tohumda aynı yön; H1 −0,0098 ve H2 −0,0160 (general üstün); H3'te konu bazında en belirgin kazanç çocuk sağlığı (+0,018) ve dahiliye (+0,014).
  - *Düzeltilen/yumuşatılan:* tohum farkları +0,0116/+0,0092/+0,0076 (yorumda 0,0091/0,0075 yazılmıştı); "net kazanç" → "küçük ama anlamlı" (nokta tahmin 0,01 marjının altında); "çok büyük artış" baseline'a göre doğru ama genel model de +0,1244 kazandı, yani bu artışın çoğu ince ayardan, karışımdan değil; konu bazlı sonuçlar düzeltmesiz (dahiliye alt sınırı +0,002).
  - *Desteklenmeyen:* "uzmanlar aşırı uyum yaşadı" (ölçülmedi; val kazançları pozitif, checkpoint val ile seçildi) → yalnız "veri azlığı olası neden"; "ensemble_routed başarısızlığı" → baseline'dan +0,108 iyi, kontrolden iyi, yalnız genelin altında; "karışım uzmanın kaybını absorbe ediyor, iki dünyanın en iyisi" → hipotez, kontrol edilmedi (herhangi iki modelin ortalamasının genel etkisi ayrıştırılmadı: genel+kontrol / genel+ikinci tohum ölçülmedi); "en güvenilir" → val'de H3 kanıtlanamamıştı, kanıt tutarlı ama zayıf.
- Drive'a kopyalanacak: `RAPOR.md`, `yapilan-islemler.md`, `proje-plani-asamalari.md`.

## 79. Y6 — RAPOR.md baştan sona kontrol (18 Aralık 2026)
- Yedek: `results/RAPOR_y6kontrol_oncesi.md`. RAPOR.md tamamı okundu; D3 konu bazlı H1–H3 değerleri `results_d3/compare_test.json` ile karşılaştırıldı: §5.8/§5.9 ifadeleri tutarlı (yalnız §5.9 madde 4'te "uzmanın en çok geride kaldığı konular" ifadesi, fiziksel tıp da eklenerek ve "aralıklar 0'ı içeriyor" biçiminde düzeltildi).
- Düzeltilenler: §2 sistem tanımı (3 uzman → deneye göre 3/6), istatistik paragrafı (D1–D2 düzeltmesiz, D3 H1–H3 Holm), kural 4 (D2 ve D3 sağlık verisi), §6 başlığı (D2↔D3 de var), §7 ortak sınırlılıklar (tek tohum/3× veri/11 bin pasaj ifadeleri D3'e göre nitelendi), §8 madde 3 (Şekil 5–8), eksi işaretleri.
- Yorum: Bunlar sunum/tutarlılık düzeltmeleridir; hiçbir sonuç değişmedi. Deney 1 testi hâlâ açılmadı; kullanıcı "D deney testini de yapalım" dedi, hangi deney olduğu netleştirilecek.

## 80. Deney 1 testi: onay ve hazırlık (18 Aralık 2026)
- Kullanıcı onayı: "Evet, Deney 1" (Deney 1 testini tek sefer açma). Yedekler: `results/config_d1_test_onay_oncesi.yaml`, `results/evaluate_d1_test_hazirlik_oncesi.py`.
- `config.yaml → test_d1` (test ÇALIŞMADAN önce yazıldı): sistemler, K1–K8/T1–T4, bootstrap, beklenen boyut (1.500 soru, 10.000 çeldirici), onay metni. Modeller `models/<ad>/best` (Seçenek B, val'e göre checkpoint); Tur 3 (hx_*) ve tanı modelleri kullanılmaz. Düzeltme yok, yön hipotezi yok (Deney 2 ile aynı; sonuçlar açıklayıcı). Val'de kazanç +0,001…+0,005 idi; testte küçük/anlamsız artış beklenebilir, olumsuz sonuç olduğu gibi raporlanır.
- `evaluate.load_split`: Deney 1 testi için yeni kapı (`test_d1.approved_by_user` + `TEST_APPROVED_D1` = tarih). D2 anahtarı artık yalnız `experiment=="d2"` için geçerli (Deney 1'de geçersiz). Kapı gerçek test dosyası okunmadan denendi: onaysız ✗, D2 anahtarı ✗, yanlış tarih ✗.
- `compare_test_d1.py` (compare_test.py'den türetildi; fark: D1 yolları, `test_d1`, boyut doğrulaması, çıktı `results/compare_test_d1.json`, varsa çalışmaz). Test verisi (`test.parquet`, `distractors_test.parquet`, rapor) Drive'a kopyalandı (içerik okunmadan; cmp-ok). Henüz çalıştırılmadı.

## 81. Deney 1 testi çalıştı ve sonuçlar rapora işlendi (18 Aralık 2026)
- Kullanıcı Colab'da `compare_test_d1.py` çalıştırdı (240 sn); `results/compare_test_d1.json` Drive'dan alındı. 1.500 soru, havuz 12.951 pasaj. Yedek: `results/RAPOR_d1test_oncesi.md`.
- Sonuç (nDCG@10): baseline 0,9196 · general 0,9215 · control 0,9216 · oracle 0,9200 · ensemble_mean 0,9223 · ensemble_routed 0,9203; yönlendirici doğruluğu 0,967. T1 (genel−baseline) +0,0019 [−0,0009, +0,0048]; baseline'a göre hiçbir fark kanıtlanamadı; K1–K6, K8 kanıtlanamadı; yalnız K7 (+0,0023, alt sınır +0,0001; düzeltmesiz) 'fark var'.
- Yorum: ödev şartı (test başarısı artışı) Deney 1'de sağlanmadı; val sonucuyla tutarlı (kazanç ≈0). Olası neden tavan etkisi (baseline 0,92) — hipotez. Sistemler arasında pratik fark yok. K7 11 düzeltmesiz karşılaştırmadan biri ve çok küçük, yorumlanmadı. Yönlendirici doğruluğu etiket yöntemi nedeniyle iyimser olabilir. Test bir daha açılmaz. Rapor §3.5 ve ilgili bölümler güncellendi (yorumlarla).

## 82. Epoch sayısı sorusu: mevcut D3 val eğrilerinin incelenmesi (19 Aralık 2026)
- Kullanıcı D3 için farklı epoch denemeyi ve kazancı ölçmeyi istedi. Önce yeni eğitim gerektirmeyen kontrol: `results_d3/train_*_s*.json → val_gecmisi` (val, test değil; ~10 değerlendirme noktası, 3 tohum).
- Bulgu [betimsel]: genel model val nDCG@10 ≈1,5 epoch'tan sonra düzleşiyor (0,303–0,313); uzman/kontrol 1–1,5 epoch'ta tepe yapıp yatay/hafif düşüş. 3 epoch'un ötesinde belirgin kazanç işareti yok; kesin öngörü değil (çizelge epoch'a bağlı). RAPOR §5.9 madde 7b'ye yazıldı. Yeni eğitim henüz yapılmadı; tasarım kullanıcıyla netleştirilecek (D3 testi kullanılamaz; yeni bölme/ön kayıt).

## 83. D3 epoch/lr taraması: ön kayıt ve betik (19 Aralık 2026)
- Kullanıcı kararı: yalnız val, ön kayıtlı; "daha fazla epoch / lr taraması". Yedek: `results/config_d3_epoch_oncesi.yaml`. D3 testi harcandı; bu taramada okunmaz.
- `config.yaml → epoch_lr_d3` (eğitimden önce yazıldı): yalnız `general` modeli; referans (ep3, lr 2e-5) val en iyi: s42 0,3103 · s43 0,3083 · s44 0,3125. Aşama 1 (tohum 42): A ep5/2e-5 · B ep8/2e-5 · C ep3/1e-5 · D ep3/4e-5 · E ep6/1e-5. Aşama 2: kazancı ≥ +0,005 olan en iyi 2 aday tohum 43, 44 ile. "Kazanç var" = 3 tohum ortalama fark ≥ +0,005 ve 3/3 tohumda > 0; yoksa "kanıtlanamadı". Sınırlılık önceden yazıldı: 5 aday arasından val seçimi iyimser, doğrulanmış değil; D3 §5.8 ve H1–H3 değişmez.
- `run_d3_epoch.py` (stage1 / stage2 / report); `train.run` yeniden kullanıldı, mevcut general_s* modellerine dokunmaz (`models_d3/gen_<ad>_s<tohum>`). Drive'a kopyalandı (cmp-ok). Henüz çalıştırılmadı.

## 84. D3 epoch/lr taraması — aşama 1 sonuçları (19 Aralık 2026; VAL, test okunmadı)
- Kullanıcı Colab'da `run_d3_epoch.py stage1` çalıştırdı; 5 eğitim bitti (7,8–15,5 dk), `results_d3/epoch_lr_d3.json` ve `train_gen_*_s42.json` Drive'dan alındı.
- Tohum 42, val nDCG@10 en iyi adım (referans 0,3103): A ep5/2e-5 0,3128 (+0,0025) · B ep8/2e-5 0,3091 (−0,0012) · C ep3/1e-5 0,2961 (−0,0142) · D ep3/4e-5 **0,3225 (+0,0122)** · E ep6/1e-5 0,3020 (−0,0083).
- Kurala göre (kazanç ≥ +0,005) yalnız D aşama 2'ye ilerler (ikinci aday yok; A eşiğin altında).
- Betimsel: daha fazla epoch kazanç getirmedi (A, B: en iyi adım erken, sonra düşüş; B son adım 0,286); düşük lr (C, E) kötü; yüksek lr (D) daha iyi. D'nin lr'si grid'in üst ucunda (4e-5); daha yüksek lr denenmedi, optimumun ötesinde olup olmadığı bilinmiyor (ön kayıt gereği grid genişletilmedi). Tek tohumlu sonuç; aşama 2 (tohum 43, 44) sonucu beklenir. Bu bulgu val'de adaylar arasından seçimle elde edildi (iyimser).

## 85. D3 epoch/lr taraması — aşama 2 sonuçları ve rapora işleme (19 Aralık 2026; VAL, test okunmadı)
- Kullanıcı Colab'da `run_d3_epoch.py stage2` çalıştırdı (D, tohum 43 ve 44); `results_d3/epoch_lr_d3.json` ve `train_gen_D_ep3_lr4e-5_s43/s44.json` Drive'dan alındı. Yedek: `results/RAPOR_epoch_asama2_oncesi.md`.
- Val nDCG@10 (en iyi adım), referansa göre fark: s42 0,3225 (+0,0122) · s43 0,3154 (+0,0071) · s44 0,3172 (+0,0047); ortalama +0,0080. Ön kayıtlı kural (ortalama ≥ +0,005 ve 3/3 pozitif) sağlandı → "kazanç var" (yalnız val'de).
- Yorum: [ölçüldü] yüksek lr (4e-5) val'de tutarlı iyi; epoch artırmak yaramadı. [betimsel] fark tohumlarda küçülüyor; seçimden bağımsız tohumlarda ort. +0,0059; s44 tek başına eşiğin altında → karar sınırda. [hipotez] neden = hızlı alan uyarlaması; denenmedi. Sınırlılık: 5 adaydan val seçimi (iyimser), yalnız genel model, test ile doğrulanmadı; §5.8/H1–H3 değişmez.
- RAPOR.md: yeni §5.10, §8 madde 9 (isteğe bağlı doğrulama: yeni bölme + ön kayıt), Ek C satırı.

## 86. D3 lr doğrulaması: ön kayıt, yeni test bölmesi ve betik (19 Aralık 2026; test AÇILMADI)
- Kullanıcı: "Hazırlayalım". Yedek: `results/config_dogrulama_d3_oncesi.yaml`. `config.yaml → confirm_d3` bölme üretilmeden önce yazıldı (tek birincil: aday−referans nDCG@10; aralık alt sınırı > 0 ise "doğrulandı"; yeni eğitim yok).
- `prepare_confirm_d3.py` (yerelde çalıştı): D3'te hiçbir rolde kullanılmamış satırlardan 5 konu × 800 = 4.000 soru + 10.000 çeldirici; sızıntı kontrollerinin tümü 0. Kullanılmamış satır: dahiliye 4.729, çocuk 3.486, ortopedi 1.260, üroloji 1.211, genel cerrahi 873, fiziksel tıp 0 (bu yüzden alınmadı). Eski D3 test dosyası yalnız satır dışlamak için okundu; değerlendirme yapılmadı.
- `compare_confirm_d3.py`: kendi kapısı (`confirm_d3.approved_by_user` + `TEST_APPROVED_CONFIRM_D3`); onaysız çalıştırmada reddettiği denendi. `evaluate.py` değişmedi.
- Yorum/risk: beklenen etki küçük (+0,004…+0,008), yarı genişlik tahmini ±0,005–0,006; gerçek bir kazanç bile "doğrulanamadı" çıkabilir. Sonuç yalnız genel model ve 5 konu için geçerli olur; H1–H3 değişmez.

## 87. D3 lr doğrulama testi: kullanıcı onayı (19 Aralık 2026)
- Onay: "Evet, doğrulama testi" (tek sefer). `config.yaml → confirm_d3.approved_by_user` testten önce yazıldı; yedek `results/config_dogrulama_d3_onay_oncesi.yaml`. Sonuç bekleniyor (kullanıcı Colab'da çalıştıracak).

## 88. D3 lr doğrulama testi sonucu ve rapora işleme (19 Aralık 2026; test tek sefer açıldı, harcandı)
- Kullanıcı Colab'da `compare_confirm_d3.py` çalıştırdı (375 sn); `results_d3/compare_confirm_d3.json` Drive'dan alındı. 4.000 soru, havuz 14.000; çeldirici sha256 ön kayıtlı dosyayla aynı.
- nDCG@10: baseline 0,1766 · referans (lr 2e-5) 0,3004 · aday (lr 4e-5) 0,3117. Aday−referans +0,0113 [+0,0077, +0,0149], p=0,0001 → "kazanç doğrulandı". Tohum farkları +0,0095 / +0,0190 / +0,0054. Konu: ortopedi aralığı 0'ı içeriyor, diğer 4 konu pozitif.
- Yorum: [ölçüldü] val kazancı yeni sorularda da görüldü; nokta tahmin 0,01'in üstünde ama alt sınır altında. [betimsel] tohum yayılımı büyük. Önceden yazdığım büyüklük/aralık tahmini tutmadı (etki daha büyük, aralık daha dar). Kapsam: yalnız genel model, 5 konu; H1–H3 (lr 2e-5) değişmez, 4e-5'te uzman−genel farkı bilinmiyor.
- RAPOR.md: yeni §5.11, §1 madde, §5.10 güncelleme notu, §8 madde 9 ✅, Ek C. Yedek: `results/RAPOR_dogrulama_sonuc_oncesi.md`. Bu doğrulama testi artık hiçbir karar/ayar için kullanılmaz.

## 89. RAPOR.md son kontrol (19 Aralık 2026)
- RAPOR.md baştan sona okundu. D1/D2/D3 test ve val tabloları, D1 ve D2/D3 eğitim val geçmişleri sonuç JSON'larıyla karşılaştırıldı. Yedek: `results/RAPOR_son_kontrol_oncesi.md`.
- Düzeltilen hatalar: §6 D2 test yönlendirici doğruluğu 0,927 (val) → 0,941; §3.4 son adımda düşen model sayısı 3 → 4; §5.9 yönlendirmeli+genel için gömme indeksi 2 → 7; §2 "tanı turu her deneyde" ifadesi (D3'te yoktu); §5.7, §5.9/7b ve §7'deki güncelliğini yitirmiş epoch/test ifadeleri; başlık tarihi; §0 alan adı iddiası.
- Kapatılmayan: ilgili çalışmalar raporda yok (§8 madde 10), D1 elle kontrol sayıları bekliyor, D2 lisans doğrulaması, kullanıcının elle son okuması.

## 90. İlgili çalışmalar bölümü rapora eklendi (19 Aralık 2026)
- Kullanıcı: "Ekle". `RAPOR.md`'de §1 ile §2 arasına "İlgili çalışmalar" (13 kaynak) eklendi; `benzer-calismalar.md`'den özetlendi, bizim sonuçlar bu bölüme konmadı. Yedek: `results/RAPOR_ilgili_calisma_oncesi.md`.
- Sınır: bu turda kaynaklar yeniden açılmadı; okuma düzeyi etiketleri korunmuştur, sayılar ve bağlantılar teslimden önce elle doğrulanmalı.

## 91. proje-raporu.docx ve RAPOR.md kontrolü (19 Aralık 2026; dosyalarda değişiklik yok)
- docx metni, tabloları, 5 şekli ve 6 sayfalık düzeni kontrol edildi (kopya üzerinden PDF'e aktarılarak). Tablo sayıları sonuç JSON'larıyla uyuşuyor.
- Bulunanlar: yazar bilgisi boş; "iki ayrı gömme indeksi" (doğrusu 7); Özet'te karışım "uzman ve genel" (doğrusu yönlendirmeli uzman + genel); SE dipnotu D2 ≈0,010, D3 ≈0,007; havuz 11–14 bin; "tek derlem çifti" cümlesi hatalı; kaynak numaraları geçiş sırasında değil; son kaynak 6. sayfaya taşıyor; dosya Strict OOXML. Düzeltme kullanıcı onayı bekliyor.

## 92. proje-raporu.docx düzeltildi (19 Aralık 2026, kullanıcı: "Düzelt")
- Değişiklik üretim betiğinde yapıldı (`rapor_uretim/build_report.py`); önce betiğin eski docx'i birebir ürettiği doğrulandı. Yedekler: `results/proje-raporu_duzeltme_oncesi.docx`, `results/build_report_duzeltme_oncesi.py`.
- Karışım için "yedi ayrı gömme indeksi"; Özet ve Sonuç'ta "yönlendirmeli uzman ile genel model"; standart hata aralıkları (D1 0,005, D2 0,009–0,010, D3 0,006–0,007); havuz 11–14 bin; kaynak/derlem cümlesi; kaynaklar metindeki geçiş sırasıyla numaralandı; kaynakça aralığı daraltıldı, rapor 6 sayfadan 5 sayfaya indi.
- Sonuç sayıları değişmedi. Açık: yazar bilgisi boş; dosya Strict OOXML (Word'de normal .docx olarak kaydedilmeli). `proje-sunumu.pptx` kontrol edilmedi.

## 93. proje-sunumu.pptx kontrolü (19 Aralık 2026; dosya değiştirilmedi)
- Dosya bu bilgisayardaki PowerPoint 16'da açılmadı (yeni oluşturulan boş sunum açılıyor). Geçici kopyada 2. slayttaki negatif yükseklikli çizgi (ve var olmayan slideMaster bildirimleri) düzeltilince 18 slayt açıldı.
- 18 slayt, metin ve notlar kontrol edildi. Bulunanlar: S1 yazar/kurum boş; S17 "yaklaşık 12 bin pasaj" (doğrusu 11–14 bin) ve "Tek kaynak site" (D1 ayrı derlem); S10 24 model ifadesi belirsiz; S7 notunda eğitim verisi "doğrulanmadı" deniyor, rapor ve model kartı MS MARCO-TR'yi kartta belirtilmiş sayıyor.
- Düzeltme kullanıcı onayı bekliyor.

## 94. proje-sunumu.pptx düzeltildi (19 Aralık 2026, kullanıcı: "Düzelt")
- 2. slayttaki negatif yükseklikli çizgi ve var olmayan slideMaster bildirimleri düzeltildi; dosya PowerPoint 16'da açılıyor (18 slayt).
- Metin: S7 notu (eğitim verisi model kartında belirtiliyor, nedensellik doğrulanmadı), S10 24 model hesabı, S17 kaynak ve havuz (11–14 bin).
- pptx doğrudan düzenlendi (pptxgenjs kurulu değil); aynı değişiklikler `rapor_uretim/build_deck.js`'e de yazıldı, betik yeniden çalıştırılmadı (yalnız sözdizimi kontrolü).
- Yedekler: `results/proje-sunumu_duzeltme_oncesi.pptx`, `results/build_deck_duzeltme_oncesi.js`. Açık: S1 yazar/kurum boş.

## 95. D3 hata analizi hazırlandı (19 Aralık 2026; henüz çalıştırılmadı)
- Ön kayıt: `config.yaml` `hata_analizi` (etiket kategorileri, örnekleme, yorum kuralı; yedek `results/config_hata_analizi_oncesi.yaml`).
- `hata_analizi.py`: yalnız train/val; baseline + genel model (3 tohum) Recall@1/10/100, nDCG@10; 75 hatalı + 25 doğru soru için kör etiketleme dosyası; etiketlerden sonra aynı komut sayımları verir.
- Yerelde yalnız sözdizimi ve saf mantık (örnekleme, kategori, sayım, rapor) sınandı; model kodlama ve xlsx yazımı ancak Colab'da sınanacak.

## 96. D3 hata analizi: otomatik ölçümler geldi (19 Aralık 2026, Colab: kullanıcı)
- Genel model nDCG@10 train 0,482 / val 0,306; Recall@10 0,687 / 0,439; val Recall@100 0,743. Val sayıları `compare_val.json` ile aynı. Yorum `RAPOR.md` §5.12.
- `etiketleme.xlsx` oluştu (100 soru); etiketler henüz girilmedi. Test okunmadı.

## 97. D3 hata analizi: etiketleme ve sayım (19 Aralık 2026)
- Kullanıcı onayıyla 100 satır yapay zekâ (Claude) tarafından kör etiketlendi; soru/cevap metni rapora ve günlüğe yazılmadı. Kullanıcı dosyasında 8 satır doluydu.
- Birleşik, hatalı grup: veri 20/75, ölçüm 40/75, model 15/75 → ön kayıtlı kurala göre baskın: ölçüm (%53, aralık 42–64; sınırda). Kullanıcıyla kategori uyumu 4/8.
- Test okunmadı, eğitim yok. Yorum ve sınırlamalar `RAPOR.md` §5.12 (yedek `results/RAPOR_etiket_oncesi.md`).
