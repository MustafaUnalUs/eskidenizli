"""eskidenizli.com ek sayfaları: fotoğraf sayfaları, bugün arşivden, eski ve yeni, künye.

build.py içinden çağrılır; build.py'deki yardımcıları (layout, write, E, kisalt…) parametre olarak alır.
"""
from foto_kunye import photo_credit
import hashlib
import json
import re
from datetime import date
from urllib.parse import quote

WA_IC = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3z"/><path d="M9 8.5c0 3.5 3 6.5 6.5 6.5l1-1.6-2-1-1 1c-1.2-.5-2.4-1.7-2.9-2.9l1-1-1-2z"/></svg>'
FB_IC = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v6h4v-6h3l1-4h-4V8z"/></svg>'
LINK_IC = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></svg>'


def foto_baslik(f, a, kisalt):
    return kisalt(f["a"], 70) if f["a"] else f"Fotoğraf No. {f['no']}"


def foto_album_uyeligi(H, f, a, lang="tr", titles=None):
    no, E = f["no"], H["E"]
    albums = H.get("ALBUM_UYELIK", {}).get(no, [(a["slug"], a["ad"])])
    albums = sorted(albums, key=lambda x: x[0] != a["slug"])
    if lang == "en":
        title = f'Published in {len(albums)} {"album" if len(albums) == 1 else "albums"}'
        prefix = "/en/albums"
    else:
        title = f"{len(albums)} albümde yayında"
        prefix = "/fotograflar"
    links = " · ".join(f'<a href="{prefix}/{E(slug)}/#f{E(no)}">{E((titles or {}).get(slug, ad))}</a>' for slug, ad in albums)
    return f'<p class="kucuk foto-album-uyelik"><strong>{title}:</strong> {links}</p>'


