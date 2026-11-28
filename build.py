#!/usr/bin/env python3
"""eskidenizli.com site üreticisi.

data/ ve static/ klasörlerinden docs/ altına statik site üretir:
    python3 build.py
Görseller (logo, simgeler, paylaşım kartları) için: python3 tools/gorseller.py
"""
import html
import json
import re
import os
import shutil
from datetime import date
from pathlib import Path

import ingilizce
import arama
import katki
import yt_yardim
import yeni
import paylasim as paylasim_plani
import videolar
import kitaplik
import mekan
import sayfalar

ROOT = Path(__file__).resolve().parent
DATA, STATIC, ASSETS, OUT = ROOT / "data", ROOT / "static", ROOT / "assets", ROOT / "docs"
ORIGIN = "https://eskidenizli.com"
ASSET_V = "19"

E = lambda s: html.escape(str(s or ""), quote=True)  # noqa: E731
J = lambda n: json.loads((DATA / n).read_text(encoding="utf-8"))  # noqa: E731
S = J("site.json")
FOTO = J("fotograflar.json")
L = S["baglantilar"]
PAGES = []

IC = {
    "fb": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v6h4v-6h3l1-4h-4V8z"/></svg>',
    "ig": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6"/></svg>',
    "grup": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8" r="3.2"/><path d="M3 19c.6-3.3 3-5 6-5s5.4 1.7 6 5"/><circle cx="17" cy="9" r="2.4"/><path d="M16.5 14c2.4.1 4 1.5 4.5 4"/></svg>',
    "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3z"/><path d="M9 8.5c0 3.5 3 6.5 6.5 6.5l1-1.6-2-1-1 1c-1.2-.5-2.4-1.7-2.9-2.9l1-1-1-2z"/></svg>',
    "ok": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6"/></svg>',
    "ara": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>',
    "ay": '<svg class="i-ay" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 13.5A8 8 0 1 1 10.5 4a6.3 6.3 0 0 0 9.5 9.5z"/></svg>',
    "gunes": '<svg class="i-gunes" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2M12 19.5v2M4.6 4.6 6 6M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4 6 18M18 6l1.4-1.4"/></svg>',
}

NAV = [("/fotograflar/", "Albüm"), ("/mekanlar/", "Mekânlar"), ("/yillar/", "Yıllar"),
       ("/eski-ve-yeni/", "Eski ve yeni"), ("/kitaplik/", "Kitaplık"), ("/sehit-bilgi-kapisi/", "Şehit Bilgi Kapısı")]


def foto_no(i):
    return f"{i + 1:03d}"


def foto_ad(f):
    return f["baslik"] or "Burası neresi?"


def layout(path, title, body, desc="", og="paylas-eski-denizli.jpg", cls="", ek_bas="", lang="tr"):
    full = title if title == S["baslik"] else f"{title} · {S['baslik']}"
    desc = desc or S["aciklama"]
    nav = "".join(f'<a href="{h}"{" aria-current=page" if path == h else ""}>{t}</a>' for h, t in NAV)
    PAGES.append(path)
    hreflang = (f'<link rel="alternate" hreflang="tr" href="{ORIGIN}/">\n<link rel="alternate" hreflang="en" href="{ORIGIN}/en/">'
                if path in ("/", "/en/") else "")
    if og.startswith("http"):  # fotoğraf sayfası: fotoğrafın kendisi
        og_meta = f'<meta property="og:image" content="{E(og)}">'
    else:
        og_meta = (f'<meta property="og:image" content="{ORIGIN}/img/{og}">\n'
                   '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">')
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{ORIGIN}{path}">
{hreflang}
<meta property="og:type" content="website">
<meta property="og:locale" content="{"en_GB" if lang == "en" else "tr_TR"}">
<meta property="og:site_name" content="Eski Denizli">
<meta property="og:title" content="{E(full)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{ORIGIN}{path}">
{og_meta}
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#efebe1">
<script>(function(){{var t;try{{t=localStorage.getItem("tema")}}catch(e){{}}if(t!=="koyu"&&t!=="acik")t=matchMedia("(prefers-color-scheme: dark)").matches?"koyu":"acik";document.documentElement.dataset.tema=t}})()</script>
<link rel="icon" href="/img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/img/simge-180.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="alternate" type="application/rss+xml" title="Eski Denizli · Yeni eklenenler" href="/rss.xml">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Eski Denizli">

