"""Facebook yorum süzgeci: bir yorumun fotoğrafa bilgi katıp katmadığına karar verir.

4 Aralık 2026'da bütün sayfa yorumları elden geçirilirken kurulan kurallar (bkz. YAPILACAKLAR.md, "Facebook yorumları").
Kullanım: from fb_suzgec import neden; neden(metin) → None ise uygun, değilse elenme nedeni.
Elle bakışta ayrıca elenenler: sitemle biten, iddia içeren, yorum yapan kişinin özel hayatına dair notlar.
"""
import re
from pathlib import Path

ADLAR = Path(__file__).resolve().parent.parent / "data" / "adlar.txt"
AD = set(w for l in ADLAR.read_text(encoding="utf-8").splitlines() if not l.startswith("#") for w in l.split()) if ADLAR.exists() else set()

# 1. aşama: bilgi puanı (yer, yapı, kişi, yıl ipuçları)
TAZIYE = re.compile(r"rahmet|mekan[ıi] cennet|nur i[çc]inde|ruhu ?(?:na)? ?[şs]ad|ba[şs]ın[ıi]z sa[ğg]|allah r", re.I)
ANAH = re.compile(r"\b(cadde|cad\.|sokak|sok\.|mahalle|cami|camii|okul|lise|ilkokul|ortaokul|han[ıi]?|otel|bina|binas[ıi]|ev(?:i|imiz|leri)?|çarş[ıi]|bakkal|dükkan|dükkân|sinema|hamam|istasyon|meydan|kavşak|köprü|park|fabrika|belediye|hükümet|konak|çeşme|ağaç|dağ[ıi]?|yerinde|yeri|şimdi|şimdiki|karş[ıi]s[ıi]|köşe|sa[ğg]daki|soldaki|ortadaki|arkadaki|öndeki|soldan|sağdan|babam|dedem|annem|amcam|day[ıi]m|teyzem|rahmetli|çekilmiş|fotoğraf|y[ıi]l[ıi]|y[ıi]llar[ıi]|muhtar|öğretmen|müdür|bayramyeri|delikliçınar|kaleiçi|saraylar|çınar|sırakapı|gazi|ulu|pamukkale|karc[ıi])\b", re.I)
YIL = re.compile(r"\b(18[5-9]\d|19\d\d|200\d)\b|\b[1-9]0['’]?l[ıiu]\b|\b[1-9]0 ?l[ıi] y[ıi]l", re.I)


def puan(m):
    m = m.strip()
    if len(m) < 35:
        return 0
    if TAZIYE.search(m) and len(m) < 120:
        return 0
    harf = sum(c.isalpha() for c in m)
    if harf < 25:
        return 0
    a = len(set(x.lower() for x in ANAH.findall(m)))
    y = 1 if YIL.search(m) else 0
    p = a + 2 * y + min(len(m), 400) / 120
    return p if (a + y) >= 2 or (a >= 1 and len(m) >= 90) else 0



# 2. aşama: sıkı eleme
KURAL = {
    "telefon": re.compile(r"(?:\+?90[\s.-]?)?\(?0?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{2}[\s.-]?\d{2}|\b\d{7,}\b"),
    "adres": re.compile(r"\b(?:no|numara)\s*[:.]?\s*\d+\s*/|\bno\s*:\s*\d|\bkat\s*:?\s*\d|\bdaire\s*:?\s*\d|\bposta kodu|\bd:\s*\d", re.I),
    "link": re.compile(r"https?://|www\.|\.com\b|\.net\b|\.org\b|\.tr\b|@\w|\bbit\.ly", re.I),
    "küfür/hakaret": re.compile(r"\b(?:amk|aq|mk|oç|orospu|piç|pic|siktir|sik[ıi]|yarrak|göt|got|ibne|puşt|pezevenk|kahpe|şerefsiz|serefsiz|haysiyetsiz|namussuz|aşağılık|asagilik|alçak|alcak|hain|it oğlu|eşek|esek|dangalak|gerizekal[ıi]|salak|aptal|ahmak|mal\b|hırsız|hirsiz|paragöz|paragoz|soysuz|rezil|yobaz|kafir|gavur|pislik|lan\b|ulan\b)", re.I),
    "siyaset": re.compile(r"\b(?:akp|ak parti|chp|mhp|hdp|dem parti|iyi parti|saadet|refah|anap|dyp|dsp|erdoğan|erdogan|tayyip|kılıçdaroğlu|kilicdaroglu|bahçeli|bahceli|imamoğlu|imamoglu|özel|ecevit|demirel|menderes|özal|ozal|erbakan|türkeş|seçim|secim|oy ver|iktidar|muhalefet|hükümet istifa|fetö|feto|pkk|darbe|cumhurbaşkanı|cumhurbaskani|başbakan|milletvekili|vekil|belediye başkanı|parti|siyaset|siyasi|rant|rantç|talan|yağma|yagma|zamanında kapatmak)", re.I),
    "reklam": re.compile(r"\b(?:satılık|satilik|kiralık|kiralik|fiyat|indirim|kampanya|sipariş|siparis|iletişim|iletisim|whatsapp|dm\b|mesaj at|takip edin|takipçi|abone ol|kanal[ıi]m|sayfam[ıi]z[ıa]|ürün|urun|tl\b|₺|kargo)", re.I),
}
UNVAN = {"Hacı", "Doktor", "Dr", "Hoca", "Rahmetli", "Merhum"}


