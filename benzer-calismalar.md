# Benzer Çalışmalar, Bizim Sonuçların Değerlendirmesi ve Deney 3 Yol Haritası

> Hazırlanma tarihi: 17 Aralık 2026 · Son güncelleme: 19 Aralık 2026 (hazır model / ince ayarlı model kıyasları: §2.10 düzeltmesi, yeni §2.13) · Proje: Contrastive Ensembles (zorunlu model: `ytu-ce-cosmos/modernbert-tr-embed`) · Bağlantılı dosyalar: `RAPOR.md`, `yapilan-islemler.md`, `proje-plani-asamalari.md`, `config.yaml`
> **Bu belge canlı bir belgedir**; yeni kaynaklar bulundukça ve Deney 3 ilerledikçe güncellenir (bkz. Sürüm geçmişi).
> **Durum notu (18 Aralık):** §1–§4 ve §5 17 Aralık'ta yazıldı; §5 o gün bir *öneriydi*. Deney 3 sonradan yapıldı, ayrıntısı §5.4'teki durum sütununda ve **§6**'da. Deney 3 **val** sonuçları var; **D3 testi açılmadı**. §4.1 iyi yönler tablosundaki sayılar Deney 2'ye aittir.

---

## 0. Nasıl okunur ve güvenilirlik kuralları

**Amaç.** (1) Bizim çalışmaya benzer yayınlanmış çalışmaları tarafsız biçimde sıralamak; (2) bizim sonuçlarımızın bu çalışmalar karşısındaki iyi yönlerini, eksiklerini ve olası iyileştirmelerini yazmak; (3) bir sonraki deney (Deney 3) için yol haritası çıkarmak.

**Kanıt düzeyi etiketleri.** Her çalışma için içeriğin ne kadarının hangi kaynaktan okunduğu belirtilir:
- **[TAM]** Makalenin tam metni (HTML) birincil kaynaktan okundu; sayılar tablolardan alındı.
- **[KISMİ]** Tam metnin yalnız bir bölümü düz metin olarak okunabildi; kalan kısım otomatik özetten geldi. Özet kaynaklı ifadeler ayrıca işaretlendi.
- **[ÖZET]** Yalnız özet (abstract) sayfası okundu; ayrıntılar bilinmiyor.
- **[KART]** Hugging Face model kartı okundu (hakemli bir yayın değil).

**Değerlendirme etiketleri.** **(Y)** = yazarların kendi belirttiği; **(B)** = bu projenin değerlendirmesi, yani yorum. İkisi karıştırılmaz.

**Sınırlar (dürüstlük notu).**
- Arama kapsamlı bir sistematik tarama değildir: yaklaşık 10 web araması yapıldı ve bulunan makalelerin birincil sayfaları okundu. Bir çalışmanın burada **olmaması, var olmadığı anlamına gelmez**.
- "Bizim tasarımın birebir aynısını yapan bir çalışma bulamadım" ifadesi bir bulgudur, bir "yoktur" iddiası değildir.
- Bazı PDF'ler sıkıştırılmış veri olarak döndü ve okunamadı (c-BTM, TR-MTEB tam metni, GPL ve Multi-CPR PDF'leri; bu ikisi için HTML sürümleri kısmen okundu).
- Arama motoru ilk turda bir makaleyi yanlış adlandırdı ("DRAMA" dedi; birincil sayfa makalenin adını **EMAR** olarak gösteriyor). Bu yüzden her çalışma adı birincil sayfadan alındı, arama özetinden değil.
- Bu belgedeki hiçbir sayı bizim deneylerimizden değilse, kaynak makaledendir ve makalenin kendi kurulumunda geçerlidir; **bizim sonuçlarımızla doğrudan kıyaslanamaz** (farklı veri, model, metrik, havuz).

---

## 1. Özet tablo

Kolonlar istendiği gibi; ayrıntılı kartlar §2'de. Hücreler kısaltılmıştır.

### 1.1 Konuya özel uzman / yönlendirme (geri getirme)

| Çalışma | Özet | Deney sonuçları | Yapılan işlemler | İyileştirilmesi gerekenler | İyi yönleri | Eksik / zayıf yönleri |
|---|---|---|---|---|---|---|
| **RouterRetriever** — Lee, Soldaini, Cohan, Seo, Lo; arXiv 2409.02685 **[TAM]** | Paylaşılan donuk kodlayıcı + alan başına LoRA uzman; yönlendirme, sorgunun uzmanların "pilot gömmelerine" benzerliğiyle. | BEIR 7 test kümesi ort. nDCG@10: MS MARCO modeli 47,5 · çok görevli 46,4 · RouterRetriever 49,6 · DatasetOracle 50,9 · InstanceOracle 57,6. | Taban Contriever; LoRA rank 8; yalnız sorgu kodlayıcı; 7 BEIR alanı. | (Y) Daha güçlü yönlendirme; InstanceOracle açığını kapatma. | (Y) Uzman ekle/çıkar yeniden eğitimsiz. (B) Yönlendirme yöntemlerini kıyaslıyor. | (Y) Çıkarımda iki ileri geçiş. (B) Alanlar veri kümeleri, aynı verinin konu dilimleri değil; LoRA uzman, tam model değil. |
| **DESIRE-ME** — Kasela, Pasi, Perego, Tonellotto; arXiv 2403.13468 **[KISMİ]** | Sorgu gömmesi üstünde MoE; çok etiketli kapı, alan "uzmanları". | NQ nDCG@10 (taban→yöntem): Contriever 0,498→0,559 · COCO-DR 0,504→0,526 · COCO-DRXL 0,546→0,577. | NQ/HotpotQA/FEVER; 37 uzman; Wikipedia kategori etiketleri. | (Y, özet kaynaklı) Sorgu alan bilgisi varsayımı. | (B) Üç tabanda, üç kümede tutarlı artış. | (B) Taban ve yöntem eğitim ayarları farklı. |
| **SB-MoE (1)** — Sokli ve ark.; arXiv 2412.11864 **[TAM]** | Son katmandan sonra tek MoE bloğu, denetimsiz kapı. | NQ nDCG@10 TinyBERT .216→.219/.217; BERT HotpotQA .372→.349/.362 (düştü); Contriever NQ .426→.416 (düştü). | TinyBERT, BERT, Contriever; 4 veri kümesi; 6 uzman. | (Y) Uzman sayısı hiperparametre. | (B) Olumsuz sonuçları da gösteriyor. | (Y) Büyük modellerde sınırlı değer. |
| **SB-MoE (2)** — aynı yazarlar; arXiv 2510.15683 **[TAM]** | Aynı yöntem, geniş değerlendirme + 13 BEIR zero-shot. | TinyBERT MS MARCO ince ayarını 13'ün 10'unda geçiyor; BERT-Small 9; BERT-Base 6; Contriever 5. En fazla %15,89 (Contriever, ArguAna). | 4 model (14,5M–110M), 7 veri kümesi. | (Y) Büyük modellerde "yedeklilik" hipotezi. | (B) Zero-shot genelleme ölçülmüş. | (B) Aynı kurulumda iki makalenin sayıları farklı, neden açıklanmamış. |
| **EMAR** — Kasela, Braga, Frieder, Goharian, Pasi, Perego; arXiv 2602.14960 **[TAM]** | Donuk paylaşılan geri getirici + alan adaptörleri; MiniLM sınıflandırıcı yönlendirici. | nDCG@10 (tek alan / tüm veri / EMAR) CompSci .300/.292/.300 · Physics .335/.330/.335 · SciFi .677/.664/.680 · Gaming .627/.615/.624. | 17 alan; Academic Search + SE-PQA; distilasyon + triplet. | (Y) Diğer verimli yöntemlerle kıyas; alan dışı yönlendirme analizi. | (B) Tek alan modeli ile eşit; depolama avantajı. | (B) Depolama sayıları kendi içinde tutarsız; yeni ve hakemlik durumu doğrulanmadı. |

### 1.2 Alan uyarlama / tek alan ve genel veri

| Çalışma | Özet | Deney sonuçları | Yapılan işlemler | İyileştirilmesi gerekenler | İyi yönleri | Eksik / zayıf yönleri |
|---|---|---|---|---|---|---|
| **GPL** — Wang, Thakur, Reimers, Gurevych; NAACL 2022; arXiv 2112.07577 **[KISMİ]** | Hedef alanda soru üretme + zor negatif + çapraz kodlayıcı etiketi; MarginMSE. | BEIR 6 küme ort. nDCG@10: MS MARCO modeli 45,2 · GPL 51,5 · TSDAE+GPL 52,9 · BM25 48,5. | DistilBERT; DocT5Query; 140k adım, batch 32. | (Y, özet kaynaklı) Karmaşık kurulum. | (B) Etiketsiz hedef alan yeterli; kod açık. | (Y) TREC-COVID farkı gürültü olabilir. |
| **Multi-CPR** — Long ve ark.; SIGIR 2022; arXiv 2203.03367 **[KISMİ]** | E-ticaret/video/tıp Çince geçit geri getirme veri kümesi. | MRR@10 DPR: genel veriyle .2106/.1950/.2133 · alan içi .2704/.2537/.3270. | Çince BERT; DPR; alan başına ~100k eğitim sorgusu. | — | (B) Alan içi veri genel veriden iyi. | (B) Uzman/genel/ensemble kıyası yok. |
| **Listwise distillation** — Tamber ve ark.; arXiv 2502.19712 **[KISMİ]** | Güçlü hazır gömme modellerini sentetik sorgularla alana uyarlama; standart kontrastif kayba karşı listwise distilasyon. | nDCG@10, hazır→ince ayarlı: E5-unsupervised DL19 0,563→0,724 · BGE FiQA 0,406→0,443, FEVER 0,863→0,800 (düştü). | BGE, GTE, Arctic, E5-unsupervised; Llama-3.1 8B sorguları. | (B) Kazancın veri kümesine göre yönü değişiyor. | (B) Aynı model için önce/sonra kıyası; düşüşler de raporlanmış. | (Y) Bazı hazır modeller BEIR ile ilişkili veride ön eğitilmiş olabilir. |

### 1.3 Uzman eğitim fikrinin dil modellerindeki karşılığı

