#!/usr/bin/env python3
"""'Eski Denizli · Denizli’nin Ortak Hafızası' fotoğraf kitabı taslağı (A4, baskıya hazır PDF).

Kullanım: python3 tools/kitap_pdf.py  →  medya/kitap-pdf/eski-denizli-albumu-taslak.pdf (site için, 25 MB altı)
          NOT: Kasım 2026 itibarıyla kitap henüz YAYIMLANMIYOR; build.py bu klasörü siteye koymaz, Kitaplık'ta yalnız tanıtım var.
          python3 tools/kitap_pdf.py --baski <klasör>  →  matbaa sürümü: filigransız asıllar, 3 mm taşma payı,
          eğik ve gölgeli baskılar, yüksek kalite (siteye konmaz).
Seçim: açıklamalı, çözünürlüğü yeterli, soru olmayan fotoğraflar; bölümlere göre, yıla göre sıralı.
"""
import hashlib, importlib.util, re, subprocess, sys, tempfile, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
BOLUMLER = [
    ("Meydanlar, sokaklar, yapılar", "Delikliçınar’dan Bayramyeri’ne, Kaleiçi’nden istasyona: bir şehrin değişen yüzü.",
     ["manzara-ve-mimari", "deliklicinar-yeni-cami", "kartpostallar"], 34),
    ("Çarşı, dükkân, gündelik hayat", "Esnaf, pazar, sinema, düğün, piknik: sıradan günlerin kıymetli kareleri.",
     ["gundelik-hayat", "cemiyet-ve-ticaret", "otomobil-otobus-kamyon", "dunya-hep-renkliydi", "grup-paylasimlarindan", "okurlardan"], 32),
    ("Okullar, bayramlar, törenler", "Sınıf fotoğrafları, 19 Mayıslar, 29 Ekimler, seçimler.",
     ["okul-hatiralari", "denizli-lisesi-19-mayis", "bayram-toren-secim", "denizlispor-ve-spor"], 30),
    ("Pamukkale ve antik kentler", "Travertenlerin herkese açık olduğu yıllardan Hierapolis ve Laodikeia’ya.",
     ["pamukkale-ve-antik-kentler", "cengiz-bektas-pamukkale-1989"], 24),
    ("İlçeler ve köyler", "Acıpayam’dan Çivril’e, Denizli’nin ilçelerinden.",
     ["acipayam-ve-cameli", "babadag", "buldan-ve-guney", "cal-baklan-bekilli", "civril", "honaz", "saraykoy", "serinhisar", "tavas-kale-beyagac", "cardak-ve-bozkurt"], 28),
    ("Tarihin tanıkları", "Milli Mücadele, Cumhuriyet’in ilk yılları, 1938, eski albümler ve koleksiyonlar.",
     ["milli-mucadele-heyet-i-milliye", "ataturk-ugurlama-1938", "abdulhamid-albumleri", "l-illustration-1950", "albert-eckstein",
      "josephine-powell", "zehra-yetimalar", "besim-yazici", "hasan-gonullu-belediye", "cengiz-bektas-1976-deprem", "gravurler"], 30),
]


GECICI = Path(tempfile.mkdtemp(prefix="kitap-"))
IZLER = []
CIKAR = {"0521"}  # elle: aynı fotoğrafın başka taraması (0490 ile aynı)


def dhash(fid, n=16):
    from PIL import Image
    im = Image.open(ROOT / "medya" / "k" / f"{fid}.webp").convert("L").resize((n + 1, n))
    px = im.load(); v = 0
    for y in range(n):
        for x in range(n):
            v = (v << 1) | (px[x, y] > px[x + 1, y])
    return v


ARGV = list(sys.argv)
BASKI = "--baski" in ARGV  # matbaa sürümü
FILIGRANSIZ = "213b4b6"  # filigran basılmadan önceki son değişiklik: fotoğrafların asılları git geçmişinde bu noktada


def asil(yol):
    """Matbaa sürümü için filigransız asıl: önce git geçmişi, sonra panelden/okurdan gelenlerin gelen/ klasörü; yoksa sitedeki dosya."""
    import io
    rel = yol.relative_to(ROOT).as_posix()
    if rel.startswith("medya/"):
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{FILIGRANSIZ}:{rel}"], capture_output=True)
        if r.returncode == 0 and r.stdout: return io.BytesIO(r.stdout)
        for g in (ROOT / "gelen").glob(yol.stem + ".*"): return g
    return yol


