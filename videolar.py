"""eskidenizli.com/videolar/: Eski Denizli YouTube kanalındaki videolar, konulara göre.

data/videolar.json içinde 'youtube' kimliği dolu olanlar gösterilir (aynı videonun kopyaları, 'tekrar_of', gösterilmez).
Oynatıcı yalnızca dokununca yüklenir (youtube-nocookie): sayfa hafif kalır, izlemeden YouTube'a veri gitmez.
"""
import json

KANAL = "https://www.youtube.com/@eskidenizli"
KONULAR = [
    ("film", "Tanıtım filmleri ve eski görüntüler", ("tanıtım", "film", "görüntü", "1956", "1967", "1968", "1969", "panorama", "8 mm", "pamukkale 19", "artamonoff")),
    ("spor", "Denizlispor ve spor", ("denizlispor", "maç")),
    ("tv", "Televizyon, reklam, müzik", ("trt", "art tv", "reklam", "sezen", "özay", "barış manço", "masıt", "program")),
    ("siir", "Şiirler ve anlatılar", ("şiir", "destan", "tahir kutsi", "bedri rahmi", "kuzgun", "özlem", "mazi")),
    ("derleme", "Fotoğraf derlemeleri ve hatıralar", ()),
]


ELLE = {"Eski basım Denizli kitapları": "derleme", "Geçmişe özlem": "derleme", "Çivril Cabar köyü": "derleme",
        "Gurbetteki iki Acıpayamlı": "siir", "Mazi kalbimde": "siir"}


def konu(v):
    for bas, k in ELLE.items():
        if v["baslik"].startswith(bas):
            return k
    m = (v["baslik"] + " " + v["aciklama"]).replace("I", "ı").replace("İ", "i").lower()
    for k, _, kelimeler in KONULAR:
        if any(x in m for x in kelimeler):
            return k
    return "derleme"


def gosterilecek(DATA):
    p = DATA / "videolar.json"
    if not p.exists():
        return []
    return [v for v in json.loads(p.read_text(encoding="utf-8")) if v.get("youtube") and not v.get("tekrar_of")]


def bilgiler(DATA):
    """data/video-bilgiler.json: videolara okurlardan gelen bilgiler (Facebook yorumları vb.), video kimliğine göre."""
    p = DATA / "video-bilgiler.json"
    B = {}
    for b in (json.loads(p.read_text(encoding="utf-8")) if p.exists() else []):
        B.setdefault(b["video"], []).append(b)
    return B


def kart(v, E, ek=()):
    acik = v["aciklama"].strip()
    kim = lambda b: f' <small>— {E(b["gonderen"])}</small>' if b.get("gonderen") else ""  # noqa: E731
    bilgi = "".join(f'<p>{E(b["metin"])}{kim(b)}</p>' for b in ek)
    return f"""<figure class="vd">
  <button type="button" class="vd-oynat" data-yt="{E(v['youtube'])}" aria-label="Oynat: {E(v['baslik'])}">
    <img src="https://i.ytimg.com/vi/{E(v['youtube'])}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360"><span class="vd-ok" aria-hidden="true">▶</span>
  </button>
  <figcaption><b>{E(v['baslik'])}</b>{f'<details><summary>Açıklama</summary><p>{E(acik)}</p></details>' if acik and acik[:40] not in v['baslik'] else ''}
  {f'<details class="vd-bilgi"><summary>Topluluktan bilgiler ({len(ek)})</summary>{bilgi}</details>' if ek else ''}
  <a class="kucuk" href="https://www.youtube.com/watch?v={E(v['youtube'])}" rel="noopener">YouTube’da aç</a></figcaption>
</figure>"""


def build(H):
    E, nokta = H["E"], H["nokta"]
    V = gosterilecek(H["DATA"])
    if not V:
        return
    B = bilgiler(H["DATA"])
    V.sort(key=lambda v: v["tarih"])
    bolumler, nav = [], []
    for k, ad, _ in KONULAR:
        xs = [v for v in V if konu(v) == k]
        if xs:
            nav.append(f'<a href="#{k}">{E(ad)} <small>{len(xs)}</small></a>')
            bolumler.append(f'<section class="bolum" id="{k}"><div class="bolum-bas"><h2>{E(ad)}</h2></div><div class="vd-liste">{"".join(kart(v, E, B.get(v["id"], ())) for v in xs)}</div></section>')
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Videolar</p>
  <h1>Hareketli <em>hatıralar</em></h1>
  <p class="giris">Eski Denizli YouTube kanalından {nokta(len(V))} video: 1950’lerin tanıtım filmlerinden Pamukkale’nin 8 mm görüntülerine, Denizlispor maçlarından fotoğraf derlemelerine. Videoya dokununca oynar.</p>
  <p class="dugmeler"><a class="dugme" href="{KANAL}" rel="noopener">YouTube kanalına abone olun</a></p>
  <nav class="grup-nav" aria-label="Video konuları">{"".join(nav)}</nav>
</header>
{"".join(bolumler)}"""
    H["write"]("/videolar/", H["layout"]("/videolar/", "Videolar", body,
                                         desc="Eski Denizli videoları: 1950’ler Denizli tanıtım filmleri, 1956 Denizli, eski Pamukkale görüntüleri, 1976 depremi, Denizlispor, fotoğraf derlemeleri.",
                                         cls="video-s"))
