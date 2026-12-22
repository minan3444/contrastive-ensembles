"""Konu anahtar kelimeleri. Liste YALNIZCA train havuzuna bakarak oluşturuldu/ayarlandı.
Val ve test havuzlarındaki soruların içeriğine bakılmadı.

Eşleşme normalize edilmiş soru üzerinde yapılır (Türkçe küçük harf, noktalama yok).
  prefix : kelime başı eşleşmesi   (ör. "pişir" -> pişirmek, pişirilir)
  exact  : tam kelime eşleşmesi    (kısa/çakışan kelimeler için)
"""
import re

from prepare_data import normalize

TOPIC_KEYWORDS = {
    "teknoloji": {
        "prefix": [
            "bilgisayar", "yazılım", "internet", "windows", "excel", "wifi", "wi fi", "ekran kartı",
            "işlemci", "e posta", "android", "iphone", "ipad", "macbook", "samsung", "microsoft",
            "google", "xbox", "playstation", "nintendo", "facebook", "youtube", "instagram", "twitter",
            "whatsapp", "bios", "bluetooth", "usb", "yazıcı", "laptop", "dizüstü", "sunucu",
            "veri tabanı", "veritabanı", "javascript", "python", "linux", "teknoloji", "yapay zeka",
            "yapay zekâ", "siber", "kablosuz", "modem", "tarayıcı", "donanım", "programlama",
            "telefon", "akıllı telefon", "cep telefonu", "mobil uygulama", "uygulama mağaza", "html", "web sitesi",
        ],
        "exact": [
            "java", "pc", "ram", "ssd",
            "gpu", "cpu", "ios", "apple", "robot", "robotlar", "çip",
        ],
    },
    "yemek_beslenme": {
        "prefix": [
            "kalori", "pişir", "pişmiş", "yemek", "yiyecek", "yiyebil", "gıda", "beslenme",
            "diyet", "vitamin", "tarif", "kahvaltı", "tatlı", "sebze",
            "meyve", "dondurma", "ekmek", "makarna", "pirinç", "baharat", "çorba", "salata", "peynir",
            "yumurta", "tavuk", "biftek", "domuz eti", "sığır eti", "kuzu eti", "şarap", "kahve",
            "patates", "tereyağı", "zeytinyağı", "fırında", "ızgara", "kızart", "haşla",
        ],
        "exact": ["hindi", "hindiyi", "hindinin", "çay", "çayı", "çaylar", "sirke", "sirkesi"],
    },
    "cografya_seyahat": {
        "prefix": [
            "nüfus", "şehir", "ülke", "başkent", "otel", "tatil", "hava durumu", "harita", "nehir",
            "plaj", "vize", "havaalanı", "havayol", "seyahat", "turist", "turizm", "coğrafya", "iklim",
            "kıta", "okyanus", "yarımada", "körfez", "kanyon", "şelale", "volkan", "kasaba",
            "konaklama", "ilçe", "mesafe", "uzaklık", "kilometre", "enlem", "boylam", "saat dilimi",
            "posta kodu", "sahil", "kıyı", "uçak bileti",
        ],
        "exact": [
            "ada", "adası", "adaları", "adalar", "adanın", "dağ", "dağı", "dağlar", "dağları",
            "dağın", "göl", "gölü", "gölün", "göller", "çöl", "çölü", "çöller", "denizi", "denizin",
            "denizde", "denizler",
        ],
    },
}

# Hiçbir konuya atanmaz (ne tekli ne çoklu sayılır): telefon/iletişim numarası arama sorguları
EXCLUDE_ALL = [
    (r"(?<!\w)numara", r"(?<!\w)(telefon|iletişim|müşteri|yardım hattı|hizmetleri|destek|arama)"),
    (r"(?<!\w)müşteri hizmet", r""),  # müşteri hizmetleri sorguları
]


def _compile(spec):
    pats = []
    for kw in spec.get("prefix", []):
        pats.append(re.compile(r"(?<!\w)" + re.escape(normalize(kw))))
    for kw in spec.get("exact", []):
        pats.append(re.compile(r"(?<!\w)" + re.escape(normalize(kw)) + r"(?!\w)"))
    return pats


_COMPILED = {t: _compile(s) for t, s in TOPIC_KEYWORDS.items()}
_EXCL = [(re.compile(a), re.compile(b)) for a, b in EXCLUDE_ALL]


def label_query(qnorm: str):
    """(durum, konu, eşleşen_konular). durum: single | multi | none | excluded"""
    for a, b in _EXCL:
        if a.search(qnorm) and b.search(qnorm):
            return "excluded", None, []
    hit = [t for t, pats in _COMPILED.items() if any(p.search(qnorm) for p in pats)]
    if not hit:
        return "none", None, []
    if len(hit) > 1:
        return "multi", None, hit
    return "single", hit[0], hit


def matching_keywords(qnorm: str, topic: str):
    """Sorguyu o konuda eşleştiren kalıpların listesi (rapor/tanı için)."""
    return [p.pattern for p in _COMPILED[topic] if p.search(qnorm)]
