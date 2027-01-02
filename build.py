#!/usr/bin/env python3
"""eskidenizli.com site üreticisi.

data/ ve static/ klasörlerinden docs/ altına statik site üretir:
    python3 build.py
Görseller (logo, simgeler, paylaşım kartları) için: python3 tools/gorseller.py
"""
import html
import json, sys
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
import yonetim
import paylasim as paylasim_plani
import videolar
import kitaplik
import mekan  # noqa: E402
import sayfalar
import aileler
import sehir
import arastirma

ROOT = Path(__file__).resolve().parent
DATA, STATIC, ASSETS, OUT = ROOT / "data", ROOT / "static", ROOT / "assets", ROOT / "docs"
ORIGIN = "https://eskidenizli.com"
ASSET_V = "163"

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
       ("/eski-ve-yeni/", "Eski ve yeni"), ("/arastirma/", "Araştırma"), ("/kitaplik/", "Kitaplık"), ("/videolar/", "Videolar")]


def foto_no(i):
    return f"{i + 1:03d}"


def foto_ad(f):
    return f["baslik"] or "Burası neresi?"




DIJITAL_KITAP_2027 = '<style>\n.dijital-kitap-2027{box-sizing:border-box;max-width:1220px;width:calc(100% - 2rem);margin:clamp(.75rem,2vw,1.6rem) auto;display:grid;grid-template-columns:minmax(0,.85fr) minmax(0,1.4fr);gap:clamp(1rem,3vw,2.6rem);align-items:center;padding:clamp(1rem,2.5vw,2rem);background:#14252f;color:#f4ecd9;border:1px solid #405861;border-radius:14px;overflow:hidden;font-family:inherit}\n.dijital-kitap-2027 *{box-sizing:border-box}\n.dijital-kitap-2027 .dk-kicker{font-size:.72rem;letter-spacing:.13em;color:#e0c58c;margin:0 0 .7rem;font-weight:700}\n.dijital-kitap-2027 h2{font-size:clamp(1.6rem,3.4vw,2.65rem);line-height:1.05;letter-spacing:-.025em;color:#f4ecd9;margin:0 0 .6rem}\n.dijital-kitap-2027 p{margin:.58rem 0;color:#e5dfce;line-height:1.45}\n.dijital-kitap-2027 .dk-links{display:flex;gap:.5rem;flex-wrap:wrap;margin-top:.85rem}\n.dijital-kitap-2027 .dk-link{display:inline-block;border:1px solid #b89c66;color:#f4ecd9;border-radius:5px;padding:.55rem .75rem;text-decoration:none;font-size:.9rem}\n.dijital-kitap-2027 .dk-link:hover,.dijital-kitap-2027 .dk-link:focus-visible{background:#30444c}\n.dijital-kitap-2027 figure{margin:0;min-width:0}\n.dijital-kitap-2027 video{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:contain;background:#081419;border-radius:8px;max-width:100%}\n.dijital-kitap-2027 figcaption{font-size:.73rem;margin:.5rem 0 0;color:#c2c8bd}\n@media(max-width:700px){.dijital-kitap-2027{grid-template-columns:1fr;width:calc(100% - 1.1rem);gap:.9rem;padding:1rem}}\n</style>\n<section class="dijital-kitap-2027" aria-labelledby="dijital-kitap-baslik" id="neden-dijital-kitap">\n<div><p class="dk-kicker">MUSTAFA ÜNAL · KİTAPLIK</p>\n<h2 id="dijital-kitap-baslik">Neden dijital kitap?</h2>\n<p>Bilgi değişir, hafıza büyür; kitaplar da gelişir.</p>\n<p>Çevrimiçi okuyun, sesli sürümleri dinleyin. PDF ve baskı dosyalarıyla kitaplar dilediğimiz zaman kâğıda dönüşebilir.</p>\n<div class="dk-links"><a class="dk-link" href="/kitaplik/">Kitaplığa git →</a></div></div>\n<figure><video controls playsinline preload="none" width="1280" height="720" poster="/filmler/neden-dijital-kitap-20270102.webp" aria-label="Neden dijital kitap? 60 saniyelik sesli tanıtım"><source src="/filmler/neden-dijital-kitap-20270102-60s.mp4" type="video/mp4">Tarayıcınız videoyu oynatamıyor. <a href="/filmler/neden-dijital-kitap-20270102-60s.mp4">Filmi açın.</a></video><figcaption>60 saniyelik sesli tanıtım · 2 Ocak 2027</figcaption></figure>\n</section>'
HAFIZA_YILBASI_2027 = '<style>\n.hafiza-yilbasi-2027{box-sizing:border-box;max-width:1220px;width:calc(100% - 2rem);margin:clamp(.75rem,2vw,1.6rem) auto;display:grid;grid-template-columns:minmax(0,.85fr) minmax(0,1.4fr);gap:clamp(1rem,3vw,2.6rem);align-items:center;padding:clamp(1rem,2.5vw,2rem);background:#101e24;color:#e9e1ce;border:1px solid #3c5051;border-radius:14px;overflow:hidden;font-family:inherit}\n.hafiza-yilbasi-2027 *{box-sizing:border-box}\n.hafiza-yilbasi-2027 .hy-kicker{font-size:.72rem;letter-spacing:.13em;color:#a4d6c3;margin:0 0 .7rem;font-weight:700}\n.hafiza-yilbasi-2027 h2{font-size:clamp(1.6rem,3.4vw,2.65rem);line-height:1.05;letter-spacing:-.025em;color:#eee6d5;margin:0 0 .6rem}\n.hafiza-yilbasi-2027 p{margin:.58rem 0;color:#e5ddc8;line-height:1.45}\n.hafiza-yilbasi-2027 .hy-date{color:#b8e5d2;font-size:clamp(1.03rem,2vw,1.3rem);font-weight:700}\n.hafiza-yilbasi-2027 .hy-link{display:inline-block;border:1px solid #839b90;color:#e9e1ce;border-radius:5px;padding:.55rem .75rem;margin-top:.65rem;text-decoration:none;font-size:.9rem}\n.hafiza-yilbasi-2027 .hy-link:hover,.hafiza-yilbasi-2027 .hy-link:focus-visible{background:#28433e}\n.hafiza-yilbasi-2027 figure{margin:0;min-width:0}\n.hafiza-yilbasi-2027 video{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:contain;background:#081419;border-radius:8px;max-width:100%}\n.hafiza-yilbasi-2027 figcaption{font-size:.73rem;margin:.5rem 0 0;color:#aebdb7}\n@media(max-width:700px){.hafiza-yilbasi-2027{grid-template-columns:1fr;width:calc(100% - 1.1rem);gap:.9rem;padding:1rem}.hafiza-yilbasi-2027 .hy-date{margin:.4rem 0}.hafiza-yilbasi-2027 figure{order:2}}\n</style>\n<section class="hafiza-yilbasi-2027" aria-labelledby="hafiza-yilbasi-baslik" id="hafiza-yilbasi">\n<div><p class="hy-kicker">2027 · YENİ YIL / YENİ KİTAP</p>\n<h2 id="hafiza-yilbasi-baslik">Denizli’nin İnsan Hafızası</h2>\n<p>Yapay zekâ çağında son organik Denizlililer.</p>\n<p class="hy-date">Yayında · <time datetime="2027-01-01">1 Ocak 2027</time> · 393 kişi, 316 sayfa</p>\n<p>Mustafa Ünal · Canlı dijital kitap</p>\n<a class="hy-link" href="/kitaplik/#denizlinin-insan-hafizasi">Kitabı oku →</a></div>\n<figure><video controls playsinline preload="none" width="1920" height="1080" poster="/filmler/insan-hafizasi-yayinda-20270101-60s.webp" aria-label="Denizli’nin İnsan Hafızası yayında: 2027’ye özel 60 saniyelik sesli duyuru"><source src="/filmler/insan-hafizasi-yayinda-20270101-60s.mp4" type="video/mp4">Tarayıcınız videoyu oynatamıyor. <a href="/filmler/insan-hafizasi-yayinda-20270101-60s.mp4">Filmi açın.</a></video><figcaption>2027’ye özel yayın duyurusu · 60 saniye · 1 Ocak 2027</figcaption></figure>\n</section>'

