"""eskidenizli.com: mekân sayfaları, yıllara göre gezinti ve harita.

Fotoğraflar açıklamalarında geçen yer adlarına ve yıllara göre otomatik toplanır.
"""
import json
import re

HARIC = ("pamukkale turizm", "pamukkale üniversite", "pamukkale belediye")
ESIK = 5  # bu sayıdan az fotoğrafı olan mekâna sayfa açma
MERKEZ = [37.7765, 29.0864]
SOZLE = {"otuzlu": 1930, "kırklı": 1940, "ellili": 1950, "altmışlı": 1960, "yetmişli": 1970, "seksenli": 1980, "seksenler": 1980,
         "yetmişler": 1970, "altmışlar": 1960, "ellilerde": 1950}


def kucuk(s):
    return (s or "").replace("I", "ı").replace("İ", "i").lower()


def yil(aciklama):
    """Açıklamadaki ilk yılı (ya da '70'li yıllar' gibi onyılı) bulur."""
    m = re.search(r"(?<!\d)(18[5-9]\d|19\d\d|20[01]\d)(?!\d)", aciklama)
    if m:
        return int(m.group(1))
    m = re.search(r"(?<!\d)([3-9])0\s*['’]?\s*l[ıiuü]\s*y[ıi]l", kucuk(aciklama))
    if m:
        return 1900 + int(m.group(1)) * 10
    k = kucuk(aciklama)
    for soz, y in SOZLE.items():
        if soz in k:
            return y
    return None


def onyil(y):
    if y < 1900:
        return "1900-oncesi", "1900 öncesi"
    if y >= 1990:
        return "1990-sonrasi", "1990 ve sonrası"
    return f"{y // 10 * 10}ler", f"{y // 10 * 10}’ler"


def topla(ALB, M):
    """Her mekân için fotoğraf listesi (fotoğraf, albüm, yıl)."""
    gorulen = set()
    tum = [(f, a, yil(f["a"])) for a in ALB for f in a["foto"] if not (f["no"] in gorulen or gorulen.add(f["no"]))]
    sonuc = []
    for m in M:
        secili = []
        for f, a, y in tum:
            c = kucuk(f["a"]) + " "
            if any(h in c for h in HARIC) and m["slug"] == "pamukkale":
                continue
            if any(k in c for k in m["ara"]) or (m.get("album") and a["slug"] == m["album"]):
                secili.append((f, a, y))
        secili.sort(key=lambda x: (x[2] is None, x[2] or 0, x[1]["slug"] != m.get("album"), x[0]["no"]))
        if len(secili) >= ESIK:
            sonuc.append((m, secili))
    return sonuc, tum


