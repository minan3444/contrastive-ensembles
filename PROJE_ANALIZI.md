# Proje: Contrastive Ensembles (Türkçe Retrieval)

## 1. Amaç

Konulara göre eğitilen **3 uzman modeli**, tüm veriyle eğitilen **genel modeli** ve uzmanların birleşimi olan **ensemble'ı**, eğitilmemiş **baseline** ile aynı testte karşılaştırmak.

**Model:** `ytu-ce-cosmos/modernbert-tr-embed`
**Yöntem:** Contrastive learning (pozitif/negatif ikililer)

**Uzman konular:**

1. Teknoloji
2. Yemek ve beslenme
3. Coğrafya ve seyahat

## 2. Ödev kuralları ve nasıl karşılandığı

| Kural | Çözüm |
|---|---|
| Eğitim en az 2.000 soru | Her uzman 2.500 soruyla eğitilir |
| Test en az 500 soru | Her konudan 500, toplam 1.500 test sorusu |
| Test başarısı artmalı | Baseline ile karşılaştırılır; artış yoksa bölüm 7 |
| Veri sızıntısı olmamalı | Önce böl, sonra konuya ayır; ortak soru ve pasaj kontrolü |
| Aynı test ve metrikler | Tüm modeller aynı 1.500 soruyla ölçülür |

Ödevde belirtilmeyen ve bu projede seçilenler: 3 konu, veri seti, metrikler, ensemble yöntemi.

## 3. Veri

**Kaynak:** `newmindai/ms-marco-turkish-triplets` (sütunlar: `query_text`, `pos_text`, `neg_text`). MS MARCO'nun Türkçe çevirisidir; bu rapora sınırlılık olarak yazılır.

**Konu etiketleme:** Her soruya anahtar kelime kuralıyla konu verilir.

| Konu | Örnek anahtar kelimeler (kelime başı eşleşmesi) |
|---|---|
| Teknoloji | bilgisayar, telefon, yazılım, internet, uygulama, windows, excel, wifi, ekran kartı, işlemci, program, e-posta |
| Yemek ve beslenme | tarif, pişir, yemek, kalori, vitamin, protein, diyet, besin, kahvaltı, tatlı, sebze, meyve |
| Coğrafya ve seyahat | nüfus, şehir, ülke, başkent, otel, tatil, hava durumu, harita, nehir, dağ, ada, plaj, vize |

Kurallar:

- Kelime başı eşleşmesi kullan (çok kısa kelimelerden kaçın, örneğin "et" gibi).
- Eşleştirmeden önce soruyu normalize et: Türkçeye uygun küçük harfe çevir (`İ` → `i`, `I` → `ı`; Python'un düz `.lower()` bunu yanlış yapar), fazla boşluk ve noktalamayı temizle. Anahtar kelimeleri de aynı şekilde normalize et.
- 20 örnek kontrolünde bulduğun yanlış etiket oranını not et; rapora yazılacak.
- Soru birden fazla konunun anahtar kelimesini içeriyorsa veya hiçbirini içermiyorsa veri setine alınmaz.
- Her konudan 20 rastgele soruyu okuyup etiketin doğru olduğunu elle kontrol et; gerekirse anahtar kelimeleri düzelt.
- Anahtar kelime listesi `keywords.py` dosyasında tutulur.

**Adımlar (sıra önemli):**

1. Satırları örnekle (başlangıç: 200.000, seed 42). Boş ve tekrar eden sorguları at.
2. Anahtar kelimeyle konu etiketle (yukarıdaki kurallar).
3. Her konuda en az 3.300 soru olduğunu kontrol et. Yetmezse örnek sayısını artır veya anahtar kelimeleri genişlet.
4. Her konunun sorularını rastgele (seed 42) 2.500 train, 300 validation ve 500 test olarak ayır.
5. Train'de geçen pasajı içeren validation/test satırlarını at ve eksilen sayıyı aynı konudan yeniden doldur. Doldurmayı en fazla 5 denemeyle sınırla; hâlâ eksik kalan konu için uyarı ver ve dur.
6. Sızıntı kontrolü (`assert`): train, validation ve test arasında hiçbir `query_text`, `pos_text` ve `neg_text` ortak olmamalı. Biri ortaksa program hata versin.
7. Her sorudan 2 ikili üret: `(soru, pos_text, 1)` ve `(soru, neg_text, 0)`.

| | Train | Validation | Test |
|---|---|---|---|
| Konu başına soru | 2.500 | 300 | 500 |
| Toplam soru (3 konu) | 7.500 | 900 | 1.500 |
| Toplam ikili | 15.000 | 1.800 | 3.000 |

## 4. Eğitim

| Model | Eğitim verisi |
|---|---|
| 3 uzman | Kendi konusunun 2.500 sorusu (5.000 ikili) |
| 1 genel model | 7.500 sorunun tamamı (15.000 ikili) |

- Kütüphane: `sentence-transformers`, loss: `ContrastiveLoss` (kosinüs mesafesi, margin 0.5).
- `max_seq_length`: 256 (modelin sınırını kontrol et; tüm modellerde ve testte aynı).
- Hepsi baz modelden başlar; learning rate 2e-5, batch 32, 3 epoch. **Dört modelde de aynı.**
- Her model, kendi konusunun validation setindeki nDCG@10'a göre en iyi checkpoint'i saklar (genel model için tüm validation seti).
- Soru tarafında modelin `query` prompt'u kullanılır; pasajda önek yok. Eğitimde ve testte aynı.
- Toplam 4 eğitim (tek seed).

## 5. Ensemble

Her uzman, soru ile pasajlar arasında kosinüs skoru üretir. İki yöntem denenir:

1. **Ortalama:** 3 uzmanın skorlarının ortalaması.
2. **Yönlendirmeli:** Soru, anahtar kelime kuralının bulduğu konunun uzmanına gönderilir.

Vektörler değil skorlar birleştirilir.

## 6. Değerlendirme

- **Test havuzu:** Tek bir ortak havuz; 1.500 test sorusunun tüm `pos_text` ve `neg_text` pasajları (en fazla 3.000 pasaj). Her sorunun tek doğru cevabı kendi `pos_text`'idir, bu yüzden Recall@10 "ilk 10'da buldu mu" anlamına gelir. Tüm modeller aynı havuzu kullanır.
- **Karşılaştırılacaklar:** baseline, genel model, 3 uzman, 2 ensemble.
- **Metrikler:** Recall@10, MRR@10, nDCG@10. Genel sonuç ve konu bazında.
- **Rapor tablosu:** Her model için "baseline → eğitim sonrası" değeri ve farkı.

## 7. Başarı artışı yoksa

Sırayla dene ve her seferinde validation sonucuna bak (test setine bakma): learning rate ve epoch → `MultipleNegativesRankingLoss` (üçlülerle) → veriyi temizleme veya artırma → gerekirse başka veri seti veya model. Denediklerini raporda yaz.

## 8. Adım adım yapılacaklar

| # | Yapılacak | Ödev aşaması |
|---|---|---|
| 1 | Ortamı kur, modeli ve veriyi indir, GPU'yu kontrol et | – |
| 2 | Veriyi konulara ayır, böl, sızıntı kontrolü yap (bölüm 3) | 1, 2, 3 |
| 3 | Baseline'ı test setinde ölç | 4 |
| 4 | Küçük bir deneme eğitimi çalıştır (~5.000 ikili, 1 epoch); süreyi ölç | – |
| 5 | 3 uzmanı eğit | 5 |
| 6 | Genel modeli eğit | 6 |
| 7 | İki ensemble'ı kur | 7 |
| 8 | Hepsini aynı testle ölç, tabloları ve grafikleri üret | 8 |
| 9 | Artış yoksa bölüm 7'yi uygula | 9 |
| 10 | Raporu yaz | 10 |

## 9. Dosyalar

```
keywords.py       # konu anahtar kelimeleri
prepare_data.py   # etiketleme, bölme, sızıntı kontrolü
train.py          # uzman ve genel model eğitimi
evaluate.py       # baseline, modeller, ensemble, tablolar
RAPOR.md
```

## 10. Claude Code için notlar

- Başlamadan önce model ve veri seti kartlarını oku; bu belgeyle çelişen bir şey varsa söyle.
- Önce küçük deneme eğitimini (adım 4) çalıştır, 4 eğitimin tahmini süresini söyle ve onay iste.
- GPU belleği yetmezse batch ve dizi uzunluğunu küçült; ayarları kaydet.
- Bir konuda yeterli soru çıkmazsa sayıları sessizce düşürme, durumu söyle.
- Sonuç uydurma; çalışmayan adımı açıkça belirt.

## 11. Teslim kontrol listesi

- [ ] Her uzman ≥ 2.000 soruyla eğitildi (hedef 2.500), her konunun testi ≥ 500 soru.
- [ ] Train/validation/test arasında ortak soru veya pasaj yok.
- [ ] Konu etiketleri her konuda 20 örnekle elle kontrol edildi.
- [ ] Tüm modeller aynı test seti ve metriklerle ölçüldü.
- [ ] Test seti ayar veya checkpoint seçiminde kullanılmadı.
- [ ] Eğitim sonrası test başarısı baseline'ı geçti (veya denenenler raporlandı).
- [ ] Rapor: baseline → sonrası tablosu, konu bazlı yorum, sınırlılıklar.

## 12. Sınırlılıklar (rapora yazılacak)

- Konular anahtar kelimeyle bulunduğu için etiketler kusursuz değildir; birden fazla konuya giren sorular çıkarılır. "Program", "uygulama" gibi kelimeler teknoloji dışında da geçebilir, bu yüzden elle kontrol edilir.
- Yalnız bir konuya net giren sorular alındığı için veri, gerçek arama sorularından daha kolay ve temiz olabilir.
- Yönlendirmeli ensemble'da test soruları da aynı kuralla etiketlendiği için yönlendirme olduğundan iyi görünür.
- Veri çeviri olduğu için sonuçlar doğal Türkçeye aynen genellenmeyebilir.
- Tek seed kullanıldığı için küçük farklar şansa bağlı olabilir.
- Genel model 7.500 soruyla, her uzman 2.500 soruyla eğitildi. Genel modelin üstünlüğü uzmanlık eksikliğinden değil veri miktarından da gelebilir; yorumlarda bu belirtilecek.
- Test havuzu küçük (en fazla 3.000 pasaj) ve yapay olduğundan sonuçlar gerçek bir arama sisteminin başarısını yansıtmaz; yalnız modelleri birbirleriyle kıyaslamak içindir.
- Anahtar kelimeyle etiketlemede bulunan yanlış etiket oranı (20 örnek kontrolünden): raporda belirtilecek.
- Ensemble 3 model kullandığı için genel modelden daha pahalıdır.