<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="/assets/fonts/fonts.css?v={ASSET_V}">
<link rel="stylesheet" href="/assets/site.css?v={ASSET_V}">
<link rel="stylesheet" href="/assets/gazete.css?v={ASSET_V}">
<link rel="stylesheet" href="/assets/tema.css?v={ASSET_V}">
{ek_bas}
</head>
<body class="{cls}">
<a class="atla" href="#icerik">İçeriğe geç</a>
<header class="ust">
  <div class="ust-ic">
    <div class="ust-araclar"><a class="tema" href="/ara/" aria-label="Arşivde ara" title="Arşivde ara">{IC['ara']}</a>
    <button type="button" class="tema" id="tema" aria-label="Karanlık oda / gün ışığı görünümü" title="Görünümü değiştir">{IC['ay']}{IC['gunes']}</button></div>
    <p class="lamba" aria-hidden="true"><i></i>Karanlık oda · ışığı açmayın<i></i></p>
    <div class="kunye-kutu" aria-hidden="true"><span>Sayı<br>{nokta(len(TEKIL))}</span><span data-bugun>Denizli’nin<br>hafıza gazetesi</span><span>Fiyatı<br>Ücretsiz</span></div>
    <a class="marka" href="/"><span class="mast">Eski Denizli</span></a>
    <p class="mast-alt"><span class="g">Denizli’nin Hafıza Gazetesi · Tesisi 2014 · 50.000 okur</span><span class="k">{nokta(len(TEKIL))} fotoğraf · banyo ediliyor</span></p>
    <nav class="menu" aria-label="Ana menü">{nav}</nav>
  </div>
</header>
<main id="icerik">
{body}
</main>
<footer class="alt">
  <div class="alt-ic">
    <div class="alt-marka">
      <p class="el">Eski Denizli</p>
      <p>Denizli’nin eski fotoğraflarını, şehrin insanlarıyla birlikte topluyor, saklıyor ve paylaşıyoruz.</p>
      <p class="sosyal">
        <a href="{L['facebook']}" rel="noopener" aria-label="Facebook sayfası">{IC['fb']}</a>
        <a href="{L['grup']}" rel="noopener" aria-label="Facebook grubu">{IC['grup']}</a>
        <a href="{L['instagram']}" rel="noopener" aria-label="Instagram">{IC['ig']}</a>
        <a href="{L['whatsapp']}" rel="noopener" aria-label="WhatsApp">{IC['wa']}</a>
      </p>
    </div>
    <div>
      <p class="kucuk-baslik">Sayfalar</p>
      <ul><li><a href="/">Ana sayfa</a></li><li><a href="/fotograflar/">Fotoğraf albümü</a></li><li><a href="/sehit-bilgi-kapisi/">Denizli Şehit Bilgi Kapısı</a></li><li><a href="/mekanlar/">Mekânlar ve harita</a></li><li><a href="/yillar/">Yıllara göre</a></li><li><a href="/eski-ve-yeni/">Eski ve yeni</a></li><li><a href="/taniyor-musunuz/">Tanıyor musunuz?</a></li><li><a href="/vekiller/">Denizli’nin vekilleri</a></li><li><a href="/kitaplik/">Kitaplık</a></li><li><a href="/yeni/">Yeni eklenenler</a></li><li><a href="/videolar/">Videolar</a></li><li><a href="/en/" lang="en" hreflang="en">English</a></li><li><a href="/#gonder">Fotoğraf gönderin</a></li><li><a href="/kunye/">Künye, haklar ve kaldırma talebi</a></li></ul>
    </div>
    <div>
      <p class="kucuk-baslik">Kardeş siteler</p>
      <ul>{"".join(f'<li><a href="{u}" rel="noopener">{E(a)}</a><small>{E(t)}</small></li>' for a, u, t in S["kardes"])}</ul>
    </div>
  </div>
  <p class="alt-not">© {date.today().year} Eski Denizli · Fotoğrafların hakları sahiplerine aittir; kullanmak isterseniz bize yazın.</p>
</footer>
<dialog class="buyut" id="buyut" aria-label="Fotoğraf">
  <form method="dialog"><button class="kapat" aria-label="Kapat">✕</button></form>
  <button type="button" class="ok ok-g" aria-label="Önceki fotoğraf" hidden>‹</button><button type="button" class="ok ok-i" aria-label="Sonraki fotoğraf" hidden>›</button>
  <figure><img alt=""><figcaption><span class="no"></span><b></b><span class="bilgi"></span></figcaption></figure>
  <div class="buyut-alt">
    <p>Bu fotoğrafı tanıyor musunuz? Yeri, yılı, içindekileri biliyorsanız yazın; adınızla ekleyelim.</p>
    <a class="dugme dugme-wa" href="{L['whatsapp']}" rel="noopener" target="_blank">{IC['wa']}<span>WhatsApp’tan yazın</span></a>
    <p class="ipucu">Mesajın başına <b class="no"></b> yazmanız yeterli.</p>
    <p><a class="sayfa-link" href="/" hidden>Fotoğrafın sayfası ve paylaşım →</a></p>
  </div>