| Çalışma | Özet | Deney sonuçları | Yapılan işlemler | İyileştirilmesi gerekenler | İyi yönleri | Eksik / zayıf yönleri |
|---|---|---|---|---|---|---|
| **Branch-Train-Merge** — Li ve ark.; arXiv 2208.03306 **[ÖZET]** | Alan başına ayrı uzman LM, sonra birleştirme. | 64 alan, 22,4B parametre: 2,5× hesapla eğitilen Transformer kadar iyi (özet). | Yalnız özet okundu. | Bilinmiyor | (B) Bağımsız, paralel uzman eğitimi. | Ayrıntı yok. |
| **c-BTM** — Gururangan ve ark.; arXiv 2303.14177 **[ÖZET]** | Denetimsiz kümeleme ile alan keşfi + uzman + seyrek topluluk. | Özet: yoğun tabandan iyi, kazanç uzman sayısıyla artıyor; sayılar okunamadı. | PDF okunamadı. | Bilinmiyor | (B) Etiketsiz alan keşfi. | Tam metin doğrulanamadı. |
| **Branch-Train-MiX** — Sukhbaatar ve ark.; arXiv 2403.07816 **[KISMİ]** | Uzman LM'leri eğitip MoE katmanlarında birleştirme. | Ort.: BTX 47,9 · seyrek upcycling 46,3 · BTM 43,4 · Llama-2 7B 40,7. | Llama-2 7B; Matematik/Kod/Wikipedia uzmanları. | (Y, özet kaynaklı) Yalnız 3 alan, 4 uzman. | (B) Birleştirme BTM ve upcycling'den iyi. | (B) Geri getirme değil. |

### 1.4 Türkçe bağlam

| Çalışma | Özet | Deney sonuçları | Yapılan işlemler | İyileştirilmesi gerekenler | İyi yönleri | Eksik / zayıf yönleri |
|---|---|---|---|---|---|---|
| **TurkEmbed4Retrieval** — Ezerceli ve ark.; arXiv 2511.07595; SIU 2025 **[TAM]** | TurkEmbed'in geri getirme için MS-MARCO-TR ile ince ayarı. | SciFact-TR R@1 0,7116 (Turkish-colBERT 0,4838) · R@10 0,9417 (0,7552) · MRR@10 0,8221 (0,5688) · nDCG@10 0,8484. İnce ayar öncesi→sonrası nDCG@10 0,8169→0,8484. | GTE-multilingual-base (305M); 1M üçlü; tek A100. | (Y) QA/sıralama uzmanlaşması, sentetik veri. | (B) Doğrudan Türkçe geri getirme ince ayarı. | (B) Özet ile tablo tutarsız; "önce" modeli eğitimsiz değil (NLI/STS eğitimli); STS düşüyor. |
| **TR-MTEB** — Baysan, Güngör; EMNLP Findings 2025 **[ÖZET]** | Türkçe gömme kıyaslaması + iki model. | Özet sayı vermiyor; 6 görev ailesi, 26 veri kümesi, 34,2M çift. | Tam metin okunamadı. | Bilinmiyor | (B) Kapsamlı kıyaslama. | Tam metin doğrulanamadı. |
| **`modernbert-tr-embed`** — YTÜ Cosmos; HF model kartı **[KART]** | Bizim zorunlu modelimiz; 150M; Qwen3-Embedding-8B'den damıtma. | Kart: Ortalama 68,14; Retr 59,4; MSMarcoTR nDCG@10 57,870 (kendi bildirimi). | msmarco-tr, SQuAD-TR, nli_tr, STS-B, sınıflandırma metinleri. | Kartta sınırlılık bölümü yok. | (B) Güçlü, apache-2.0. | (B) Kart ve örnek kod farklı depo adları gösteriyor. |

---

## 2. Ayrıntılı kartlar

Her kartta: künye · kaynak · okuma düzeyi · ne yapıyor · kurulum · sonuçlar · yazarların belirttiği sınırlılıklar · bu projeyle ilişki.