def baski_jpg(yol):
    """Site sürümünde en uzun kenar 1250 px (Cloudflare dosya sınırı 25 MB); matbaa sürümünde asıl boyut, yüksek kalite, filigransız."""
    from PIL import Image
    hedef = GECICI / (yol.stem + ".jpg")
    if not hedef.exists():
        im = Image.open(asil(yol) if BASKI else yol).convert("RGB")
        if BASKI: im.save(hedef, quality=92, optimize=True, subsampling=0)
        else: im.thumbnail((1250, 1250), Image.LANCZOS); im.save(hedef, quality=55, optimize=True, progressive=True)
    return hedef


def main():
    spec = importlib.util.spec_from_file_location("b", ROOT / "build.py"); b = importlib.util.module_from_spec(spec)
    sys.argv = ["build.py"]; spec.loader.exec_module(b)
    import mekan
    TAM = b.J("tam-boy.json")
    E = lambda s: html.escape(s or "")  # noqa: E731
    kullanilan, bolum_html, toplam = set(), [], 0
    M = __import__("json").loads((ROOT / "data" / "mekanlar.json").read_text(encoding="utf-8"))
    FOTO_MEKAN, DIZIN, YILLAR = {}, {}, []
    for m, F in mekan.topla(b.ALB, M)[0]:
        for f, a, y in F: FOTO_MEKAN.setdefault(f["id"], []).append(m)
    import json as _j
    SH = _j.loads((ROOT / "data" / "sehir.json").read_text(encoding="utf-8"))
    TEKRAR = _j.loads((ROOT / "data" / "tekrarlar.json").read_text(encoding="utf-8"))
    NO = {f["no"]: (f, a) for f, a in b.TEKIL}
    bul = lambda n: NO.get(TEKRAR.get(n, n))
    for x in SH["kaybolan"]:
        for n in x["foto"][:3]:
            if bul(n): kullanilan.add(bul(n)[0]["no"])
    for bi, (baslik, alt, sluglar, adet) in enumerate(BOLUMLER, 1):
        aday = []
        for f, a in b.TEKIL:
            if a["slug"] not in sluglar or f["no"] in kullanilan or f["no"] in CIKAR:
                continue
            c = f["a"].strip()
            if not (20 <= len(c) <= 260) or "?" in c or re.search(r"\b(bilen|bilgi|tanıyan|kimdir|neresi|var mı|hatırlayan)\b", c.lower()):
                continue
            boy = max(TAM.get(f["id"], [f["w"], f["h"]]))
            if boy < 900 or not (0.6 <= f["w"] / f["h"] <= 1.95):
                continue
            puan = (2 if mekan.yil(c) else 0) + (1 if f["id"] in TAM else 0) + (1 if 40 <= len(c) <= 180 else 0)
            aday.append((puan, hashlib.md5(f["id"].encode()).hexdigest(), f, a))
        aday.sort(key=lambda x: (-x[0], x[1]))
        secim, ilk30 = [], set()
        for _, _, f, a in aday:
            anahtar = re.sub(r"\W", "", f["a"].lower())[:30]
            if anahtar in ilk30:
                continue
            h = dhash(f["id"])
            if any(bin(h ^ x).count("1") <= 34 for x in IZLER):
                continue  # başka taraması / çok benzeri zaten seçildi
            IZLER.append(h); ilk30.add(anahtar); secim.append((f, a))
            if len(secim) >= adet:
                break
        secim.sort(key=lambda x: (mekan.yil(x[0]["a"]) or 3000, x[0]["no"]))
        kullanilan |= {f["no"] for f, a in secim}
        toplam += len(secim)
        fig = []
        for f, a in secim:
            kaynak = baski_jpg(ROOT / "medya" / ("t" if f["id"] in TAM else "b") / f"{f['id']}.{'webp' if f['id'] in TAM else 'jpg'}")
            yatay = f["w"] >= f["h"] * 1.05
            y = mekan.yil(f["a"])
            yerler = [m["ad"] for m in FOTO_MEKAN.get(f["id"], [])]
            for m in yerler: DIZIN.setdefault(m, []).append(f["no"])
            if y: YILLAR.append(y)
            egim = ("-4", "3", "-2", "5")[len(fig) % 4]
            kunye = " · ".join([f"No. {f['no']}"] + ([str(y)] if y else []) + yerler[:2])
            fig.append(f'<figure class="{"yatay" if yatay else "dikey"}"><div class="baski"><i class="bant" style="transform:rotate({egim}deg)"></i><img src="file://{kaynak}"></div>'
                       f'<figcaption><span class="kunye">{E(kunye)}</span>{E(" ".join(f["a"].split()))}</figcaption></figure>')
        kapak_f = next((f for f, a in secim if f["w"] >= f["h"] * 1.2), secim[0][0])
        kp = baski_jpg(ROOT / "medya" / ("t" if kapak_f["id"] in TAM else "b") / f"{kapak_f['id']}.{'webp' if kapak_f['id'] in TAM else 'jpg'}")
        bolum_html.append(f'<section class="bolum"><div class="bolum-kapak"><span class="bno">{bi:02d}</span><h2>{E(baslik)}</h2><p>{E(alt)}</p>'
                          f'<div class="baski kb"><i class="bant"></i><img src="file://{kp}"></div><small>{len(secim)} fotoğraf</small></div>{"".join(fig)}</section>')
    def resim(f):
        return baski_jpg(ROOT / "medya" / ("t" if f["id"] in TAM else "b") / f"{f['id']}.{'webp' if f['id'] in TAM else 'jpg'}")
    bn = len(BOLUMLER)
    # Kaybolan Denizli
    kb = []
    for x in SH["kaybolan"]:
        F = [bul(n)[0] for n in x["foto"] if bul(n)][:3]
        if not F: continue
        kucuk = "".join(f'<div class="baski kc"><img src="file://{resim(f)}"></div>' for f in F[1:])
        kb.append(f'<article class="kayip"><div class="baski"><i class="bant"></i><img src="file://{resim(F[0])}"></div>'
                  f'<div class="kayip-yazi"><span class="kunye">{E(" · ".join(z for z in [x["yil"] and "Yıkıldı: " + x["yil"], x["yer"]] if z))}</span><h3>{E(x["ad"])}</h3><p>{E(x["not"])}</p>'
                  f'<p class="nolar">No. {", ".join(f["no"] for f in F)}</p>{f"<div class=kclar>{kucuk}</div>" if kucuk else ""}</div></article>')
    bn += 1; BOLUM_EK = [("Kaybolan Denizli", bn)]
    ilk = bul(SH["kaybolan"][2]["foto"][0])[0]
    bolum_html.append(f'<section class="bolum"><div class="bolum-kapak"><span class="bno">{bn:02d}</span><h2>Kaybolan Denizli</h2><p>Yıkılan camiler, okullar, hastaneler, hanlar ve konaklar. Artık olmayan yapılar, geriye kalan fotoğraflarıyla.</p>'
                      f'<div class="baski kb"><i class="bant"></i><img src="file://{resim(ilk)}"></div><small>{len(kb)} yapı ve yer</small></div><div class="kayiplar">{"".join(kb)}</div></section>')
    toplam += sum(1 for x in SH["kaybolan"] for n in x["foto"][:3] if bul(n))
    # Belgelerle Denizli: devlet arşivinden seçilmiş belgeler
    BELGE = ["3388", "3382", "3386", "3398", "3395", "3502", "3501", "3500", "3503", "3522", "3511", "3427", "3469", "3467", "3515", "3516"]
    bel = []
    for n in BELGE:
        if n not in NO: continue
        f = NO[n][0]
        satir = [z for z in f["a"].split("\n") if z.strip() and not z.startswith("Kaynak:")]
        kaynak = next((z for z in f["a"].split("\n") if z.startswith("Kaynak:")), "")
        govde = " ".join(satir[1:])
        if len(govde) > 900: govde = govde[:880].rsplit(" ", 1)[0] + "…"
        yatay = f["w"] >= f["h"] * 1.05
        bel.append(f'<figure class="belge {"yatay" if yatay else "dikey"}"><div class="baski"><img src="file://{resim(f)}"></div>'
                   f'<figcaption><span class="kunye">No. {f["no"]}</span><b>{E(satir[0] if satir else "")}</b> {E(govde)}<small>{E(kaynak.replace("Kaynak: ", ""))}</small></figcaption></figure>')
        toplam += 1
    bn += 1; BOLUM_EK.append(("Belgelerle Denizli", bn))
    bolum_html.append(f'<section class="bolum"><div class="bolum-kapak"><span class="bno">{bn:02d}</span><h2>Belgelerle Denizli</h2><p>Cumhurbaşkanlığı Devlet Arşivleri’nden: Gazi imzalı kararnameler, Goca Mektep’in 1926 çizimleri, okul defterleri, Talebe Yurdu’nun inşaatı. Osmanlıca ve eski yazılar günümüz Türkçesiyle.</p>'
                      f'<small>{len(bel)} belge</small></div>{"".join(bel)}</section>')
    # eski ve yeni: aynı yerin dünü ve bugünü
    EY = __import__("json").loads((ROOT / "data" / "eski-yeni.json").read_text(encoding="utf-8"))
    ey_html = "".join(f'<figure class="ey"><div class="baski"><img src="file://{baski_jpg(ROOT / "medya" / "ey" / (e["id"] + "-e.jpg"))}"><small>DÜN</small></div>'
                      f'<div class="baski"><img src="file://{baski_jpg(ROOT / "medya" / "ey" / (e["id"] + "-y.jpg"))}"><small>BUGÜN</small></div><figcaption>{E(e["baslik"])}</figcaption></figure>'
                      for e in EY if (ROOT / "medya" / "ey" / (e["id"] + "-e.jpg")).exists())
    bolum_html.append(f'<section class="bolum"><div class="bolum-kapak"><span class="bno">{bn + 1:02d}</span><h2>Eski ve yeni</h2><p>Aynı yerin dünü ve bugünü: değişen meydanlar, kaybolan yapılar, yerinde duranlar.</p><small>{len(EY)} karşılaştırma</small></div>{ey_html}</section>')
    # onyıl şeridi: arşivin tamamında hangi döneme ait kaç fotoğraf var
    say = {}
    for f, a in b.TEKIL:
        y = mekan.yil(f["a"])
        if y: k = mekan.onyil(y)[1]; say[k] = say.get(k, 0) + 1
    sira = sorted(say, key=lambda k: (k != "1900 öncesi", k))
    en = max(say.values())
    serit = "".join(f'<div class="cubuk"><i style="height:{max(3, round(60 * say[k] / en))}mm"></i><b>{k.replace("’ler", "").replace(" ve sonrası", "+").replace(" öncesi", " önc.")}</b><small>{say[k]}</small></div>' for k in sira)
    # mekân dizini
    dizin = "".join(f'<p><b>{E(m)}</b> {", ".join(sorted(set(v)))}</p>' for m, v in sorted(DIZIN.items(), key=lambda x: x[0].replace("Ç", "C~").replace("İ", "I~").replace("Ö", "O~").replace("Ş", "S~").replace("Ü", "U~")))
    zc = "".join(f'<li><b>{E(z["yil"])}</b><div><i>{E(z["baslik"])}</i>{" " + E(z["not"]) if z["not"] else ""}</div></li>' for z in SH["zaman"])
    import qrcode, io, base64
    qb = io.BytesIO(); qrcode.make("https://eskidenizli.com/gonder/", border=1, box_size=8).save(qb, format="PNG")
    qr = "data:image/png;base64," + base64.b64encode(qb.getvalue()).decode()
    icerik = "".join(f'<li><span>{i:02d}</span>{E(bb[0])}</li>' for i, bb in enumerate(BOLUMLER, 1)) + "".join(f'<li><span>{i:02d}</span>{E(t)}</li>' for t, i in BOLUM_EK) + f'<li><span>{bn + 1:02d}</span>Eski ve yeni</li><li><span>·</span>Zaman çizelgesi</li><li><span>·</span>Mekân dizini</li>'
    katki = __import__("sayfalar").katkilar(b.ALB)
    kisiler = ", ".join(ad for ad, _ in katki)
    KAPAK_CSS = __import__("kapak_on").CSS + "\n.onk { page-break-after: always; }"
    page = f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><link rel="stylesheet" href="file://{ROOT / "assets" / "fonts" / "fonts.css"}"><style>
