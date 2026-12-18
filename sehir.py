"""eskidenizli.com şehir sayfaları: Kaybolan Denizli, Eski adlar, Zaman çizelgesi, Çarşı ve esnaf.

İçerik data/sehir.json'dan gelir. Oradaki her bilgi fotoğraf açıklamalarından derlenmiştir; yeni bir bilgi eklerken kaynağı
bir fotoğrafın açıklaması ya da onaylı okur bilgisi olmalı.
"""
import json

SAYFALAR = [
    ("kaybolan", "/kaybolan-denizli/", "Kaybolan Denizli", "Yıkılan camiler, hanlar, okullar ve konaklar: artık olmayan Denizli."),
    ("zaman", "/zaman-cizelgesi/", "Zaman çizelgesi", "1250’lerden bugüne şehrin önemli anları, fotoğraflarıyla."),
    ("adlar", "/eski-adlar/", "Eski adlar", "Orkul Parkı, Şeytan Pazarı, Enver Paşa Caddesi… Eski adlar ve bugünkü karşılıkları."),
    ("carsi", "/carsi-ve-esnaf/", "Çarşı ve esnaf", "Sinemalar, pazarlar, oteller, kahveler, demirciler ve fabrikalar."),
]


KAPAK = {"kaybolan": "0211", "zaman": "0756", "adlar": "0293", "carsi": "0619"}


def veri(DATA):
    return json.loads((DATA / "sehir.json").read_text(encoding="utf-8"))


def _bul(H):
    tekrar = json.loads((H["DATA"] / "tekrarlar.json").read_text(encoding="utf-8")) if (H["DATA"] / "tekrarlar.json").exists() else {}
    no_f = {f["no"]: (f, a) for f, a in H["TEKIL"]}
    def bul(nolar):
        out, gor = [], set()
        for n in nolar:
            n = tekrar.get(n, n)
            if n in no_f and n not in gor:
                gor.add(n); out.append(no_f[n])
        return out
    return bul


# Ana sayfa kartları için çizimler (fotoğraf yerine): albümle karışmasın diye
_C = 'class'
ILLUS = {
"kaybolan": """<svg viewBox="0 0 120 120" role="img" aria-label="Eski minare ve yıkık kemer">
<g class="il-m"><path d="M60 14v8"/><path d="M57 12a4 4 0 1 0 5 -4"/><path d="M53 40l7-18 7 18"/><path d="M52 40h16v6H52z"/><path d="M48 46h24"/><path d="M53 52v52M67 52v52"/><path d="M53 64h14M53 78h14M53 92h14"/><path d="M57 58v4M63 70v4M57 84v4"/></g>
<g class="il-m"><path d="M16 104V76a14 14 0 0 1 28 0v6"/><path d="M22 104V78a8 8 0 0 1 16 0v4"/><path d="M44 82l-3 6 4 4-2 12"/></g>
<g class="il-m il-ince"><path d="M80 104v-10l6-4 4 3 5-6 3 17"/><path d="M84 104l2-5 3 2"/></g>
<path d="M8 104h104" class="il-m"/><g class="il-tara"><path d="M18 108l6-4M30 108l6-4M42 108l6-4M74 108l6-4M86 108l6-4M98 108l6-4"/></g>
</svg>""",
"zaman": """<svg viewBox="0 0 120 120" role="img" aria-label="Köstekli cep saati">
<g class="il-m"><circle cx="60" cy="68" r="34"/><circle cx="60" cy="68" r="28"/><path d="M60 34v-6"/><rect x="54" y="20" width="12" height="8" rx="3"/><circle cx="60" cy="14" r="6"/></g>
<path d="M66 14c14-2 26 4 34 14s10 22 6 32" class="il-m il-ince" stroke-dasharray="3 4"/>
<g class="il-m"><path d="M60 68V48"/><path d="M60 68l13 8"/></g><circle cx="60" cy="68" r="3" class="il-dolu"/>
<g class="il-ince il-m"><path d="M60 43v4M60 89v4M35 68h4M81 68h4M42 50l3 3M78 50l-3 3M42 86l3-3M78 86l-3-3"/></g>
<circle cx="60" cy="68" r="34" class="il-vurgu"/>
</svg>""",
"adlar": """<svg viewBox="0 0 120 120" role="img" aria-label="Eski emaye sokak tabelası">
<rect x="12" y="34" width="96" height="46" rx="7" class="il-emaye"/><rect x="17" y="39" width="86" height="36" rx="4" class="il-emaye-ic"/>
<circle cx="20" cy="42" r="1.8" class="il-civi"/><circle cx="100" cy="42" r="1.8" class="il-civi"/><circle cx="20" cy="72" r="1.8" class="il-civi"/><circle cx="100" cy="72" r="1.8" class="il-civi"/>
<text x="60" y="56" class="il-tab-k">ŞEYTAN</text><text x="60" y="69" class="il-tab-k">PAZARI</text>
<path d="M30 80l-4 8M90 80l4 8" class="il-m il-ince"/><path d="M78 36l5 3-2 4 4 2" class="il-pas"/><path d="M24 76l4-3 3 2" class="il-pas"/>
<path d="M60 80v30" class="il-m"/><path d="M48 110h24" class="il-m"/>
</svg>""",
"carsi": """<svg viewBox="0 0 120 120" role="img" aria-label="Eski çarşı terazisi">
<g class="il-m"><path d="M60 22v74"/><circle cx="60" cy="18" r="4"/><path d="M24 34h72"/><path d="M56 30l4-6 4 6"/>
<path d="M24 34l-12 30M24 34l12 30M96 34l-12 30M96 34l12 30"/><path d="M8 64q16 12 32 0z"/><path d="M80 64q16 12 32 0z"/>
<path d="M42 96h36l4 10H38z"/></g>
<g class="il-dolu"><circle cx="18" cy="60" r="4"/><circle cx="26" cy="59" r="4"/><circle cx="22" cy="54" r="4"/></g>
<path d="M90 58h12v6H90zM93 52h6v6h-6z" class="il-dolu"/>
<g class="il-tara"><path d="M44 106l4-8M54 106l4-8M64 106l4-8M74 106l4-8"/></g>
</svg>""",
}


