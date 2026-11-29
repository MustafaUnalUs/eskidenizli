#!/usr/bin/env python3
"""'Eski Denizli · Bir Şehrin Albümü' fotoğraf kitabı taslağı (A4, baskıya hazır PDF).

Kullanım: python3 tools/kitap_pdf.py  →  medya/kitap-pdf/eski-denizli-albumu-taslak.pdf
Seçim: açıklamalı, çözünürlüğü yeterli, soru olmayan fotoğraflar; bölümlere göre, yıla göre sıralı.
"""
import hashlib, importlib.util, re, subprocess, sys, tempfile, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
BOLUMLER = [
    ("Meydanlar, sokaklar, yapılar", "Delikliçınar’dan Bayramyeri’ne, Kaleiçi’nden istasyona: bir şehrin değişen yüzü.",
     ["manzara-ve-mimari", "deliklicinar-yeni-cami", "kartpostallar"], 22),
    ("Çarşı, dükkân, gündelik hayat", "Esnaf, pazar, sinema, düğün, piknik: sıradan günlerin kıymetli kareleri.",
     ["gundelik-hayat", "cemiyet-ve-ticaret", "otomobil-otobus-kamyon", "dunya-hep-renkliydi", "grup-paylasimlarindan"], 22),
    ("Okullar, bayramlar, törenler", "Sınıf fotoğrafları, 19 Mayıslar, 29 Ekimler, seçimler.",
     ["okul-hatiralari", "denizli-lisesi-19-mayis", "bayram-toren-secim", "denizlispor-ve-spor"], 20),
    ("Pamukkale ve antik kentler", "Travertenlerin herkese açık olduğu yıllardan Hierapolis ve Laodikeia’ya.",
     ["pamukkale-ve-antik-kentler", "cengiz-bektas-pamukkale-1989"], 16),
    ("İlçeler ve köyler", "Acıpayam’dan Çivril’e, Denizli’nin ilçelerinden.",
     ["acipayam-ve-cameli", "babadag", "buldan-ve-guney", "cal-baklan-bekilli", "civril", "honaz", "saraykoy", "serinhisar", "tavas-kale-beyagac", "cardak-ve-bozkurt"], 18),
    ("Tarihin tanıkları", "Milli Mücadele, Cumhuriyet’in ilk yılları, 1938, eski albümler ve koleksiyonlar.",
     ["milli-mucadele-heyet-i-milliye", "ataturk-ugurlama-1938", "abdulhamid-albumleri", "l-illustration-1950", "albert-eckstein",
      "josephine-powell", "zehra-yetimalar", "besim-yazici", "hasan-gonullu-belediye", "cengiz-bektas-1976-deprem", "gravurler"], 20),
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


def baski_jpg(yol):
    """Baskı boyutuna (en uzun kenar 1800 px) küçültülmüş JPEG: PDF'i makul boyutta tutar."""
    from PIL import Image
    hedef = GECICI / (yol.stem + ".jpg")
    if not hedef.exists():
        im = Image.open(yol).convert("RGB"); im.thumbnail((1800, 1800), Image.LANCZOS)
        im.save(hedef, quality=82, optimize=True, progressive=True)
    return hedef


def main():
    spec = importlib.util.spec_from_file_location("b", ROOT / "build.py"); b = importlib.util.module_from_spec(spec)
    sys.argv = ["build.py"]; spec.loader.exec_module(b)
    import mekan
    TAM = b.J("tam-boy.json")
    E = lambda s: html.escape(s or "")  # noqa: E731
    kullanilan, bolum_html, toplam = set(), [], 0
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
            fig.append(f'<figure class="{"yatay" if yatay else "dikey"}"><img src="file://{kaynak}"><figcaption>{E(f["a"].strip())}'
                       f'<span>No. {f["no"]} · {E(a["ad"])}</span></figcaption></figure>')
        bolum_html.append(f'<section class="bolum"><div class="bolum-kapak"><span>{bi:02d}</span><h2>{E(baslik)}</h2><p>{E(alt)}</p></div>{"".join(fig)}</section>')
    katki = __import__("sayfalar").katkilar(b.ALB)
    kisiler = ", ".join(ad for ad, _ in katki)
    page = f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><link rel="stylesheet" href="file://{ROOT / "assets" / "fonts" / "fonts.css"}"><style>
@page {{ size: A4; margin: 16mm 16mm 18mm; @bottom-center {{ content: counter(page); font: 600 9pt Archivo; color: #2F8F8B; }} }}
@page :first {{ margin: 0; }}
body {{ font: 10.5pt/1.5 Archivo; color: #16243A; margin: 0; }}
.kapak {{ height: 297mm; background: #16243A; color: #fff; display: flex; flex-direction: column; justify-content: flex-end; align-items: flex-start; padding: 22mm; box-sizing: border-box; page-break-after: always;
  background-image: linear-gradient(to bottom, rgba(22,36,58,0) 0, rgba(22,36,58,.1) 40%, #16243A 61%), url(file://{ROOT / "static" / "img" / "giris-catalcesme.jpg"}); background-size: 100% 100%, auto 62%; background-repeat: no-repeat; background-position: center top; }}
.kapak img {{ width: 46mm; height: 46mm; margin-bottom: 8mm; }}
.kapak small {{ font: 700 10pt Archivo; letter-spacing: .14em; color: #6FD0C9; text-transform: uppercase; }}
.kapak h1 {{ font: 800 54pt/1 Archivo; font-stretch: 75%; margin: 4mm 0 4mm; letter-spacing: -.01em; }}
.kapak p {{ font: 500 16pt Archivo; margin: 0; color: #C3D0DA; }}
.giris {{ page-break-after: always; padding-top: 30mm; }}
.giris h2 {{ font: 800 26pt Archivo; font-stretch: 75%; }}
.giris h2::before, .son h2::before {{ content: ""; display: block; width: 16mm; height: 1.6mm; background: #2F8F8B; border-radius: 1mm; margin-bottom: 4mm; }}
.giris p {{ font: 11.5pt/1.65 Archivo; max-width: 150mm; }}
.taslak {{ border-left: 1.6mm solid #2F8F8B; background: #E3EDEB; padding: 4mm 5mm; color: #16243A; font-size: 10pt; margin-top: 10mm; }}
.bolum-kapak {{ page-break-before: always; height: 235mm; display: flex; flex-direction: column; justify-content: center; }}
.bolum-kapak span {{ font: 800 78pt/1 Archivo; font-stretch: 75%; color: #2F8F8B; }}
.bolum-kapak h2 {{ font: 800 34pt/1.05 Archivo; font-stretch: 75%; margin: 3mm 0 4mm; }}
.bolum-kapak p {{ font: 500 14pt/1.4 Archivo; color: #5C6B78; max-width: 140mm; }}
figure {{ margin: 0 0 8mm; break-inside: avoid; }}
figure img {{ display: block; width: 100%; object-fit: contain; background: #E8EDEC; }}
figure.yatay img {{ max-height: 112mm; }}
figure.dikey {{ page-break-before: always; }} figure.dikey img {{ max-height: 225mm; }}
figcaption {{ font: 500 10.5pt/1.45 Archivo; margin-top: 2.5mm; }}
figcaption span {{ display: block; font: 700 8pt Archivo; color: #2F8F8B; margin-top: 1mm; letter-spacing: .04em; }}
.son {{ page-break-before: always; padding-top: 20mm; }}
.son h2 {{ font: 800 22pt Archivo; font-stretch: 75%; }}
.son p {{ font-size: 10pt; }}
</style></head><body>
<div class="kapak"><img src="file://{ROOT / "static" / "img" / "logo.svg"}"><small>Eski Denizli · Denizli’nin ortak hafızası</small><h1>Bir Şehrin<br>Albümü</h1><p>Denizli’nin eski fotoğraflarından {toplam} kare</p></div>
<div class="giris"><h2>Bu kitap hakkında</h2>
<p>Eski Denizli, 2014’ten beri Facebook’ta büyüyen, 50.000’i aşkın takipçinin aile albümlerinden, çekmecelerinden çıkan fotoğraflarla oluşmuş bir topluluk arşividir. Bugün {b.nokta(len(b.TEKIL))} fotoğrafın tamamı eskidenizli.com’da numaralı, aranabilir ve ücretsiz olarak duruyor.</p>
<p>Bu kitap o arşivden seçilmiş {toplam} kareyi altı bölümde bir araya getiriyor. Her fotoğrafın altındaki numara, sitedeki sayfasının numarasıdır: eskidenizli.com/foto/<i>numara</i> adresinde büyüğünü görebilir, bildiğiniz bir şeyi ekleyebilirsiniz.</p>
<div class="taslak"><b>Taslak.</b> Basılı dağıtımdan önce fotoğraf sahiplerinden ve koleksiyonlardan (II. Abdülhamid Yıldız Albümleri, Josephine Powell, Cengiz Bektaş, Albert Eckstein vb.) izin alınmalı; açıklamalar gözden geçirilmelidir.</div></div>
{"".join(bolum_html)}
<div class="son"><h2>Teşekkür</h2><p>Fotoğraflarını ve bildiklerini paylaşan herkese, özellikle: {E(kisiler)}.</p>
<p>Ve fotoğrafların altına “burası bizim sokak”, “bu benim dedem” diye yazan on binlerce takipçimize.</p>
<p><b>eskidenizli.com</b> · facebook.com/eskidenizli</p></div>
</body></html>"""
    out = ROOT / "medya" / "kitap-pdf"; out.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as t:
        t.write(page); yol = t.name
    js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{yol}',{{waitUntil:'load',timeout:120000}});await p.waitForTimeout(1500);
await p.pdf({{path:'{out}/eski-denizli-albumu-taslak.pdf',format:'A4',printBackground:true,preferCSSPageSize:true}});await b.close();}})();"""
    subprocess.run(["node", "-e", js], check=True)
    print(toplam, "fotoğraf →", out / "eski-denizli-albumu-taslak.pdf")


if __name__ == "__main__":
    main()
