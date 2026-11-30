"""eskidenizli.com/ailemi-bul/: açıklamalarda ve okur bilgilerinde geçen kişi adlarından soyadı dizini.

Adlar otomatik bulunur: bilinen bir ad (data/adlar.txt) + büyük harfle başlayan soyadı. Her soyadına bir sayfa açılır;
fotoğraf sayfalarında da "Adı geçenler" satırı olur. Yanlış yakalanan ifadeler RED listesine eklenir.
"""
import json
import re

DUR = set("""bey beyin beyle beylerle hanım hanımın hanim efendi paşa paşanın ağa usta hatun hoca hocası hocam hocamız
albümü albümünden albümleri albümünü arşivi arşivinden arşivinde ailesi ailesinin ailesinden kızı oğlu eşi torunu anlatıyor
mektebi mektep mektebinin ilkmektebi okulu okulları okulunda okul ilkokulu ilkokulunun lisesi caddesi bulvarı sokağı sokak mahallesi
üniversitesi fakültesi eğitim bölümü sağlık evi tiyatro tiyatrosu tiyatronun tiyatrokare ödülü armağanı roman konağı türbesi bağı camii cami
parkı karyesi köyü ticaret kütüphanesi eserler yağlı güreşleri matematik kimya imparatorluğu osmanlı seccadesi kimdir cumhuriyet hayatı
teorisini savaşını bayramı bayramında saati atelier ilk denizli izmir ankara istanbul nazilli kastamonu çivril pamukkale acıpayam tavas
buldan honaz sarayköy gönderen katkı alıntı fotoğrafı fotoğraf fotoğrafta yapay gazeteci eğitimci aile kırkpınar başpehlivanı öğretmenim ögretmenim ilkoku ılkoku kız aralık ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım baba arka arkadaşları""".split())
UNVAN = set("gazi cumhur önder dr prof doç hacı hafız merhum rahmetli muallim avukat eczacı ecz öğretmen vali müftü sayın".split())
RED = {"Sevgi Yukarıdan Gelir", "Yeter Bile Diyemiyorum", "Umut Hep Var", "Işık Yok", "Mustafa Böyle", "Hasan Anlatıyor", "Can Veren Pervaneler",
       "Eşref Saati", "Özgür Pamukkale", "Ebru Atelier", "Yeter Artık", "Münir Münir", "Sultan Sarı", "Aziz Ahmet", "Yeter Bile", "Mustafa Ali"}
TOK = re.compile(r"[A-Za-zÇĞİÖŞÜçğıöşüÂÎÛâîû]+(?:['’][A-Za-zçğıöşüÇĞİÖŞÜ]+)?|\n|[^\sA-Za-zÇĞİÖŞÜçğıöşüÂÎÛâîû]")