def ana_blok(D, no_id, MEDYA, E):
    """Ana sayfa: kısa, fotoğraflı içindekiler listesi (sepya küçük resim + başlık + tek satır)."""
    def satir(yol, no, ad, alt, ek=""):
        img = f'<img src="{MEDYA}/k/{no_id[no]}.webp" alt="" loading="lazy">' if no in no_id else ""
        return (f'<a class="sh-etiket{ek}" href="{yol}"><span class="sh-yazi"><b>{E(ad)}</b><span>{E(alt)}</span></span>{img}</a>')
    kisa = {"kaybolan": "Yıkılan camiler, hanlar, okullar, konaklar",
            "zaman": "1250’lerden bugüne şehrin önemli anları",
            "adlar": "Orkul Parkı, Şeytan Pazarı ve bugünkü adları",
            "carsi": "Sinemalar, pazarlar, oteller, kahveler"}
    sat = "".join(satir(yol, KAPAK.get(k, ""), ad, kisa.get(k, alt)) for k, yol, ad, alt in SAYFALAR)
    return f"""<section class="ana-blok sehir-blok" aria-labelledby="sh-baslik">
  <h2 id="sh-baslik">Şehrin hafızası</h2>
  <div class="sh-etiketler">{sat}</div>
</section>"""


def dosya_seridi(E, haric=None):
    from arastirma import DOSYALAR
    lnk = " · ".join(f'<a href="{u}">{E(t)}</a>' for u, t, n, a in DOSYALAR if u != haric)
    return f'<p class="ar-serit"><b>Araştırma dosyaları:</b> {lnk} · <a href="/arastirma/">hepsi</a></p>'


def kart_gezinme(kimlik, ad):
    return f"""<div class="ar-ana-gezinme" data-yatay-kontrol hidden>
    <button type="button" data-ar-adim="-1" aria-controls="{kimlik}" aria-label="Önceki {ad}">←</button>
    <span>Kartları yana kaydırın</span>
    <button type="button" data-ar-adim="1" aria-controls="{kimlik}" aria-label="Sonraki {ad}">→</button>
  </div>"""