def build(H):
    E, kare, MEDYA, write, layout, nokta = H["E"], H["kare"], H["MEDYA"], H["write"], H["layout"], H["nokta"]
    M = json.loads((H["DATA"] / "mekanlar.json").read_text(encoding="utf-8"))
    mekanlar, tum = topla(H["ALB"], M)

    # --- mekân sayfaları
    for m, F in mekanlar:
        yilli = sum(1 for x in F if x[2])
        izgara, son = [], None
        for f, a, y in F:
            baslik = onyil(y)[1] if y else "Yılı bilinmeyenler"
            if baslik != son:
                izgara.append(f'<h2 class="onyil-bas">{E(baslik)}</h2>')
                son = baslik
            izgara.append(kare(f, a))
        # kareleri onyıl başlıklarıyla bölümlere ayır
        bolumler, acik = [], []
        for parca in izgara:
            if parca.startswith('<h2'):
                if acik:
                    bolumler.append(f'<div class="album-sayfa">{"".join(acik)}</div>'); acik = []
                bolumler.append(parca)
            else:
                acik.append(parca)
        if acik:
            bolumler.append(f'<div class="album-sayfa">{"".join(acik)}</div>')
        alb = next((a for a in H["ALB"] if a["slug"] == m.get("album")), None)
        import videolar
        ilgili = [v for v in videolar.gosterilecek(H["DATA"]) if any(k in kucuk(v["baslik"] + " " + v["aciklama"]) + " " for k in m["ara"])]
        vd_html = (f'<section class="bolum ust-yok"><h2 class="onyil-bas">Videolar</h2><div class="vd-liste">{"".join(videolar.kart(v, E) for v in ilgili[:6])}</div>'
                   + (f'<p><a class="ok-link" href="/videolar/">Bütün videolar</a></p>' if len(ilgili) > 6 else "") + "</section>") if ilgili else ""
        body = f"""<header class="sayfa-bas">
  <p class="dosya"><a href="/mekanlar/">Mekânlar</a> · {E({"sehir": "Şehir merkezi", "antik": "Pamukkale ve antik kentler", "ilce": "İlçeler"}[m["tur"]])}</p>
  <h1>{E(m["ad"])}</h1>
  <p class="giris">{E(m.get("not") or "")} Arşivimizde {E(m["ad"])} ile ilgili {nokta(len(F))} fotoğraf var{f"; {nokta(yilli)} tanesi yıllara göre sıralı" if yilli else ""}.{f' Ayrıca <a href="/fotograflar/{alb["slug"]}/">{E(alb["ad"])}</a> albümüne bakın.' if alb else ""}{' Köyleri tek tek, kitapları, sözlü tarihi ve haritasıyla Acıpayam için kardeş sitemiz <a href="https://acipayam.com/" rel="noopener">acipayam.com</a>.' if m["slug"] == "acipayam" else ""}</p>
</header>
{vd_html}<section class="bolum ust-yok mekan-fotolar">{"".join(bolumler)}</section>
{H["gonder_kutusu"]()}"""
        write(f"/mekan/{m['slug']}/", layout(f"/mekan/{m['slug']}/", f"Eski {m['ad']}", body,
                                             desc=f"Eski {m['ad']} fotoğrafları: {nokta(len(F))} fotoğraf, yıllara göre sıralı. Eski Denizli arşivinden.",
                                             cls="mekan-s"))

    # --- mekânlar dizini ve harita
    def kartlar(tur):
        out = []
        for m, F in mekanlar:
            if m["tur"] != tur:
                continue
            kapak = next((f for f, a, y in F if f["w"] >= f["h"]), F[0][0])
            out.append(f'<a class="alb-kart" href="/mekan/{m["slug"]}/"><span class="alb-yigin"><img src="{MEDYA}/k/{kapak["id"]}.webp" alt="" loading="lazy"></span>'
                       f'<b>{E(m["ad"])}</b><small>{len(F)} fotoğraf</small></a>')
        return "".join(out)
    pinler = [{"ad": m["ad"], "u": f"/mekan/{m['slug']}/", "n": len(F), "k": m["konum"], "t": m["tur"]}
              for m, F in mekanlar if m.get("konum")]
    sehir_say = sum(len(F) for m, F in mekanlar if m["tur"] == "sehir")
    pinler.append({"ad": "Denizli şehir merkezi", "u": "#sehir", "n": sehir_say, "k": MERKEZ, "t": "sehir"})
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Dosya 07 · Mekânlar</p>
  <h1>Denizli’yi <em>yer yer</em> gezin</h1>
  <p class="giris">Fotoğraf açıklamalarında geçen meydanlar, caddeler, parklar, antik kentler ve ilçeler. Her mekânın bütün fotoğrafları tek sayfada, yıllara göre sıralı. Haritadaki iğnelere dokunun.</p>
</header>
<section class="bolum ust-yok">
  <div id="harita" class="harita" data-pinler='{E(json.dumps(pinler, ensure_ascii=False))}' role="region" aria-label="Mekânlar haritası"></div>
  <p class="kucuk">Harita © OpenStreetMap katkıcıları. İğneler ilçe merkezlerini ve antik kentleri gösterir; şehir merkezindeki mekânlar aşağıda.</p>