/* Karma tasarım: A müze kataloğu (krem kâğıt, serif anlatı) + B dergi (Oswald başlıklar, turkuaz) + C aile albümü (koyu karton, beyaz kenarlı baskılar, daktilo künye) */
@page {{ size: A4; margin: 18mm 18mm 20mm; background: #F4EEE2;
  @bottom-center {{ content: counter(page); font: 9pt Daktilo; color: #2F8F8B; }} }}
@page :first {{ margin: 0; background: #2E2A26; @bottom-center {{ content: none; }} }}
@page acik {{ margin: 18mm 18mm 20mm; background: #F4EEE2; @bottom-center {{ content: counter(page); font: 9pt Daktilo; color: #2F8F8B; }} }}
@page koyu {{ margin: 0; background: #2E2A26; @bottom-center {{ content: none; }} }}
body {{ font: 11pt/1.6 "Old Standard", serif; color: #2B2620; margin: 0; }}
.doku {{ background: #2E2A26 radial-gradient(#3b3631 1px, transparent 1.2px) 0 0 / 2.2mm 2.2mm; }}
/* kapak */
.kapak {{ height: 297mm; color: #EDE6D6; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 9mm; page-break-after: always; text-align: center; }}
.kapak img.logo {{ width: 26mm; height: 26mm; }}
.etiket {{ background: #EDE6D6; color: #2B2620; padding: 9mm 14mm 7mm; transform: rotate(-1.4deg); box-shadow: 0 3mm 7mm rgba(0,0,0,.45); }}
.etiket small {{ font: 9pt Daktilo; letter-spacing: .18em; color: #2F8F8B; }}
.etiket h1 {{ font: 700 40pt/1 "Old Standard", serif; margin: 3mm 0 2mm; }}
.etiket p {{ font: 10.5pt Daktilo; margin: 0; }}
.kapak .baski {{ width: 125mm; transform: rotate(2.2deg); }}
.kapak .alt {{ font: 700 10pt Oswald; letter-spacing: .3em; color: #6FD0C9; text-transform: uppercase; }}
/* albüm baskısı (beyaz kenarlı fotoğraf) ve bant */
.baski {{ position: relative; display: inline-block; background: #fff; padding: 3mm 3mm 3.4mm; border: .3mm solid #D9CFBB; border-bottom-width: .9mm; border-right-width: .6mm; max-width: 100%; box-sizing: border-box; }}
.baski img {{ display: block; max-width: 100%; }}
.bant {{ position: absolute; top: -3mm; left: 50%; width: 26mm; height: 7mm; margin-left: -13mm; background: #A8DDD8; transform: rotate(-3deg); }}
figure {{ margin: 0 0 6mm; padding-top: 4mm; break-inside: avoid; text-align: center; }}
figure.yatay .baski img {{ max-height: 94mm; }}
figure.dikey {{ page-break-before: always; }} figure.dikey .baski img {{ max-height: 196mm; }}
figcaption {{ text-align: left; font: italic 11pt/1.5 "Old Standard", serif; margin: 4mm 2mm 0; }}
.kunye {{ display: block; font: normal 8.5pt Daktilo; color: #2F8F8B; margin-bottom: 1mm; letter-spacing: .02em; }}
/* bölüm açılışı: koyu karton, dergi başlığı */
.bolum-kapak {{ page: koyu; page-break-before: always; page-break-after: always; height: 297mm; box-sizing: border-box; padding: 34mm 22mm 0; color: #EDE6D6;
  background: #2E2A26 radial-gradient(#3b3631 1px, transparent 1.2px) 0 0 / 2.2mm 2.2mm; }}
.bno {{ display: block; font: 700 92pt/.9 Oswald; color: #6FD0C9; }}
.bolum-kapak h2 {{ font: 700 36pt/1.02 Oswald; text-transform: uppercase; margin: 5mm 0 5mm; letter-spacing: .01em; }}
.bolum-kapak p {{ font: italic 14pt/1.5 "Old Standard", serif; color: #CFC6B2; max-width: 135mm; margin: 0; }}
.bolum-kapak .kb {{ margin-top: 14mm; width: 120mm; transform: rotate(-1.6deg); }}
.bolum-kapak small {{ display: block; margin-top: 8mm; font: 10pt Daktilo; color: #9C9381; }}
.etiket p.haz {{ margin-top: 4mm; font: 700 10pt Oswald; letter-spacing: .22em; text-transform: uppercase; color: #2F8F8B; }}
.ickapak {{ page-break-after: always; height: 240mm; display: flex; flex-direction: column; align-items: center; text-align: center; padding-top: 40mm; box-sizing: border-box; }}
.ickapak small {{ font: 9pt Daktilo; letter-spacing: .3em; color: #2F8F8B; }}
.ickapak h1 {{ font: 700 38pt/1.05 "Old Standard", serif; margin: 6mm 0 3mm; }}
.ickapak .alt {{ font: italic 14pt "Old Standard", serif; margin: 0; }}
.ickapak .yazar {{ margin: 30mm 0 0; font: 9pt Daktilo; letter-spacing: .12em; color: #8A7B63; }}
.ickapak .yazar b {{ display: block; margin-top: 3mm; font: 700 22pt Oswald; letter-spacing: .06em; text-transform: uppercase; color: #2B2620; }}
.ickapak img {{ width: 22mm; height: 22mm; margin-top: auto; }}
.ickapak .yer {{ font: 9pt Daktilo; color: #8A7B63; margin: 4mm 0 0; }}
.imzali {{ margin-top: 8mm; text-align: right; font: italic 15pt "Old Standard", serif; }}
.imzali small {{ display: block; font: 8.5pt Daktilo; color: #8A7B63; font-style: normal; }}
.kunye-blok {{ margin-top: 30mm; padding-top: 4mm; border-top: .4pt solid #B8AD97; font: 8.5pt/1.7 Daktilo; color: #6D624F; }}
.kunye-blok b {{ font: 700 11pt "Old Standard", serif; color: #2B2620; }}
.arka .imza2 {{ margin-top: 3mm; font: 9pt Daktilo; color: #9C9381; }}
/* giriş, içindekiler, zaman */
h2.bas {{ font: 700 26pt/1.05 Oswald; text-transform: uppercase; margin: 0 0 6mm; }}
h2.bas::before {{ content: ""; display: block; width: 16mm; height: 1.6mm; background: #2F8F8B; margin-bottom: 4mm; }}
.giris {{ page-break-after: always; padding-top: 22mm; }}
.giris p {{ font-size: 12pt; line-height: 1.75; text-align: justify; hyphens: auto; max-width: 150mm; }}
.giris p.ilk::first-letter {{ float: left; font: 700 40pt/.85 "Old Standard", serif; margin: 1.5mm 2.5mm 0 0; color: #2F8F8B; }}
.taslak {{ border-left: 1.6mm solid #2F8F8B; background: #EAE2D1; padding: 4mm 5mm; font: 9pt/1.5 Daktilo; margin-top: 10mm; }}
.icindekiler {{ page-break-after: always; padding-top: 22mm; }}
.icindekiler ol {{ list-style: none; padding: 0; margin: 6mm 0 0; }}
.icindekiler li {{ display: flex; align-items: baseline; gap: 6mm; padding: 3.5mm 0; border-bottom: .4pt dashed #B8AD97; font: 15pt "Old Standard", serif; }}
.icindekiler li span {{ font: 700 20pt Oswald; color: #2F8F8B; width: 14mm; }}
.zaman {{ page-break-after: always; padding-top: 22mm; }}
.zaman p {{ font-size: 12pt; max-width: 150mm; }}
.serit {{ display: flex; align-items: flex-end; gap: 2mm; height: 85mm; margin-top: 10mm; border-bottom: .8pt solid #2B2620; }}
.cubuk {{ flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 1mm; }}
.cubuk i {{ display: block; width: 100%; background: #2F8F8B; }}
.cubuk b {{ font: 700 9pt Oswald; }} .cubuk small {{ font: 7.5pt Daktilo; color: #8A7B63; }}
/* eski ve yeni */
figure.ey {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; align-items: start; }}
figure.ey .baski img {{ max-height: 78mm; width: 100%; object-fit: cover; }}
figure.ey small {{ position: absolute; top: 5mm; left: 5mm; background: #2E2A26; color: #EDE6D6; font: 700 8pt Oswald; letter-spacing: .15em; padding: .8mm 2.4mm; }}
figure.ey figcaption {{ grid-column: 1 / -1; }}
/* kaybolan denizli */
.kayiplar {{ page: acik; page-break-before: always; }} .bolum-kapak + figure.belge {{ page-break-before: always; }}
.kayip, .kayip * {{ color: #2B2620; }}
.kayip {{ display: flex; gap: 7mm; align-items: start; margin: 0 0 9mm; padding-top: 4mm; break-inside: avoid; }}
.kayip > .baski {{ flex: 0 0 92mm; }} .kayip-yazi {{ flex: 1; }}
.kayip .baski img {{ max-height: 80mm; width: 100%; object-fit: cover; }}
.kayip h3 {{ font: 700 17pt/1.1 Oswald; text-transform: uppercase; margin: 1mm 0 2mm; }}
.kayip p {{ margin: 0 0 2mm; font-size: 10.5pt; line-height: 1.55; }}
.kayip .nolar {{ font: 8pt Daktilo; color: #8A7B63; }}
.kclar {{ display: flex; gap: 3mm; margin-top: 2mm; }} .kclar .kc {{ padding: 1.5mm; }} .kclar .kc img {{ width: 30mm; height: 24mm; object-fit: cover; }}
/* belgeler */
figure.belge figcaption {{ font-size: 10pt; line-height: 1.55; }}
figure.belge figcaption b {{ display: block; font: 700 12pt "Old Standard", serif; margin-bottom: 1.5mm; font-style: normal; }}
figure.belge figcaption small {{ display: block; margin-top: 2mm; font: 7.5pt Daktilo; color: #8A7B63; font-style: normal; }}
figure.belge.dikey .baski img {{ max-height: 150mm; }}
/* zaman çizelgesi */
.zcz {{ page-break-before: always; padding-top: 22mm; }}
.zcz ol {{ list-style: none; padding: 0; margin: 6mm 0 0; border-left: 1.2mm solid #A8DDD8; }}
.zcz li {{ display: grid; grid-template-columns: 24mm 1fr; gap: 4mm; padding: 2.2mm 0 2.2mm 5mm; break-inside: avoid; font-size: 10pt; line-height: 1.45; }}
.zcz li b {{ font: 700 12pt Oswald; color: #2F8F8B; }} .zcz li i {{ font-weight: 700; font-style: normal; }}
/* dizin ve son */
.dizin {{ page-break-before: always; columns: 2; column-gap: 9mm; font-size: 10pt; }}
.dizin h2 {{ column-span: all; }}
.dizin p {{ margin: 0 0 2mm; break-inside: avoid; font: 8.5pt/1.5 Daktilo; color: #6D624F; }}
.dizin p b {{ font: 700 11pt "Old Standard", serif; color: #2B2620; margin-right: 2mm; }}
.son {{ page-break-before: always; padding-top: 22mm; }}
.son p {{ font-size: 11.5pt; text-align: justify; }}
.arka {{ page: koyu; page-break-before: always; height: 297mm; box-sizing: border-box; padding: 60mm 24mm 0; color: #EDE6D6; text-align: center;
  background: #2E2A26 radial-gradient(#3b3631 1px, transparent 1.2px) 0 0 / 2.2mm 2.2mm; }}
.arka h2 {{ font: 700 30pt/1.05 Oswald; text-transform: uppercase; margin: 0 0 6mm; }}
.arka p {{ font: italic 13pt/1.6 "Old Standard", serif; color: #CFC6B2; max-width: 130mm; margin: 0 auto; }}
.arka .baski {{ margin-top: 14mm; padding: 4mm 4mm 9mm; transform: rotate(-2deg); }}
.arka .baski img {{ width: 48mm; height: 48mm; }}
.arka .baski span {{ position: absolute; left: 0; right: 0; bottom: 2.5mm; font: 8.5pt Daktilo; color: #333; }}
.arka .imza {{ margin-top: 18mm; font: 700 11pt Oswald; letter-spacing: .3em; color: #6FD0C9; }}
{__import__("kapak_on").CSS.replace("{","{{").replace("}","}}") if False else ""}</style><style>{KAPAK_CSS}</style></head><body>
{__import__("kapak_on").govde((ROOT / "static" / "img" / "logo.svg").as_uri(), str(toplam) + " kare", 1400 if BASKI else 900)}
<div class="ickapak"><small>FOTOĞRAFLARLA BİR ŞEHİR</small><h1>Eski Denizli</h1><p class="alt">Denizli’nin Ortak Hafızası</p>
<p class="yazar">Derleyen ve hazırlayan<b>Mustafa Ünal</b></p><img src="file://{ROOT / "static" / "img" / "logo.svg"}"><p class="yer">Denizli · 2026 · eskidenizli.com</p></div>
<div class="giris"><h2 class="bas">Bu kitap hakkında</h2>
<p class="ilk">Eski Denizli, 2014’ten beri Facebook’ta büyüyen, 50.000’i aşkın takipçinin aile albümlerinden, çekmecelerinden çıkan fotoğraflarla oluşmuş bir topluluk arşividir. Bugün {b.nokta(len(b.TEKIL))} fotoğrafın tamamı eskidenizli.com’da numaralı, aranabilir ve ücretsiz olarak duruyor.</p>
<p>Bu kitap o arşivden seçilmiş {toplam} kareyi ve belgeyi {bn + 1} bölümde bir araya getiriyor; sonunda bir zaman çizelgesi ve mekân dizini var. Her fotoğrafın altındaki numara, sitedeki sayfasının numarasıdır: eskidenizli.com/foto/<i>numara</i> adresinde büyüğünü görebilir, bildiğiniz bir şeyi ekleyebilirsiniz.</p>
<p>Her fotoğrafın üstündeki daktilo satırı künyesidir: numarası, bilinen yılı ve çekildiği yer. Altındaki yazı, fotoğrafı paylaşanların ve tanıyanların anlattıklarıdır. Kitabın sonunda mekânlara göre bir dizin var.</p>
<p class="imzali">Mustafa Ünal<small>Eski Denizli sayfasının kurucusu</small></p>
<div class="taslak"><b>Taslak.</b> Basılı dağıtımdan önce fotoğraf sahiplerinden ve koleksiyonlardan (II. Abdülhamid Yıldız Albümleri, Josephine Powell, Cengiz Bektaş, Albert Eckstein vb.) izin alınmalı; açıklamalar gözden geçirilmelidir.</div></div>
<div class="icindekiler"><h2 class="bas">İçindekiler</h2><ol>{icerik}</ol></div>
<div class="zaman"><h2 class="bas">Onyıl onyıl Denizli</h2><p>Eski Denizli arşivinde açıklamasında yıl geçen fotoğrafların dönemlere göre dağılımı. En kalabalık onyıllar okul, düğün ve kartpostal fotoğraflarının çoğaldığı 1960’lar ve 1970’ler.</p><div class="serit">{serit}</div></div>
{"".join(bolum_html)}
<section class="zcz"><h2 class="bas">Zaman çizelgesi</h2><p>Arşivdeki fotoğraf ve belgelerin anlattıklarıyla Denizli’nin önemli anları.</p><ol>{zc}</ol></section>
<section class="dizin"><h2 class="bas">Mekân dizini</h2><p style="column-span:all;font:italic 11pt 'Old Standard',serif;color:#2B2620">Kitaptaki fotoğrafların numaraları, çekildikleri yere göre.</p>{dizin}</section>
<div class="son"><h2 class="bas">Teşekkür</h2><p>Fotoğraflarını ve bildiklerini paylaşan herkese, özellikle: {E(kisiler)}.</p>
<p>Ve fotoğrafların altına “burası bizim sokak”, “bu benim dedem” diye yazan on binlerce takipçimize.</p>
<p><b>eskidenizli.com</b> · facebook.com/eskidenizli</p>
<div class="kunye-blok"><b>Eski Denizli · Denizli’nin Ortak Hafızası</b><br>Derleyen ve hazırlayan: Mustafa Ünal<br>Fotoğraflar: Eski Denizli topluluk arşivi ve adları fotoğrafların yanında geçen katkıcılar<br>Tasarım ve dizgi: Eski Denizli · Kasım 2026<br>Kaynaklar: Cumhurbaşkanlığı Devlet Arşivleri; İstanbul Üniversitesi Nadir Eserler Kütüphanesi (II. Abdülhamid Yıldız Albümleri); L’Illustration de l’Orient (1950); Prof. Dr. Albert Eckstein; Josephine Powell; Cengiz Bektaş; aile arşivleri.<br><br><b style="font-size:10pt">Ücretsizdir, satılamaz.</b><br>Kâr amacı gütmeyen bir topluluk yayınıdır. Fotoğrafların hakları sahiplerine aittir; izinsiz çoğaltılamaz. Kendi fotoğrafının yer almasını istemeyen ya da bir bilgiyi düzeltmek isteyen bize ulaşırsa sonraki baskıda düzeltilir: eskidenizli.com/kunye</div></div>
<div class="arka"><h2>Çekmecenizde bir fotoğraf mı var?</h2><p>Telefonla çekip eskidenizli.com/gonder adresinden gönderin; bildiklerinizle birlikte, adınızla bu albüme ekleyelim. Karekodu telefonunuzun kamerasıyla okutun.</p>
<div class="baski"><img src="{qr}" alt=""><span>eskidenizli.com/gonder</span></div><div class="imza">Denizli’nin ortak hafızası</div><div class="imza2">Mustafa Ünal · Eski Denizli</div></div>
</body></html>"""
    ad = "eski-denizli-albumu-taslak.pdf"
    out = ROOT / "medya" / "kitap-pdf"
    if BASKI:  # 3 mm taşma payı (A4 + 2×3 mm), iç sayfalarda da eğik ve gölgeli baskılar
        out, ad = Path(ARGV[ARGV.index("--baski") + 1]), "eski-denizli-bir-sehrin-albumu-MATBAA.pdf"
        page = (page.replace("size: A4;", "size: 216mm 303mm;").replace("height: 297mm", "height: 303mm").replace("margin: 18mm 18mm 20mm;", "margin: 21mm 21mm 23mm;")
                .replace("border: .3mm solid #D9CFBB; border-bottom-width: .9mm; border-right-width: .6mm;", "box-shadow: 0 1.2mm 3.5mm rgba(43,38,32,.28);")
                .replace('<div class="baski"><i class="bant" style="transform:rotate(', '<div class="baski" style="transform:rotate(').replace("deg)\"></i><img", "deg)\"><i class=\"bant\"></i><img"))
        page = re.sub(r'(<div class="baski" style="transform:rotate\()(-?\d+)(deg\)">)', lambda m: m.group(1) + str(round(int(m.group(2)) / 4.5, 2)) + m.group(3), page)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as t:
        t.write(page); yol = t.name
    js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{yol}',{{waitUntil:'load',timeout:120000}});await p.waitForTimeout(1500);
await p.pdf({{path:'{out}/{ad}',format:'A4',printBackground:true,preferCSSPageSize:true}});await b.close();}})();"""
    subprocess.run(["node", "-e", js], check=True)
    print(toplam, "fotoğraf →", out / ad)


if __name__ == "__main__":
    main()