def build_foto_sayfalari(H):
    """Her fotoğrafa kalıcı bir sayfa: /foto/0169/"""
    E, kisalt, MEDYA, ORIGIN, L = H["E"], H["kisalt"], H["MEDYA"], H["ORIGIN"], H["L"]
    yazilan = set()
    for a in H["ALB"]:
        F = a["foto"]
        for i, f in enumerate(F):
            if f.get("_ana_album", a["slug"]) != a["slug"] or f["no"] in yazilan:
                continue  # başka albümde de olan fotoğrafın sayfası ilk albümüyle yazılır
            yazilan.add(f["no"])
            onceki, sonraki = (F[i - 1] if i else None), (F[i + 1] if i + 1 < len(F) else None)
            yol = f"/foto/{f['no']}/"
            baslik = foto_baslik(f, a, kisalt)
            url = quote(ORIGIN + yol, safe=":/")
            metin = quote(f"Eski Denizli · {baslik}")
            komsu = [x for x in F[max(0, i - 4):i + 5] if x is not f][:8]
            komsu_html = "".join(
                f'<a href="/foto/{x["no"]}/"><img src="{MEDYA}/k/{x["id"]}.webp" alt="{E(kisalt(x["a"], 80) or "Fotoğraf No. " + x["no"])}" loading="lazy"></a>'
                for x in komsu)
            sol = f'<a href="/foto/{onceki["no"]}/" rel="prev">← Önceki</a>' if onceki else "<span></span>"
            sag = f'<a href="/foto/{sonraki["no"]}/" rel="next">Sonraki →</a>' if sonraki else "<span></span>"
            gez = f'<nav class="foto-gez">{sol}<a href="/fotograflar/{a["slug"]}/#f{f["no"]}">Albüme dön <small>({i + 1} / {len(F)})</small></a>{sag}</nav>'
            # görselin iki yanında oklar (klavyede ←/→, telefonda kaydırma: site.js) ve sonrakinin önceden yüklenmesi
            oklar = ((f'<a class="foto-ok foto-ok-g" href="/foto/{onceki["no"]}/" aria-label="Önceki fotoğraf">‹</a>' if onceki else "")
                     + (f'<a class="foto-ok foto-ok-i" href="/foto/{sonraki["no"]}/" aria-label="Sonraki fotoğraf">›</a><link rel="prefetch" href="/foto/{sonraki["no"]}/">' if sonraki else ""))
            body = f"""<article class="foto-sayfa">
  <p class="dosya"><a href="/fotograflar/">Albüm</a> · <a href="/fotograflar/{a['slug']}/">{E(a['ad'])}</a></p>
  <figure class="foto-buyuk">
    <button type="button" class="zum-ac" data-zum="{MEDYA}/{'t' if f['id'] in H['TAM'] else 'b'}/{f['id']}.{'webp' if f['id'] in H['TAM'] else 'jpg'}" aria-label="Yakınlaştır: fotoğrafı tam ekran açın">
      <img src="{MEDYA}/b/{f['id']}.jpg" alt="{E(kisalt(f['a'], 160) or a['ad'] + ': açıklaması olmayan eski bir fotoğraf' + (' (' + ', '.join(H.get('ETIKET', {}).get(f['id'], [])) + ')' if f['id'] in H.get('ETIKET', {}) else ''))}" width="{f['w']}" height="{f['h']}">
      <span class="zum-ipucu" aria-hidden="true">⤢ Yakınlaştır</span>
    </button>{oklar}
  </figure>
  <div class="foto-bilgi">
    <p class="no">Fotoğraf No. {f['no']}</p>
    <h1>{E(f['a'].split(chr(10))[0]) if f['a'] else '<em>Bu fotoğrafı tanıyor musunuz?</em>'}</h1>
    {('<div class="aciklama-devam">' + "".join(f"<p>{E(x)}</p>" for x in f['a'].split(chr(10))[1:] if x.strip()) + '</div>') if chr(10) in f['a'] else ''}
    {f'<p class="etiket">Görünenler: {E(", ".join(H["ETIKET"][f["id"]]))} <small>(otomatik etiket)</small></p>' if not f['a'] and f['id'] in H.get('ETIKET', {}) else ''}
    <p class="kucuk">{E(a['ad'])}{' · ' + E(H['paylasim'](f['t']).replace('sayfasında', 'grubunda' if a['slug'] == 'grup-paylasimlarindan' else 'sayfasında')) if f['t'] else ''}</p>
    {foto_album_uyeligi(H, f, a)}
    {photo_credit(f)}
    {{mekan_html}}
    {{ek_html}}
    {{ses_html}}
    {{yil_html}}
    <div class="katki">
      <p><b>{'Bildiğiniz bir şey var mı?' if f['a'] else 'Yeri, yılı, içindekiler…'}</b> {'Fotoğraftaki kişileri, yeri ya da yılı biliyorsanız yazın; adınızla ekleyelim.' if f['a'] else 'Bu fotoğrafın açıklaması yok. Bildiğiniz bir şey varsa yazın; adınızla ekleyelim.'}</p>
      <form class="bilgi-form" data-no="{f['no']}" novalidate>
        <label>Bildikleriniz<textarea name="metin" rows="3" maxlength="2000" required placeholder="Örn. Soldan ikinci benim dedem Ahmet Yılmaz; 1962’de Delikliçınar’da çekildi."></textarea></label>
        <label>Adınız <small>(bilginin altında görünür)</small><input name="ad" maxlength="120" autocomplete="name"></label>
        <label class="gf-tuzak" aria-hidden="true">Web siteniz<input name="web_sitesi" tabindex="-1" autocomplete="off"></label>
        <p class="dugmeler"><button class="dugme" type="submit">Gönder</button>
</p>
        <p class="bilgi-durum" role="status" aria-live="polite"></p>
      </form>
    </div>
    <p class="paylas-sat"><span>Paylaşın:</span>
      <a href="https://wa.me/?text={metin}%20{url}" rel="noopener" target="_blank">{WA_IC}WhatsApp</a>
      <a href="https://www.facebook.com/sharer/sharer.php?u={url}" rel="noopener" target="_blank">{FB_IC}Facebook</a>
      <button type="button" data-kopyala="{ORIGIN}{yol}">{LINK_IC}Bağlantıyı kopyala</button></p>
  </div>
  {gez}
  {f'<section class="komsu"><h2>Aynı albümden</h2><div>{komsu_html}</div></section>' if komsu_html else ''}
</article>"""
            ek = f.get("ek", [])
            body = body.replace("{ek_html}", ('<section class="ek-bilgi"><h2>Topluluktan bilgiler</h2><ul>' + "".join(
                f'<li><p>“{E(x["metin"])}”</p><p class="kucuk">{E(x.get("gonderen") or "Bir okurumuz")} · {E(x["tarih"])}</p></li>' for x in ek) + "</ul></section>") if ek else "")
            ms = H.get("foto_mekan", {}).get(f["id"], [])
            koy = H.get("ACP_KOY", {}).get(f["no"], [])
            cipler = "".join(f'<a href="/mekan/{m["slug"]}/">{E(m["ad"])}</a>' for m in ms)
            cipler += "".join(f'<a class="cip-dis" href="{E(u)}" rel="noopener">{E(k)} · acipayam.com</a>' for k, u in koy)
            sesler = [x for x in H.get("SES", []) if x["no"] == f["no"]]
            body = body.replace("{ses_html}", ('<section class="ses-bilgi"><h2>Sesli hatıra</h2>' + "".join(
                f'<figure><audio controls preload="none" src="/{E(x["dosya"])}"></audio><figcaption>{E(x.get("kisi") or "Bir okurumuz")} anlatıyor'
                f'{" · " + E(x["not"]) if x.get("not") else ""}<small>{E(x["tarih"])}</small></figcaption></figure>' for x in sesler) + "</section>") if sesler else "")
            body = body.replace("{yil_html}", "" if yil_belli(f, a) else yil_kutusu(f["no"]))
            body = body.replace("{mekan_html}", f'<p class="mekan-cip">{cipler}</p>' if cipler else "")
            desc = kisalt(f["a"], 150) if f["a"] else f"{a['ad']} albümünden eski bir Denizli fotoğrafı. Tanıyorsanız yazın."
            ld = {"@context": "https://schema.org", "@type": "ImageObject",
                  "contentUrl": f"{ORIGIN}{MEDYA}/b/{f['id']}.jpg", "thumbnailUrl": f"{ORIGIN}{MEDYA}/k/{f['id']}.webp",
                  "name": baslik, "description": f["a"] or f"{a['ad']}: eski bir Denizli fotoğrafı",
                  "width": f["w"], "height": f["h"], "inLanguage": "tr",
                  "creditText": "Eski Denizli", "copyrightNotice": "Fotoğrafın hakları sahibine aittir; Eski Denizli topluluk arşivi.",
                  "acquireLicensePage": f"{ORIGIN}/kunye/", "isPartOf": {"@type": "Collection", "name": a["ad"], "url": f"{ORIGIN}/fotograflar/{a['slug']}/"},
                  "contentLocation": {"@type": "Place", "name": ", ".join([m["ad"] for m in ms] + ["Denizli"])}}
            if a["slug"] in LISANSLI:
                kredi, lisans, lisans_adi = LISANSLI[a["slug"]]
                ld.update(creditText=kredi, copyrightNotice=f"{kredi}, {lisans_adi}", license=lisans, acquireLicensePage=lisans)
            ek = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"
            H["write"](yol, H["layout"](yol, f"{baslik} · No. {f['no']}", body, desc=desc,
                                        og=f"{ORIGIN}{MEDYA}/b/{f['id']}.jpg", cls="foto-s", ek_bas=ek))
            H["GORSEL"].append((yol, f"{ORIGIN}{MEDYA}/b/{f['id']}.jpg", baslik))