def layout(path, title, body, desc="", og="paylas-eski-denizli.jpg", cls="", ek_bas="", lang="tr", alternate_path=None):
    album_alt = ingilizce.english_counterpart(path) if lang == "tr" and not alternate_path else None
    alternate_path = alternate_path or album_alt
    full = title if (title == S["baslik"] or path == "/en/") else f"{title} · {S['baslik']}"
    paylas_etiketi = "ARAŞTIRMA DOSYASI" if path.startswith("/arastirma/") and path != "/arastirma/" else ""
    paylas_basligi = f"{paylas_etiketi} · {full}" if paylas_etiketi else full
    desc = desc or S["aciklama"]
    geri = "" if path in ("/", "/en/") else ('<a class="geri-dugme" href="' + ("/en/" if path in ("/en/research/", "/en/albums/", "/en/about/", "/en/search/", "/en/contribute/", "/en/then-and-now/", "/en/historic-names/", "/en/contributors/", "/en/places/", "/en/years/", "/en/films/", "/en/library/", "/en/timeline/", "/en/lost-denizli/", "/en/markets-and-trades/") else "/en/albums/" if path.startswith(("/en/albums/", "/en/photo/")) else "/en/research/" if lang == "en" else "/fotograflar/" if path.startswith("/foto/") else "/") + '" id="geri-dugme" aria-label="Geri" title="Geri">'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg><span>Geri</span></a>')
    tr_path = (alternate_path or ("/arastirma/" if path == "/en/research/" else "/")) if lang == "en" else (path if path == "/arastirma/" else "/")
    en_path = path if lang == "en" else (alternate_path or ("/en/research/" if path == "/arastirma/" else "/en/"))
    nav = "".join(f'<a href="{h}"{" aria-current=page" if path == h else ""}>{t}</a>' for h, t in NAV)
    dil_secici = (
        '<span class="dil-secici" role="group" aria-label="Site dili / Site language">'
        f'<a href="{E(tr_path)}" data-site-dil="tr" lang="tr" hreflang="tr" aria-label="Türkçe"{" aria-current=true" if lang == "tr" else ""}>TR</a>'
        f'<a href="{E(en_path)}" data-site-dil="en" lang="en" hreflang="en" aria-label="English"{" aria-current=true" if lang == "en" else ""}>EN</a></span>'
    )
    PAGES.append(path)
    hreflang = (f'<link rel="alternate" hreflang="tr" href="{ORIGIN}/">\n<link rel="alternate" hreflang="en" href="{ORIGIN}/en/">'
                if path in ("/", "/en/") else "")
    if album_alt:
        hreflang = f'<link rel="alternate" hreflang="tr" href="{ORIGIN}{path}">\n<link rel="alternate" hreflang="en" href="{ORIGIN}{album_alt}">'
    if og.startswith("http"):  # fotoğraf sayfası: fotoğrafın kendisi
        og_meta = f'<meta property="og:image" content="{E(og)}">'
    else:
        og_meta = (f'<meta property="og:image" content="{ORIGIN}/img/{og}?v={ASSET_V}">\n'
                   '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">')
    dokuman = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="format-detection" content="telephone=no, date=no, address=no, email=no">
<title>{E(full)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{ORIGIN}{path}">
{hreflang}
<meta property="og:type" content="website">
<meta property="og:locale" content="{"en_GB" if lang == "en" else "tr_TR"}">
<meta property="og:site_name" content="Eski Denizli">
<meta property="og:title" content="{E(paylas_basligi)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{ORIGIN}{path}">
{og_meta}
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#24364B">
<script>(function(){{try{{if(location.pathname==="/"&&!location.search&&!location.hash&&localStorage.getItem("ed-site-dil")==="en")location.replace("/en/");}}catch(e){{}}document.addEventListener("click",function(e){{var a=e.target.closest("a[data-site-dil]");if(a)try{{localStorage.setItem("ed-site-dil",a.dataset.siteDil)}}catch(e){{}}}});}})()</script>
<script>(function(){{var t,y;try{{t=localStorage.getItem("tema");y=localStorage.getItem("yazi")}}catch(e){{}}if(t!=="koyu"&&t!=="acik")t=matchMedia("(prefers-color-scheme: dark)").matches?"koyu":"acik";document.documentElement.dataset.tema=t;if(y==="buyuk")document.documentElement.dataset.yazi="buyuk"}})()</script>
<link rel="icon" href="/img/favicon.png?v={ASSET_V}" type="image/png">
<link rel="apple-touch-icon" href="/img/simge-180.png?v={ASSET_V}">
<link rel="manifest" href="/site.webmanifest">
<link rel="alternate" type="application/rss+xml" title="Eski Denizli · Yeni eklenenler" href="/rss.xml">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Eski Denizli">

<link rel="stylesheet" href="/assets/fonts/fonts.css?v={ASSET_V}">
<link rel="stylesheet" href="/assets/site.css?v={ASSET_V}">
<link rel="stylesheet" href="/assets/zaman.css?v={ASSET_V}">
<link rel="stylesheet" href="/assets/palet-v9.css">
{ek_bas}
</head>
<body class="{cls}">
<a class="atla" href="#icerik">İçeriğe geç</a>
<header class="ust">
  <div class="ust-ic">
    <div class="ust-araclar"><button type="button" class="tema paylas-dugme" id="paylas-dugme" data-paylas-etiketi="{E(paylas_etiketi)}" aria-label="Bu sayfayı paylaş" title="Paylaş"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V4M8 8l4-4 4 4"/><path d="M7 11H6a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-6a2 2 0 0 0-2-2h-1"/></svg></button><button type="button" class="tema yazi-dugme" id="yazi-dugme" aria-pressed="false" aria-label="Yazıları büyüt" title="Yazıları büyüt"><span aria-hidden="true">A<small>A</small></span></button><a class="tema" href="/ara/" aria-label="Arşivde ara" title="Arşivde ara">{IC['ara']}</a>
    <button type="button" class="tema" id="tema" aria-label="Karanlık oda / gün ışığı görünümü" title="Görünümü değiştir">{IC['ay']}{IC['gunes']}</button>
    <button type="button" class="menu-dugme" id="menu-dugme" aria-expanded="false" aria-controls="tum-menu"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><span>Menü</span></button></div>
    {geri}<a class="marka" href="/"><img src="/img/logo-objektif-128.webp?v={ASSET_V}" srcset="/img/logo-objektif-128.webp?v={ASSET_V} 1x, /img/logo-objektif-256.webp?v={ASSET_V} 2x" alt="" width="56" height="56"><span>Eski Denizli</span></a>
    <nav class="menu" aria-label="Ana menü">{dil_secici}{nav}</nav>
  </div>
  <div class="tum-menu" id="tum-menu" hidden>
    <nav class="tum-menu-ic" aria-label="Bütün sayfalar">
      <div><p class="kucuk-baslik">Arşiv</p><ul><li><a href="/fotograflar/">Fotoğraf albümü</a></li><li><a href="/mekanlar/">Mekânlar ve harita</a></li><li><a href="/yillar/">Yıllara göre</a></li><li><a href="/eski-ve-yeni/">Eski ve yeni</a></li><li><a href="/yeni/">Yeni eklenenler</a></li><li><a href="/ara/">Arşivde ara</a></li></ul></div>
      <div><p class="kucuk-baslik">Şehrin hafızası</p><ul><li><a href="/kaybolan-denizli/">Kaybolan Denizli</a></li><li><a href="/zaman-cizelgesi/">Zaman çizelgesi</a></li><li><a href="/eski-adlar/">Eski adlar</a></li><li><a href="/carsi-ve-esnaf/">Çarşı ve esnaf</a></li><li><a href="/arastirma/">Araştırma dosyaları</a></li></ul></div>
      <div><p class="kucuk-baslik">Okuyun, izleyin</p><ul><li><a href="/kitaplik/">Kitaplık</a></li><li><a href="/kitaplik/#kitabimiz">Fotoğraf kitabımız (hazırlanıyor)</a></li><li><a href="/kitaplik/#yayinlarimiz">Mustafa Ünal’ın kitapları</a></li><li><a href="/videolar/">Videolar</a></li><li><a href="/vekiller/">Denizli’nin vekilleri</a></li><li><a href="/sehit-bilgi-kapisi/">Denizli Şehit Bilgi Kapısı</a></li></ul></div>
      <div><p class="kucuk-baslik">Katılın</p><ul><li><a href="/gonder/">Fotoğraf gönderin</a></li><li><a href="/taniyor-musunuz/">Tanıyor musunuz?</a></li><li><a href="/katkilar/">Katkıda bulunanlar</a></li><li><a href="{L['facebook']}" rel="noopener">Facebook sayfası</a></li><li><a href="{L['grup']}" rel="noopener">Facebook grubu</a></li><li><a href="/kunye/">Künye ve haklar</a></li><li><a href="/en/" lang="en" hreflang="en">English</a></li></ul></div>
    </nav>
  </div>
</header>
<main id="icerik">
{DIJITAL_KITAP_2027 if path == "/" else ""}
{HAFIZA_YILBASI_2027 if path == "/" else ""}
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
      <ul><li><a href="/">Ana sayfa</a></li><li><a href="/fotograflar/">Fotoğraf albümü</a></li><li><a href="/sehit-bilgi-kapisi/">Denizli Şehit Bilgi Kapısı</a></li><li><a href="/mekanlar/">Mekânlar ve harita</a></li><li><a href="/yillar/">Yıllara göre</a></li><li><a href="/eski-ve-yeni/">Eski ve yeni</a></li><li><a href="/kaybolan-denizli/">Kaybolan Denizli</a></li><li><a href="/zaman-cizelgesi/">Zaman çizelgesi</a></li><li><a href="/eski-adlar/">Eski adlar</a></li><li><a href="/carsi-ve-esnaf/">Çarşı ve esnaf</a></li><li><a href="/arastirma/">Araştırma dosyaları</a></li><li><a href="/taniyor-musunuz/">Tanıyor musunuz?</a></li><li><a href="/katkilar/">Katkıda bulunanlar</a></li><li><a href="/vekiller/">Denizli’nin vekilleri</a></li><li><a href="/kitaplik/">Kitaplık</a></li><li><a href="/yeni/">Yeni eklenenler</a></li><li><a href="/videolar/">Videolar</a></li><li><a href="/en/" lang="en" hreflang="en">English</a></li><li><a href="/gonder/">Fotoğraf gönderin</a></li><li><a href="/kunye/">Künye, haklar ve kaldırma talebi</a></li></ul>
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
    <form class="hizli-bilgi" novalidate>
      <label for="hb-metin">Bu fotoğraf hakkında ne biliyorsunuz?</label>
      <textarea id="hb-metin" name="metin" rows="2" maxlength="2000" placeholder="Yer, yıl, içindekiler… Bir cümle yeter."></textarea>
      <div class="hb-alt"><input name="ad" maxlength="120" autocomplete="name" placeholder="Adınız (isteğe bağlı)" aria-label="Adınız"><button class="dugme" type="submit">Gönder</button></div>
      <p class="hb-durum" role="status" aria-live="polite"></p>
    </form>
    <p class="kucuk"><a class="sayfa-link" href="/" hidden>Fotoğrafın sayfası ve paylaşım →</a></p>
  </div>
</dialog>
<script src="/assets/site.js?v={ASSET_V}" defer></script>
</body>
</html>
"""

    if lang != "en":
        return dokuman
    # İngilizce sayfalarda menü ve altbilgideki dil bağlantısı Türkçe sürüme gider
    dokuman = dokuman.replace('<a href="/en/" lang="en" hreflang="en">English</a>', f'<a href="{E(tr_path)}" data-site-dil="tr" lang="tr" hreflang="tr">Türkçe</a>')
    ust, sep1, rest = dokuman.partition('<main id="icerik">')
    asil, sep2, alt = rest.partition("</main>")
    return _english_chrome(ust) + sep1 + asil + sep2 + _english_chrome(alt)


def _english_chrome(markup):
    ceviri = {
        "İçeriğe geç": "Skip to content",
        "Site dili / Site language": "Site language",
        "Acıpayam’ın ortak hafızası: kitaplar, köyler, sözlü tarih": "Acıpayam’s shared memory: books, villages and oral history",
        "Mustafa Ünal: yazılar, kitaplar, fotoğraflar": "Mustafa Ünal: writing, books and photographs",
        "Bu sayfayı paylaş": "Share this page",
        "Paylaş": "Share",
        "Yazıları büyüt": "Increase text size",
        "Arşivde ara": "Search photographs",
        "Karanlık oda / gün ışığı görünümü": "Dark or light mode",
        "Görünümü değiştir": "Change appearance",
        "Menü": "Menu",
        "Ana menü": "Main navigation",
        "Bütün sayfalar": "All pages",
        "Geri": "Back",
        "Albüm": "Albums",
        "Mekânlar": "Places",
        "Yıllar": "Years",
        "Eski ve yeni": "Then and now",
        "Araştırma": "Research",
        "Kitaplık": "Library",
        "Videolar": "Films",
        "Arşiv": "Archive",
        "Fotoğraf albümü": "Photo albums",
        "Mekânlar ve harita": "Places and map",
        "Yıllara göre": "By decade",
        "Yeni eklenenler": "Recent additions",
        "Şehrin hafızası": "Memory of the city",
        "Kaybolan Denizli": "Lost Denizli",
        "Zaman çizelgesi": "Timeline",
        "Eski adlar": "Historic names",
        "Çarşı ve esnaf": "Markets and trades",
        "Araştırma dosyaları": "Research files",
        "Okuyun, izleyin": "Read and watch",
        "Fotoğraf kitabımız (hazırlanıyor)": "Our photo book (in preparation)",
        "Mustafa Ünal’ın kitapları": "Mustafa Ünal’s books",
        "Denizli’nin vekilleri": "Denizli’s members of parliament (TR)",
        "Denizli Şehit Bilgi Kapısı": "Denizli memorial records",
        "Katılın": "Take part",
        "Fotoğraf gönderin": "Share a photograph",
        "Tanıyor musunuz?": "Do you recognise it?",
        "Katkıda bulunanlar": "Contributors",
        "Facebook sayfası": "Facebook page",
        "Facebook grubu": "Facebook group",
        "Künye ve haklar": "Credits and rights",
        "Künye, haklar ve kaldırma talebi": "Credits, rights and photo removal",
        "Ana sayfa": "Home",
        "Sayfalar": "Pages",
        "Kardeş siteler": "Sister sites",
        "Denizli’nin eski fotoğraflarını, şehrin insanlarıyla birlikte topluyor, saklıyor ve paylaşıyoruz.": "We collect, preserve and share historical photographs of Denizli with the people of the city.",
        "Fotoğrafların hakları sahiplerine aittir; kullanmak isterseniz bize yazın.": "Photographs belong to their rights holders. Please contact us before reusing an image.",
        "Fotoğraf": "Photograph",
        "Kapat": "Close",
        "Önceki fotoğraf": "Previous photograph",
        "Sonraki fotoğraf": "Next photograph",
        "Bu fotoğraf hakkında ne biliyorsunuz?": "What do you know about this photograph?",
        "Yer, yıl, içindekiler… Bir cümle yeter.": "Place, year, people… A sentence is enough.",
        "Adınız (isteğe bağlı)": "Your name (optional)",
        "Adınız": "Your name",
        "Gönder": "Send",
        "Fotoğrafın sayfası ve paylaşım →": "Photo page and sharing →",
    }
    for old, new in ceviri.items():
        markup = (markup.replace(">" + old + "<", ">" + new + "<")
                       .replace('="' + old + '"', '="' + new + '"'))
    markup = markup.replace('href="/arastirma/">Research', 'href="/en/research/">Research')
    markup = markup.replace('href="/arastirma/" aria-current=page>Research', 'href="/en/research/" aria-current=page>Research')
    if 'href="/en/research/" data-site-dil="en"' in markup:
        markup = markup.replace('href="/en/research/">Research<', 'href="/en/research/" aria-current="page">Research<')
    markup = markup.replace('href="/fotograflar/">Albums<', 'href="/en/albums/">Albums<')
    markup = markup.replace('href="/fotograflar/">Photo albums<', 'href="/en/albums/">Photo albums<')
    markup = markup.replace('href="/kunye/">Credits', 'href="/en/about/">Credits')
    if 'href="/en/albums/" data-site-dil="en"' in markup:
        markup = markup.replace('href="/en/albums/">Albums<', 'href="/en/albums/" aria-current="page">Albums<')
    markup = markup.replace('class="marka" href="/"', 'class="marka" href="/en/"')
    markup = markup.replace('href="/">Home<', 'href="/en/">Home<')
    for tr, en in (("/ara/", "/en/search/"), ("/gonder/", "/en/contribute/"),
                   ("/yeni/", "/en/recent/"), ("/taniyor-musunuz/", "/en/identify/"), ("/sehit-bilgi-kapisi/", "/en/memorial/"),
                   ("/mekanlar/", "/en/places/"), ("/yillar/", "/en/years/"), ("/videolar/", "/en/films/"),
                   ("/kitaplik/", "/en/library/"), ("/zaman-cizelgesi/", "/en/timeline/"),
                   ("/kaybolan-denizli/", "/en/lost-denizli/"), ("/carsi-ve-esnaf/", "/en/markets-and-trades/"), ("/kitaplik/#yayinlarimiz", "/en/library/#yayinlarimiz"),
                   ("/kitaplik/#kitabimiz", "/en/library/#kitabimiz"),
                   ("/eski-ve-yeni/", "/en/then-and-now/"),
                   ("/eski-adlar/", "/en/historic-names/"), ("/katkilar/", "/en/contributors/")):
        markup = re.sub(r'href="' + re.escape(tr) + r'"(?! data-site-dil="tr")', 'href="' + en + '"', markup)
    return markup.replace(" · Fotoğrafların hakları sahiplerine aittir; kullanmak isterseniz bize yazın.", " · Photographs belong to their rights holders. Please contact us before reusing an image.")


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
    <p class="dosya">Katkı</p>
    <h2 id="gonder-b">Çekmecede bir fotoğraf mı var?</h2>
    <p>Eski bir aile albümü, bir düğün, bir okul fotoğrafı, bir dükkân önü… Telefonla çekip gönderin; şehrin hafızasına sizin adınızla ekleyelim.</p>
    <ol class="adim">
      <li><b>Fotoğrafı çekin</b><span>Düz bir yere koyup gölgesiz, tam karşıdan.</span></li>
      <li><b>Bildiklerinizi yazın</b><span>Yer, yıl, içindekiler. Bilmediğiniz yer kalsın, topluluk tamamlar.</span></li>
      <li><b>Gönderin</b><span>Buradan “Siteden gönderin” düğmesiyle; isterseniz WhatsApp’tan.</span></li>
    </ol>
    <p class="dugmeler">
      <a class="dugme" href="/gonder/">Siteden gönderin</a>
      <a class="dugme dugme-wa" href="{L['whatsapp']}" rel="noopener" target="_blank">{IC['wa']}<span>WhatsApp’tan gönderin</span></a>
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




def onyil_yolu(d):
    return "1900-oncesi" if d < 1900 else "1990-sonrasi" if d >= 1990 else f"{d}ler"


def build_gonder():
    """/gonder/: siteden fotoğraf gönderme formu (functions/api/gonder.js'e yükler)."""
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Katkı</p>
  <h1>Fotoğraf <em>gönderin</em></h1>
  <p class="giris">Evinizdeki eski bir fotoğrafı telefonla çekip buradan gönderin. Bildiklerinizi de yazın; fotoğrafı adınızla arşive ekleyelim.</p>
</header>
<section class="bolum ust-yok">
<form class="gonder-form" id="gform" novalidate>
  <div class="gf-foto">
    <label class="gf-sec" for="gf-dosya"><b>Fotoğraf seçin</b><span>En fazla 6 fotoğraf. Telefonda “Fotoğraf Arşivi” ya da “Fotoğraf Çek” seçebilirsiniz.</span></label>
    <input id="gf-dosya" name="foto" type="file" accept="image/*" multiple required>
    <div class="gf-onizleme" id="gf-onizleme" aria-live="polite"></div>
  </div>
  <label>Adınız soyadınız<input name="ad" autocomplete="name" maxlength="120" placeholder="Fotoğrafın altına bu adla yazılır"></label>
  <label>Telefon ya da e-posta <small>(isteğe bağlı; yalnız size soru sormak için, yayımlanmaz)</small><input name="iletisim" maxlength="120" inputmode="email"></label>
  <label>Fotoğraf nerede çekilmiş?<input name="yer" maxlength="300" placeholder="Örn. Delikliçınar, Acıpayam’da bir düğün"></label>
  <label>Hangi yıl ya da yıllar?<input name="yil" maxlength="80" placeholder="Örn. 1965 ya da 1960’lar"></label>
  <label>Fotoğrafta kimler var?<textarea name="kisiler" rows="3" maxlength="1500" placeholder="Soldan sağa bildiğiniz kadarıyla"></textarea></label>
  <label>Eklemek istedikleriniz<textarea name="not" rows="3" maxlength="3000"></textarea></label>
  <label class="gf-tuzak" aria-hidden="true">Web siteniz<input name="web_sitesi" tabindex="-1" autocomplete="off"></label>
  <label class="gf-izin"><input type="checkbox" name="izin" value="evet" checked> Fotoğrafın adımla Eski Denizli arşivinde ve sayfalarında yayımlanmasına izin veriyorum.</label>
  <p class="dugmeler"><button class="dugme" type="submit" id="gf-gonder">Gönder</button></p>
  <p class="gf-durum" id="gf-durum" role="status" aria-live="polite"></p>
</form>
<div class="gf-tamam" id="gf-tamam" hidden><h2>Teşekkürler!</h2><p>Fotoğrafınız bize ulaştı. İnceleyip açıklamasıyla birlikte arşive ekleyeceğiz; eklenince <a href="/yeni/">Yeni eklenenler</a> sayfasında görünür.</p>
  <p class="dugmeler"><a class="dugme dugme-cizgi" href="/gonder/">Bir fotoğraf daha gönderin</a></p></div>
<p class="kucuk">Göndermekte zorlanırsanız <a href="{L['whatsapp']}" rel="noopener" target="_blank">WhatsApp’tan</a> da gönderebilirsiniz.</p>
</section>"""
    write("/gonder/", layout("/gonder/", "Fotoğraf gönderin", body, desc="Eski Denizli arşivine fotoğraf gönderin: telefonla çekin, bildiklerinizi yazın, adınızla ekleyelim.", cls="gonder-s"))


@__import__("functools").lru_cache(maxsize=None)
def _bos_gorunum(fid):
    """Fotoğrafın arka yüzü ya da boş kâğıt gibi neredeyse tek renk görüntüler (küçük görselin gri tonu çok az değişiyor)."""
    q = OUT / "medya" / "k" / f"{fid}.webp"
    if not q.exists():
        return False
    from PIL import Image, ImageStat
    try:
        with Image.open(q) as im:
            return ImageStat.Stat(im.convert("L")).stddev[0] < 25
    except Exception:
        return False


def yeni_girenler(n):
    """Ana sayfadaki 'Arşive yeni girenler': en yeni fotoğraflar; arka yüzler, boş kâğıtlar ve aynı açıklamanın tekrarı gösterilmez.
    Fotoğraflar arşivde kalır, yalnızca bu şeritte yer almaz."""
    out, gorulen = [], set()
    for f, a in sorted(TEKIL, key=lambda x: int(x[0]["no"]), reverse=True):
        ilk = (f["a"] or "").split("\n")[0].strip()
        anahtar = re.sub(r"\W+", " ", ilk.casefold()).strip()
        if re.search(r"arka y[üu]z|reverse side", ilk, re.I) or _bos_gorunum(f["id"]):
            continue
        if anahtar in gorulen:
            continue
        gorulen.add(anahtar)
        out.append((f, a))
        if len(out) == n:
            break
    return out


def build_home():
    """Ana sayfa: 'zaman cetveli'. Dev yıl rakamının içinde o yılın fotoğrafı; altında onyıllara göre fotoğraf sayısı."""
    import hashlib
    say, aday = {}, {}
    for f, a in TEKIL:
        y = mekan.yil(f["a"])
        if not y or y < 1880 or y > 1999:
            continue
        d = y // 10 * 10
        say[d] = say.get(d, 0) + 1
        if 12 <= len(f["a"]) <= 150 and f["w"] >= 800 and 1.15 <= f["w"] / f["h"] <= 1.9:
            aday.setdefault(d, []).append([f["no"], f["id"], f["a"].split("\n")[0].strip(), y, a["ad"]])
    for d in aday:
        aday[d].sort(key=lambda x: hashlib.md5(x[1].encode()).hexdigest())
    (OUT / "veri").mkdir(parents=True, exist_ok=True)
    (OUT / "veri" / "onyillar.json").write_text(json.dumps(aday, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    enbuyuk = max(say.values())
    kap = lambda a: next((f for f in a["foto"] if f["w"] >= f["h"]), a["foto"][0])["id"]  # noqa: E731
    dizin = "".join(f'<li><a href="/fotograflar/{a["slug"]}/"><img src="{MEDYA}/k/{kap(a)}.webp" alt="" loading="lazy" width="56" height="56">'
                    f'<span class="ad">{E(a["ad"])}</span><span class="n">{len(a["foto"])}</span></a></li>' for a in ALB if a["slug"] in VITRIN)
    sayfali, _ = mekan.topla(ALB, json.loads((DATA / "mekanlar.json").read_text(encoding="utf-8")))
    yerler = "".join(f'<li><a href="/mekan/{m["slug"]}/">{E(m["ad"])}<span>{len(F)}</span></a></li>' for m, F in sayfali if m["tur"] != "ilce")
    sh = S["sehit"]
    cetvel = "".join(
        f'<li><a href="/yillar/{onyil_yolu(d)}/" aria-label="{d}’ler: {say[d]} fotoğraf">'
        f'<span class="ty-yil">{d}</span><span class="ty-ek">’{"ler" if (d // 10) % 10 in (0, 2, 5, 7, 8) else "lar"}</span>'
        f'<span class="ty-adet">{say[d]}</span></a></li>' for i, d in enumerate(sorted(say)))
    import random as _r
    def _vitrin_alb():
        out = []
        for a in ALB:
            ac = re.sub(r"\s+", " ", (a.get("aciklama") or "").split("Alıntı")[0].split("Fotoğraf alıntısı")[0]).strip()
            if len(a["foto"]) < 6 or len(ac) < 30:
                continue
            if len(ac) > 260:
                ac = ac[:260].rsplit(" ", 1)[0].rstrip(",;:") + "…"
            dolu = [f for f in a["foto"] if not _bos_gorunum(f["id"])] or a["foto"]  # arka yüz ve boş kâğıtlar kolaja girmez
            yatay = [f for f in dolu if f["w"] >= f["h"]] or dolu
            sec = [yatay[i * len(yatay) // 4]["id"] for i in range(4)] if len(yatay) >= 4 else [f["id"] for f in yatay[:4]]
            out.append({"s": a["slug"], "a": a["ad"], "t": ac, "n": len(a["foto"]), "f": sec})
        return out
    VA = _vitrin_alb()
    va0 = VA[0]  # JavaScript olmadan açılan sayfa için
    def _va_html(v):
        k = "".join(f'<img src="{MEDYA}/k/{i}.webp" alt="" loading="lazy">' for i in v["f"])
        return (f'<a class="va-kolaj" href="/fotograflar/{v["s"]}/" data-va-link tabindex="-1" aria-hidden="true">{k}</a>'
                f'<div class="va-yazi"><h3><a href="/fotograflar/{v["s"]}/" data-va-link data-va-ad>{E(v["a"])}</a></h3>'
                f'<p class="va-t" data-va-t>{E(v["t"])}</p><p class="dugmeler"><a class="dugme" href="/fotograflar/{v["s"]}/" data-va-link><span><span data-va-n>{v["n"]}</span> fotoğrafı görün</span></a>'
                f'</p></div>')
    vitrin_alb = (f'<section class="va" aria-labelledby="va-b" data-va><header class="va-bas"><h2 id="va-b">Arşivden bir albüm</h2>'
                  f'<p>Sayfayı her yenilediğinizde arşivden farklı bir albüm görün.</p></header>{_va_html(va0)}'
                  f'<script type="application/json" id="va-veri">{json.dumps(VA, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")}</script></section>')
    _ay = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
    _gun = "Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar".split()
    from datetime import datetime
    from zoneinfo import ZoneInfo
    _b = datetime.now(ZoneInfo("Europe/Istanbul")).date()
    GZ_TARIH, GZ_YIL = f"{_b.day} {_ay[_b.month-1]} {_b.year} {_gun[_b.weekday()]}", _b.year - 2014 + (1 if (_b.month, _b.day) >= (11, 2) else 0)
    GZ_SAYI = (_b - date(2014, 11, 2)).days + 1
    _f = {f["no"]: f for f, _ in TEKIL}
    GM = [{"no": no, "id": _f[no]["id"], "w": _f[no]["w"], "h": _f[no]["h"], "b": bas, "k": k, "a": (_f[no]["a"] or bas).split("\n")[0]}
          for no, bas, k in J("manset.json") if no in _f]
    gm = GM[(_b - date(2026, 1, 1)).days % len(GM)]
    gz_edit_path = DATA / "gazete-editoryal.json"
    gz_edit = J(gz_edit_path.name) if gz_edit_path.is_file() else {}
    # Published daily newspaper is authoritative; use editorial selection before export,
    # and keep the historic rotation only as fallback for days without a selected issue.
    gm_by_no = {f["no"]: f for f in GM}
    def gz_foto_sec(no, baslik=None, altyazi=None):
        n = re.search(r"\d+", str(no or ""))
        no = n.group().zfill(4) if n else ""
        f = _f.get(no)
        if not f:
            return None
        aday = gm_by_no.get(no, {})
        aciklama = (f["a"] or "").split("\n")[0].strip()
        baslik = baslik or aday.get("b") or aciklama or "Günün fotoğrafı"
        return {"no": no, "id": f["id"], "w": f["w"], "h": f["h"],
                "b": baslik, "k": altyazi or aday.get("k") or aciklama, "a": aciklama or baslik}

    for gun, edit in gz_edit.items():
        secim = gz_foto_sec(edit.get("no"), edit.get("baslik"), edit.get("altyazi"))
        if secim:
            edit["foto"] = secim
    for kayit in manset_arsiv_kayitlari():
        secim = gz_foto_sec(kayit.get("no"), kayit.get("baslik"), kayit.get("alt"))
        if not secim:
            continue
        edit = gz_edit.setdefault(kayit["gun"], {})
        edit.update({"no": secim["no"], "foto": secim})
        for kaynak, hedef in (("alt", "altyazi"), ("surmanset", "surmanset"), ("denizli_agzi", "agiz")):
            if kayit.get(kaynak):
                edit[hedef] = kayit[kaynak]
    gz_b = gz_edit.get(_b.isoformat(), {})
    gm = gz_b.get("foto") or gm
    gz_b = gz_b if gz_b.get("no") == gm["no"] else {"agiz": gz_b.get("agiz")}
    gz_sur = gz_b.get("surmanset", "")
    gz_altyazi = gz_b.get("altyazi") or gm["k"]
    gz_agiz = gz_b.get("agiz") or {}
    gz_agiz_url = gz_agiz.get("url", "")
    gz_agiz_ok = all(gz_agiz.get(k) for k in ("kelime", "anlam", "kaynak")) and gz_agiz_url.startswith("https://")
    gz_agiz_yore = f' ({gz_agiz["yore"]})' if gz_agiz.get("yore") else ""
    gz_agiz_ornek = gz_agiz.get("ornek", "")
    gz_agiz_ornek_url = gz_agiz.get("ornek_url", "")
    gz_ornek_ok = gz_agiz_ok and gz_agiz_ornek and gz_agiz_ornek_url.startswith("https://")

    gz_edit_json = json.dumps(gz_edit, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    _bilmece_alb = {"manzara-ve-mimari", "bayram-toren-secim", "otomobil-otobus-kamyon", "gundelik-hayat", "cemiyet-ve-ticaret", "yakin-zaman",
                    "acipayam-ve-cameli", "babadag", "cal-baklan-bekilli", "civril", "tavas-kale-beyagac", "buldan-ve-guney", "okul-hatiralari"}
    _zd = J("sehir.json")["zaman"]
    GZ_EK = {
        "takvim": [[a, g, y, no, _f[no]["id"], t] for a, g, y, no, t in J("takvim.json") if no in _f],
        "zaman": [[x["yil"], x["baslik"], x["not"], x["foto"][0], _f[x["foto"][0]]["id"]] for x in _zd if x["foto"] and x["foto"][0] in _f],
        "bilmece": [[f["no"], f["id"], (f["a"] or "").split("\n")[0][:110]] for f, a in TEKIL if a["slug"] in _bilmece_alb and f["w"] >= f["h"] * 1.2 and not sayfalar.yil_belli(f, a)],
        "medya": MEDYA,
    }
    _ey = [c for c in J("eski-yeni.json") if c.get("id") in {f["id"] for f, _ in TEKIL}]
    _eyno = {f["id"]: f["no"] for f, _ in TEKIL}
    EY_L = [{"id": c["id"], "no": _eyno[c["id"]], "b": c["baslik"], "w": c["w"], "h": c["h"]} for c in _ey]
    _e0 = EY_L[(_b - date(2026, 1, 1)).days % len(EY_L)] if EY_L else None
    EY_ANA = "" if not _e0 else f"""<section class="ana-blok ey-ana" aria-labelledby="ey-baslik" data-ey-ana>
  <div class="ar-ana-bas"><h2 id="ey-baslik">Aynı yer, iki zaman</h2><a href="/eski-ve-yeni/">Hepsi →</a></div>
  <p>Ortadaki çizgiyi parmağınızla sağa sola kaydırın: bir yanda eski Denizli, öbür yanda bugünü.</p>
  <figure class="ey" style="--oran:{_e0['w']}/{_e0['h']}">
    <div class="ey-alan">
      <img src="{MEDYA}/ey/{_e0['id']}-y.jpg" alt="Bugün: {E(_e0['b'])}" loading="lazy" width="{_e0['w']}" height="{_e0['h']}" data-ey-y>
      <img class="ey-eski" src="{MEDYA}/ey/{_e0['id']}-e.jpg" alt="Eskiden: {E(_e0['b'])}" loading="lazy" width="{_e0['w']}" height="{_e0['h']}" data-ey-e>
      <span class="ey-cizgi" aria-hidden="true"></span>
      <span class="ey-etiket ey-e" aria-hidden="true">Eskiden</span><span class="ey-etiket ey-y" aria-hidden="true">Bugün</span>
      <input type="range" min="0" max="100" value="50" aria-label="Eski ve yeni arasında kaydırın">
    </div>
    <figcaption><b data-ey-b>{E(_e0['b'])}</b><a href="/foto/{_e0['no']}/" data-ey-link>Fotoğraf No. {_e0['no']}</a></figcaption>
  </figure>
  <script type="application/json" id="ey-veri">{json.dumps(EY_L, ensure_ascii=False, separators=(",", ":"))}</script>
</section>"""
    _kisa = lambda t, n=70: t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",;:(") + "…"
    _yeni = yeni_girenler(10)
    YENI_ANA = """<section class="ana-blok yeni-ana" aria-labelledby="yn-baslik">
  <div class="ar-ana-bas"><h2 id="yn-baslik">Arşive yeni girenler</h2><a href="/fotograflar/">Bütün albümler →</a></div>
  <ol class="yn-liste">""" + "".join(
        f'<li><a href="/foto/{f["no"]}/"><img src="{MEDYA}/k/{f["id"]}.webp" alt="" loading="lazy" width="320" height="240">'
        f'<small>No. {f["no"]} · {E(a["ad"].replace(" Eski Fotoğrafları", "").replace(" Eski Fotoğraflar", ""))}</small>'
        f'<span>{E(_kisa((f["a"] or "").split(chr(10))[0] or "Bilgisi bekleniyor"))}</span></a></li>' for f, a in _yeni) + "</ol>\n</section>"
    GZ_YAZI = (ROOT / "static/img/eski-denizli-yazi.svg").read_text(encoding="utf-8").replace("<svg ", '<svg aria-hidden="true" focusable="false" fill="currentColor" ', 1).replace(' role="img" aria-label="Eski Denizli"', "")
    gz_alt = ""
    gz_kose = gz_edit.get(_b.isoformat(), {}).get("alt_kose") or {}
    gz_e = _f.get(gz_kose.get("no"))
    if gz_e and all(gz_kose.get(k) for k in ("eski_baslik", "eski_kunye", "baslik", "metin", "kaynak", "bag")) and re.fullmatch(r"https://[^\s]+", gz_kose.get("url", "")):
        gz_alt = f'''<div class="gz-alt-gundem" data-gz-alt-gundem data-gz-alt-gun="{_b.isoformat()}">
    <section class="gz-alt-arsiv" aria-labelledby="gz-alt-arsiv-baslik">
      <p class="gz-alt-etiket">Arşivden Bugüne</p>
      <h2 id="gz-alt-arsiv-baslik"><a href="/foto/{gz_e["no"]}/" data-gz-alt-eski>{E(gz_kose["eski_baslik"])}</a></h2>
      <a href="/foto/{gz_e["no"]}/"><img src="{MEDYA}/b/{gz_e["id"]}.jpg" width="{gz_e["w"]}" height="{gz_e["h"]}" loading="lazy" alt="{E(gz_kose["eski_baslik"])}" data-gz-alt-foto></a>
      <p data-gz-alt-kunye>No. {gz_e["no"]} · {E(gz_kose["eski_kunye"])}</p>
    </section>
    <section class="gz-alt-haber" aria-labelledby="gz-alt-haber-baslik">
      <p class="gz-alt-etiket">Güncel Haberler</p>
      <h2 id="gz-alt-haber-baslik" data-gz-alt-haber>{E(gz_kose["baslik"])}</h2>
      <p data-gz-alt-metin>{E(gz_kose["metin"])}</p>
      <p><a href="{E(gz_kose["url"])}" data-gz-alt-kaynak>{E(gz_kose["kaynak"])}</a></p>
    </section>
    <p class="gz-alt-bag" data-gz-alt-bag>{E(gz_kose["bag"])}</p>
  </div>'''
    body = f"""<section class="gazete" aria-labelledby="g-ad">
  <div class="gz-bas">
    <div class="gz-kulak"><span>Kuruluşu</span><b>2014</b><span>2 Kasım</span></div>
    <h1 id="g-ad" class="gz-baslik"><span class="gorunmez">Eski Denizli</span>{GZ_YAZI}</h1>
    <div class="gz-kulak"><span>Arşivde</span><b>{nokta(len(TEKIL))}</b><span>fotoğraf</span></div>
  </div>
  <p class="gz-slogan">Denizli’nin ortak hafızası<span class="gz-s2"> · Fotoğraf, hatıra ve havadis</span></p>
  <div class="gz-serit"><span data-gz-tarih>{GZ_TARIH}</span><span class="gz-sayi"><span data-gz-yil>Yıl {GZ_YIL}</span> · <span data-gz-sayi>Sayı {nokta(GZ_SAYI)}</span></span><span class="gz-hava" data-gz-hava hidden></span><span class="gz-www">www.eskidenizli.com</span></div>
  <p class="gz-agiz" data-gz-agiz{"" if gz_agiz_ok else " hidden"}>
    <strong>Denizli Ağzından</strong>
    <span><b data-gz-kelime>{E(gz_agiz.get("kelime", ""))}</b><span data-gz-anlam>{E(": " + gz_agiz.get("anlam", "") + gz_agiz_yore) if gz_agiz_ok else ""}</span></span>
    <a href="{E(gz_agiz_url if gz_agiz_ok else "#")}" data-gz-dil-kaynak title="{E(gz_agiz.get("kaynak", ""))}">Kaynak</a>
    <span class="gz-agiz-ornek" data-gz-ornek-satir{"" if gz_ornek_ok else " hidden"}><span>Örnek:</span> <q data-gz-ornek>{E(gz_agiz_ornek)}</q> <a href="{E(gz_agiz_ornek_url if gz_ornek_ok else "#")}" data-gz-ornek-kaynak>{E(gz_agiz.get("ornek_kaynak", "Örnek cümlenin kaynağı"))}</a></span>

  </p>
  <script type="application/json" id="gz-edit">{gz_edit_json}</script>
  <div class="gz-izgara">
    <div class="gz-sol">
    <figure class="gz-mansat" data-gz-manset>
      <p class="gz-ust-baslik">Günün fotoğrafı · <span data-gz-no>No. {gm["no"]}</span></p>
      <p class="gz-surmanset" data-gz-surmanset{"" if gz_sur else " hidden"}>{E(gz_sur)}</p>
      <h2 class="gz-manset" data-gz-baslik>{E(gm["b"])}</h2>
      <a class="gz-foto" href="/foto/{gm["no"]}/" data-gz-link><img src="{MEDYA}/b/{gm["id"]}.jpg" alt="{E(gm["a"])}" width="{gm["w"]}" height="{gm["h"]}" data-gz-img></a>
      <figcaption class="gz-aciklama"><span data-gz-k>{E(gz_altyazi)}</span></figcaption>
      <p class="dugmeler"><a class="dugme" href="/fotograflar/">Fotoğraf Albümleri</a><a class="dugme dugme-cizgi" href="/gonder/">Fotoğraf Ekleyin</a></p>
      <p class="gz-araclar"><button type="button" data-gz-paylas>Manşeti paylaş</button><button type="button" data-gz-yazdir>Bu sayıyı yazdır</button><a href="/gecmis-sayilar/">Geçmiş sayılar</a><span class="gz-pdurum" role="status" aria-live="polite"></span></p>
      <script type="application/json" id="gz-veri">{json.dumps(GM, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")}</script>
    </figure>
    <section id="tanitim-filmi" aria-labelledby="tanitim-baslik">
      <h2 id="tanitim-baslik">Eski Denizli’yi 90 saniyede keşfet</h2>
      <div class="ed-film-stage" data-film-player>
        <video id="ed-intro-video" lang="tr" preload="none" playsinline webkit-playsinline width="1280" height="720" aria-labelledby="tanitim-baslik" poster="/filmler/eski-denizli-tanitim.jpg">
          <source src="/filmler/eski-denizli-tanitim.mp4" type="video/mp4">
        </video>
        <button type="button" class="ed-film-start" data-film-start aria-controls="ed-intro-video" aria-label="Tanıtım filmini oynat" hidden><span aria-hidden="true">▶</span></button>
      <div class="site-film-buttons" data-film-controls hidden>
        <button type="button" data-film-toggle aria-controls="ed-intro-video" aria-label="Oynat"><span data-film-play-icon><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M8 5v14l11-7z"/></svg></span><span data-film-pause-icon hidden><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M7 5h4v14H7zm6 0h4v14h-4z"/></svg></span></button>
        <input type="range" data-film-seek min="0" max="90" value="0" step="0.1" aria-label="Videoda ilerle" disabled>
        <button type="button" data-film-mute aria-controls="ed-intro-video" aria-label="Sesi kapat"><span data-film-sound-icon><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M3 9h4l5-4v14l-5-4H3zm11-1a4 4 0 010 8v-2a2 2 0 000-4zm2-4a8 8 0 010 16v-2a6 6 0 000-12z"/></svg></span><span data-film-muted-icon hidden><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M3 9h4l5-4v14l-5-4H3zm12 .3 2 2 2-2 1.4 1.4-2 2 2 2L19 16l-2-2-2 2-1.4-1.3 2-2-2-2z"/></svg></span></button>
      </div>
      <button type="button" class="hero-film-full" data-film-full aria-controls="ed-intro-video" aria-label="Tam ekran" title="Tam ekran" hidden><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path d="M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
      <p class="site-film-status" data-film-status role="status" hidden></p>
      </div>
      <noscript><p><a href="/filmler/eski-denizli-tanitim.mp4">Tanıtım filmini izle</a></p></noscript>
    </section>
    <style>{(ASSETS / "ana-tanitim.css").read_text(encoding="utf-8")}</style>
    <script>{(ASSETS / "ana-tanitim.js").read_text(encoding="utf-8")}</script>
    {sehir.dosya_blok({f["no"]: f["id"] for f, a in TEKIL}, MEDYA, E)}
    </div>
    {ana_gecmis_gazeteler(_b)}
    <div class="gz-sag">
    <section class="gz-kutu" data-gz-takvim aria-labelledby="tk-b" hidden>
      <p class="gz-ust-baslik" data-tk-ust>Takvimden bir yaprak</p>
      <h2 id="tk-b" data-tk-baslik></h2>
      <a class="gz-kutu-ic" data-tk-link href="/"><img alt="" data-tk-img loading="lazy" width="120" height="90"><span data-tk-not></span></a>
      <p class="gz-kaynak" data-tk-kaynak hidden>Kaynak: Vikipedi</p>
    </section>
    <section class="gz-kutu gz-bilmece" data-gz-bilmece aria-labelledby="bl-b" hidden>
      <p class="gz-ust-baslik">Okura soru</p>
      <h2 id="bl-b">Bu fotoğraf hangi yıllardan?</h2>
      <a class="gz-bl-foto" data-bl-link href="/"><img alt="Yılı bilinmeyen fotoğraf" data-bl-img loading="lazy"></a>
      <p class="gz-bl-not"><span data-bl-not></span> <b data-bl-no></b></p>
      {sayfalar.yil_kutusu("0000").replace('class="yil-oy"', 'class="yil-oy gz-yil"')}
      <p class="gz-kutu-alt"><a data-bl-yaz href="/">Yerini ya da içindekileri biliyorum</a> <a href="/taniyor-musunuz/">Başka sorular</a></p>
    </section>
    </div>
  </div>
  {gz_alt}
  <script type="application/json" id="gz-ek">{json.dumps(GZ_EK, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")}</script>
</section>
  <section class="ana-blok" id="hatirla-ey-denizli-tanitim" aria-labelledby="hatirla-film-baslik" style="max-width:740px;margin:1.2rem 0 1.8rem;padding:1rem 0">
    <p style="color:#27834e;font-weight:700;margin:0 0 .4rem">YAYINDA · 29 bölüm · 713 sayfa</p>
    <h2 id="hatirla-film-baslik" style="margin:0 0 .65rem">Hatırla Ey Denizli · Kitap tanıtımı</h2>
    <video controls playsinline preload="none" width="1280" height="720" style="display:block;width:100%;height:auto;background:#171b1c;border-radius:.4rem" poster="/img/hatirla-ey-denizli-3b.webp?v=20261224" aria-label="Hatırla Ey Denizli sesli tanıtım videosu"><source src="/filmler/hatirla-ey-denizli-tanitim.mp4" type="video/mp4"></video>
    <p style="margin:.65rem 0"><a href="/kitaplik/#hatirla-ey-denizli">Kitabı oku ve indir →</a></p>
  </section>
{YENI_ANA}
{vitrin_alb}
<section class="ana-blok populer" id="populer" data-medya="{MEDYA}" aria-labelledby="pop-baslik" hidden>
  <h2 id="pop-baslik">Bu hafta en çok bakılanlar</h2>
  <p>Ziyaretçilerin son yedi günde en çok açtığı fotoğraflar.</p>
  {sehir.kart_gezinme("pop-kartlar", "fotoğraf")}
  <div class="pop-liste yatay-kartlar" id="pop-kartlar" tabindex="0" role="group" aria-label="Yatay kaydırılabilir popüler fotoğraflar"></div>
</section>
<style>{(ASSETS / "yatay-kartlar.css").read_text(encoding="utf-8")}</style>
<script>{(ASSETS / "yatay-kartlar.js").read_text(encoding="utf-8")}</script>
{sehir.ana_blok(sehir.veri(DATA), {f["no"]: f["id"] for f, a in TEKIL}, MEDYA, E)}
{kitaplik.ana_yayinlar_html()}
<section class="ana-blok" aria-labelledby="a-baslik">
  <h2 id="a-baslik">Albümler</h2>
  <ul class="dizin">{dizin}</ul>
  <p><a class="ok-link" href="/fotograflar/">{len(ALB)} albümün hepsi</a></p>
</section>
<section class="ana-blok" aria-labelledby="m-baslik">
  <h2 id="m-baslik">Mekânlar</h2>
  <ul class="yer-cip">{yerler}</ul>
  <p><a class="ok-link" href="/mekanlar/">Bütün mekânlar, ilçeler ve harita</a></p>
</section>
<section class="ana-blok ana-iki" aria-labelledby="s-baslik">
  <div>
    <h2 id="s-baslik">{E(sh['baslik'])}</h2>
    <p>{E(sh['lead'])}</p>
  </div>
  <form class="anma-ara" action="/sehit-bilgi-kapisi/" role="search">
    <label for="ana-q">Ad, köy ya da ilçe</label>
    <div><input id="ana-q" name="q" type="search" placeholder="Örneğin Tavas ya da Kızılhisar" autocomplete="off"><button class="dugme" type="submit">Ara</button></div>
  </form>
</section>
<section class="ana-blok ana-defter" aria-labelledby="df-b">
  <div class="defter" data-defter>
      <p class="gz-ust-baslik">Ziyaretçi defteri</p>
      <h2 id="df-b">Okuyucu Mektupları</h2>
      <ol class="df-liste" aria-live="polite"><li class="df-bos">Mesajlar yükleniyor…</li></ol>
      <button type="button" class="df-tumu" data-df-tumu hidden>Bütün mesajlar</button>
      <details class="df-yaz"><summary class="dugme">Deftere yazın</summary>
        <form class="df-form" data-df-form>
          <label>Mesajınız<textarea name="metin" rows="3" maxlength="600" required placeholder="Hatıranız, selamınız, teşekkürünüz…"></textarea></label>
          <div class="df-iki"><label>Adınız <small>(isteğe bağlı)</small><input name="ad" maxlength="40" autocomplete="name"></label>
          <label>Nereden <small>(isteğe bağlı)</small><input name="yer" maxlength="40" placeholder="Denizli, İzmir…"></label></div>
          <label class="tuzak" aria-hidden="true">Web sitesi<input name="web_sitesi" tabindex="-1" autocomplete="off"></label>
          <p class="df-not">Mesajınız hemen yayımlanır. Bağlantı ve kaba söz içeren mesajlar kabul edilmez.</p>
          <p><button type="submit" class="dugme">Gönder</button> <span class="df-durum" role="status"></span></p>
        </form>
      </details>
  </div>
</section>
<section class="ana-blok ana-iki" id="gonder" aria-labelledby="g-baslik">
  <div>
    <h2 id="g-baslik">Çekmecede bir fotoğraf mı var?</h2>
    <p>Evinizde eski bir aile, okul ya da düğün fotoğrafı varsa telefonla çekip bize gönderin. Fotoğrafı, bildiklerinizle birlikte adınızla arşive ekleyelim.</p>
    <p>Fotoğraflarda tanıdığınız biri ya da bir yer varsa <a href="/taniyor-musunuz/">Tanıyor musunuz?</a> sayfasına bakın.</p>
  </div>
  <p class="dugmeler"><a class="dugme" href="/gonder/">Siteden gönderin</a><a class="dugme dugme-wa" href="{L['whatsapp']}" rel="noopener" target="_blank">{IC['wa']}<span>WhatsApp’tan gönderin</span></a>
    <a class="dugme dugme-cizgi" href="{L['grup']}" rel="noopener">Facebook grubu</a></p>
</section>
<p class="ed-film-credit">Tanıtım filmi <span>Müzik:</span> <a href="https://www.scottbuckley.com.au/library/midsommar/">Midsommar</a> · Scott Buckley · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> <span>(kısaltıldı ve miksaj yapıldı)</span></p>"""
    write("/", layout("/", S["baslik"], body, cls="ana"))


MEDYA = os.environ.get("MEDYA", "/medya")
GRUPLAR = [
    ("sehir", "Şehir ve gündelik hayat", "Sokaklar, meydanlar, çarşı, okullar, spor, düğünler, bayramlar."),
    ("ilceler", "İlçeler", "Acıpayam’dan Çivril’e, Denizli’nin ilçelerinden eski fotoğraflar."),
    ("tarih", "Tarih, belge ve basın", "Milli Mücadele, Atatürk, gazete küpürleri, gravürler, kartpostallar."),
    ("koleksiyon", "Özel koleksiyonlar", "Ailelerin, fotoğrafçıların ve araştırmacıların arşivlerinden."),
]
BOS_ALBUM = []  # yönetim panelinde açılmış ama henüz fotoğrafı olmayan albümler
KIRP = {}  # panelden kırpılan fotoğraflar: id → [x, y, en, boy] (döndürülmüş görüntüye göre 0–1 oranları)
DONDUR = {}  # panelden döndürülen fotoğraflar: id → derece (saat yönünde)
SILINEN = set()  # yönetim panelinden silinen fotoğrafların dosya kimlikleri: sitede yayımlanmaz
YONETIM_SILINEN = []  # panelin çöp kutusu için: (no, id, açıklama, eski albüm)


def yonetim_uygula(A):
    """data/yonetim.json: yönetim panelinde yapılan değişiklikler. Asıl veriye dokunmadan üstüne uygulanır;
    böylece her değişiklik geri alınabilir. foto: {no: {a, album, sil}}, album: {slug: {ad, grup, aciklama, kapak, sira}},
    yeni_album: {slug: {ad, grup, aciklama}}, album_sil: [slug] (yalnız boş albüm silinir)."""
    p = DATA / "yonetim.json"
    if not p.exists():
        return
    Y = json.loads(p.read_text(encoding="utf-8"))
    for slug, v in Y.get("yeni_album", {}).items():
        if not any(x["slug"] == slug for x in A):
            A.append({"slug": slug, "ad": v.get("ad", slug), "grup": v.get("grup", "sehir"), "aciklama": v.get("aciklama", ""), "foto": []})
    bul = lambda slug: next((x for x in A if x["slug"] == slug), None)  # noqa: E731
    for no, d in Y.get("foto", {}).items():
        yer = [(x, f) for x in A for f in x["foto"] if f.get("no") == no]
        if not yer:
            continue
        f = yer[0][1]
        if "a" in d:
            for _, g in yer: g["a"] = d["a"]
        for alan in ("yil", "mekan"):
            if alan in d:
                for _, g in yer: g["_" + alan] = d[alan]
        if d.get("dondur") in (90, 180, 270):
            for _, g in yer: g["_dondur"] = d["dondur"]
            if d["dondur"] in (90, 270) and not f.get("_dondu"):
                for _, g in yer: g["w"], g["h"], g["_dondu"] = g["h"], g["w"], True
            DONDUR[f["id"]] = d["dondur"]
        k = d.get("kirp")
        if isinstance(k, list) and len(k) == 4 and all(isinstance(v, (int, float)) for v in k) and 0 < k[2] <= 1 and 0 < k[3] <= 1:
            for _, g in yer:
                g["_kirp"] = k
                if not g.get("_kirpildi"): g["w"], g["h"], g["_kirpildi"] = max(1, round(g["w"] * k[2])), max(1, round(g["h"] * k[3])), True
            KIRP[f["id"]] = k
        if d.get("sil"):
            for x, g in yer: x["foto"].remove(g)
            SILINEN.add(f["id"])
            if d.get("sil") != "kalici":  # kalıcı silinen çöp kutusunda da görünmez
                YONETIM_SILINEN.append((no, f["id"], f["a"], yer[0][0]["slug"]))
        elif d.get("album") and bul(d["album"]) and (len(yer) > 1 or bul(d["album"]) is not yer[0][0]):
            for x, g in yer: x["foto"].remove(g)
            bul(d["album"])["foto"].append(f)
    sira0 = {id(x): i for i, x in enumerate(A)}
    for slug, v in Y.get("album", {}).items():
        x = bul(slug)
        if x:
            for k in ("ad", "grup", "aciklama", "kapak"):
                if v.get(k) not in (None, ""): x[k] = v[k]
            if "sira" in v: x["sira"] = v["sira"]
    for slug in Y.get("album_sil", []):
        x = bul(slug)
        if x and not x["foto"]: A.remove(x)
    A.sort(key=lambda x: x.get("sira", sira0[id(x)]))
    ek_albumleri_uygula(A, Y.get("foto", {}))


def ek_albumleri_uygula(albumler_, duzenlemeler):
    """Ek albümler aynı fotoğraf nesnesini gösterir; sayfa ve numara ana albüme aittir."""
    alb = {a["slug"]: a for a in albumler_}
    yerler = {}
    for a in albumler_:
        for f in a["foto"]:
            if f.get("no"):
                yerler.setdefault(f["no"], []).append((a, f))
    for no, d in duzenlemeler.items():
        hedefler = d.get("ek_albumler")
        yer = yerler.get(no)
        if not isinstance(hedefler, list) or not yer:
            continue
        ana, f = yer[0]
        f["_ana_album"] = ana["slug"]
        for a, g in yer[1:]:
            if a["slug"] != ana["slug"]:
                a["foto"].remove(g)
        for slug in dict.fromkeys(x for x in hedefler if isinstance(x, str)):
            if slug != ana["slug"] and slug in alb:
                alb[slug]["foto"].append(f)


def album_uyelikleri(albumler_):
    uyelikler = {}
    for a in albumler_:
        for f in a["foto"]:
            uyelikler.setdefault(f["no"], []).append((a["slug"], a["ad"]))
    return uyelikler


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
    # panelden onaylanan okur fotoğrafları (data/gelen-onay.json): seçilen albüme, verilmiş numarasıyla eklenir
    sys.path.insert(0, str(ROOT / "tools"))
    import gelen_isle
    okur = {"slug": "okurlardan", "ad": "Okurlardan gelenler", "grup": "sehir", "foto": [],
            "aciklama": "eskidenizli.com/gonder/ sayfasından gönderilen, incelenip yayına alınan fotoğraflar."}
    A.insert(2, okur)
    for r in gelen_isle.kayitlar():
        a = next((x for x in A if x["slug"] == r["album"]), okur)
        w, h = gelen_isle.isle(r)
        a["foto"].append({"id": r["id"], "w": w, "h": h, "t": r["t"], "a": r["a"], "no": r["no"]})
    A = [x for x in A if x["foto"]]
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
    yonetim_uygula(A)
    BOS_ALBUM[:] = [x for x in A if not x["foto"]]  # panelde görünsün, sitede görünmesin
    A = [x for x in A if x["foto"]]
    bp = DATA / "bilgiler-onay.json"  # yönetim panelinden onaylanan okur bilgileri
    if bp.exists():
        no_f = {f.get("no"): f for x in A for f in x["foto"]}
        for b in json.loads(bp.read_text(encoding="utf-8")):
            f = no_f.get(b["no"])
            if f is not None and not any(e.get("metin") == b["metin"] for e in f.get("ek", [])):
                f.setdefault("ek", []).append({"metin": b["metin"], "gonderen": b.get("gonderen", ""), "tarih": b["tarih"]})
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
            if f.get("_ana_album", a["slug"]) == a["slug"] and f["no"] not in gorulen:
                gorulen.add(f["no"]); out.append((f, a))
    return out


TEKIL = tekil(ALB)
ALBUM_UYELIK = album_uyelikleri(ALB)
ETIKET = J("etiketler.json") if (DATA / "etiketler.json").exists() else {}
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
    return (f'<figure class="kare" id="f{f["no"]}"><a class="baski-ac" href="/foto/{f["no"]}/" aria-label="Fotoğraf No. {f["no"]}: {E(alt)}">'
            f'<img src="{MEDYA}/k/{f["id"]}.webp" alt="{E(alt)}" width="{min(420, f["w"]) if f["w"] >= f["h"] else round(420 * f["w"] / f["h"])}" '
            f'height="{round(420 * f["h"] / f["w"]) if f["w"] >= f["h"] else 420}" loading="{yukle}" decoding="async"></a>'
            f'<figcaption><span class="no">No. {f["no"]}</span>{E(kisalt(f["a"])) if f["a"] else "<em>Tanıyor musunuz?</em>"}</figcaption></figure>')


def album_kart(a):
    kapak = next((f for f in a["foto"] if f["no"] == a.get("kapak")), None) or next((f for f in a["foto"] if f["w"] >= f["h"]), a["foto"][0])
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
  <p class="dosya">Albüm</p>
  <h1>Fotoğraf albümü</h1>
  <p class="giris">{len(ALB)} albümde {nokta(toplam)} eski fotoğraf, her birinin altında açıklamasıyla. Tanıdığınız bir yer ya da yüz görürseniz fotoğrafın sayfasından bize yazın; bilginizi adınızla ekleyelim.</p>
  <form class="foto-ara" role="search" onsubmit="return false"><label for="fq">Albümlerde ara</label>
    <div><input id="fq" type="search" placeholder="Örn. Delikliçınar, Denizli Lisesi, 1960, Pamukkale" autocomplete="off"></div></form>
  <p class="sayac" id="fsayac" aria-live="polite"></p>
  <div class="album-sayfa foto-sonuc" id="fsonuc" hidden></div>
  <p class="dugmeler"><a class="dugme" href="/taniyor-musunuz/">Tanınmayı bekleyen fotoğraflar</a> <a class="dugme dugme-cizgi" href="/vekiller/">Denizli’nin vekilleri 1920–2020</a></p>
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
         # açıklaması olmayan fotoğraflar da aranır: görünene göre otomatik etiketleriyle (data/etiketler.json)
         "f": [[f["no"], ALB.index(a), f["id"], f["a"]] + ([] if f["a"] else [", ".join(ETIKET.get(f["id"], []))]) for f, a in TEKIL
               if f["a"] or f["id"] in ETIKET]},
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
  <p class="dosya">{E(sh['ust'])}</p>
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


def manset_arsiv_kayitlari():
    kayitlar = sorted((json.loads(f.read_text(encoding="utf-8")) for f in (DATA / "manset-arsiv").glob("*.json")), key=lambda k: k["gun"], reverse=True) if (DATA / "manset-arsiv").exists() else []
    return [k for k in kayitlar if (STATIC / "manset-arsiv" / (k["gun"] + ".jpg")).exists()]


def manset_medya_surum(k):
    surum = str(k.get("surum", ""))
    return "?v=" + surum if surum.isascii() and surum.isdecimal() else ""


def ana_gecmis_gazeteler(bugun):
    kayitlar = [k for k in manset_arsiv_kayitlari() if k["gun"] <= bugun.isoformat()][:6]
    if not kayitlar:
        return ""
    kartlar = []
    for k in kayitlar:
        gun = k["gun"]
        y, a, g = map(int, gun.split("-"))
        tarih = f"{g} {AY[a - 1]} {y}"
        kapak = f"/manset-arsiv/k/{gun}.webp"
        if not (STATIC / kapak.lstrip("/")).exists():
            kapak = f"/manset-arsiv/{gun}.jpg"
        kartlar.append(f'<li><a href="/gecmis-sayilar/#{gun}"><img src="{kapak}{manset_medya_surum(k)}" alt="{tarih} tarihli Eski Denizli gazete sayfası" loading="lazy" width="150" height="233"><small>{tarih}</small><span>{E(k.get("baslik") or "Gazeteyi aç")}</span></a></li>')
    return f"""<section class="gz-onceki gz-gazete-arsivi" aria-labelledby="on-b">
    <div class="ar-ana-bas"><h2 id="on-b">Önceki sayıların manşetleri</h2><a href="/gecmis-sayilar/">Bütün sayılar →</a></div>
    {sehir.kart_gezinme("onceki-manset-kartlar", "gazete sayfası")}
    <ol id="onceki-manset-kartlar" class="yatay-kartlar" tabindex="0" aria-label="Yatay kaydırılabilir gazete sayfaları">{"".join(kartlar)}</ol>
  </section>"""


def build_gecmis():
    """/gecmis-sayilar/: her sabah paylaşılan gazete sayfalarının arşivi (tools/fb_manset_paylas.py kaydeder)."""
    kayitlar = manset_arsiv_kayitlari()
    if not kayitlar:
        return
    def gun_adi(k):
        y, a, g = map(int, k["gun"].split("-")); return f"{g} {AY[a - 1]} {y}"
    veri = [{"g": k["gun"], "t": k.get("tarih") or gun_adi(k), "s": k.get("sayi", ""), "b": k.get("baslik", ""), "l": k.get("link", ""), "r": manset_medya_surum(k)} for k in kayitlar]
    ilk = kayitlar[0]
    aylar = {}
    for k in kayitlar:
        aylar.setdefault(k["gun"][:7], []).append(k)
    ay_html = ""
    for ay, L in aylar.items():
        y, a = map(int, ay.split("-"))
        pdf = STATIC / "manset-arsiv" / "pdf" / f"{ay}.pdf"
        pdf_l = (f' <a class="gs-pdf" href="/manset-arsiv/pdf/{ay}.pdf" download>Ayın bütün sayıları (PDF)</a>' if pdf.exists() else ' <span class="gs-pdf">Ayın PDF’i ay bitince hazırlanır</span>')
        ogeler = "".join(f'<li><a href="#{k["gun"]}" data-gs-git="{k["gun"]}"><img src="/manset-arsiv/k/{k["gun"]}.webp{manset_medya_surum(k)}" alt="" loading="lazy" width="150" height="233"><span>{int(k["gun"][8:])} {AY[a - 1]}</span></a></li>' for k in L)
        ay_html += f'<section class="gs-ay"><h2>{AY[a - 1]} {y}{pdf_l}</h2><ol class="gs-liste">{ogeler}</ol></section>'
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Gazete arşivi</p>
  <h1>Geçmiş <em>sayılar</em></h1>
  <p class="giris">Eski Denizli her sabah arşivden bir fotoğrafla yeni bir sayı çıkarıyor; o günün havası, gündemi ve fiyatlarıyla. Bütün sayılar burada. İleri geri gezebilir, istediğinizi indirebilirsiniz.</p>
</header>
<section class="bolum ust-yok gs" data-gs>
  <div class="gs-ust">
    <button type="button" class="dugme dugme-cizgi" data-gs-onceki aria-label="Bir önceki gün">‹ Önceki gün</button>
    <p class="gs-bilgi"><b data-gs-tarih>{E(veri[0]["t"])}</b><span data-gs-sayi>{E(veri[0]["s"])}</span></p>
    <button type="button" class="dugme dugme-cizgi" data-gs-sonraki aria-label="Bir sonraki gün">Sonraki gün ›</button>
  </div>
  <figure class="gs-sayfa"><img data-gs-img src="/manset-arsiv/{ilk["gun"]}.jpg{manset_medya_surum(ilk)}" alt="{E(gun_adi(ilk))} tarihli Eski Denizli sayısı" width="1080" height="1680"></figure>
  <p class="gs-alt"><span>Manşet: <b data-gs-manset>{E(veri[0]["b"])}</b></span>
    <a data-gs-foto href="{E(veri[0]["l"])}">Fotoğrafın sayfası</a>
    <a data-gs-indir href="/manset-arsiv/{ilk["gun"]}.jpg{manset_medya_surum(ilk)}" download>Bu sayıyı indir</a></p>
  <script type="application/json" id="gs-veri">{json.dumps(veri, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")}</script>
</section>
<div class="bolum gs-aylar">{ay_html}</div>"""
    write("/gecmis-sayilar/", layout("/gecmis-sayilar/", "Geçmiş sayılar", body, desc="Eski Denizli’nin her sabah çıkan gazete sayfaları: arşivden günün fotoğrafı, tarihte bugün, hava, gündem ve fiyatlarla.", cls="gecmis-s"))


def build_404():
    body = """<header class="sayfa-bas"><p class="dosya">Dosya bulunamadı</p><h1>Bu fotoğraf albümden düşmüş</h1>
<p class="giris">Aradığınız sayfa burada yok. Ana sayfadan devam edebilirsiniz.</p><p class="dugmeler"><a class="dugme" href="/">Ana sayfa</a> <a class="dugme dugme-cizgi" href="/fotograflar/">Albüm</a></p></header>"""
    (OUT / "404.html").write_text(layout("/404", "Sayfa bulunamadı", body), encoding="utf-8")
    PAGES.remove("/404")


GUNUN = []
GORSEL = []  # görsel site haritası: (sayfa, görsel adresi, başlık)


def yardim():
    return {"ALBUM_UYELIK": ALBUM_UYELIK, "SES": J("sesler.json") if (DATA / "sesler.json").exists() else [], "ROOT": ROOT, "TEKIL": TEKIL, "ETIKET": ETIKET, "english_counterpart": ingilizce.english_counterpart, "E": E, "kisalt": kisalt, "MEDYA": MEDYA, "ORIGIN": ORIGIN, "L": L, "S": S, "IC": IC, "AY": AY, "ALB": ALB,
            "paylasim": paylasim, "nokta": nokta, "layout": layout, "write": write, "gonder_kutusu": gonder_kutusu,
            "kare": kare, "PAGES": PAGES, "TEKIL": TEKIL, "TAM": J("tam-boy.json") if (DATA / "tam-boy.json").exists() else {}, "ACP_KOY": J("acipayam-koyler.json") if (DATA / "acipayam-koyler.json").exists() else {}, "GORSEL": GORSEL, "DATA": DATA, "OUT": OUT, "WA_IC": sayfalar.WA_IC}


_TEMIZ_MEDYA = frozenset(J("filigransiz-medya.json"))
_TEMIZ_MEDYA_RE = re.compile(r"/medya/(?:b/[-A-Za-z0-9_]+\.jpg|t/[-A-Za-z0-9_]+\.webp)(?![?A-Za-z0-9_])")


def _temiz_medya_url(match):
    path = match.group()
    return path + "?temiz=1" if path in _TEMIZ_MEDYA else path


def write(path, text):
    p = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(_TEMIZ_MEDYA_RE.sub(_temiz_medya_url, text), encoding="utf-8")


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
    site_js = OUT / "assets" / "site.js"
    site_js.write_text(
        "const temizMedyaYollari = new Set(" + json.dumps(sorted(_TEMIZ_MEDYA), separators=(",", ":")) + ");\n"
        + site_js.read_text(encoding="utf-8"), encoding="utf-8")

    if (ROOT / "medya").exists():
        shutil.copytree(ROOT / "medya", OUT / "medya")
        if DONDUR or KIRP:
            from PIL import Image
            for fid in set(DONDUR) | set(KIRP):  # panelden döndürülen/kırpılanlar: önce saat yönünde çevrilir, sonra kırpılır
                derece, k = DONDUR.get(fid, 0), KIRP.get(fid)
                for q in [x for alt in ("b", "k", "t") for x in (OUT / "medya" / alt).glob(f"{fid}.*")]:
                    im = Image.open(q); im.load()
                    if derece: im = im.rotate(-derece, expand=True)
                    if k:
                        W, Hh = im.size
                        x0, y0 = round(k[0] * W), round(k[1] * Hh)
                        im = im.crop((x0, y0, min(W, x0 + max(8, round(k[2] * W))), min(Hh, y0 + max(8, round(k[3] * Hh)))))
                    im.save(q, **({"quality": 82} if q.suffix == ".jpg" else {"quality": 78}))
        shutil.rmtree(OUT / "medya" / "kitap-pdf", ignore_errors=True)  # kitap henüz yayımlanmıyor: PDF siteye konmaz
        for fid in SILINEN:  # panelden silinen fotoğraf: hiçbir boyutu yayımlanmaz (aslı GitHub geçmişinde durur)
            for alt in ("b", "k", "t"):
                for q in (OUT / "medya" / alt).glob(f"{fid}.*"): q.unlink()
    global GUNUN
    GUNUN = sayfalar.gunun_listesi(ALB)
    (OUT / "veri").mkdir(parents=True, exist_ok=True)
    (OUT / "veri" / "son.json").write_text(json.dumps({"no": max(int(f["no"]) for a in ALB for f in a["foto"])}), encoding="utf-8")
    (OUT / "veri" / "gunun.json").write_text(json.dumps(GUNUN, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    build_home(); build_gonder(); build_gecmis(); build_album(); build_sehit(); build_404(); build_cevrimdisi()
    H = yardim()
    sayfalar.build_eski_yeni(H, J("eski-yeni.json"))
    sayfalar.build_kunye(H)
    sayfalar.build_katkilar(H)
    mekanlar = mekan.build(H)
    arama.build(H, mekanlar)
    H["foto_mekan"] = {}
    for m, F in mekanlar:
        for f, a, y in F:
            H["foto_mekan"].setdefault(f["id"], []).append(m)
    yonetim.build(H, GRUPLAR, YONETIM_SILINEN, BOS_ALBUM, mekan)
    aileler.build(H)
    sehir.build(H)
    arastirma.build(H)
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
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /yonetim/\nDisallow: /gelen/\n\nSitemap: {ORIGIN}/sitemap.xml\nSitemap: {ORIGIN}/sitemap-gorseller.xml\n", encoding="utf-8")
    (OUT / "site.webmanifest").write_text(json.dumps({
        "name": "Eski Denizli", "short_name": "Eski Denizli", "lang": "tr", "start_url": "/", "display": "standalone",
        "background_color": "#F5F0E3", "theme_color": "#F5F0E3",
        "icons": [{"src": f"/img/simge-192.png?v={ASSET_V}", "sizes": "192x192", "type": "image/png"},
                  {"src": f"/img/simge-512.png?v={ASSET_V}", "sizes": "512x512", "type": "image/png"}]}, ensure_ascii=False), encoding="utf-8")
    tekrar = J("tekrarlar.json") if (DATA / "tekrarlar.json").exists() else {}
    (OUT / "_redirects").write_text("".join(f"/foto/{k}/ /foto/{v}/ 301\n/en/photo/{k}/ /en/photo/{v}/ 301\n" for k, v in tekrar.items()), encoding="utf-8")
    (OUT / "_headers").write_text("/sw.js\n  Cache-Control: no-cache\n/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n/img/*\n  Cache-Control: public, max-age=604800\n/veri/*\n  Cache-Control: public, max-age=86400\n/medya/*\n  Cache-Control: public, max-age=2592000\n", encoding="utf-8")
    print("tamam:", len(PAGES), "sayfa")


if __name__ == "__main__":
    main()