def kucuk(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def bas(s):
    s = kucuk(s)
    return ({"i": "İ", "ı": "I"}.get(s[0]) or s[0].upper()) + s[1:]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", kucuk(s).translate(str.maketrans("çğıöşüâîû", "cgiosuaiu"))).strip("-")


def _adlar_yukle(D):
    return {kucuk(w) for l in (D / "adlar.txt").read_text(encoding="utf-8").splitlines() if not l.startswith("#") for w in l.split()}


def adlar(metin, AD):
    """Metindeki kişi adları: ['Ziya Yazıcı', 'Mustafa Kemal Atatürk', …]"""
    t, out, i = TOK.findall(metin or ""), [], 0
    kok = lambda w: re.split(r"['’]", w)[0]
    buyuk = lambda w: w[0].isalpha() and w[0].isupper()
    while i < len(t):
        if not (buyuk(t[i]) and kucuk(kok(t[i])) in AD):
            i += 1; continue
        parca, j, soyad_var = [], i, False
        while j < len(t) and buyuk(t[j]) and len(parca) < 4:
            k = kucuk(kok(t[j]))
            if k in DUR or k in UNVAN or len(kok(t[j])) < 3 or kok(t[j]) in parca:
                break
            if soyad_var and k in AD and j + 1 < len(t) and buyuk(t[j + 1]):
                break  # yeni bir ad başlıyor (virgülsüz sayılan adlar)
            parca.append(kok(t[j]))
            if k not in AD: soyad_var = True
            j += 1
            if kok(t[j - 1]) != t[j - 1]: break  # ek almış söz ('Yazıcı'nın): ad burada biter
        if len(parca) >= 2:
            ad = " ".join(bas(p) for p in parca)
            if ad not in RED:
                out.append(ad)
        i = max(j, i + 1)
    return out


def topla(H):
    AD = _adlar_yukle(H["DATA"])
    S = {}      # soyadı slug → {"ad": görünen, "kisi": {tam ad: set(no)}, "foto": [(f, a)]}
    FOTO_AD = {}
    for f, a in H["TEKIL"]:
        metinler = [f["a"]] + [x["metin"] for x in f.get("ek", [])]
        bulunan = []
        for m in metinler:
            bulunan += adlar(m, AD)
        bulunan += [" ".join(bas(p) for p in x["gonderen"].split()) for x in f.get("ek", []) if len((x.get("gonderen") or "").split()) in (2, 3)]
        gorulen = []
        for ad in bulunan:
            if ad in gorulen: continue
            gorulen.append(ad)
            sl = slug(ad.split()[-1])
            if len(sl) < 3: continue
            s = S.setdefault(sl, {"ad": ad.split()[-1], "kisi": {}, "foto": [], "no": set(), "yazim": {}})
            s["yazim"][ad.split()[-1]] = s["yazim"].get(ad.split()[-1], 0) + 1
            s["ad"] = max(s["yazim"], key=lambda w: (s["yazim"][w], w))  # en çok geçen yazımı
            s["kisi"].setdefault(ad, set()).add(f["no"])
            if f["no"] not in s["no"]:
                s["no"].add(f["no"]); s["foto"].append((f, a))
            FOTO_AD.setdefault(f["no"], []).append((ad, sl))
    return S, FOTO_AD


HARF = "ABCÇDEFGHIİJKLMNOÖPRSŞTUÜVYZ"


def sirala(s):
    return [HARF.index(c) if c in HARF else 99 for c in s.upper().replace("i", "İ")]


def build(H):
    E, kare, nokta = H["E"], H["kare"], H["nokta"]
    S, FOTO_AD = topla(H)
    H["FOTO_AD"] = FOTO_AD
    liste = sorted(S.items(), key=lambda x: sirala(bas(x[1]["ad"]).replace("ı", "I")))
    for sl, s in liste:
        kisiler = sorted(s["kisi"].items(), key=lambda x: (-len(x[1]), x[0]))
        cip = "".join(f'<li><a href="#k-{slug(ad)}">{E(ad)}</a> <small>{len(n)}</small></li>' for ad, n in kisiler)
        bolum = ""
        for ad, nolar in kisiler:
            F = [(f, a) for f, a in s["foto"] if f["no"] in nolar]
            bolum += f'<h2 class="onyil-bas" id="k-{slug(ad)}">{E(ad)} <small>{len(F)} fotoğraf</small></h2><div class="album-sayfa">{"".join(kare(f, a) for f, a in F)}</div>'
        body = f"""<header class="sayfa-bas">
  <p class="dosya"><a href="/ailemi-bul/">Ailemi bul</a></p>
  <h1>“{E(s['ad'])}” adı geçen <em>fotoğraflar</em></h1>
  <p class="giris">Arşivde {E(s['ad'])} soyadıyla {nokta(len(kisiler))} kişi, {nokta(len(s['foto']))} fotoğraf. Kimi fotoğrafta görünüyor, kimi fotoğrafı gönderen ya da hakkında bilgi yazan.</p>
  <ul class="aile-kisiler">{cip}</ul>
</header>
<section class="bolum ust-yok">{bolum}
  <div class="aile-not"><p><b>Bu aileden bir fotoğrafınız ya da bilginiz mi var?</b> Fotoğrafı <a href="/gonder/">buradan gönderin</a>; tanıdığınız bir yüz varsa fotoğrafın sayfasındaki kutuya yazın.</p>
  <p class="kucuk">Adlar fotoğraf açıklamalarından otomatik derlenir; yanlış ya da eksik bir şey görürseniz <a href="/kunye/">bize yazın</a>.</p></div>
</section>"""
        yol = f"/ailemi-bul/{sl}/"
        H["write"](yol, H["layout"](yol, f"{s['ad']} · Ailemi bul", body,
                                    desc=f"Eski Denizli arşivinde {s['ad']} adının geçtiği {nokta(len(s['foto']))} fotoğraf: " + ", ".join(a for a, _ in kisiler[:6]) + ".",
                                    cls="aile-s"))
    veri = [[sl, s["ad"], len(s["foto"]), sorted(s["kisi"])] for sl, s in liste]
    (H["OUT"] / "veri" / "aileler.json").write_text(json.dumps(veri, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    harfler, gruplar = [], {}
    for sl, s in liste:
        h = bas(s["ad"])[0]
        gruplar.setdefault(h, []).append((sl, s))
    dizin = ""
    for h, L in gruplar.items():
        harfler.append(f'<a href="#h-{slug(h) or h}">{E(h)}</a>')
        dizin += (f'<h2 class="onyil-bas" id="h-{slug(h) or h}">{E(h)}</h2><ul class="aile-dizin">' +
                  "".join(f'<li><a href="/ailemi-bul/{sl}/">{E(s["ad"])}</a> <small>{len(s["foto"])}</small></li>' for sl, s in L) + "</ul>")
    toplam_kisi = sum(len(s["kisi"]) for s in S.values())
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Ailemi bul</p>
  <h1>Arşivde <em>aileniz</em> var mı?</h1>
  <p class="giris">Soyadınızı ya da bir büyüğünüzün adını yazın. Fotoğraf açıklamalarında ve okurlarımızın yazdıklarında adı geçen {nokta(toplam_kisi)} kişi, {nokta(len(S))} soyadı.</p>
  <form class="foto-ara genis aile-ara" role="search" onsubmit="return false"><label for="aile-q">Soyadı ya da ad</label>
    <div><input id="aile-q" type="search" placeholder="Örn. Yazıcı, Kaşıkçı, Ahmet" autocomplete="off"></div></form>
  <div id="aile-sonuc" aria-live="polite"></div>
</header>
<section class="bolum ust-yok">
  <nav class="aile-harf" aria-label="Harfler">{"".join(harfler)}</nav>
  {dizin}
  <div class="aile-not"><p><b>Adınızı bulamadınız mı?</b> <a href="/ara/">Bütün arşivde arayın</a>; ya da ailenizin fotoğraflarını <a href="/gonder/">bize gönderin</a>. Bir fotoğrafta tanıdığınız birini görürseniz fotoğrafın altındaki kutuya adını yazın: onaylanınca burada da görünür.</p></div>
</section>"""
    H["write"]("/ailemi-bul/", H["layout"]("/ailemi-bul/", "Ailemi bul", body,
                                           desc=f"Eski Denizli fotoğraflarında adı geçen {nokta(toplam_kisi)} kişi: soyadınızı yazın, ailenizin fotoğraflarını bulun.",
                                           cls="aile-s"))
    return len(S), toplam_kisi