ONYIL = [(1920, "1920’ler ve öncesi"), (1930, "1930’lar"), (1940, "1940’lar"), (1950, "1950’ler"), (1960, "1960’lar"), (1970, "1970’ler"),
         (1980, "1980’ler"), (1990, "1990’lar ve sonrası")]


def slug_ad(ad):
    import aileler
    return aileler.slug(ad)


def yil_belli(f, a):
    """Fotoğrafın yılı biliniyor mu: panelden girilen yıl, açıklama, okur bilgileri ya da albüm adı."""
    import mekan
    if str(f.get("_yil") or "").isdigit():
        return True
    return any(mekan.yil(m or "") for m in [f["a"], a["ad"]] + [x["metin"] for x in f.get("ek", [])])


def yil_kutusu(no):
    dugme = "".join(f'<button type="button" data-y="{y}">{ad}</button>' for y, ad in ONYIL)
    return (f'<div class="yil-oy" data-no="{no}"><p><b>Sizce hangi yıllar?</b> Bu fotoğrafın yılı bilinmiyor. Tahmininizi tek dokunuşla verin; '
            f'okurların çoğunun dediği onaylanınca fotoğrafa yazılır.</p><div class="yo-dugmeler">{dugme}</div><p class="yo-durum" role="status" aria-live="polite"></p></div>')


def gunun_listesi(ALB):
    """Ana sayfadaki 'Bugün arşivden' için 366 fotoğraf: açıklamalı, yatay, karışık sırada."""
    gorulen = set()
    aday = [(f, a) for a in ALB for f in a["foto"] if not (f["no"] in gorulen or gorulen.add(f["no"]))
            if f["a"] and 20 <= len(f["a"]) <= 220 and 1.15 <= f["w"] / f["h"] <= 1.9 and f["w"] >= 700]
    aday.sort(key=lambda x: hashlib.md5(x[0]["id"].encode()).hexdigest())
    def temiz(t):  # başlık olarak: ilk satır, "bilen yazsın" gibi çağrılar olmadan
        t = t.split("\n")[0].strip()
        t = re.sub(r"\s*[^.;:!?]*(bilen|tanıyan|tanıdığınız)[^.;!?]*(yazsın|yazın)[.!]?\s*$", "", t, flags=re.I).strip(" ;,")
        t = re.sub(r"\s*(Fotoğraf|Foto|Gönderen|Fotoğrafı gönderen|Kaynak)\s*:.*$", "", t, flags=re.I).strip(" ;,.")
        return t + "." if t and t[-1] not in ".!?…”\"" else t
    out = [[f["no"], f["id"], temiz(f["a"]), a["ad"]] for f, a in aday]
    return [x for x in out if len(x[2]) >= 15][:366]