### 2.1 RouterRetriever **[TAM]**
- **Künye:** Hyunji Lee, Luca Soldaini, Arman Cohan, Minjoon Seo, Kyle Lo. "RouterRetriever: Routing over a Mixture of Expert Embedding Models". arXiv:2409.02685v2 (26 Şubat 2025). Sayfada gösterilen kayıt: arXiv; bir arama sonucu AAAI 2025 yayınını da gösterdi ama bu sayfadan doğrulanmadı. Kaynak: <https://arxiv.org/abs/2409.02685>
- **Ne yapıyor:** Tek bir paylaşılan donuk taban kodlayıcı üzerine her alan için küçük bir LoRA "uzman" eğitir. Çıkarımda yönlendirme, sorgunun her uzmanın "pilot gömmeleriyle" ortalama benzerliğine bakıp en yüksek uzmanı seçer. Uzman eklemek/çıkarmak diğerlerini yeniden eğitmeyi gerektirmez.
- **Kurulum:** Taban Contriever. LoRA rank 8, alpha 32, uzman başına ~1M parametre (~%0,5); yalnız sorgu kodlayıcı (bağlam kodlayıcı donuk). lr 1e-4, batch 256 (batch-içi negatifler), en çok 500 epoch (erken durdurma). Veri: BEIR eğitim/test bölmeleri ve BEIR üretilmiş sorguları; Tablo 1'de yedi alan (MS MARCO, Quora, ArguAna, HotpotQA, NFCorpus, SciFact, FiQA).
- **Sonuçlar (nDCG@10, BEIR 7 test kümesi ortalaması, Tablo 1):** Tek model MS MARCO 47,5; çok görevli 46,4; RouterRetriever MS MARCO uzmanı olmadan 49,3, ile 49,6; DatasetOracle 50,9; InstanceOracle 57,6. Yönlendirme taban çizgileri: ExpertClassifierRouter 46,4; ClassificationHeadRouter 46,8; DatasetRouter 48,5. Özet: MS MARCO modelinden +2,1, çok görevliden +3,2, diğer yönlendirmelerden +1,8. Tablo 2 (uzmansız 7 zero-shot küme): 31,6 / 31,2 / 31,9. Özet kaynaklı: TREC-COVID'de uzman eklenince 44,9→56,2.
- **Yazarların sınırlılıkları (Y):** "Gelişmeye hâlâ çok yer var"; daha güçlü yönlendirme ve InstanceOracle açığını kapatma. Yönlendirme iki ileri geçiş gerektirir (Bölüm 5.4).
- **Bizimle ilişki (B):** Kavramsal olarak en yakını: uzman + yönlendirme + genel model karşılaştırması. Farklar: onlarda alanlar ayrı veri kümeleri ve uzmanlar LoRA; bizde alanlar aynı veri kümesinin konu dilimleri ve uzmanlar tam ince ayarlı. Onların "oracle" kavramı bizim `expert_oracle` ile benzer (yönlendirme hatasız üst sınır) ama onlar dataset düzeyinde ve instance düzeyinde ayırıyor; bizde yalnız konu etiketi düzeyi var. Onların bulgusu "yönlendirme açığı büyük" (46,4–49,6 arası router'lar, InstanceOracle 57,6); bizde yönlendirmeli ensemble oracle'ın yalnız 0,007 altında, çünkü konuları ayıran bir etiketimiz var ve yönlendirici doğruluğu %94,1.

### 2.2 DESIRE-ME **[KISMİ]**
- **Künye:** Pranav Kasela, Gabriella Pasi, Raffaele Perego, Nicola Tonellotto. "DESIRE-ME: Domain-Enhanced Supervised Information REtrieval using Mixture-of-Experts". arXiv:2403.13468v1 (20 Mart 2024). Kod: <https://github.com/pkasela/DESIRE-ME>. Kaynak: <https://arxiv.org/abs/2403.13468>
- **Ne yapıyor:** Yoğun geri getiricinin sorgu gömmesine MoE modülü ekler. Çok etiketli (sigmoid, BCE) bir kapı sınıflandırıcı, alan "specializer"larını ağırlıklandırır; alan dışı sorgular için atlama bağlantısı vardır. Alan etiketleri Wikipedia kategorilerinden gelir.
- **Kurulum:** NQ (132.803 eğitim), HotpotQA (85.000), FEVER (109.810); Climate-FEVER sıfır atış. 37 specializer (= sorgu kategorisi sayısı). Batch 512, lr 1e-5, 60 epoch. Tabanlar: COCO-DR base, COCO-DRXL, Contriever. Taban çizgileri: Base, "Fine-tuned" (batch 32, lr 1e-6, 10 epoch), rastgele kapı, BM25.
- **Sonuçlar:** NQ nDCG@10 (taban→DESIRE-ME): COCO-DR 0,504→0,526; Contriever 0,498→0,559; COCO-DRXL 0,546→0,577; P@1 Contriever 0,311→0,379. HotpotQA: 0,604→0,614 / 0,638→0,648 / 0,633→0,646. FEVER: 0,715→0,749 / 0,758→0,772 / 0,749→0,792. Özet: nDCG@10'da en fazla %12, P@1'de %22 artış. Climate-FEVER (özet kaynaklı): 0,210→0,228; 0,237→0,268; 0,231→0,247.
- **Yazarların sınırlılıkları (Y, özet kaynaklı):** Ana sınırlılık sorgu alan bilgisi varsayımı; etiketleme süreci başka durumlara taşınamaz. Gelecek: LLM yumuşak etiketleri, alana özel sorgu genişletme.
- **Bizimle ilişki (B):** Kapı ağını eğiten bir yaklaşım; bizim yönlendiricimiz eğitimsiz (merkez benzerliği). Karşılaştırmada taban ve yöntem eğitim ayarları farklı (batch/lr/epoch), bu yüzden artışın ne kadarı MoE'den ne kadarı daha uzun/farklı eğitimden geliyor tam ayrılamaz; biz bunu `control` modeli ve aynı ayarla ayırmaya çalıştık.

### 2.3 SB-MoE (1) — "Investigating Mixture of Experts in Dense Retrieval" **[TAM]**
- **Künye:** Effrosyni Sokli, Pranav Kasela, Georgios Peikos, Gabriella Pasi. arXiv:2412.11864v1 (16 Aralık 2024). Kaynak: <https://arxiv.org/abs/2412.11864>. Kod bağlantısı anonim (4open.science); model yayını belirtilmemiş.
- **Ne yapıyor:** Son transformer katmanından sonra, sorgu ve belge gömmelerine uygulanan tek bir MoE bloğu (SB-MoE). Kapı, gürültülü Top-1, denetimsiz eğitilir. İki havuzlama: Top-1 ve ALL (softmax ağırlıklı toplam).
- **Kurulum:** TinyBERT, BERT, Contriever. NQ (132k eğitim), HotpotQA (85k), Multi-Domain Benchmark PS (160k) ve CS (550k). 6 uzman (RQ1), 3/6/9/12 (RQ2, yalnız TinyBERT). Batch 64, lr 1e-6 (geri getirici) ve 1e-4 (uzmanlar), TinyBERT 30 epoch, BERT/Contriever 20 (CS'te 10), tohum 42, sıcaklık 0,05.
- **Sonuçlar (nDCG@10, ince ayarlı / TOP-1 / ALL):** TinyBERT NQ .216/.219/.217; HotpotQA .158/.162/.171; PS .125/.130/.129; CS .150/.153/.153. BERT HotpotQA .372/.349/.362 (ikisi de düştü). Contriever NQ .426/.416/.416 (düştü).
- **Yazarlar (Y):** "Daha çok parametreli modellerde ek uzmanlar sınırlı değer sunuyor"; uzman sayısı bir hiperparametre.
- **Bizimle ilişki (B):** Küçük modellerde kazanç, büyük modellerde yok; bizim 150M model orta ölçekli. Gözlem: uzman/MoE artışının model büyüdükçe azalması, bizim "uzman ≈ genel" sonucuyla bir miktar örtüşüyor, ama yöntemler farklı (onlarda MoE bloğu, bizde ayrı modeller) ve bu bir doğrulama değil, yalnız bir örüntü benzerliği.

### 2.4 SB-MoE (2) — "Mixture of Experts Approaches in Dense Retrieval Tasks" **[TAM]**
- **Künye:** Sokli, Kasela, Peikos, Pasi. arXiv:2510.15683v1 (17 Ekim 2025). Kod: <https://github.com/FaySokli/SB-MoE>. Kaynak: <https://arxiv.org/abs/2510.15683>
- **Ne yapıyor:** Aynı SB-MoE; iki havuzlama (Top-1, ALL). Alan içi (her kümede ince ayarlı) ve MS MARCO ince ayarı sonrası sıfır atış (13 BEIR) değerlendirmesi.
- **Kurulum:** Contriever (110M), BERT-Base (110M), BERT-Small (29M), TinyBERT (14,5M). MSMARCO v1, TREC DL19/DL20, NQ, HotpotQA, PS, CS; 13 BEIR. 6 uzman (3–12 arası). Batch 64; lr 1e-6/1e-4; tohum 42.
- **Sonuçlar:** TinyBERT NQ .261/.263/.271; HotpotQA .243/.236/.252. BERT-Small NQ .215/.227/.218 (metne göre TOP-1, NQ'da ince ayarın %5,58 üstü). Contriever NQ .426/.416/.416 (altında). Metin: TinyBERT, ftMSMARCO'yu 13 BEIR'in 10'unda; BERT-Small 9; BERT-Base 6; Contriever 5 küme için eşit/daha iyi. En fazla %15,89 artış (Contriever, ArguAna).
- **Yazarlar (Y):** Kazanç "özellikle küçük parametreli modellerde avantajlı"; büyük modellerde "yedeklilik" olabileceği önerilir (hipotez); özet kaynaklı: büyük geri getiricilerde yalnız marjinal kazanç.
- **Bilinen tutarsızlık (B):** (1) ve (2) aynı kurulumda farklı sayılar veriyor (TinyBERT NQ ince ayarlı nDCG@10 .216 ve .261; HotpotQA .158 ve .243); makalelerde nedeni açıklanmıyor. İkisini aynı tabloda karıştırmayın.

### 2.5 EMAR **[TAM]**
- **Künye:** Pranav Kasela, Marco Braga, Ophir Frieder, Nazli Goharian, Gabriella Pasi, Raffaele Perego. "EMAR: Efficient Multi-domain Adaptive Retrieval". arXiv:2602.14960 (v3, 2 Kasım 2026). HTML başlığında GREEN-AI (8 Kasım 2026, Roma) gösteriliyor. Kod: <https://github.com/DetectiveMB/EMAR>. Kaynak: <https://arxiv.org/abs/2602.14960>
- **Ne yapıyor:** Donuk paylaşılan geri getirici + alan başına hafif adaptör (Houlsby veya LoRA); öğrenilmiş sınıflandırıcı yönlendirici (MiniLM) sorgu başına bir adaptör seçer. Adaptörler, alana özel öğretmenden distilasyon ve triplet-margin kaybıyla eğitilir.
- **Kurulum:** Academic Search (CS, Physics, Pol Sci, Psych; her biri ~5M belge) ve SE-PQA (Apple, English, Gaming, SciFi; alan başına 52k–100k eğitim sorgusu). Görülmemiş BEIR/cqadupstack setleri sıfır atış. MiniLM bi-encoder ve çapraz kodlayıcı; Academic Search'te DistilBERT. Toplam 17 alan. 40 epoch, batch 128, lr 2e-5 (adaptörler 5e-7).
- **Sonuçlar (MiniLM bi-encoder, nDCG@10, tek alan ince ayar / tüm veri ince ayar / EMAR-Houlsby):** CompSci .300/.292/.300; Physics .335/.330/.335; SciFi .677/.664/.680; Gaming .627/.615/.624. Metin: EMAR birleşik modellerden "en fazla %4,7 nDCG@10" daha iyi. Yönlendirme doğruluğu: Academic Search %89, SE-PQA %99, Siyaset Bilimi %63. Depolama (Tablo 7): DistilBERT topluluğu 264,0M parametre; EMAR-DistilBERT LoRA bellek 66,8M, fakat metin "toplam 132,7M parametre" diyor (kendi içinde tutarsız).
- **Yazarlar (Y):** "Diğer parametre-verimli yaklaşımlarla geniş karşılaştırma gelecek işe bırakıldı"; "alan dışı veri kümelerinde yönlendirme sınıflandırıcısının ayrıntılı analizi gelecek işe bırakıldı".
- **Bizimle ilişki (B):** En kritik benzerlik: tek alan modeli ile EMAR sistemi bu tabloda eşit (ör. CompSci .300 / .300), tüm veriyle eğitilen birleşik model ise biraz altında (.292). Bizim sonucumuz farklı bir yapıda: bizde genel model, uzmandan farksız (K1 +0,006, kanıtlanamadı). Yani onlarda "tüm veri" biraz geride, bizde eşit. Kaynak veri ve model farklı, bu yüzden ikisini doğrudan kıyaslamıyoruz. Yönlendirme zorluğu da paralel: Siyaset Bilimi'nde %63 doğruluk, benzer konulu alanlarda yönlendirmenin zor olduğunu gösteriyor; bizde de en zor konu beyin-sinir cerrahisi (%91,0), hatalar ruh sağlığına gidiyor.

### 2.6 GPL **[KISMİ]**
- **Künye:** Kexin Wang, Nandan Thakur, Nils Reimers, Iryna Gurevych. "GPL: Generative Pseudo Labeling for Unsupervised Domain Adaptation of Dense Retrieval". NAACL 2022; arXiv:2112.07577v3. Kod/model: <https://github.com/UKPLab/gpl>. Kaynak: <https://arxiv.org/abs/2112.07577>
- **Ne yapıyor:** Hedef alan pasajları için T5 ile sorgu üretir; mevcut geri getiriciyle zor negatif madenciliği yapar; çapraz kodlayıcı ile (sorgu, pasaj) çiftlerine yalancı etiket verir; yoğun geri getiriciyi MarginMSE ile eğitir. Altı ön eğitim yöntemini de dener; özete göre TSDAE en iyisi ve GPL ile birleştirilebilir.
- **Kurulum:** Kaynak MS MARCO (8,8M pasaj, 532,8K eğitim çifti). Hedefler: FiQA, SciFact, BioASQ (derlem 1M'a kırpıldı), TREC-COVID, CQADupStack, Robust04. DistilBERT, maks. uzunluk 350, ortalama havuzlama, nokta çarpımı. DocT5Query (sıcaklık 1,0, k=25, p=0,95). Zor negatif: msmarco-distilbert-base-v3 ve msmarco-MiniLM-L-6-v3, 50'şer. Yalancı etiket: ms-marco-MiniLM-L-6-v2. GPL 140k adım, batch 32.
- **Sonuçlar (nDCG@10, Tablo 1):** MS MARCO sıfır atış ort. 45,2 (FiQA 26,7; SciFact 57,1; BioASQ 52,9; TREC-COVID 66,1; CQADupStack 29,6; Robust04 39,0). GPL ort. 51,5 (32,8; 66,4; 61,0; 72,6; 34,5; 41,4). TSDAE+GPL ort. 52,9. QGen ort. 48,8; BM25 48,5. Özet: "en fazla 9,3 puan"; metin: GPL, QGen'i en fazla 4,5 puan (BioASQ), ortalama 2,7 geçiyor.
- **Yazarlar (Y):** "İstisna TREC-COVID, ama yalnız 50 test sorgusu olduğundan fark gürültü olabilir." Özet kaynaklı: kurulum görece karmaşık.
- **Bizimle ilişki (B):** Bizim zor negatif madenciliği GPL'den esinlenir (aynı fikir: baz geri getiriciyle negatif arama). Fark: GPL yalancı etiket ve soru üretimi ile **etiketsiz** alan uyarlar; biz **etiketli** soru-cevap çiftleri kullanıyoruz. GPL, bizim "zor negatif %81 yedek" zayıflığına karşı bir yol gösterebilir: yanlış negatifi çapraz kodlayıcıyla süzme (bkz. §4).

### 2.7 Multi-CPR **[KISMİ]**
- **Künye:** Dingkun Long ve ark. "Multi-CPR: A Multi Domain Chinese Dataset for Passage Retrieval". SIGIR 2022 (Resource Track); arXiv:2203.03367. Kaynak: <https://arxiv.org/abs/2203.03367>. Lisans (arXiv): CC BY-NC-SA 4.0.
- **Ne yapıyor:** E-ticaret, eğlence videosu ve tıp alanlarında insan etiketli sorgu-pasaj çiftleriyle Çince geçit geri getirme veri kümesi; BM25, Doc2Query, DPR ve BERT yeniden sıralama taban çizgileri.
- **Kurulum (Tablo 4):** E-ticaret 100.000 eğitim / 1.000 test / 1.002.822 pasaj; Video 100.000 / 1.000 / 1.000.000; Tıp 99.999 / 1.000 / 959.526; genel alan (DuReader) 245.897 eğitim. DPR: Çince BERT-base, batch-içi negatifler, lr 1e-5, batch 32, tek V100. DPR-1 alan içi etiketli veriyle; DPR-2 ek olarak alan içi ham metinle devam eden ön eğitilmiş BERT ile.
- **Sonuçlar (Tablo 5, MRR@10 / Recall@1000):** Genel alan DPR: 0,2106/0,7750 (e-ticaret), 0,1950/0,7710 (video), 0,2133/0,5220 (tıp). Alan içi DPR-1: 0,2704/0,9210; 0,2537/0,9340; 0,3270/0,7470. DPR-2: 0,2894/0,9260; 0,2627/0,9350; 0,3388/0,7690. BM25 0,2253; 0,2252; 0,1869. Metin: BM25 ort. 0,2124, DPR-1 0,2837 ("%33,57"). Özet: "genel alanda eğitilen modellerin başarımı özel alanda kaçınılmaz olarak düşer."
- **Yazarlar (Y):** Açık sınırlılık bölümü yok (okunan kısımda). Özet kaynaklı gelecek: çapraz alan geri getirme, sorgu yeniden yazma.
- **Not (B):** Ajanın kendi hesabı, Tablo 5'ten genel→DPR-1 MRR@10 artışını %28,4 / %30,1 / %53,3 buldu; özet kaynaklı "%38,49 ve %25,06" gibi sayılar tabloyla örtüşmedi, kullanılmadı.
- **Bizimle ilişki (B):** Bizim bulgumuzun zıddı gibi görünebilir: onlarda genel alan verisi özel alanda düşüyor, alan içi eğitim iyi. Ama onların "genel" verisi **başka bir alandan** (DuReader), bizim `general` modelimiz **aynı üç konunun birleşiminden** eğitiliyor; bu iki durum aynı soruyu cevaplamıyor. Bizim `general` zaten hedef konuları içeriyor.

### 2.8 Branch-Train-Merge ve c-BTM **[ÖZET]**
- **BTM:** Margaret Li, Suchin Gururangan, Tim Dettmers, Mike Lewis, Tim Althoff, Noah A. Smith, Luke Zettlemoyer. arXiv:2208.03306 (5 Ağustos 2022). Özet: Alan başına bağımsız uzman LM'leri paralel eğitir; GPT tarzı Transformer'lara göre alan içi ve alan dışı perpleksiteyi aynı eğitim maliyetinde iyileştirir. 64 alan (192B boşluk-ayraçlı token) ile 22,4B parametreli LM, 2,5 kat fazla hesapla eğitilen bir Transformer kadar iyi. Kaynak: <https://arxiv.org/abs/2208.03306>
- **c-BTM:** Suchin Gururangan ve ark. arXiv:2303.14177 (24 Mart 2023). Özet: Derlemi denetimsiz kümeler, küme başına bir uzman LM eğitir ve seyrek topluluk olarak birleştirir; yoğun tabanları geçer, kazanç uzman sayısı ve veriyle artar. PDF okunamadığından veri, sayı ve sınırlılıklar doğrulanamadı. Kaynak: <https://arxiv.org/abs/2303.14177>
- **Bizimle ilişki (B):** Uzmanları alt kümelerde bağımsız eğitip birleştirme fikri bizimkiyle felsefe olarak aynı, ama bu çalışmalar dil modelleme üzerine; sonuçlar geri getirme için geçerli sayılamaz.

### 2.9 Branch-Train-MiX **[KISMİ]**
- **Künye:** Sainbayar Sukhbaatar ve ark. (FAIR, Meta). arXiv:2403.07816 (12 Mart 2024). Kaynak: <https://arxiv.org/abs/2403.07816>
- **Ne yapıyor:** Tohum LLM'yi kopyalar, kopyaları alan alt kümelerinde asenkron eğitir, uzmanların ileri beslemeli katmanlarını MoE katmanlarında birleştirir (diğer parametreler ortalanır) ve MoE'yi ince ayar yapar. BTM'yi (yönlendirme ince ayarı yok) ve seyrek upcycling'i (asenkron uzman eğitimi yok) genelleştirdiğini söyler.
- **Kurulum:** Llama-2 7B tohum. Uzmanlar: Math (Llemma karışımı, 48k adım, 201B token), Code (CodeLlama karışımı, 50k adım, 210B token), Wikipedia (42B token) ve özgün Llama-2 7B "genel" uzman. Top-2 yönlendirme; AdamW, lr 1e-4, 4M token batch, 4096 uzunluk. MoE ince ayar "80B token" (düz metin; özet kaynaklı sürüm 10B diyor, doğrulanamadı).
- **Sonuçlar (Tablo 2, ortalama):** BTX Top-2 47,9; BTX Sample Top-1 47,3; seyrek upcycling (DM) 46,3; yoğun (DM) 44,5; BTM Top-2 43,4; Llama-2 13B 45,4; Llama-2 7B 40,7; CodeLlama 7B 37,9; Llemma 7B 32,1. Alan bazında BTX Top-2, Llama-2 7B'ye karşı: Math 27,4 vs 8,6; Code 34,0 vs 16,8; Knowledge 41,0 vs 37,4; Reasoning 63,5 vs 63,3; MMLU 52,5 vs 46,1.
- **Yazarlar (Y, özet kaynaklı):** "Hesaplama kısıtı nedeniyle yalnız üç alan ve dört uzman denendi." MoE uygulaması "basit", optimize edilmemiş.
- **Bizimle ilişki (B):** Önemli bir ders: orada "genel" uzman da (Llama-2 7B) karışıma dahil. Bizde `ensemble_mean` yalnız üç konu uzmanını birleştirdi; genel modeli karışıma katmadık ve birleştirme için yönlendirme ince ayarı yapmadık. Ayrıca model ağırlıklarını birleştirme (BTM/BTX'te ağırlık ortalaması) bizde denenmedi (bkz. §4 ve §5).

### 2.10 TurkEmbed4Retrieval **[TAM]**
- **Künye:** Özay Ezerceli (Newmind AI), Gizem Gümüşçekiçci, Tuğba Erkoç, Berke Özenç (Işık Üniversitesi). "TurkEmbed4Retrieval: Turkish Embedding Model for Retrieval Task". arXiv:2511.07595v1 (10 Kasım 2025); sayfa atfı: SIU 2025, DOI 10.1109/SIU66497.2025.11112338. Kaynak: <https://arxiv.org/abs/2511.07595>
- **Ne yapıyor:** NLI ve STS için kurulmuş TurkEmbed'in geri getirme için özelleşmiş sürümü; MS-MARCO-TR ile Matryoshka temsil öğrenimi ve çoklu negatif sıralama kaybıyla ince ayar.
- **Kurulum:** Taban GTE-multilingual-base (305M). Aşama 2: ALL-NLI-TR (482.091 örnek, MNRL) ve STSB-TR (5.749 örnek, CoSENT). Aşama 3: MS-Marco-TR (1M sorgu-pozitif-negatif üçlüsü), önbellekli MNRL, batch 1024'e kadar. Test: SciFact-TR (6.292 örnek). Tek NVIDIA A100 40GB. Epoch ve öğrenme hızı belirtilmemiş.
- **Sonuçlar (Tablo I, TurkEmbed4Retrieval vs Turkish-colBERT):** Recall@1 0,7116 vs 0,4838 (+%19,26); Recall@5 0,9003 vs 0,6785 (+%32,68); Recall@10 0,9417 vs 0,7552 (+%24,73); MRR@10 0,8221 vs 0,5688 (+%28,25); nDCG@10 0,8484 (tabloda taban değeri verilmemiş). Eğitim sonrası STS (Tablo III): Pearson 0,8455→0,7896; Spearman 0,8534→0,7773 (düşüş).
- **İnce ayarın etkisi (Tablo II, TurkEmbed → TurkEmbed4Retrieval):** nDCG@10 0,8169→0,8484; MRR@10 0,7957→0,8221; MAP@100 0,7937→0,8188; Sensitivity@10 0,8937→0,9417. Tablo II'nin kendisi veri kümesini adlandırmıyor; test kümesi olarak Bölüm IV-B SciFact-TR'yi veriyor. "Önce" modeli NLI/STS ile zaten eğitilmiş TurkEmbed'dir, hazır bir geri getirici değil.
- **Yazarlar (Y):** Gelecek: QA ve belge sıralama için uzmanlaşma, doğal+sentetik veri karışımı, alana özel sentetik veri.
- **Eksik/zayıf (B):** Özet "%19–26" diyor, tablodaki farklar %19,26–32,68 aralığında; eğitimsiz GTE tabanıyla doğrudan kıyas yok (Tablo II yalnız ikinci aşama sonrasını önce/sonra veriyor); test yalnız SciFact-TR. Kod/model yayını sayfada belirtilmemiş.
- **Bizimle ilişki (B):** En yakın Türkçe örnek ama farklı hedef (genel geri getirme, MS MARCO-TR). Dikkat: kendi modelimiz de msmarco-tr verisini eğitimde görmüştü (model kartı); Deney 1'de küçük kazanç bu nedenle şaşırtıcı değil (hipotez).

### 2.11 TR-MTEB **[ÖZET]**
- **Künye:** Mehmet Selman Baysan, Tunga Güngör. "TR-MTEB: A Comprehensive Benchmark and Embedding Model Suite for Turkish Sentence Representations". Findings of ACL: EMNLP 2025, s. 8867–8887, DOI 10.18653/v1/2025.findings-emnlp.471. Kaynak: <https://aclanthology.org/2025.findings-emnlp.471/>
- **Ne yapıyor (özet):** 6 görev ailesi (sınıflandırma, kümeleme, çift sınıflandırma, geri getirme, bitext madenciliği, STS), 26 veri kümesi (yerli ve çevrilmiş); 34,2M zayıf denetimli Türkçe cümle çifti ile iki Türkçe gömme modeli (kontrastif ön eğitim + denetimli ince ayar). Özet sayı vermiyor; "çoğu görevde rekabetçi", "tek dilli tabanlardan anlamlı iyi".
- **Doğrulanamayanlar:** Model adları/boyutları, tam sonuçlar, sınırlılıklar (tam metin PDF'i okunamadı). Sayfada `ytu-ce-cosmos/modernbert-tr-embed` veya YTÜ/Cosmos adı görülmedi; tam metinde yok olduğunu söyleyemem.
- **Bizimle ilişki (B):** Model kartındaki sızıntı kontrolü "MTEB(Turkish) test bölmelerine karşı"; TR-MTEB ile ilişkisi doğrulanmadı.

### 2.12 `ytu-ce-cosmos/modernbert-tr-embed` (bizim zorunlu modelimiz) **[KART]**
- **Kaynak:** <https://huggingface.co/ytu-ce-cosmos/modernbert-tr-embed>
- **Kartta yazanlar:** Sahibi "Yıldız Teknik Üniversitesi Bilgisayar Mühendisliği Bölümü Cosmos Araştırma Grubu". 150M parametre; taban `ytu-ce-cosmos/modernbert-tr-base`; öğretmen `Qwen/Qwen3-Embedding-8B`; lisans apache-2.0. Yöntem: ~7,9M Türkçe pasajı öğretmenle gömme; öğrencide projeksiyon (4096→768); Jasper/Stella tarifinden üç terimli kayıp; üç öğretmen denetimli ince ayar (geri getirme InfoNCE+KL, çok görevli NLI/STS/SupCon/tekrar, diller arası); son model, kontrol noktalarının ağırlık ortalaması.
- **Eğitim verisi:** msmarco-tr, Squad-TR train/dev, boun-tabi/nli_tr train, Türkçe STS-B train, Türkçe sınıflandırma alanı metinleri (ürün yorumu, haber, sosyal). MTEB(Turkish) test bölmelerine karşı metin-özet sızıntı kontrolü.
- **Sonuçlar (kart):** Retr 59,4; Classif 76,5; PairCls 69,2; Cluster 63,3; STS 77,6; Bitext 94,1; Ortalama 68,14. Karşılaştırma: `turkish-e5-large` (560M, 67,17), `multilingual-e5-large` (66,56), `Qwen3-Embedding-4B` (66,69), `harrier-oss-v1-0.6b` (65,57). Kart tablonun hangi kıyaslama olduğunu belirtmiyor. Kendi bildirdiği değerler: MSMarcoTRRetrieval nDCG@10 57,870; ArguAnaTR 50,010; MnliTr max_ap 65,920.
- **Eksik/zayıf (B):** Kartta sınırlılık bölümü yok. Kullanım örneğinde `sentence-transformers` kodu farklı bir depo adını (`mrbesher/modernbert-tr-embed`) yüklüyor; bizim kullandığımız revizyonu config'te sabitlemiştik (`855820e0…`), bu belirsizlik bizi etkilemiyor.
- **Bizimle ilişki (B):** Deney 1'deki yüksek baseline'ın (0,937) olası nedeni: eğitim verisinde msmarco-tr var. Deney 2 (doktorsitesi) kartta listelenen veriler arasında yok; bu, baseline'ın düşük (0,19–0,22) olmasıyla tutarlı ama **nedensellik kanıtlanmadı**.

### 2.13 Listwise distillation ile alan uyarlama **[KISMİ]**
- **Künye:** Tamber ve ark. "Teaching Dense Retrieval Models to Specialize with Listwise Distillation and LLM Data Augmentation". arXiv:2502.19712v1. Kaynak: <https://arxiv.org/abs/2502.19712>. Metnin yaklaşık üçte ikisi okundu (tablolar dahil).
- **Ne yapıyor:** Zaten güçlü olan yoğun geri getiricileri hedef derlemin pasajlarından üretilen sentetik sorgularla ince ayarlar; standart kontrastif kaybı, çapraz kodlayıcıdan listwise distilasyonla kıyaslar.
- **Kurulum:** BGE-base-en-v1.5, GTE-base-en-v1.5, snowflake-arctic-embed-m-v1.5, E5-unsupervised. Sorgular Llama-3.1 8B; DL19/DL20 ve BEIR kümeleri. BEIR'de eğitim derlemi değerlendirme derlemiyle aynı (test sorguları kullanılmadan).
- **Sonuçlar (nDCG@10, Tablo 2, hazır → birleşik kayıpla ince ayar, 12 veri kümesi):** BGE'de 8 kümede artış, 4 kümede düşüş (FEVER 0,863→0,800; Climate-FEVER 0,312→0,251; Touche 0,257→0,353). Ortalama fark BGE +0,010, GTE −0,001, Arctic +0,001 (ortalamalar tablodaki sayılardan bu projede hesaplandı).
- **Sonuçlar (Tablo 3, E5-unsupervised, hazır → ince ayar):** DL19 0,563→0,724; DL20 0,546→0,732; FiQA 0,401→0,454; SciFact 0,743→0,763.
- **Kayıp fonksiyonu (Tablo 3):** Standart kontrastif kayıp BGE, GTE ve Arctic'te gösterilen dört kümenin hepsinde hazır modelin altında kaldı.
- **Yorum (B):** İnce ayarın kazancı, hazır modelin o görevde ne kadar güçlü olduğuna ve kayıp fonksiyonuna bağlı görünüyor. Bu okunan tablolardan çıkan bir okumadır, genel bir kanıt değildir.

---

## 3. Doğrulanmamış adaylar (tabloya alınmadı)

Aşağıdakiler yalnız arama sonucu özetlerinde göründü; birincil kaynaktan okunmadı, bu yüzden bilgi vermiyoruz:
- Çankaya Üniversitesi kaydında anılan **Pubmed-RAG-TR / WikiRAG-TR** ile geri getirme bileşenlerinin ince ayarı.
- **TurkishMedLLM** (2026 ön baskı, BGE-M3 gömmeleri).
- **TurkMedNLI** (Türkçe tıbbi NLI veri kümesi; PeerJ CS) — geri getirme değil.
- **Bayram ve Diri**'nin Türkçe tıbbi LLM'i ve 167.732 hasta-doktor çifti; bizim `doktorsitesi` verisiyle ilişkisi doğrulanmadı.
- **TR-TEB** (LREC 2026) ve Türkçe'ye uyarlama üzerine 2605.29992 numaralı arXiv çalışması.
- **BEIR** (Thakur ve ark., NeurIPS 2021, arXiv 2104.08663): [ÖZET] düzeyinde okundu; 18 veri kümesi, 10 sistem; BM25'in güçlü bir taban olduğu, yoğun modellerin sıfır atış genellemesinde "geliştirilecek çok yer" olduğu söyleniyor. Yöntem karşılaştırması olmadığı için tabloya alınmadı; bağlam olarak GPL'in ve diğerlerinin neden alan uyarlamayı önemsediğini açıklar.
- **TSDAE** (Wang, Reimers, Gurevych; EMNLP Findings 2021; arXiv 2104.06979): [ÖZET] düzeyinde; özet "en fazla 6,4 puan", "alan içi denetimli yaklaşımın %93,1'ine kadar" diyor, ayrıntılar okunmadı.

---

## 4. Bizim sonuçlar: iyi yönler, geliştirilebilecek kısımlar ve çözüm önerileri

Kaynak: `RAPOR.md`, `results_d2/compare_test.json`, `compare_val.json`, `config.yaml`. Önerilerin hiçbiri **sonuçları değiştirmek için** değildir; yeni bir deneyde önceden kayıtla denenebilecek fikirlerdir ve hiçbirinin başarılı olacağı garanti edilemez.

### 4.1 İyi yönler

| # | İyi yön | Kanıt |
|---|---|---|
| 1 | **Testte açık eğitim kazancı.** Eğitilen her sistem baseline'ı geçti, üç konuda da; aralıklar 0'ın üstünde. | nDCG@10: baseline 0,190 → genel 0,300, kontrol 0,276, uzman (oracle) 0,306, yönlendirmeli ensemble 0,299; farklar +0,086…+0,116 (T2–T4, K5). |
| 2 | **Önceden kayıtlı, sızıntıya karşı disiplinli yöntem.** Kurallar sonuçtan önce `config.yaml`'a yazıldı; test tek seferde, kodla kilitli (`TEST_APPROVED`) ve kullanıcı onayıyla açıldı; çıktı dosyası varsa betik çalışmıyor. | `config.yaml` (`compare_d2`, `test_d2`), `evaluate.py`, `compare_test.py`. |
| 3 | **Sızıntı kontrolleri.** Sorgu, pozitif pasaj ve çeldirici çakışmaları 0; çeldirici dosyaları sha256 ile doğrulanıyor. | `selection_report_d2.json`. |
| 4 | **Veri miktarı karışıklığının ayrılması.** `control` modeli (2.000 karışık) uzman boyutunda; böylece "uzman" etkisi "daha çok veri" etkisinden ayrıştırılabiliyor. | K2 +0,030 (uzman−kontrol), K6 +0,024 (genel−kontrol). |
| 5 | **Eşli bootstrap ve aralıklar.** Yalnız nokta tahmini değil, %95 aralık; "fark kanıtlanamadı" ile "fark yok" ayrımı korundu. | `compare_test.json`, Şekil 2. |
| 6 | **Olumsuz ve nötr sonuçlar dürüstçe raporlanıyor** (Deney 1'de eşiğin geçilememesi, Deney 2'de uzman−genel farkının kanıtlanamaması, skor ortalamasının kötü çıkması). | `RAPOR.md` §3.3, §4.6. |
| 7 | **Val–test boşluğunun görünür kılınması.** Val'in iyimser olduğu Şekil 3 ile gösterildi. | Şekil 3. |
| 8 | **Tanı turu ve doğrulama.** Beş aday bir konuda denendi, kazanan ikinci konuda doğrulandı. | `diag_karar_d2.json`. |
| 9 | **Yeniden üretilebilirlik.** Model revizyonu, tohum, veri bölmeleri ve çeldirici hash'leri sabit; her aşamadan önce config yedeği. | `results/config_*_oncesi.yaml`. |
| 10 | **Modüler yapı.** Yeni deney `EXPERIMENT=<ad>` anahtarı, `make_figures.py` ve `compare_*.py` ile eklenebiliyor. | `RAPOR.md` §0. |

### 4.2 Geliştirilebilecek kısımlar ve çözüm önerileri

Maliyet tahminleri bu projedeki ölçülen süreleri (A100 üzerinde model başına yaklaşık 4–6 dakika; genel model ~6 dakika) esas alır ve tahmindir.

> **Deney 3'te ne adreslendi (18 Aralık, val aşaması):** #1 tek tohum → 3 tohum (42/43/44) uygulandı; #3 yedek zor negatif → kalibre madencilik penceresi, yedek (fallback) oranı %0; #4 birleştirme varyantları → 3A'da (eğitimsiz, val); #6 ve #7 → yeni 6 konu; #10 çoklu karşılaştırma → H1–H3 + Holm. **Adreslenmedi:** #2 epoch/lr ızgarası (D2 ayarı aynen kullanıldı), #5 eğitilmiş yönlendirici, #8 öğrenme eğrisi, #9 ağırlık birleştirme, #11 gecikme, #12 şablon ablasyonu, #13 Deney 1 testi, #14. Sonuçlar §6'da.

| # | Zayıf nokta / açık soru | Neden önemli | Çözüm önerisi | Tahmini maliyet | Risk / not |
|---|---|---|---|---|---|
| 1 | **Tek tohum.** Tüm modeller tohum 42. | Uzman−genel farkı (+0,006) tohum gürültüsü içinde olabilir; "eşit" mi, "tohuma bağlı" mı bilinmiyor. | Her sistem için 3 tohum; sorgu başına tohum ortalaması üzerinden eşli bootstrap + tohum bazında yayılım tablosu. | 3 × 5 model ≈ 1–1,5 saat A100 | Test seti yeniden açılmaz; **yeni test bölmesi gerekir** (§5). |
| 2 | **Genel modelin en iyi adımı son adım** (564/567). Epoch sayısı belki yetersiz. | `general` eksik eğitilmiş olabilir; bu uzman−genel kıyasını genel modelin aleyhine kaydırır. | Epoch ve öğrenme hızı ızgarasını **val üzerinde**, tüm sistemler için aynı kuralla genişlet (ör. 3, 5, 8 epoch; 2e-5 ve 5e-5). | 4–6 ek eğitim ≈ 1 saat | Kazanan lr 2e-5 denenen en yüksek değerdi: ızgara kenarında olabilir. Val'de ayar serbest, test yeniden açılmaz. |
| 3 | **Zor negatiflerin %81'i yedek** (başka konudan rastgele pasaj). | "Zor negatif" katkısı ölçülmüş sayılmaz; öğrenme çoğunlukla batch-içi negatiflerden gelmiş olabilir. | Madencilik derlemini genişlet (kullanılmayan, çeldiricilerle ve val/test ile ayrık temiz satırlar); çapraz kodlayıcı ile yanlış negatif süz (GPL'deki gibi); yedek oranını önceden hedefle (≤ %20) ve raporla. | Veri hazırlama + 1 tur eğitim | Derlemin test/val/çeldirici ile ayrık olduğu sızıntı kontrolüyle doğrulanmalı; çapraz kodlayıcı Türkçe için uygun mu bilinmiyor. |
| 4 | **Skor-ortalaması ensemble zayıf** (K3: −0,024). Uzman skorları kalibre değil. | Ensemble'ın kötü çıkması yöntemin değil, kalibrasyon eksikliğinin sonucu olabilir. | Eğitimsiz birleştirme varyantları: sorgu başına z-skor normalizasyonu, yönlendirici olasılıklarıyla ağırlıklı ortalama (yumuşak yönlendirme), top-2 yönlendirme, genel modeli karışıma katma (BTX'te "genel" uzman var). | Eğitim yok, ölçüm dakikalar | Çok varyant = çoklu karşılaştırma; birincil varyantı **val'de** önceden seç, test'te yalnız onu raporla. |
| 5 | **Yönlendirme küçük bir bedel ödetiyor** (K8 −0,007; beyin-sinir → ruh sağlığı hatası 36/500). | Konular yakın olduğunda hata artar (EMAR'da Siyaset Bilimi %63). | Daha iyi yönlendirici: eğitilmiş küçük sınıflandırıcı (yalnız train sorularıyla), yumuşak yönlendirme, güven eşiğiyle "genel modele düş". | Küçük | Eğitilmiş yönlendirici ek hiperparametre getirir. |
| 6 | **Tek kaynak, tek site, tek pozitif/soru, küçük havuz** (≈11,5 bin pasaj). | Başka sitelere genelleme ve gerçek arama ölçeği ölçülmedi. | Başka bir Türkçe sağlık soru-cevap kaynağı veya aynı veri kümesinin başka uzmanlıkları ile **yeni** test; çoklu pozitif/yanlış negatif denetimi; daha büyük çeldirici havuzu. | Veri araştırması + hazırlama | Başka kaynağın lisansı/gizliliği kontrol edilmeli. |
| 7 | **Konular birbirine yakın alanlar** (ruh sağlığı: psikiyatri+psikoloji karışık; kadın-doğum alt uzmanlıkları karışık). | "Uzmanlık" etkisi bu yüzden küçük olabilir; daha ayrık konularda farklı çıkabilir. | Daha ayrık (içerik olarak uzak) 6 konuyla replikasyon; konu seçimi sonuçlara bakmadan, ölçütle (temiz satır sayısı) yapılır. | Büyük (yeni deney) | Konu seçimi bir serbestlik derecesi, önceden kayıt gerekir. |
| 8 | **Genel model ve uzmanlar aynı toplam örnek sayısıyla kıyaslanmıyor** (uzman 2.000, genel 6.000). | Veri ölçeği ile uzmanlaşma etkileşebilir. | Öğrenme eğrisi: konu başına 500/1.000/2.000 örnekle uzman ve toplam eşit sayıda örnekli genel model. | 6–9 ek eğitim | Eğrinin uç noktaları gürültülü olabilir. |
| 9 | **Model ağırlığı birleştirme denenmedi** (BTM/BTX'teki gibi). Ensemble 3× çıkarım maliyeti getiriyor. | Birleştirilmiş tek model çıkarım maliyetini azaltabilir. | Üç uzmanın ağırlık ortalaması (aynı tabandan geldiği için uyumlu) ve genel modelle karşılaştırma. | Eğitim yok | Başarı garantisi yok; bunun bir hipotez olduğu açıkça yazılmalı. |
| 10 | **Çoklu karşılaştırma düzeltmesi yok** (11 karşılaştırma). | Bazı "fark var" sonuçları şans olabilir. | Birincil hipotez ailesini 2–3 ile sınırla ve Holm düzeltmesi uygula; kalanlar açıklayıcı. | Sıfır | Birincil hipotezler **önceden** yazılmalı. |
| 11 | **Hesaplama/gecikme analizi yok.** Ensemble 3× kodlama, yönlendirici ek ileri geçiş. | Pratik değer için maliyet bilgisi gerekli. | Sorgu başına gecikme ve bellek ölçümü (tek A100 üzerinde). | Küçük | Colab ölçümü gürültülü olabilir. |
| 12 | **Veri kalitesi.** `selection_report_d2.json` alanları: `cevap_merhaba_orani` 0,294 ve `isim_deseni_satir` (soruda 23, cevapta 891). Hangi alt kümeden hesaplandıkları raporda yazmıyor; seçilen satırlar olduğunu varsayıyorum (8.400 satırsa cevapta isim deseni ≈ %10,6), bu varsayım doğrulanmadı. | Şablon/imza örüntüsü gösterge olabilir; model bunları ezberleyip pozitifi bulmayı kolaylaştırıyor olabilir. | Şablon/imza temizliğini bir ablasyon olarak ekle (temizlenmiş veriyle aynı deney, val'de kıyas). | Orta | İçeriğe bakarak kural ayarlama riskine karşı kural önceden yazılmalı. |
| 13 | **Deney 1 testi açılmadı; Deney 1↔2 kıyası kontrolsüz.** | Karşılaştırma tanımlayıcı kalıyor. | Y1'i (Deney 1 testi) ayrı onayla aç; aynı sistem kümesi. | Orta | Açılmadan hiçbir sonuç yok. |
| 14 | **Baz modelin alanı görmüş olabileceği belirsizliği** (msmarco-tr eğitimde). | Deney 1'in neden işe yaramadığı hipotez düzeyinde. | Baz modeli kendi eğitim verisinden bağımsız ek bir alanla da ölçmek (örn. başka bir Türkçe alan) ve sonuçları aynı kayıt kurallarıyla raporlamak. | Orta | Nedensel iddia yapılamaz. |

---

## 5. Deney 3 yol haritası (öneri; onay bekliyor)

### 5.1 Neden bir üçüncü deney, ve neden bu tasarım
Deney 2 bir soruyu cevapladı (eğitim kazandırıyor) ve bir soruyu açık bıraktı (uzmanlar genelden iyi mi). Açık kalan soruyu bozan başlıca üç şey var: tek tohum, veri/eğitim miktarı karışıklığı ve zor negatif kalitesi. Üstelik **Deney 2 test seti bir kez açıldı**: aynı test üzerinde yeni ayar yapmak kuralları bozar. Bu yüzden Deney 3 **yeni bir test bölmesi** gerektirir.

Önerilen çerçeve: **"Deney 3 — Replikasyon ve sağlamlaştırma"**. İki parça, önce eğitimsiz olanlar:

- **3A (eğitimsiz, ucuz):** Mevcut beş modelle birleştirme varyantları (z-skor, yumuşak yönlendirme, top-2, genel model dahil) ve ağırlık birleştirme; **yalnız val'de** ve D2 testine dokunmadan. Amaç: "ensemble kötü çıktı" bulgusunun kalibrasyon sorunu olup olmadığını anlamak.
- **3B (eğitimli, esas deney):** Aynı yöntemi **yeni konularda** (öneri: 6 konu), **3 tohumla** ve **yeni test** ile tekrarlamak; zor negatif iyileştirmesiyle birlikte.

### 5.2 Temel tasarım seçimleri (önceden kayıt edilecek)
- **Model:** `ytu-ce-cosmos/modernbert-tr-embed` (revizyon sabit). Değişmez.
- **Veri kaynağı:** `doktorsitesi` içinden **farklı uzmanlıklar** (yeni test doğal olarak yeni sorulardan oluşur). Ham satır sayıları (aggregate): `uroloji` 11.620, `ortopedi-ve-travmatoloji` 7.900, `genel-cerrahi` 7.313, `dahiliye-ve-ic-hastaliklari-nefroloji` 7.100, `plastik-rekonstruktif-ve-estetik-cerrahi` 5.398, `kulak-burun-bogaz-hastaliklari` 5.270, `fiziksel-tip-ve-rehabilitasyon` 4.915, `dermatoloji` 3.698, `kardiyoloji` 2.637. **Temizlik sonrası kalan satır sayıları henüz bilinmiyor** (Deney 2'de temizlikten sonra kalan oran konuya göre değişti: beyin-sinir 13.912 ham → 5.208 temiz ≈ %37, ruh sağlığı ≈ 6.477 ham → 4.435 temiz ≈ %68; kadın-doğum alt uzmanlıkları dahil ≈ %54 veya altı), bu nedenle konu seçimi temizlik sayıları görüldükten sonra, **model skorları görülmeden** yapılacak.
- **Konu seçim ölçütü (öneri):** (i) temiz satır ≥ 3.500 (2.000 eğitim + 300 val + 500 test + payı), (ii) konular içerik olarak birbirinden mümkün olduğunca uzak, (iii) seçim sonuçlara bakmadan config'e yazılır. Hangi konuların birbirinden uzak olduğuna ben değil, bir ölçüt (ör. baz modelin konu merkezleri arası kosinüs uzaklığı, **yalnız train sorularıyla**) karar verir.
- **Bölme:** Deney 2 ile aynı mantık (grup bazlı, test → val → train; çeldirici 10.000/10.000 ayrık, sha256). Kotalar: konu başına 2.000 / 300 / 500.
- **Eğitim ayarı:** Başlangıç noktası Deney 2'nin kazananı (MNRL, lr 2e-5, 3 epoch, batch 32). Epoch/lr ızgarası genişletilecekse **yalnız val'de**, kuralı önceden yazılmış bir tanı turuyla (ör. 3/5 epoch × 2e-5/5e-5 aday).
- **Tohumlar:** 3 (örn. 42, 43, 44); sorgu başına tohum ortalaması.
- **Zor negatif:** Madencilik derlemini genişlet (ayrık, kullanılmayan temiz satırlar); yedek oranı hedefi ≤ %20; ulaşılamazsa sayı raporlanır ve gerekçe yazılır.
- **Sistemler:** Deney 2 ile aynı (baseline, general, control, 6 uzman, oracle, ensemble_mean, ensemble_routed) + 3A'dan val'de seçilen **tek** birincil birleştirme varyantı (önceden kural: val nDCG@10'u en yüksek olan).
- **İstatistik:** Birincil hipotez ailesi en çok 3 karşılaştırma (uzman−genel; yönlendirmeli ensemble−genel; birincil birleştirme−genel), **Holm düzeltmesi**; kalanlar açıklayıcı. Sorgu başına tohum ortalaması üzerinden eşli bootstrap (10.000, tohum 42) + tohum bazında yayılım tablosu.
- **Test:** Yeni bölme, tek sefer, kullanıcı onayıyla. D2 testi **hiçbir kararda kullanılmaz**.
- **Kabul/devam kuralı:** Deney 2'deki gibi baseline val nDCG@10 ≤ 0,85 (kazanç alanı) kontrolü; aksi halde durulur.

### 5.3 Güç analizi (tahmin, B)
Deney 2 testinde K1 aralığı [−0,003; +0,015] (n=1.500, yarı genişlik ≈ 0,009). Aynı varyans varsayımıyla n=3.000 (6 konu × 500) için yarı genişlik ≈ 0,009 × √(1500/3000) ≈ 0,0064 olur. Yani ancak yaklaşık ±0,007'den büyük bir uzman−genel farkı "kanıtlanabilir" olur; daha küçük farkı ayırt edemeyiz. Bu **bir tahmindir**: farklı konular farklı varyans verebilir ve tohum ortalaması varyansı düşürebilir.

### 5.4 Aşama tablosu

Durum işaretleri proje planıyla aynı: ✅ yapıldı · ⏳ sürüyor · ⬜ yapılacak · ⛔ koşula bağlı. **Not (18 Aralık):** Tablo 17 Aralık'ta yazılmış öneriydi; satırların güncel durumu aşağıda her satırın sonundaki "[18 Aralık]" notundadır. Ayrıntı ve tarihler `proje-plani-asamalari.md` Y8 satırında.

| # | Aşama | Durum | Çıktı / kapı |
|---|---|---|---|
| D3-0 | **Karar noktası:** kapsam (3A/3B), konu sayısı, tohum sayısı, öğrenme eğrisi dahil mi | ✅ [17–18 Aralık] kullanıcı önce 3A'yı, ardından 3B'yi başlattı; uygulanan kapsam 6 konu, 3 tohum | Kapsam `proje-plani-asamalari.md` Y8 ve `config.yaml → d3` içinde |
| D3-1 | Konu adayları için temizlik sayıları (aggregate, soru-cevap metni yok) | ✅ [18 Aralık] | Konu adayı tablosu |
| D3-2 | Konu seçim ölçütünü ve konu listesini `config.yaml`'a yaz (sonuç/skor görülmeden) | ✅ [18 Aralık] | `config.yaml → d3`; yedek `results/config_d3_oncesi.yaml` |
| D3-3 | Birincil hipotezleri, Holm düzeltmesini, birleştirme varyantlarını ve seçim kuralını config'e yaz | ✅ [18 Aralık] (test kapısı ön kaydı dahil) | `config.yaml → compare_d3`, `test_d3` |
| D3-4 | **3A (eğitimsiz):** mevcut D2 modelleriyle birleştirme varyantları, val'de | ✅ [17 Aralık] D2 modelleri ve D2 val üzerinde yapıldı (D3 verisi üzerinde değil); D2 testine dokunulmadı | `results_d3/fusion_val.json` |
| D3-5 | Veri hazırlama (`prepare_data_d3.py`, `EXPERIMENT=d3`), sızıntı kontrolleri | ✅ [18 Aralık] sızıntı 0 | `data/processed_d3/`, `selection_report_d3.json` |
| D3-6 | Baseline val ölçümü ve devam kararı (≤ 0,85) | ✅ [18 Aralık] baseline val nDCG@10 0,1759 → devam | `results_d3/baseline_val.json` |
| D3-7 | Zor negatif madenciliği (genişletilmiş derlem, yedek oranı raporu) | ✅ [18 Aralık] ilk denemede yedek %84,8 (hedef ≤ %20 karşılanmadı), pencere değişikliği ön kayıtla yapıldı; son durumda yedek %0 | `hardneg_train.parquet`, rapor |
| D3-8 | Tanı turu (val): epoch/lr adayları, kural önceden yazılmış | ⬜ **yapılmadı** (D2 ayarı lr 2e-5, 3 epoch, batch 32 aynen kullanıldı) | — |
| D3-9 | Eğitim: 3 tohum × (6 uzman + general + control) | ✅ [18 Aralık] 24/24 model, val sağlık kontrolü geçti. Tohum hatası bulunup düzeltildi (s43/s44 yeniden eğitildi) | `models_d3/<ad>_s<tohum>/best` (Drive) |
| D3-10 | Val karşılaştırması (`compare_d3.py`), val'de birincil birleştirme varyantı seçimi | ✅ [18 Aralık] H1/H2'de general üstün; H3 kanıtlanamadı (bkz. §6) | `results_d3/compare_val.json` |
| D3-11 | **Test (tek sefer):** kullanıcı onayıyla | ⛔ onay bekliyor [18 Aralık: açılmadı] | `compare_test.json` |
| D3-12 | Grafikler (`make_figures.py d3`), `RAPOR.md` §5 ve `benzer-calismalar.md` güncellemesi, D2 ile tanımlayıcı karşılaştırma | ⏳ [18 Aralık] val için grafikler ve RAPOR §5 ✅, bu belge ✅ (§6); test sonrası güncelleme bekliyor | Rapor |
| D3-13 | (İsteğe bağlı) öğrenme eğrisi: konu başına 500/1.000/2.000 | ⛔ yapılmadı | `results_d3/learning_curve.json` |
| D3-14 | (İsteğe bağlı) ağırlık ortalaması birleştirme (uzmanların ortalaması) | ⛔ yapılmadı | Eğitimsiz; val'de, sonra yeni testte |

### 5.5 Riskler ve karşı önlemler
- **Seçim serbestliği:** Konu seçimi, epoch/lr, birleştirme varyantı. Hepsi val ile ve önceden yazılmış kuralla; test yalnız bir kez.
- **Veri yetersizliği:** Temiz satırı yetmeyen konular elenir; kota düşürülmez.
- **Sonuçlar yine "fark kanıtlanamadı" çıkabilir.** Bu geçerli bir sonuçtur; rapora olduğu gibi yazılır ve tahmin edilen güç sınırı (§5.3) belirtilir.
- **Süre:** Colab oturum kopmaları (D2'de görüldü); her eğitim Drive'a yazıp kaldığı yerden devam ediyor.
- **Gizlilik:** Sağlık verisi; rapora ve günlüğe yalnız toplu sayılar.
- **Deney 1 testi** (Y1) bu planla birbirine bağlı değil; ayrı onayla ve ayrı zamanda yapılabilir.

### 5.6 Kullanıcıdan beklenen kararlar
1. Kapsam: yalnız 3A mı (eğitimsiz, hızlı), yoksa 3A + 3B mi?
2. Konu sayısı (6 öneri) ve konu adaylarının temizlik sayılarına bakmaya onay.
3. Tohum sayısı (3 öneri).
4. Öğrenme eğrisi (D3-13) ve ağırlık birleştirme (D3-14) dahil mi?
5. Deney 1 test aşaması (Y1) Deney 3'ten önce mi, sonra mı?

---

## 6. Deney 3 val sonuçları ve literatürle ilişkisi (18 Aralık 2026)

> **Kapsam uyarısı.** Bu bölüm yalnız **val** sonuçlarını içerir. **D3 testi açılmadı**; aşağıdaki hiçbir sayı test sonucu değildir. Sayılar `RAPOR.md` §5 ve `results_d3/compare_val.json` ile aynıdır. Soru/cevap metni yoktur.

### 6.1 Ne yapıldı
Altı konu (çocuk sağlığı, dahiliye, fiziksel tıp, genel cerrahi, ortopedi, üroloji), 3 tohum (42/43/44), 24 model (6 uzman + general + control, her biri 3 tohum). Eğitim ayarı D2'nin kazananı: MNRL, lr 2e-5, 3 epoch, batch 32, zor negatifli üçlüler. Val havuzu 11.784 pasaj, 1.800 sorgu. Sorgu başına tohum ortalaması üzerinden eşli bootstrap (10.000, tohum 42), birincil hipotez ailesi 3 karşılaştırma, Holm düzeltmesi (`config.yaml → compare_d3`, sonuçtan önce yazıldı).

### 6.2 Sonuçlar (val, nDCG@10, 3 tohum ortalaması)

| Sistem | nDCG@10 |
|---|---|
| baseline (eğitimsiz) | 0,1759 |
| control (karışık, uzman boyutunda) | 0,2636 |
| ensemble_mean | 0,2761 |
| ensemble_routed | 0,2780 |
| oracle (doğru uzmana yönlendirme) | 0,2843 |
| general (tüm veri) | 0,3065 |
| routed_plus_general (0,5·routed + 0,5·general) | 0,3099 |

| Birincil hipotez | Fark | %95 aralık | p (Holm) | Yorum |
|---|---|---|---|---|
| H1 oracle − general | −0,0221 | [−0,0317; −0,0127] | .0003 | general anlamlı olarak daha iyi; 3/3 tohumda aynı yön |
| H2 routed − general | −0,0285 | [−0,0378; −0,0194] | .0003 | general anlamlı olarak daha iyi |
| H3 routed_plus_general − general | +0,0035 | [−0,0021; +0,0089] | .224 | kanıtlanamadı; 3A'daki +0,0105 tekrarlanmadı |

Betimsel (düzeltme dışı) farklar: oracle − control +0,0207 [+0,0131; +0,0285]; general − control +0,0429; general − baseline +0,1305. Yönlendirici doğruluğu .756 (konu bazında .647 dahiliye … .883 çocuk sağlığı). Tohum varyansı bootstrap aralığına girmiyor; tohum bazında tablo ayrıca `RAPOR.md` §5'te.

### 6.3 Literatürle ilişki (değerlendirme (B); doğrulama değil)

Kaynakların sayıları kendi kurulumlarında geçerlidir ve bizimkilerle **doğrudan kıyaslanamaz** (§0). Aşağıdakiler yalnız örüntü benzerliği/farklılığı gözlemidir; hiçbiri bir açıklama kanıtı değildir.

| Çalışma | Onların bulgusu | Bizim D3 val bulgumuz | Karşılaştırma notu (B) |
|---|---|---|---|
| RouterRetriever [TAM] | Alan başına LoRA uzman; DatasetOracle (50,9) tek MS MARCO modelinden (47,5) iyi. | Oracle (0,284), general'den (0,307) kötü. | **Zıt yön.** Ama onlarda uzmanlar küçük LoRA modülleri ve "alanlar" ayrı veri kümeleri, genel model ise başka bir veriyle eğitilmiş; bizde konular aynı veri kümesinin dilimleri ve general konuların birleşimiyle eğitildi. Aynı soruyu cevaplamıyorlar. |
| EMAR [TAM] | Tek alan modeli ≈ EMAR ≥ tüm veriyle eğitilen model (ör. CompSci .300/.300/.292). | Tüm veri (general) > uzman (oracle) > control. | **Zıt yön** (onlarda tüm veri biraz geride, bizde belirgin önde). Kurulum farkları büyük (donuk taban + adaptör, MiniLM). Nedeni bu deneyle ayrılamıyor. |
| DESIRE-ME [KISMİ] | Yönlendirilmiş MoE, ince ayarlı tabana göre NQ'da artış. | Yönlendirmeli ensemble general'in altında. | Onların "taban"ı bizim general ile aynı şey değil (ince ayar ayarları farklı). Karşılaştırma yapılamaz. |
| SB-MoE (1), (2) [TAM] | Küçük modellerde kazanç, büyük modellerde azalma/yok, "yedeklilik" hipotezi. | 150M modelde uzman/ensemble kazancı yok. | Örüntü benzerliği olabilir, ama onlarda MoE bloğu var, bizde ayrı modeller. Doğrulama sayılmaz. |
| Branch-Train-MiX [KISMİ] | "Genel" uzman karışımda yer alıyor; BTX BTM'den iyi. | `routed_plus_general` yalnız +0,0035 ve kanıtlanamadı. | Karışıma general'i katmak (BTX'teki gibi) bizde istatistiksel olarak kanıtlanabilir kazanç getirmedi. Onlar dil modelleme, biz geri getirme. |
| Multi-CPR [KISMİ] | Genel veriyle eğitim özel alanda düşük; alan içi veri daha iyi. | general (konuların birleşimi) en iyi. | Onların "genel" verisi başka alandan; bizim general hedef konuları zaten içeriyor. Çelişki değil, farklı soru. |

**Dürüst özet.** Uzman/yönlendirme yaklaşımının kazandığını gösteren çalışmalar (RouterRetriever, DESIRE-ME) ile tek-alan ve tüm-veri modelinin birbirine yakın çıktığı çalışmalar (EMAR, SB-MoE'nin büyük modellerdeki sonuçları) var. Bizim D3 val sonucunda tüm veriyle eğitilen model uzmanları belirgin geçti. RouterRetriever ve EMAR'ın bulgularına göre bu zıt yöndedir (onlarda uzman/alan modeli genel modelin geride ya da eşit); SB-MoE'nin "büyük modelde kazanç yok" bulgusuyla ise yalnız gevşek bir örüntü benzerliği var. Kurulumlar çok farklı olduğundan bunlardan genel bir sonuç çıkarılamaz. Bu ifade okuduğumuz kaynaklarla sınırlıdır; taramamız sistematik değil (§0).

### 6.4 Olası nedenler (hipotez; D3'te test edilmedi)
1. **Veri miktarı karışıklığı.** General her uzmanın 6 katı veriyle eğitildi. Control uzman boyutunda olduğu için bunu kısmen ayırıyor (oracle − control +0,021; general − control +0,043). Yani veri miktarı etkisi uzmanlık etkisinden büyük görünüyor; bu betimsel bir okumadır.
2. **Konu heterojenliği.** Seçilen verilerde dahiliyede 8, çocuk sağlığında 12 alt uzmanlık var (temizlik sonrası tüm havuzda çocuk sağlığı 13 alt uzmanlık; fark seçim örnekleminden); "konu" sınırı temiz değil.
3. **Yönlendirme hatası.** Doğruluk .756; oracle ile routed arasındaki fark (0,0063) bunun üst sınırını gösteriyor. Asıl fark (general ile oracle arasında 0,0221) yönlendirmeyle açıklanamaz.
4. **Dağılım kayması.** Uzmanlar yalnız kendi konularının pasajlarını görüyor, değerlendirme havuzu karışık.
5. **Zor negatif ve havuz farkı.** D3'te zor negatifler kalibre edildi (medyan sıra 2.151) ve havuz D2'den farklı. D2 ile D3 aynı kontrol altında kıyaslanmadı.

Bu beşi ayırmak için ayrı, önceden kayıtlı deneyler gerekir (ör. §4.2 #8 öğrenme eğrisi, #2 ızgara). **D3 val üzerinde yeni ayar yapılmaz**; ayar gerekirse yeni bölme şarttır.

### 6.5 D2 ile tanımlayıcı karşılaştırma (kontrollü değil)
D2 val: oracle − general +0,0015, routed − general +0,0006 (fark neredeyse sıfır). D3 val: −0,0221 ve −0,0285. Yön ve büyüklük değişti; konular, veri, zor negatif ve havuz da değiştiği için bu farkın nedeni belirlenemez. D2 testinde (harcandı, karar için kullanılmaz) oracle .306, general .300, routed .299 idi.

### 6.6 Bu sonucun §4.2 önerilerine etkisi
- Önerilerin hiçbiri bu val sonucunun ardından otomatik olarak seçilmedi; yeni ayar için yeni bölme gerekir.
- #2 (epoch/lr ızgarası) ve #8 (öğrenme eğrisi) **hâlâ en bilgilendirici** açık sorular: general'in lehine görünen farkın kısmen eğitim süresi/veri miktarı kaynaklı olup olmadığını ayırabilirler.
- Test açılırsa sonuç tek sefer raporlanır ve bu belgeye ayrıca işlenir.

---

## Kaynaklar (birincil sayfalar)

- RouterRetriever: <https://arxiv.org/abs/2409.02685> · tam metin <https://arxiv.org/html/2409.02685v2>
- DESIRE-ME: <https://arxiv.org/abs/2403.13468> · <https://arxiv.org/html/2403.13468v1>
- SB-MoE (1): <https://arxiv.org/abs/2412.11864> · <https://arxiv.org/html/2412.11864v1>
- SB-MoE (2): <https://arxiv.org/abs/2510.15683> · <https://arxiv.org/html/2510.15683v1>
- EMAR: <https://arxiv.org/abs/2602.14960> · <https://arxiv.org/html/2602.14960>
- GPL: <https://arxiv.org/abs/2112.07577> · <https://arxiv.org/html/2112.07577v3>
- Multi-CPR: <https://arxiv.org/abs/2203.03367> · <https://arxiv.org/html/2203.03367v2>
- Branch-Train-Merge: <https://arxiv.org/abs/2208.03306> · c-BTM: <https://arxiv.org/abs/2303.14177>
- Branch-Train-MiX: <https://arxiv.org/abs/2403.07816> · <https://arxiv.org/html/2403.07816v1>
- TurkEmbed4Retrieval: <https://arxiv.org/abs/2511.07595> · <https://arxiv.org/html/2511.07595v1>
- TR-MTEB: <https://aclanthology.org/2025.findings-emnlp.471/>
- Listwise distillation (Tamber ve ark.): <https://arxiv.org/abs/2502.19712> · <https://arxiv.org/html/2502.19712v1>
- Model kartı: <https://huggingface.co/ytu-ce-cosmos/modernbert-tr-embed>
- BEIR: <https://arxiv.org/abs/2104.08663> · TSDAE: <https://arxiv.org/abs/2104.06979>

## Sürüm geçmişi

| Tarih | Değişiklik |
|---|---|
| 2026-12-17 | İlk sürüm: özet tablolar, ayrıntılı kartlar, doğrulanmamış adaylar, bizim sonuçların değerlendirmesi, Deney 3 yol haritası taslağı |
| 2026-12-18 | Deney 3 val sonuçları eklendi (yeni §6); §5.4 durum sütunu güncellendi; §4.2'ye durum notu; üst bilgiye durum notu. Yeni kaynak okunmadı, §1–§3 değişmedi. D3 testi açılmadı. Yedek: `results/benzer-calismalar_d3val_oncesi.md` |
| 2026-12-19 | Hazır model / ince ayarlı model taraması: yeni §2.13 (Tamber ve ark.) ve §1.2 satırı; TurkEmbed4Retrieval için Tablo II önce/sonra sayıları eklendi ve "kıyas yok" notu düzeltildi. Kısa bir web araması; sistematik değil, Google Scholar'ın kendisi taranmadı |