</dialog>
<script src="/assets/site.js?v={ASSET_V}" defer></script>
</body>
</html>
"""


def baski(f, i, cls="", yukle="lazy"):
    """Albüme yapıştırılmış tek bir fotoğraf baskısı."""
    alt = foto_ad(f) if f["baslik"] else "Yeri bilinmeyen eski bir Denizli fotoğrafı"
    bilgi = " · ".join(x for x in (f.get("yer"), f.get("yil")) if x)
    return (f'<figure class="baski {cls}" style="--e:{(-2.2, 1.6, -1, 2.4, -1.8, 1.1)[i % 6]}deg">'
            f'<button type="button" class="baski-ac" data-buyut="/img/arsiv/{E(f["dosya"])}" data-no="Fotoğraf No. {foto_no(i)}" '
            f'data-ad="{E(foto_ad(f))}" data-bilgi="{E(bilgi or f.get("not", ""))}" aria-label="{E(alt)}: büyüt">'
            f'<img src="/img/arsiv/{E(f["dosya"])}" alt="{E(alt)}" loading="{yukle}"></button>'
            f'<figcaption><span class="no">No. {foto_no(i)}</span>'
            f'{E(f["baslik"]) if f["baslik"] else "<em>Burası neresi?</em>"}</figcaption></figure>')


def gonder_kutusu():
    return f"""<section class="gonder" id="gonder" aria-labelledby="gonder-b">
  <div class="zarf">
    <p class="dosya">Dosya 04 · Katkı</p>
    <h2 id="gonder-b">Çekmecede bir fotoğraf mı var?</h2>
    <p>Eski bir aile albümü, bir düğün, bir okul fotoğrafı, bir dükkân önü… Telefonla çekip gönderin; şehrin hafızasına sizin adınızla ekleyelim.</p>
    <ol class="adim">
      <li><b>Fotoğrafı çekin</b><span>Düz bir yere koyup gölgesiz, tam karşıdan.</span></li>
      <li><b>Bildiklerinizi yazın</b><span>Yer, yıl, içindekiler. Bilmediğiniz yer kalsın, topluluk tamamlar.</span></li>
      <li><b>Gönderin</b><span>WhatsApp’tan ya da Facebook grubumuza.</span></li>
    </ol>
    <p class="dugmeler">
      <a class="dugme dugme-wa" href="{L['whatsapp']}" rel="noopener" target="_blank">{IC['wa']}<span>WhatsApp’tan gönderin</span></a>
      <a class="dugme dugme-cizgi" href="{L['grup']}" rel="noopener">{IC['grup']}<span>Gruba paylaşın</span></a>
    </p>
    <span class="pul" aria-hidden="true">Denizli<br><b>Hatıra</b></span>
  </div>