def gunun_kutusu(H, liste):
    E, MEDYA, IC = H["E"], H["MEDYA"], H["IC"]
    no, fid, aciklama, album = liste[(date.today().timetuple().tm_yday - 1) % len(liste)]
    return f"""<section class="bolum gunun" aria-labelledby="gun-b" data-gunun>
  <div class="gunun-yazi">
    <p class="dosya">Bugün arşivden · <span data-gun>{date.today().day} {H['AY'][date.today().month - 1]}</span></p>
    <h2 id="gun-b" data-gunun-baslik>{E(aciklama)}</h2>
    <p class="kucuk"><span data-gunun-no>Fotoğraf No. {no}</span> · <span data-gunun-album>{E(album)}</span></p>
    <p class="dugmeler"><a class="dugme" href="/foto/{no}/" data-gunun-link>Fotoğrafın sayfası{IC['ok']}</a>
      <button type="button" class="dugme dugme-cizgi" data-gunun-baska>Başka bir fotoğraf</button>
      <button type="button" class="dugme dugme-cizgi" data-gunun-tanima>Tanınmayı bekleyen bir fotoğraf</button></p>
    <form class="hizli-bilgi gunun-form" data-no="{no}" novalidate>
      <label for="gn-metin" data-gunun-soru>Bu fotoğrafa ekleyeceğiniz bir bilgi var mı?</label>
      <textarea id="gn-metin" name="metin" rows="2" maxlength="2000" placeholder="Yer, yıl, içindekiler… Bir cümle yeter."></textarea>
      <div class="hb-alt"><input name="ad" maxlength="120" autocomplete="name" placeholder="Adınız (isteğe bağlı)" aria-label="Adınız"><button class="dugme" type="submit">Gönder</button></div>
      <p class="hb-durum" role="status" aria-live="polite"></p>
    </form>
  </div>
  <a class="gunun-baski" href="/foto/{no}/" data-gunun-link><img src="{MEDYA}/b/{fid}.jpg" alt="{E(aciklama)}" loading="lazy" data-gunun-img></a>
</section>"""