def dosya_blok(no_id, MEDYA, E):
    from arastirma import DOSYALAR, DOSYA_NUMARALARI, dosya_etiketi, kart_gorseli
    kart = "".join(f'<a class="ar-ana-kart" href="{u}"><img src="{E(src)}" alt="" loading="lazy">'
                   f'<span class="ar-ana-ic"><small>{E(dosya_etiketi(DOSYA_NUMARALARI.get(u)))}</small><b>{E(t)}</b><span>{E(a)}</span></span></a>'
                   for u, t, n, a in reversed(DOSYALAR)
                   if (src := kart_gorseli(n, lambda k: f"{MEDYA}/k/{no_id[k]}.webp" if k in no_id else None)))
    return f"""<section class="ar-ana gz-arastirma" aria-labelledby="ar-baslik">
  <div class="ar-ana-bas"><h2 id="ar-baslik">Araştırma dosyaları</h2><a href="/arastirma/">{len(DOSYALAR)} dosyanın hepsi →</a></div>
  <p class="ar-ana-giris">Kaybolan yapıların ve değişen sokakların hikâyesi; eski fotoğraflar, devlet belgeleri ve kaynaklarla.</p>
  {kart_gezinme("ar-kartlar", "araştırma dosyası")}
  <div class="ar-ana-kartlar" id="ar-kartlar" tabindex="0" role="group" aria-label="Yatay kaydırılabilir araştırma kartları">{kart}</div>
</section>"""


def _kucukler(H, F, n=8):
    E, MEDYA, kisalt = H["E"], H["MEDYA"], H["kisalt"]
    return "".join(f'<a href="/foto/{f["no"]}/"><img src="{MEDYA}/k/{f["id"]}.webp" alt="{E(kisalt(f["a"], 100) or "Fotoğraf No. " + f["no"])}" loading="lazy"></a>' for f, a in F[:n])


def _bas(dosya, h1, giris):
    return f"""<header class="sayfa-bas">
  <p class="dosya">Şehrin hafızası · {dosya}</p>
  <h1>{h1}</h1>
  <p class="giris">{giris}</p>
</header>"""


def _alt(H, yol):
    E = H["E"]
    diger = "".join(f'<a href="{y}">{E(ad)}</a>' for k, y, ad, alt in SAYFALAR if y != yol)
    return f"""<div class="sh-not"><p>Buradaki bilgiler fotoğrafların açıklamalarından ve okurlarımızın notlarından derlendi. Eksik ya da yanlış bir şey görürseniz fotoğrafın sayfasındaki kutuya yazın; ekleyelim.</p>
  <p class="sh-diger"><span>Şehrin hafızası:</span>{diger}<a href="/arastirma/">Araştırma dosyaları</a></p></div>"""