</section>"""


KAPAK = ["515344380599703", "895763337174941", "629768059157334", "515306430603498", "739386982812578", "720346404716636"]
VITRIN = ("manzara-ve-mimari", "gundelik-hayat", "okul-hatiralari", "pamukkale-ve-antik-kentler",
          "kartpostallar", "ataturk-ugurlama-1938", "abdulhamid-albumleri", "acipayam-ve-cameli")


def kapak_baski(fid, i):
    """Film şeridindeki bir kare (ilk fotoğraf manşette büyük gösterildiği için şeritte atlanır)."""
    for f, a in TEKIL:
        if f["id"] == fid and i > 0:
            return f'<a href="/foto/{f["no"]}/" title="{E(kisalt(f["a"], 80))}"><img src="{MEDYA}/k/{fid}.webp" alt="{E(kisalt(f["a"], 80))}" loading="eager"></a>'
    return ""


def ip_baskilari():
    """Karanlık oda: ipe asılı üç baskı."""
    out = []
    for j, fid in enumerate(KAPAK[1:4]):
        for f, a in TEKIL:
            if f["id"] == fid:
                out.append(f'<a class="asili a{j + 1}" href="/foto/{f["no"]}/" tabindex="-1"><img src="{MEDYA}/k/{fid}.webp" alt=""><small>No. {f["no"]}</small></a>')
    return "".join(out)


def manset_foto():
    for f, a in TEKIL:
        if f["id"] == KAPAK[0]:
            return (f'<figure class="manset-foto"><p class="legen-k" aria-hidden="true">Banyo · 00:45 · manşet</p><a href="/foto/{f["no"]}/"><img src="{MEDYA}/b/{f["id"]}.jpg" alt="{E(f["a"])}" width="{f["w"]}" height="{f["h"]}"></a>'
                    f'<figcaption>{E(f["a"])}. Fotoğraf No. {f["no"]}</figcaption></figure>')
    return ""


def build_home():
    sayilar = "".join(f'<li><b>{E(nokta(len(TEKIL)) if "arşiv" in b else a)}</b><span>{E(b)}</span></li>' for a, b in S["sayilar"])
    yigin = "".join(kapak_baski(fid, i) for i, fid in enumerate(KAPAK))
    neden = "".join(f'<li><span class="sira">{i + 1:02d}</span><h3>{E(a)}</h3><p>{E(b)}</p></li>'
                    for i, (a, b) in enumerate(S["neden"]))
    sh = S["sehit"]
    body = f"""<section class="kapak gazete-kapak">
  <div class="ip" aria-hidden="true">{ip_baskilari()}</div>
  <p class="manset-k"><span>Son baskı</span></p>
  <h1><span class="g">Şehrin hafızası <em>sayfa sayfa</em> açılıyor!</span><span class="k">Bir şehrin <em>sepya</em> hafızası</span></h1>
  <p class="spot"><span class="g">Binlerce eski fotoğraf, elli bin okurun çekmecelerinden çıkıp bu sayfalarda buluştu.</span><span class="k">Elli bin kişinin çekmecesinden çıkan fotoğraflar burada yeniden banyo ediliyor.</span></p>
  {manset_foto()}
  <div class="serit" aria-label="Arşivden fotoğraflar"><span class="kenar">KODAK SAFETY FILM 5063 ▸ 14 ▸ 14A ▸ 15 ▸ 15A ▸ ESKİ DENİZLİ</span><div>{yigin}</div></div>
  <div class="sutun">
    <p class="ilk-harf">{E(S['giris'])} {E(S['ust'])}, {nokta(len(TEKIL))} fotoğraf.</p>
    <div class="ilan"><b>İlân</b>Çekmecenizde eski fotoğraf mı var? Gönderin, adınızla yayımlayalım. <a href="#gonder">Nasıl?</a></div>
    <blockquote class="el">“{E(S['soz'])}”</blockquote>
    <p class="dugmeler">
      <a class="dugme" href="/fotograflar/">Albümü açın{IC['ok']}</a>
      <a class="dugme dugme-cizgi" href="#gonder">Fotoğraf gönderin</a>
    </p>
  </div>
</section>
<ul class="sayilar" aria-label="Topluluk sayıları">{sayilar}</ul>
{sayfalar.gunun_kutusu(yardim(), GUNUN) if GUNUN else ""}

<section class="bolum" id="hakkinda" aria-labelledby="hak-b">
  <div class="bolum-bas"><p class="dosya">Dosya 01 · Neden buradayız</p>
  <h2 id="hak-b">Bir şehrin hafızasını kaybetmeden saklamak</h2>
  <p>Eski Denizli, yıllar içinde binlerce kişinin paylaştığı fotoğraflardan oluşan, şehrin sokaklarını ve insanlarını belgeleyen bir topluluk arşividir.</p></div>
  <ol class="neden">{neden}</ol>
</section>

<section class="bolum bolum-album" aria-labelledby="alb-b">
  <div class="bolum-bas"><p class="dosya">Dosya 02 · Albüm</p>
  <h2 id="alb-b">Burası neresi, bu kim, hangi yıl?</h2>
  <p>{len(ALB)} albüm: sokaklar, okullar, sinemalar, Pamukkale, ilçeler, Milli Mücadele ve ailelerin özel arşivleri. Her fotoğrafın bir numarası var; tanıdığınız bir yer ya da yüz görürseniz numarasıyla bize yazın.</p>
  <p><a class="ok-link" href="/fotograflar/">Bütün albüm{IC['ok']}</a></p></div>
</section>

<section class="bolum anma" id="sehitler" aria-labelledby="seh-b">
  <a class="anma-kapak" href="/sehit-bilgi-kapisi/" aria-label="Denizli Şehit Bilgi Kapısı"><img src="/img/kapak-sehit-450.jpg" alt="" width="450" height="600" loading="lazy"></a>
  <div>
    <p class="dosya">Dosya 03 · {E(sh['ust'])}</p>
    <h2 id="seh-b">{E(sh['baslik'])}</h2>
    <p>{E(sh['lead'])}</p>
    <form class="anma-ara" action="/sehit-bilgi-kapisi/" role="search">
      <label for="ana-q">Ad, köy ya da ilçe</label>
      <div><input id="ana-q" name="q" type="search" placeholder="Örn. Tavas, Kızılhisar, Mehmet" autocomplete="off"><button class="dugme" type="submit">{IC['ara']}<span>Ara</span></button></div>
    </form>
  </div>
</section>

