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
"kaybolan": """<svg viewBox="0 0 320 200" role="img" aria-label="Kaybolan yapılar: kesik çizgilerle çizilmiş cami ve ev">
<rect width="320" height="200" class="il-z"/><circle cx="250" cy="52" r="22" class="il-a"/>
<path d="M0 168h320v32H0z" class="il-y"/>
<g class="il-k" stroke-dasharray="7 6"><path d="M70 168v-58a40 40 0 0 1 80 0v58"/><path d="M60 168h100"/><path d="M170 168V58l6-16 6 16v110"/><path d="M176 42v-10"/><path d="M92 168v-26a18 18 0 0 1 36 0v26"/></g>
<g class="il-d"><path d="M205 168v-50l30-24 30 24v50z"/></g><path d="M222 168v-26h26v26" class="il-z"/><path d="M196 120l39-31 39 31" class="il-c"/>
<path d="M30 168l10-20 8 10 7-14 9 24z" class="il-a"/></svg>""",
"zaman": """<svg viewBox="0 0 320 200" role="img" aria-label="Zaman çizelgesi: yıllar boyunca uzanan çizgi">
<rect width="320" height="200" class="il-z"/><path d="M28 110h264" class="il-c" stroke-width="5"/>
<g class="il-d"><circle cx="48" cy="110" r="10"/><circle cx="112" cy="110" r="10"/><circle cx="176" cy="110" r="10"/><circle cx="240" cy="110" r="10"/></g>
<circle cx="292" cy="110" r="14" class="il-a"/><circle cx="292" cy="110" r="6" class="il-z"/>
<g class="il-t"><text x="48" y="146">1250</text><text x="112" y="146">1899</text><text x="176" y="146">1931</text><text x="240" y="146">1976</text></g>
<g class="il-k"><path d="M48 98V78M112 98V66M176 98V82M240 98V70"/></g>
<g class="il-y"><rect x="30" y="48" width="36" height="28" rx="4"/><rect x="94" y="36" width="36" height="28" rx="4"/><rect x="158" y="52" width="36" height="28" rx="4"/><rect x="222" y="40" width="36" height="28" rx="4"/></g></svg>""",
"adlar": """<svg viewBox="0 0 320 200" role="img" aria-label="Eski ve yeni sokak tabelaları">
<rect width="320" height="200" class="il-z"/><path d="M0 178h320v22H0z" class="il-y"/><rect x="154" y="34" width="12" height="146" rx="3" class="il-d"/>
<g transform="rotate(-4 160 70)"><rect x="66" y="50" width="178" height="40" rx="6" class="il-y"/><text x="155" y="77" class="il-t il-eski">ORKUL PARKI</text><path d="M80 70h150" class="il-c" stroke-width="3"/></g>
<rect x="76" y="104" width="178" height="40" rx="6" class="il-d"/><text x="165" y="131" class="il-t il-yeni">CANDOĞAN PARKI</text>
<path d="M254 104l18 20-18 20" class="il-d"/></svg>""",
"carsi": """<svg viewBox="0 0 320 200" role="img" aria-label="Çarşı tezgâhı, tente ve terazi">
<rect width="320" height="200" class="il-z"/><path d="M0 176h320v24H0z" class="il-y"/>
<path d="M60 64h200l14 34H46z" class="il-d"/><g class="il-a"><path d="M86 64h28l-6 34H72zM142 64h36l2 34h-40zM206 64h28l20 34h-26z"/></g>
<path d="M46 98q16 14 32 0q16 14 32 0q16 14 32 0q16 14 32 0q16 14 32 0q16 14 32 0q16 14 32 0" class="il-d"/>
<rect x="66" y="132" width="188" height="44" class="il-y"/><path d="M66 132h188" class="il-c" stroke-width="4"/>
<g class="il-k"><path d="M120 132v-22M96 110h48M96 110l-8 12h16zM144 110l-8 12h16z"/></g>
<g class="il-a"><circle cx="196" cy="124" r="9"/><circle cx="214" cy="124" r="9"/><circle cx="205" cy="114" r="9"/></g></svg>""",
}


def ana_blok(D, no_id, MEDYA, E):
    """Ana sayfa için dört kart; fotoğraf yerine çizim (albümle karışmasın)."""
    kart = ""
    for k, yol, ad, alt in SAYFALAR:
        resim = f'<span class="sh-cizim" aria-hidden="true">{ILLUS[k]}</span>'
        kart += f'<a class="sh-kart" href="{yol}">{resim}<b>{E(ad)}</b><span>{E(alt)}</span></a>'
    return f"""<section class="ana-blok sehir-blok" aria-labelledby="sh-baslik">
  <h2 id="sh-baslik">Şehrin hafızası</h2>
  <div class="sh-kartlar">{kart}</div>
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
  <p class="sh-diger"><span>Şehrin hafızası:</span>{diger}</p></div>"""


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
                "Bir yapının yerinde bugün ne olduğunu biliyorsanız yazın.") + f'<section class="bolum ust-yok kb-liste">{kartlar}{_alt(H, yol)}</section>'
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