def build(H):
    E, MEDYA = H["E"], H["MEDYA"]
    D, bul = veri(H["DATA"]), _bul(H)

    # Kaybolan Denizli
    kartlar = ""
    for x in D["kaybolan"]:
        F = bul(x["foto"])
        if not F: continue
        f0 = F[0][0]
        rozet = f'<span class="sh-yil">{E(x["yil"])}</span>' if x["yil"] else ""
        kartlar += f"""<article class="kb">
  <a class="kb-resim" href="/foto/{f0['no']}/"><img src="{MEDYA}/b/{f0['id']}.jpg" alt="{E(x['ad'])}" loading="lazy" width="{f0['w']}" height="{f0['h']}"></a>
  <div class="kb-yazi">{rozet}<h2>{E(x['ad'])}</h2>{f'<p class="kb-yer">{E(x["yer"])}</p>' if x["yer"] else ''}<p>{E(x['not'])}</p>
    {f'<div class="sh-kucuk">{_kucukler(H, F[1:])}</div>' if len(F) > 1 else ''}</div>
</article>"""
    yol = "/kaybolan-denizli/"
    body = _bas("Kaybolan Denizli", "Artık <em>olmayan</em> Denizli",
                f"Yıkılan camiler, okullar, hastaneler, hanlar ve konaklar. {len(D['kaybolan'])} yapının ve yerin hikâyesi, kalan fotoğraflarıyla. "
                "Bir yapının yerinde bugün ne olduğunu biliyorsanız yazın.") + dosya_seridi(H['E']) + f'<section class="bolum ust-yok kb-liste">{kartlar}{_alt(H, yol)}</section>'
    H["write"](yol, H["layout"](yol, "Kaybolan Denizli", body, desc="Yıkılan Ulu Cami, Fatma Hoca Camii, Halkevi, Memleket Hastanesi, Özel İdare İşhanı… Artık olmayan Denizli’nin fotoğrafları.", cls="sehir-s"))

    # Zaman çizelgesi
    satir = ""
    for x in D["zaman"]:
        F = bul(x["foto"])
        satir += (f'<li><span class="zc-yil">{E(x["yil"])}</span><div><h2>{E(x["baslik"])}</h2>{f"<p>{E(x["not"])}</p>" if x["not"] else ""}'
                  f'<div class="sh-kucuk">{_kucukler(H, F, 4)}</div></div></li>')
    yol = "/zaman-cizelgesi/"
    body = _bas("Zaman çizelgesi", "Denizli’nin <em>zamanı</em>",
                "Türklerin yerleşmesinden 1899 depremine, Atatürk’ün gelişinden Ulu Cami’nin yıkılışına: arşivdeki fotoğraflarla şehrin önemli anları.") + \
        f'<section class="bolum ust-yok"><ol class="zc">{satir}</ol>{_alt(H, yol)}</section>'
    H["write"](yol, H["layout"](yol, "Zaman çizelgesi", body, desc="Denizli’nin zaman çizelgesi: 1874 Rüştiye, 1881 belediye, 1899 depremi, 1931 Atatürk’ün gelişi, 1966 Denizlispor, 2002 Ulu Cami.", cls="sehir-s"))

    # Eski adlar
    satir = ""
    for x in D["adlar"]:
        F = bul(x["foto"])
        satir += (f'<li><div class="ea-ad"><b>{E(x["eski"])}</b>{f"<span>bugün</span><b>{E(x["yeni"])}</b>" if x["yeni"] else ""}</div>'
                  f'{f"<p>{E(x["not"])}</p>" if x["not"] else ""}<div class="sh-kucuk">{_kucukler(H, F, 4)}</div></li>')
    yol = "/eski-adlar/"
    body = _bas("Eski adlar", "Eski adlar, <em>bugünkü</em> yerler",
                "Büyüklerimizin “Orkul’da buluşalım”, “Şeytan Pazarı’na çıkalım” dediği yerler bugün hangi adla anılıyor? Fotoğraflarıyla eski adlar sözlüğü.") + \
        f'<section class="bolum ust-yok"><ul class="ea">{satir}</ul>{_alt(H, yol)}</section>'
    H["write"](yol, H["layout"](yol, "Eski adlar", body, desc="Denizli’nin eski yer adları ve bugünkü karşılıkları: Orkul Parkı, Şeytan Pazarı, Enver Paşa Caddesi, Davas, Yarengüme…", cls="sehir-s"))

    # Çarşı ve esnaf
    bolum = ""
    for x in D["carsi"]:
        F = bul(x["foto"])
        bolum += (f'<h2 class="onyil-bas">{E(x["ad"])}</h2>{f"<p>{E(x["not"])}</p>" if x["not"] else ""}'
                  f'<div class="album-sayfa">{"".join(H["kare"](f, a) for f, a in F)}</div>')
    yol = "/carsi-ve-esnaf/"
    body = _bas("Çarşı ve esnaf", "Eski <em>çarşı</em>, eski esnaf",
                "Cem ve Venüs sinemaları, Kadınlar Pazarı, Meserret kahvesi, Bayramyeri demircileri, Bir-Emek televizyon fabrikası… Denizli’nin alışveriş, eğlence ve iş hayatı.") + \
        f'<section class="bolum ust-yok">{bolum}{_alt(H, yol)}</section>'
    H["write"](yol, H["layout"](yol, "Çarşı ve esnaf", body, desc="Eski Denizli’nin sinemaları, pazarları, otelleri, kahveleri, esnafı ve fabrikaları.", cls="sehir-s"))