<section class="bolum" id="topluluk" aria-labelledby="top-b">
  <div class="bolum-bas"><p class="dosya">Dosya 05 · Topluluk</p>
  <h2 id="top-b">Her gün yeni bir fotoğraf</h2>
  <p>En yeni paylaşımlar, yorumlar ve hatıralar Facebook’ta. Bize katılın, siz de anlatın.</p></div>
  <div class="kartpostal">
    <a href="{L['facebook']}" rel="noopener">{IC['fb']}<b>Facebook sayfası</b><span>50.000+ takipçi · günlük paylaşım</span><em>Takip edin</em></a>
    <a href="{L['grup']}" rel="noopener">{IC['grup']}<b>Eski Denizli grubu</b><span>41.000+ üye · herkese açık</span><em>Gruba katılın</em></a>
    <a href="{L['instagram']}" rel="noopener">{IC['ig']}<b>Instagram</b><span>@eskidenizlim</span><em>Takip edin</em></a>
  </div>
</section>
{gonder_kutusu()}"""
    vitrin = "".join(album_kart(a) for a in ALB if a["slug"] in VITRIN)
    body = body.replace('Bütün albüm' + IC['ok'] + '</a></p></div>\n</section>',
                        f'{nokta(len(TEKIL))} fotoğrafın hepsi' + IC['ok'] + f'</a></p></div>\n  <div class="alb-kartlar">{vitrin}</div>\n</section>', 1)
    write("/", layout("/", S["baslik"], body, cls="ana"))


MEDYA = os.environ.get("MEDYA", "/medya")
GRUPLAR = [
    ("sehir", "Şehir ve gündelik hayat", "Sokaklar, meydanlar, çarşı, okullar, spor, düğünler, bayramlar."),
    ("ilceler", "İlçeler", "Acıpayam’dan Çivril’e, Denizli’nin ilçelerinden eski fotoğraflar."),
    ("tarih", "Tarih, belge ve basın", "Milli Mücadele, Atatürk, gazete küpürleri, gravürler, kartpostallar."),
    ("koleksiyon", "Özel koleksiyonlar", "Ailelerin, fotoğrafçıların ve araştırmacıların arşivlerinden."),
]
def albumler():
    """data/albumler.json + data/album-adlari.json: sıra, ad, grup; her fotoğrafa kalıcı bir numara."""
    p = DATA / "albumler.json"
    if not p.exists(): return []
    ham = {a["slug"]: a for a in json.loads(p.read_text(encoding="utf-8"))}
    A, n = [], 0
    for o in J("album-adlari.json"):
        a = ham.get(o["eski"])
        if not a: continue
        A.append(dict(a, slug=o["slug"], ad=o["ad"], grup=o["grup"]))
    # numaralar data/albumler.json içinde kalıcıdır; yeni eklenen fotoğraf en büyük numaradan devam eder
    n = max((int(f["no"]) for a in A for f in a["foto"] if f.get("no")), default=0)
    # görsel olarak aynı olan tekrarlar (data/tekrarlar.json: kaldırılan no -> tutulan no) albümden çıkar
    tekrar = J("tekrarlar.json") if (DATA / "tekrarlar.json").exists() else {}
    no_foto = {f["no"]: f for a in A for f in a["foto"] if f.get("no")}
    for a in A:
        yeni, gorulen = [], set()
        for f in a["foto"]:
            f = no_foto[tekrar[f["no"]]] if f.get("no") in tekrar else f  # aynı fotoğraf: tek sayfa, tek numara
            if f.get("no") not in gorulen:
                gorulen.add(f.get("no")); yeni.append(f)
        a["foto"] = yeni
    for a in A:
        for f in a["foto"]:
            if not f.get("no"):
                n += 1; f["no"] = f"{n:04d}"
            f["a"] = re.sub(r"@\[\d+:\d+:([^\]]+)\]", r"\1", f["a"])
            if not f["a"] and f.get("ek"):  # açıklaması olmayan fotoğrafa topluluktan gelen ilk bilgi açıklama olur
                f["a"] = f["ek"][0]["metin"]
    return A


ALB = albumler()


def tekil(albumler_):
    """Her fotoğraf bir kez: (fotoğraf, ilk göründüğü albüm)."""
    gorulen, out = set(), []
    for a in albumler_:
        for f in a["foto"]:
            if f["no"] not in gorulen:
                gorulen.add(f["no"]); out.append((f, a))
    return out


TEKIL = tekil(ALB)
AY = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def paylasim(t):
    if not t: return ""
    from datetime import datetime, timezone
    d = datetime.fromtimestamp(t, timezone.utc)
    return f"Eski Denizli sayfasında paylaşıldı: {AY[d.month - 1]} {d.year}"


def kisalt(s, n=90):
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + "…"


def kare(f, a, yukle="lazy"):
    alt = kisalt(f["a"], 140) or f"{a['ad']}: açıklaması olmayan eski bir fotoğraf"
    return (f'<figure class="kare" id="f{f["no"]}"><button type="button" class="baski-ac" data-buyut="{MEDYA}/b/{f["id"]}.jpg" '
            f'data-no="Fotoğraf No. {f["no"]}" data-sayfa="/foto/{f["no"]}/" data-ad="{E(f["a"] or a["ad"])}" data-bilgi="{E(paylasim(f["t"]))}" aria-label="Büyüt: {E(alt)}">'
            f'<img src="{MEDYA}/k/{f["id"]}.webp" alt="{E(alt)}" width="{min(420, f["w"]) if f["w"] >= f["h"] else round(420 * f["w"] / f["h"])}" '
            f'height="{round(420 * f["h"] / f["w"]) if f["w"] >= f["h"] else 420}" loading="{yukle}" decoding="async"></button>'
            f'<figcaption><span class="no">No. {f["no"]}</span>{E(kisalt(f["a"])) if f["a"] else "<em>Tanıyor musunuz?</em>"}</figcaption></figure>')


def album_kart(a):
    kapak = next((f for f in a["foto"] if f["w"] >= f["h"]), a["foto"][0])
    return (f'<a class="alb-kart" href="/fotograflar/{a["slug"]}/"><span class="alb-yigin"><img src="{MEDYA}/k/{kapak["id"]}.webp" alt="" loading="lazy"></span>'
            f'<b>{E(a["ad"])}</b><small>{len(a["foto"])} fotoğraf</small></a>')


def build_album():
    if not ALB:
        return
    toplam = len(TEKIL)
    aciklamali = sum(1 for f, a in TEKIL if f["a"])
    bolumler = ""
    for g, baslik, alt in GRUPLAR:
        kartlar = "".join(album_kart(a) for a in ALB if a["grup"] == g)
        if kartlar:
            bolumler += f'<section class="bolum alb-grup" id="{g}"><div class="bolum-bas"><h2>{E(baslik)}</h2><p>{E(alt)}</p></div><div class="alb-kartlar">{kartlar}</div></section>'
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Dosya 02 · Albüm</p>
  <h1>Fotoğraf albümü</h1>
  <p class="giris">{len(ALB)} albümde {nokta(toplam)} eski fotoğraf. {nokta(aciklamali)} tanesinin altında açıklaması var; geri kalanını birlikte tamamlayacağız. Tanıdığınız bir yer ya da yüz görürseniz fotoğrafın numarasıyla bize yazın.</p>
  <form class="foto-ara" role="search" onsubmit="return false"><label for="fq">Albümlerde ara</label>
    <div><input id="fq" type="search" placeholder="Örn. Delikliçınar, Denizli Lisesi, 1960, Pamukkale" autocomplete="off"></div></form>
  <p class="sayac" id="fsayac" aria-live="polite"></p>
  <div class="album-sayfa foto-sonuc" id="fsonuc" hidden></div>
  <p class="dugmeler"><a class="dugme" href="/taniyor-musunuz/">Açıklama bekleyen fotoğraflar</a> <a class="dugme dugme-cizgi" href="/vekiller/">Denizli’nin vekilleri 1920–2020</a></p>
  <nav class="grup-nav" aria-label="Albüm grupları">{"".join(f'<a href="#{g}">{E(b)}</a>' for g, b, _ in GRUPLAR)}</nav>
</header>
{bolumler}
{gonder_kutusu()}"""
    write("/fotograflar/", layout("/fotograflar/", "Fotoğraf albümü", body,
                                  desc=f"Eski Denizli fotoğraf albümü: {len(ALB)} albümde {nokta(toplam)} eski fotoğraf. Şehir, ilçeler, okullar, Pamukkale, Milli Mücadele ve özel koleksiyonlar.",
                                  cls="album"))
    # arama dizini
    (OUT / "veri").mkdir(parents=True, exist_ok=True)
    (OUT / "veri" / "fotolar.json").write_text(json.dumps(
        {"m": MEDYA, "a": [[a["slug"], a["ad"]] for a in ALB],
         "f": [[f["no"], ALB.index(a), f["id"], f["a"]] for f, a in TEKIL if f["a"]]},
        ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for i, a in enumerate(ALB):
        onceki, sonraki = ALB[i - 1] if i else None, ALB[i + 1] if i + 1 < len(ALB) else None
        kareler = "".join(kare(f, a, "eager" if j < 6 else "lazy") for j, f in enumerate(a["foto"]))
        gezinti = (f'<nav class="alb-gez">{f"<a href=/fotograflar/{onceki["slug"]}/>← {E(onceki["ad"])}</a>" if onceki else "<span></span>"}'
                   f'<a href="/fotograflar/">Bütün albümler</a>{f"<a href=/fotograflar/{sonraki["slug"]}/>{E(sonraki["ad"])} →</a>" if sonraki else "<span></span>"}</nav>')
        body = f"""<header class="sayfa-bas">
  <p class="dosya"><a href="/fotograflar/">Albüm</a> · {E(dict((g, b) for g, b, _ in GRUPLAR)[a["grup"]])}</p>
  <h1>{E(a["ad"])}</h1>
  {f'<p class="giris">{E(kisalt(a["aciklama"], 600))}</p>' if a["aciklama"] else ""}
  <p class="sayac">{len(a["foto"])} fotoğraf · bir fotoğrafa dokunun, büyüsün</p>
</header>
<section class="bolum ust-yok"><div class="album-sayfa">{kareler}</div>{gezinti}</section>
{gonder_kutusu()}"""
        ilk = a["foto"][0]
        write(f"/fotograflar/{a['slug']}/", layout(f"/fotograflar/{a['slug']}/", a["ad"], body,
                                                    desc=kisalt(a["aciklama"] or f"Eski Denizli albümü: {a['ad']}. {len(a['foto'])} eski fotoğraf.", 155),
                                                    cls="album"))


def nokta(n):
    return f"{n:,}".replace(",", ".")


def build_sehit():
    sh = S["sehit"]
    d = J("sehitler.json")
    (OUT / "veri").mkdir(parents=True, exist_ok=True)
    (OUT / "veri" / "sehitler.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    h = d["h"]; ki = h.index("İLÇE")
    say = {}
    for r in d["r"]:
        if r[ki] not in ("-", "", "KARAMAN"):
            say[r[ki]] = say.get(r[ki], 0) + 1
    ilceler = "".join(f'<button type="button" data-ilce="{E(k)}">{E(ilce_ad(k))}<small>{v}</small></button>'
                      for k, v in sorted(say.items(), key=lambda x: -x[1]))
    body = f"""<header class="sayfa-bas anma-bas">
  <blockquote>{"<br>".join(E(s) for s in sh['soz'])}<cite>Mehmet Âkif Ersoy</cite></blockquote>
  <p class="dosya">Dosya 03 · {E(sh['ust'])}</p>
  <h1>{E(sh['baslik'])}</h1>
  <p class="giris">{E(sh['lead'])}</p>
</header>
<section class="bolum arama">
  <form class="arac" role="search" onsubmit="return false">
    <label class="ara-kutu"><span>Ad, baba adı, köy ya da şehadet yeri</span><input type="search" id="q" autocomplete="off" placeholder="Yazmaya başlayın…"></label>
    <label><span>Savaş</span><select id="savas"><option value="">Bütün savaşlar</option></select></label>
    <label><span>İlçe</span><select id="ilce"><option value="">Bütün ilçeler</option></select></label>
  </form>
  <div class="ilce-dugme" aria-label="İlçeye göre">{ilceler}</div>
  <p class="sayac" id="sayac" aria-live="polite">Kayıtlar yükleniyor…</p>
  <ol class="kayitlar" id="liste"></ol>
  <p class="ortala"><button type="button" class="dugme dugme-cizgi" id="daha" hidden>Daha fazla göster</button></p>
  <p class="kaynak">Kaynak: <a href="{sh['kaynak'][1]}" rel="noopener">{E(sh['kaynak'][0])}</a>. Kayıtlar arşivdeki özgün yazımıyla korunmuştur; köy adları dönemin adlarıyla geçebilir. Acıpayamlı şehitlerimiz için <a href="https://acipayam.com/sehit-bilgi-kapisi/" rel="noopener">acipayam.com</a>.</p>
</section>"""
    write("/sehit-bilgi-kapisi/", layout("/sehit-bilgi-kapisi/", sh["baslik"], body, desc=sh["lead"],
                                         og="paylas-sehit-bilgi-kapisi.jpg", cls="anma-sayfa"))


def ilce_ad(k):
    low = k.replace("I", "ı").replace("İ", "i").lower()
    return ("İ" if low[0] == "i" else low[0].upper()) + low[1:]


def build_cevrimdisi():
    body = """<header class="sayfa-bas"><p class="dosya">Bağlantı yok</p><h1>Şu an çevrimdışısınız</h1>
<p class="giris">Bu sayfa henüz cihazınıza kaydedilmemiş. İnternete bağlanınca kaldığınız yerden devam edebilirsiniz; daha önce açtığınız sayfalar ve fotoğraflar bağlantı olmadan da açılır.</p>
<p class="dugmeler"><a class="dugme" href="/">Ana sayfa</a></p></header>"""
    (OUT / "cevrimdisi.html").write_text(layout("/cevrimdisi", "Çevrimdışı", body), encoding="utf-8")
    PAGES.remove("/cevrimdisi")


def build_404():
    body = """<header class="sayfa-bas"><p class="dosya">Dosya bulunamadı</p><h1>Bu fotoğraf albümden düşmüş</h1>
<p class="giris">Aradığınız sayfa burada yok. Ana sayfadan devam edebilirsiniz.</p><p class="dugmeler"><a class="dugme" href="/">Ana sayfa</a> <a class="dugme dugme-cizgi" href="/fotograflar/">Albüm</a></p></header>"""
    (OUT / "404.html").write_text(layout("/404", "Sayfa bulunamadı", body), encoding="utf-8")
    PAGES.remove("/404")


GUNUN = []
GORSEL = []  # görsel site haritası: (sayfa, görsel adresi, başlık)


def yardim():
    return {"E": E, "kisalt": kisalt, "MEDYA": MEDYA, "ORIGIN": ORIGIN, "L": L, "S": S, "IC": IC, "AY": AY, "ALB": ALB,
            "paylasim": paylasim, "nokta": nokta, "layout": layout, "write": write, "gonder_kutusu": gonder_kutusu,
            "kare": kare, "PAGES": PAGES, "TEKIL": TEKIL, "TAM": J("tam-boy.json") if (DATA / "tam-boy.json").exists() else {}, "ACP_KOY": J("acipayam-koyler.json") if (DATA / "acipayam-koyler.json").exists() else {}, "GORSEL": GORSEL, "DATA": DATA, "OUT": OUT, "WA_IC": sayfalar.WA_IC}


def write(path, text):
    p = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(STATIC, OUT, dirs_exist_ok=True)
    (OUT / "sw.tmpl.js").unlink()
    from datetime import datetime
    surum = f"ed-{ASSET_V}-{datetime.now().strftime('%Y%m%d%H%M')}"
    (OUT / "sw.js").write_text((STATIC / "sw.tmpl.js").read_text(encoding="utf-8").replace("__V__", surum).replace("__A__", ASSET_V), encoding="utf-8")
    shutil.copytree(ASSETS, OUT / "assets")
    if (ROOT / "medya").exists():
        shutil.copytree(ROOT / "medya", OUT / "medya")
    global GUNUN
    GUNUN = sayfalar.gunun_listesi(ALB)
    (OUT / "veri").mkdir(parents=True, exist_ok=True)
    (OUT / "veri" / "gunun.json").write_text(json.dumps(GUNUN, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    build_home(); build_album(); build_sehit(); build_404(); build_cevrimdisi()
    H = yardim()
    sayfalar.build_eski_yeni(H, J("eski-yeni.json"))
    sayfalar.build_kunye(H)
    mekanlar = mekan.build(H)
    arama.build(H, mekanlar)
    H["foto_mekan"] = {}
    for m, F in mekanlar:
        for f, a, y in F:
            H["foto_mekan"].setdefault(f["id"], []).append(m)
    katki.build_taniyor(H)
    katki.build_vekiller(H)
    kitaplik.build(H)
    ingilizce.build(H)
    videolar.build(H)
    paylasim_plani.build(H)
    yeni.build(H)
    yt_yardim.build(H)
    sayfalar.build_foto_sayfalari(H)
    today = date.today().isoformat()
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                     "".join(f"  <url><loc>{ORIGIN}{p}</loc><lastmod>{today}</lastmod></url>\n" for p in PAGES) + "</urlset>\n", encoding="utf-8")
    (OUT / "sitemap-gorseller.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
        + "".join(f"  <url><loc>{ORIGIN}{y}</loc><image:image><image:loc>{E(g)}</image:loc></image:image></url>\n" for y, g, b in GORSEL)
        + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {ORIGIN}/sitemap.xml\nSitemap: {ORIGIN}/sitemap-gorseller.xml\n", encoding="utf-8")
    (OUT / "site.webmanifest").write_text(json.dumps({
        "name": "Eski Denizli", "short_name": "Eski Denizli", "lang": "tr", "start_url": "/", "display": "standalone",
        "background_color": "#efe6d4", "theme_color": "#1d3349",
        "icons": [{"src": "/img/simge-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/img/simge-512.png", "sizes": "512x512", "type": "image/png"}]}, ensure_ascii=False), encoding="utf-8")
    tekrar = J("tekrarlar.json") if (DATA / "tekrarlar.json").exists() else {}
    (OUT / "_redirects").write_text("".join(f"/foto/{k}/ /foto/{v}/ 301\n" for k, v in tekrar.items()), encoding="utf-8")
    (OUT / "_headers").write_text("/sw.js\n  Cache-Control: no-cache\n/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n/img/*\n  Cache-Control: public, max-age=604800\n/veri/*\n  Cache-Control: public, max-age=86400\n/medya/*\n  Cache-Control: public, max-age=2592000\n", encoding="utf-8")
    print("tamam:", len(PAGES), "sayfa")


if __name__ == "__main__":
    main()