</section>
<section class="bolum" id="sehir"><div class="bolum-bas"><h2>Şehir merkezi</h2><p>Meydanlar, caddeler, parklar, okullar.</p></div><div class="alb-kartlar">{kartlar("sehir")}</div></section>
<section class="bolum" id="antik"><div class="bolum-bas"><h2>Pamukkale ve antik kentler</h2></div><div class="alb-kartlar">{kartlar("antik")}</div></section>
<section class="bolum" id="ilceler"><div class="bolum-bas"><h2>İlçeler</h2></div><div class="alb-kartlar">{kartlar("ilce")}</div></section>"""
    write("/mekanlar/", layout("/mekanlar/", "Mekânlar ve harita", body,
                               desc="Eski Denizli fotoğrafları mekânlara göre: Delikliçınar, Bayramyeri, Kaleiçi, Çamlık, Pamukkale, Hierapolis ve ilçeler. Harita üzerinde.",
                               cls="mekanlar-s", ek_bas=LEAFLET))

    # --- yıllar
    gruplar = {}
    for f, a, y in tum:
        if y:
            gruplar.setdefault(onyil(y), []).append((f, a, y))
    sira = sorted(gruplar, key=lambda k: min(x[2] for x in gruplar[k]))
    for i, k in enumerate(sira):
        F = sorted(gruplar[k], key=lambda x: (x[2], x[0]["no"]))
        sol = f'<a href="/yillar/{sira[i - 1][0]}/">← {E(sira[i - 1][1])}</a>' if i else "<span></span>"
        sag = f'<a href="/yillar/{sira[i + 1][0]}/">{E(sira[i + 1][1])} →</a>' if i + 1 < len(sira) else "<span></span>"
        body = f"""<header class="sayfa-bas">
  <p class="dosya"><a href="/yillar/">Yıllar</a></p>
  <h1>{E(k[1])}</h1>
  <p class="giris">Açıklamasında bu döneme ait bir yıl geçen {nokta(len(F))} fotoğraf, eskiden yeniye. Yıllar açıklamalardan okunmuştur; yanlış gördüğünüz olursa yazın.</p>
</header>
<section class="bolum ust-yok"><div class="album-sayfa">{"".join(kare(f, a) for f, a, y in F)}</div>
<nav class="alb-gez">{sol}<a href="/yillar/">Bütün yıllar</a>{sag}</nav></section>"""
        write(f"/yillar/{k[0]}/", layout(f"/yillar/{k[0]}/", f"{k[1]} Denizli", body,
                                         desc=f"{k[1]} Denizli’sinden {nokta(len(F))} eski fotoğraf. Eski Denizli arşivi.", cls="yillar-s"))
    serit = "".join(
        f'<a class="yil-kart" href="/yillar/{k[0]}/"><img src="{MEDYA}/k/{next((f for f, a, y in sorted(gruplar[k], key=lambda x: x[2]) if f["w"] >= f["h"]), gruplar[k][0][0])["id"]}.webp" alt="" loading="lazy">'
        f'<b>{E(k[1])}</b><small>{len(gruplar[k])} fotoğraf</small></a>' for k in sira)
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Dosya 08 · Yıllar</p>
  <h1>Onyıl onyıl <em>Denizli</em></h1>
  <p class="giris">Açıklamasında yıl geçen {nokta(sum(len(v) for v in gruplar.values()))} fotoğraf, dönemlerine göre. 1890’ların gravürlerinden 1970’lerin okul hatıralarına.</p>
</header>
<section class="bolum ust-yok"><div class="yil-serit">{serit}</div></section>"""
    write("/yillar/", layout("/yillar/", "Yıllara göre", body,
                             desc="Eski Denizli fotoğrafları onyıllara göre: 1900 öncesinden 1980’lere.", cls="yillar-s"))
    return mekanlar


LEAFLET = ('<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">'
           '<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js" defer></script>')