def etiket(m):
    w = re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşüÂâÎîÛû']+", m)[:4]
    if len(w) >= 2 and w[0] in AD and w[1][:1].isupper() and w[0] not in UNVAN:
        return True  # "Ayşe Yılmaz bak..." gibi başta ad soyad: etiket
    return bool(re.search(r"(?:^|[\s,])(?:[A-ZÇĞİÖŞÜ][a-zçğıöşü]+ ){1,2}[A-ZÇĞİÖŞÜ][a-zçğıöşü]+\s+(?:bak|gör|bu sen|senin|sizin|bunu|hatırl|hatirl|tanıd|tanid)", m))


def anlamsiz(m):
    harf = sum(c.isalpha() for c in m)
    kelime = len(re.findall(r"\w{2,}", m))
    if len(m) < 60 or kelime < 10 or harf / max(1, len(m)) < 0.6:
        return True
    if re.search(r"(.)\1{4,}", m):  # "çoooook", ",,,,,,"
        return True
    buyuk = sum(c.isupper() for c in m)
    return buyuk / max(1, harf) > 0.6  # büyük harfle bağırma


DUA = re.compile(r"cennet|mekan[ıi]n? |mekân|rahmet eyle|nur i[çc]inde|ruhu ?(?:na)? ?[şs]ad|ba[şs]ın[ıi]z sa[ğg]|yeri dolmu|allah(?:'?[ıi]n)? (?:rahmet|taksirat|affet|korusun|razı)|inşallah|insallah|amin\b|dua", re.I)
SITEM = re.compile(r"yaz[ıi]klar olsun|hakk[ıi]m[ıi] helal etm|içine tükür|icine tukur|yaz[ıi]k ettiler|yaz[ıi]k oldu|kahrol|utan[çc]|vicdans[ıi]z|cahil|sahip ç[ıi]kamad|sahip c[ıi]kamad|değerine sahip|y[ıi]kt[ıi]lar|y[ıi]kt[ıi]n[ıi]z|beton y[ıi][ğg][ıi]n|mahvett|berbat|eski tad[ıi]|tad[ıi] tuzu|nerede o günler|nerde o günler|hey gidi|o günler", re.I)
SOMUT = re.compile(r"\b(cadde\w*|cad\.|sokak\w*|sok\.|mahalle\w*|camii?\w*|okul\w*|lise\w*|ilkokul\w*|ortaokul\w*|enstitü\w*|han[ıi]|işhan\w*|otel\w*|bina\w*|apartman\w*|çarş[ıi]\w*|bakkal\w*|dükkan\w*|dükkân\w*|pastane\w*|kahve\w*|f[ıi]r[ıi]n\w*|berber\w*|eczane\w*|sinema\w*|tiyatro\w*|hamam\w*|istasyon\w*|gar\w*|meydan\w*|kavşa\w*|köprü\w*|park\w*|fabrika\w*|belediye\w*|valilik\w*|hükümet konağ\w*|konak\w*|çeşme\w*|hastane\w*|banka\w*|muhtar\w*|öğretmen\w*|müdür\w*|sağdaki|soldaki|ortadaki|arkadaki|öndeki|sağdan|soldan|ileride|karş[ıi]s[ıi]\w*|köşe\w*|yerinde|bayramyeri|delikliçınar|çınar\w*|kaleiçi|saraylar|sırakapı|çatalçeşme|saltak|karşıyaka|gazi|ulu|pamukkale|karc[ıi]|honaz|merkezefendi|kayalık|bahçelievler|istasyon|enverpaşa|mithatpaşa|lise caddesi|ordu caddesi|izmir|acıpayam|tavas|çivril|sarayköy|buldan)\b", re.I)
YIL2 = re.compile(r"\b(18[5-9]\d|19\d\d|200\d)\b|\b[1-9]0['’]? ?l[ıiu]\b", re.I)

def somut(m):
    return len(set(x.lower() for x in SOMUT.findall(m))) + (2 if YIL2.search(m) else 0)


SORU = re.compile(r"\?|\b(m[ıiuü]|m[ıiuü]s[ıi]n[ıi]z|m[ıiuü]y[ıd]?[ıi])\b\s*$", re.I)
GORUS = re.compile(r"\b\w+(?:mal[ıi]|meli)(?:d[ıi]r|yiz|y[ıi]z)?\b|\bbence\b|\bgerek(?:ir|iyor)\b|beton apartman|ingiltere|unesco", re.I)


def neden(metin):
    """None: yorum uygun. Değilse elenme nedeni (kısa bir ad)."""
    m = re.sub(r"[ \t]+", " ", metin or "").strip()
    if not puan(m):
        return "bilgi yok"
    for k, rx in KURAL.items():
        if rx.search(m):
            return k
    if etiket(m): return "etiket"
    if anlamsiz(m): return "kısa/anlamsız"
    if DUA.search(m): return "başsağlığı/dua"
    if SITEM.search(m): return "sitem/yakınma"
    if somut(m) < 2: return "somut ipucu yok"
    if SORU.search(m): return "soru"
    if GORUS.search(m): return "görüş/öneri"
    return None