def ikiye_bol(kaynak, hedef_e, hedef_y):
    """Birleşik eski/yeni görselini ikiye böler: dikeyse üst/alt, yataysa sol/sağ."""
    from PIL import Image, ImageChops
    im = Image.open(kaynak).convert("RGB")
    w, h = im.size
    if h > w * 1.05:
        e, y = im.crop((0, 0, w, h // 2)), im.crop((0, h - h // 2, w, h))
    else:
        e, y = im.crop((0, 0, w // 2, h)), im.crop((w - w // 2, 0, w, h))

    def kirp(p):
        bg = Image.new("RGB", p.size, p.getpixel((0, 0)))
        kutu = ImageChops.difference(p, bg).convert("L").point(lambda v: 255 if v > 28 else 0).getbbox()
        return p.crop(kutu) if kutu and (kutu[2] - kutu[0]) > p.width * .6 and (kutu[3] - kutu[1]) > p.height * .6 else p
    e, y = kirp(e), kirp(y)
    # ikisini aynı boyuta getir
    W = min(e.width, y.width); Hh = round(W * min(e.height / e.width, y.height / y.width))
    def sigdir(p):
        r = max(W / p.width, Hh / p.height)
        p = p.resize((round(p.width * r), round(p.height * r)), Image.LANCZOS)
        L_, T_ = (p.width - W) // 2, (p.height - Hh) // 2
        return p.crop((L_, T_, L_ + W, T_ + Hh))
    sigdir(e).save(hedef_e, quality=80, optimize=True, progressive=True)
    sigdir(y).save(hedef_y, quality=80, optimize=True, progressive=True)
    return W, Hh


def ey_hazirla(H, c):
    """Karşılaştırmanın eski/yeni görselleri medya/ey/<id>-e.jpg ve -y.jpg. Yoksa ve kayıtta "bolme" varsa
    (panelden eklenen: bolme "yan" = yan yana, "ust" = alt alta; eski "sol"/"sag"/"ust"/"alt") fotoğrafı ikiye böler.
    Olmazsa False: karşılaştırma sayfada gösterilmez."""
    hedef = H["OUT"] / "medya" / "ey"
    e, y = hedef / f"{c['id']}-e.jpg", hedef / f"{c['id']}-y.jpg"
    from PIL import Image
    if not (e.exists() and y.exists()):
        kaynak = H["OUT"] / "medya" / "b" / f"{c['id']}.jpg"
        if c.get("bolme") not in ("yan", "ust") or not kaynak.exists():
            return False
        im = Image.open(kaynak).convert("RGB")
        W, Y = im.size
        if c["bolme"] == "ust":
            ilk, ikinci = im.crop((0, 0, W, Y // 2)), im.crop((0, Y - Y // 2, W, Y))
        else:
            ilk, ikinci = im.crop((0, 0, W // 2, Y)), im.crop((W - W // 2, 0, W, Y))
        eski_ilk = c.get("eski", "sol" if c["bolme"] == "yan" else "ust") in ("sol", "ust")
        hedef.mkdir(parents=True, exist_ok=True)
        (ilk if eski_ilk else ikinci).save(e, quality=85, optimize=True, progressive=True)
        (ikinci if eski_ilk else ilk).save(y, quality=85, optimize=True, progressive=True)
    if not (c.get("w") and c.get("h")):
        with Image.open(e) as im:
            c["w"], c["h"] = im.size
    return True


def build_eski_yeni(H, ciftler):
    """/eski-ve-yeni/: kaydırmalı karşılaştırma."""
    E, MEDYA, kisalt = H["E"], H["MEDYA"], H["kisalt"]
    bulunan = {f["id"]: (f, a) for a in H["ALB"] for f in a["foto"]}
    kartlar = []
    for c in ciftler:
        if c.get("id") not in bulunan or not ey_hazirla(H, c):
            continue  # fotoğraf arşivde yok (silinmiş) ya da görseli hazırlanamadı
        f, a = bulunan[c["id"]]
        kartlar.append(f"""<figure class="ey" style="--oran:{c['w']}/{c['h']}">
  <div class="ey-alan">
    <img src="{MEDYA}/ey/{c['id']}-y.jpg" alt="Bugün: {E(c['baslik'])}" loading="lazy" width="{c['w']}" height="{c['h']}">
    <img class="ey-eski" src="{MEDYA}/ey/{c['id']}-e.jpg" alt="Eskiden: {E(c['baslik'])}" loading="lazy" width="{c['w']}" height="{c['h']}">
    <span class="ey-cizgi" aria-hidden="true"></span>
    <span class="ey-etiket ey-e" aria-hidden="true">Eskiden</span><span class="ey-etiket ey-y" aria-hidden="true">Bugün</span>
    <input type="range" min="0" max="100" value="50" aria-label="Eski ve yeni arasında kaydırın: {E(c['baslik'])}">
  </div>
  <figcaption><b>{E(c['baslik'])}</b><a href="/foto/{f['no']}/">Fotoğraf No. {f['no']}</a></figcaption>
</figure>""")
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Eski ve yeni</p>
  <h1>Aynı yer, <em>iki zaman</em></h1>
  <p class="giris">Ortadaki çizgiyi parmağınızla ya da farenizle sağa sola kaydırın: bir yanda eski Denizli, öbür yanda bugünü. Takipçilerimizin hazırladığı karşılaştırmalardan {len(kartlar)} tanesi.</p>
</header>
<section class="bolum ust-yok"><div class="ey-liste">{''.join(kartlar)}</div></section>
{H['gonder_kutusu']()}"""
    H["write"]("/eski-ve-yeni/", H["layout"]("/eski-ve-yeni/", "Eski ve yeni", body,
                                            desc="Denizli’nin aynı sokakları, meydanları ve binaları: eski ve bugünkü halleri, kaydırmalı karşılaştırma.",
                                            cls="eski-yeni"))


def katkilar(ALB):
    """Açıklamalardaki 'Gönderen:' ve 'Katkı:' adlarını toplar."""
    say = {}
    for a in ALB:
        for f in a["foto"]:
            for m in re.finditer(r"(?:Gönderen|Katkı)\s*:\s*([^\n.,;(]{3,40})", f["a"]):
                ad = re.sub(r"^(Torunu|torunu)\s+", "", m.group(1)).strip()
                ad = re.sub(r"\s+", " ", ad)
                if len(ad.split()) < 2 or len(ad.split()) > 4 or any(ch.isdigit() for ch in ad):
                    continue
                k = ad.replace("I", "ı").replace("İ", "i").lower()
                guzel = " ".join(("İ" if w[0] == "i" else w[0].upper()) + w[1:] for w in k.split())
                say.setdefault(k, [guzel, 0])[1] += 1
    for a in ALB:
        for f in a["foto"]:
            for x in f.get("ek", []):
                ad = (x.get("gonderen") or "").strip()
                if len(ad.split()) >= 2:
                    k = ad.replace("I", "ı").replace("İ", "i").lower()
                    say.setdefault(k, [ad, 0])[1] += 1
    for ad in _ek_adlar():
        k = ad.replace("I", "ı").replace("İ", "i").lower()
        say.setdefault(k, [ad, 0])
    return sorted(say.values(), key=lambda x: (-x[1], x[0]))


def moderatorler():
    from pathlib import Path
    p = Path(__file__).resolve().parent / "data" / "katki-ek.json"
    return json.loads(p.read_text(encoding="utf-8")).get("moderatorler", []) if p.exists() else []


def moderator_kutusu(E):
    M = moderatorler()
    if not M:
        return ""
    from pathlib import Path
    gp = Path(__file__).resolve().parent / "data" / "grup-katki.json"
    G = json.loads(gp.read_text(encoding="utf-8")) if gp.exists() else {"kisiler": {}}
    nokta = lambda n: f"{n:,}".replace(",", ".")
    def kart(a):
        k = G["kisiler"].get(a)
        if not k:
            return f"<li><b>{E(a)}</b></li>"
        enler = "".join(f'<li><a href="{E(e["url"])}" rel="noopener" target="_blank">{E(e["baslik"])}</a></li>' for e in k["enler"])
        return f'<li><b>{E(a)}</b><span class="mod-en">Grupta en çok ilgi gören paylaşımlarından:</span><ol>{enler}</ol></li>'
    adlar = "".join(kart(a) for a in M)
    kurucu = ('<div class="kurucu-kutu"><p class="dosya">Kurucu</p><h2>Mustafa Ünal</h2>'
              '<p>Eski Denizli’yi 2014’te kurdu; sayfayı, grubu ve bu siteyi yıllardır ayakta tutuyor. Fotoğrafları topluyor, numaralıyor, açıklıyor ve bu arşivi derliyor. '
              '“Eski Denizli: Denizli’nin Ortak Hafızası” kitabının da derleyicisi. <a href="https://mustafaunal.tr/" rel="noopener">mustafaunal.tr</a></p></div>')
    return kurucu + (f'<div class="mod-kutu"><p class="dosya">Teşekkür</p><h2>Grubun yükünü taşıyanlar</h2>'
            f'<p>Eski Denizli Topluluğu’nun moderatörleri. Her gün gelen gönderileri okuyup onaylıyor, grubu düzenli ve güvenli tutuyor, '
            f'en çok paylaşılan hatıraları da onlar getiriyor. Bu arşiv büyük ölçüde onların emeğiyle büyüdü.</p><ul>{adlar}</ul>'
            f'<p class="mod-bilgi"><b>Not:</b> Bu sitedeki arşiv şimdilik büyük ölçüde Eski Denizli sayfasında paylaşılan fotoğraflardan oluşuyor. '
            f'Grupta paylaşılan binlerce fotoğrafın çoğu henüz burada değil; paylaşanların izniyle zamanla buraya da eklemeyi umuyoruz. '
            f'O zamana kadar bu hatıraları grupta görebilirsiniz.</p>'
            f'<p class="mod-not"><a href="https://www.facebook.com/groups/eskidenizli" rel="noopener" target="_blank">Eski Denizli Topluluğu grubuna katılın →</a></p></div>')


def _ek_adlar():
    """data/katki-ek.json: açıklamalarda adı geçmeyen katkıcılar (sahibin isteğiyle eklenir)."""
    from pathlib import Path
    p = Path(__file__).resolve().parent / "data" / "katki-ek.json"
    return json.loads(p.read_text(encoding="utf-8")).get("adlar", []) if p.exists() else []


KOLEKSIYON_NOT = {
    "abdulhamid-albumleri": "İstanbul Üniversitesi Nadir Eserler Kütüphanesi, II. Abdülhamid Yıldız Albümleri",
    "l-illustration-1950": "L’Illustration de l’Orient dergisi, 1950 Denizli özel sayısı",
    "albert-eckstein": "Prof. Dr. Albert Eckstein (1891–1950) fotoğrafları",
    "josephine-powell": "Josephine Powell Koleksiyonu",
    "cengiz-bektas-pamukkale-1989": "Mimar Cengiz Bektaş’ın fotoğrafları",
    "cengiz-bektas-babadag": "Mimar Cengiz Bektaş’ın fotoğrafları",
    "cengiz-bektas-1976-deprem": "Mimar Cengiz Bektaş’ın fotoğrafları",
    "zehra-yetimalar": "Muallim Zehra Yetimalar ailesinin arşivi",
    "besim-yazici": "Resim öğretmeni Besim Yazıcı’nın arşivi (gönderen: Ziya Yazıcı)",
    "hasan-gonullu-belediye": "Belediye Başkanı Hasan Gönüllü dönemi (1974–1980) belediye albümü",
    "kasikci-ailesi": "Kaşıkçı ailesi (gönderen: Nilgün Kaşıkçı)",
    "kasap-ismail-albas": "İsmail Albaş’ın özel albümü",
    "gertrude-bell": "Gertrude Bell Archive, Newcastle University (CC BY-SA 4.0)",
    "marcel-jusserand": "Marcel Jusserand, “Souvenirs d’Orient”, 1900–1910; gallica.bnf.fr / Bibliothèque nationale de France",
}
# Açık lisanslı koleksiyonlar: fotoğraf sayfasının yapısal verisinde kaynak ve lisans
LISANSLI = {"gertrude-bell": ("Gertrude Bell Archive, Newcastle University", "https://creativecommons.org/licenses/by-sa/4.0/", "CC BY-SA 4.0"),
            "marcel-jusserand": ("gallica.bnf.fr / Bibliothèque nationale de France", "http://rightsstatements.org/vocab/NoC-OKLR/1.0/", "No Copyright - Other Known Legal Restrictions")}


def _anahtar(ad):
    return re.sub(r"\s+", " ", ad.replace("I", "ı").replace("İ", "i").lower()).strip()


def katki_tablosu(H):
    """Kişi başına fotoğraf ve bilgi sayısı: açıklamalardaki 'Gönderen:/Katkı:' adları (fotoğraf) ve onaylanan okur bilgileri (bilgi)."""
    T = {}
    def ekle(ad, tur, no):
        ad = re.sub(r"\s+", " ", ad).strip(" .:-")
        if len(ad.split()) < 2 or len(ad.split()) > 4 or any(ch.isdigit() for ch in ad) or len(ad) > 40:
            return
        k = _anahtar(ad)
        g = " ".join(("İ" if w[0] == "i" else w[0].upper()) + w[1:] for w in k.split())
        t = T.setdefault(k, {"ad": g, "foto": set(), "bilgi": set(), "son": ""})
        t[tur].add(no)
    for f, a in H["TEKIL"]:
        for m in re.finditer(r"(?:Gönderen|Katkı|Fotoğrafı gönderen)\s*:\s*([^\n.,;(]{3,40})", f["a"]):
            ekle(re.sub(r"^(Torunu|torunu)\s+", "", m.group(1)), "foto", f["no"])
        for x in f.get("ek", []):
            if x.get("gonderen"): ekle(x["gonderen"], "bilgi", f["no"])
    for ad in _ek_adlar():
        T.setdefault(_anahtar(ad), {"ad": ad, "foto": set(), "bilgi": set(), "son": ""})
    return sorted(T.values(), key=lambda t: (-(len(t["foto"]) + len(t["bilgi"])), t["ad"]))


def build_katkilar(H):
    """/katkilar/: fotoğraf gönderen ve fotoğrafları tanıyan herkes, katkı sayısıyla."""
    E, nokta = H["E"], H["nokta"]
    T = katki_tablosu(H)
    if not T:
        return
    from urllib.parse import quote
    HARF = "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ"
    def tr(ad):
        return [HARF.index(c) if c in HARF else 99 for c in ad.replace("i", "İ").upper() if c != " "]
    T = sorted(T, key=lambda t: tr(t["ad"]))
    satir = "".join(f'<li><a href="/ara/?q={quote(t["ad"])}"><b>{E(t["ad"])}</b></a></li>' for t in T)
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Katkı</p>
  <h1>Bu arşivi <em>birlikte</em> kuranlar</h1>
  <p class="giris">Fotoğraf gönderen, fotoğrafları tanıyıp bilgi yazan ve grubu ayakta tutan dostlarımız. Adınıza dokunursanız adınızın geçtiği fotoğrafları görürsünüz. Siz de <a href="/taniyor-musunuz/">bir fotoğrafı tanıyın</a> ya da <a href="/gonder/">fotoğraf gönderin</a>; adınız burada görünsün.</p>
</header>
<section class="bolum ust-yok katki-s">
  {moderator_kutusu(E)}
  <h2>Katkıda bulunanlar <small>(alfabetik)</small></h2>
  <ul class="katki-liste">{satir}</ul>
  <p class="kucuk">Adlar fotoğraf açıklamalarından, onaylanan okur bilgilerinden ve grubumuzdan derlenir. Adınız eksik ya da yanlışsa <a href="/kunye/">bize yazın</a>.</p>
</section>"""
    H["write"]("/katkilar/", H["layout"]("/katkilar/", "Katkıda bulunanlar", body,
                                         desc=f"Eski Denizli arşivine fotoğraf ve bilgi katan {nokta(len(T))} kişi.", cls="katkilar-s"))


def build_kunye(H):
    E, L, S = H["E"], H["L"], H["S"]
    kol = "".join(f'<li><a href="/fotograflar/{a["slug"]}/">{E(a["ad"])}</a><small>{E(KOLEKSIYON_NOT.get(a["slug"], ""))}</small></li>'
                  for a in H["ALB"] if a["grup"] == "koleksiyon")
    HARF = "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ"
    kisiler = sorted(katkilar(H["ALB"]), key=lambda x: [HARF.index(c) if c in HARF else 99 for c in x[0].replace("i", "İ").upper() if c != " "])
    kisi_html = "".join(f"<li>{E(ad)}</li>" for ad, _ in kisiler)
    toplam = len(H["TEKIL"])
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Künye</p>
  <h1>Bu arşiv kimin?</h1>
  <p class="giris">Hepimizin. Eski Denizli, 2014’ten beri Facebook’ta büyüyen bir topluluğun ortak emeği. Bu sitede o emeğin {H['nokta'](toplam)} fotoğrafı, albümleriyle ve açıklamalarıyla, kalıcı ve aranabilir biçimde duruyor.</p>
</header>
<section class="bolum kunye">
  <div class="kunye-izgara">
    <div>
      <h2>Yayın</h2>
      <p><b>Eski Denizli</b> · <a href="{L['facebook']}" rel="noopener">facebook.com/eskidenizli</a></p>
      <p>Site yapımı ve arşiv düzeni: Mustafa Ünal · <a href="https://mustafaunal.tr/" rel="noopener">mustafaunal.tr</a></p>
      <p>Kardeş siteler: <a href="https://acipayam.com/" rel="noopener">acipayam.com</a>, <a href="https://mustafaunal.tr/" rel="noopener">mustafaunal.tr</a></p>
      <h2>Şehit Bilgi Kapısı</h2>
      <p>Kayıtlar, T.C. Millî Savunma Bakanlığı’nın <a href="{S['sehit']['kaynak'][1]}" rel="noopener">{E(S['sehit']['kaynak'][0])}</a> verisinden derlenmiştir; özgün yazımı korunmuştur.</p>
      <h2 id="istatistik">İstatistik ve çerezler</h2>
      <p>Siteyi kaç kişinin ziyaret ettiğini ve hangi sayfalara bakıldığını ölçmek için, yalnızca izin verirseniz Google Analytics kullanıyoruz. Reklam ve kişiselleştirme kapalıdır; adınız, e-postanız gibi bilgiler toplanmaz. İzin vermezseniz hiçbir ölçüm çerezi yüklenmez.</p>
      <p><span data-istatistik-durum></span> <button type="button" class="dugme dugme-cizgi" data-istatistik-tercih>Tercihimi değiştir</button></p>
    </div>
    <div>
      <h2>Fotoğraflar ve haklar</h2>
      <p>Fotoğrafların büyük bölümü takipçilerimizin aile albümlerinden gönderildi; her birinin hakkı sahibine aittir. Burada yalnızca şehrin ortak hafızasını yaşatmak için, ticari olmayan amaçla yayımlanıyor.</p>
      <p><b>Fotoğrafınızın kaldırılmasını, adınızın eklenmesini ya da bir bilginin düzeltilmesini mi istiyorsunuz?</b> Fotoğraf numarasıyla bize yazın; en kısa sürede yerine getiririz.</p>
      <p><a class="dugme dugme-wa" href="{L['whatsapp']}" rel="noopener" target="_blank">{WA_IC}<span>WhatsApp’tan yazın</span></a></p>
      <p class="kucuk">Fotoğrafları kullanmak isterseniz lütfen önce bize sorun ve kaynak olarak “Eski Denizli” ile varsa gönderenin adını belirtin.</p>
    </div>
  </div>
  {moderator_kutusu(E)}
  <h2>Koleksiyonlar</h2>
  <ul class="kunye-liste">{kol}</ul>
  {f'<h2>Fotoğraf gönderen ve bilgi katan dostlarımız</h2><p class="kucuk">Bütün katkıcılarımızı <a href="/katkilar/">Katkıda bulunanlar</a> sayfasında görebilirsiniz. Adınız eksikse yazın, ekleyelim.</p><ul class="kunye-kisiler">{kisi_html}</ul>' if kisi_html else ''}
  <p>Ve fotoğrafların altına yorum yazan, “burası bizim sokak”, “bu benim dedem” diyen on binlerce takipçimiz. Bu arşiv sizinle büyüdü.</p>
</section>"""
    H["write"]("/kunye/", H["layout"]("/kunye/", "Künye", body,
                                      desc="Eski Denizli arşivinin künyesi: koleksiyonlar, fotoğraf gönderenler, haklar ve kaldırma talebi.",
                                      cls="kunye-s"))
