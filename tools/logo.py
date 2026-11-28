#!/usr/bin/env python3
"""Eski Denizli logosu (C · fotoğraflı rozet).

- "Eski Denizli" yazısı Facebook logosundaki el yazısının kendisidir: tools/logo/yazi-izi.svg
  (potrace ile vektöre çevrildi). Yazı tipi gerekmez, her boyutta nettir.
- Rozetin etrafında dört eski Denizli fotoğrafı, altında www.eskidenizli.com.
Kullanım: python3 tools/logo.py <lato-font-klasörü>   →  static/img/logo.svg ve logo-kucuk.svg
"""
import base64, io, re, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
LACI, BEYAZ, GRI = "#1D2B3E", "#FFFFFF", "#B9C3CF"
IZ = ROOT / "tools" / "logo" / "yazi-izi.svg"
ARSIV = ROOT / "static" / "img" / "arsiv"


def iz_yolu():
    """potrace çıktısındaki yolu ve yazının gerçek sınırlarını (piksel) döndürür."""
    t = IZ.read_text()
    g = re.search(r'<g transform="([^"]+)"[^>]*>(.*?)</g>', t, re.S)
    yollar = "".join(re.findall(r'<path d="[^"]+"/>', g.group(2)))
    im = Image.open(ROOT / "tools" / "logo" / "yazi-izi.pbm").convert("L")
    kutu = Image.eval(im, lambda v: 255 - v).getbbox()
    return g.group(1), yollar, kutu


def yazi(transform, yollar, kutu, x, y, genislik, renk):
    x0, y0, x1, y1 = kutu
    o = genislik / (x1 - x0)
    return (f'<g transform="translate({x - x0 * o:.2f} {y - y0 * o:.2f}) scale({o:.5f})" fill="{renk}">'
            f'<g transform="{transform}">{yollar}</g></g>'), (y1 - y0) * o


def metin_yolu(font_dosyalari, metin, boy, cx, taban):
    fontlar = [TTFont(f) for f in font_dosyalari]
    o = boy / fontlar[0]["head"].unitsPerEm
    sec = lambda ch: next(f for f in fontlar if ord(ch) in f.getBestCmap())  # noqa: E731
    w = sum(sec(ch)["hmtx"][sec(ch).getBestCmap()[ord(ch)]][0] * o for ch in metin)
    x, parca = cx - w / 2, []
    for ch in metin:
        f = sec(ch); ad = f.getBestCmap()[ord(ch)]; gs = f.getGlyphSet(); pen = SVGPathPen(gs)
        gs[ad].draw(TransformPen(pen, (o, 0, 0, -o, x, taban)))
        parca.append(pen.getCommands()); x += f["hmtx"][ad][0] * o
    return " ".join(parca)


def gomulu(ad, boyut=320):
    """Arşivdeki büyük fotoğraf (medya/b/<id>.jpg) ya da static/img/arsiv'deki parça; kare olarak kırpılır."""
    yol = ROOT / "medya" / "b" / f"{ad}.jpg" if ad.isdigit() else ARSIV / ad
    im = Image.open(yol).convert("RGB")
    k = min(im.size); im = im.crop(((im.width - k) // 2, (im.height - k) // 2, (im.width + k) // 2, (im.height + k) // 2))
    im.thumbnail((boyut, boyut), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=74)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def rozet(lato, fotolu=True, adres=True):
    tr, yol, kutu = iz_yolu()
    ic_r = 70 if fotolu else 100
    parca = []
    if fotolu:
        # Otel Meserret (0310), Hükümet Konağı 1960 (0157), horoz Yeni Cami bahçesinde (0440), cami (logodaki parça)
        kareler = [("944878878930053", 0, 0), ("737366083014668", 100, 0), ("1541660402585228", 0, 100), ("minareli-cami.jpg", 100, 100)]
        resim = "".join(f'<image href="{gomulu(a)}" x="{x}" y="{y}" width="100" height="100" preserveAspectRatio="xMidYMid slice"/>' for a, x, y in kareler)
        parca.append(f'<defs><clipPath id="ed-d"><circle cx="100" cy="100" r="100"/></clipPath></defs>'
                     f'<g clip-path="url(#ed-d)">{resim}<rect width="200" height="200" fill="{LACI}" opacity=".1"/>'
                     f'<path d="M100 0V200M0 100H200" stroke="{BEYAZ}" stroke-width="3"/></g>')
    parca.append(f'<circle cx="100" cy="100" r="{ic_r}" fill="{LACI}"/>')
    if fotolu:
        parca.append(f'<circle cx="100" cy="100" r="{ic_r}" fill="none" stroke="{BEYAZ}" stroke-width="3"/>')
    gen = ic_r * 1.3
    _, yuk = yazi(tr, yol, kutu, 0, 0, gen, BEYAZ)
    bosluk, adres_boy = ic_r * 0.2, ic_r * 0.125
    ust = 100 - (yuk + (bosluk if adres else 0)) / 2
    yz, yuk = yazi(tr, yol, kutu, 100 - gen / 2, ust, gen, BEYAZ)
    parca.append(yz)
    if adres:
        parca.append(f'<path d="{metin_yolu(lato, "www.eskidenizli.com", adres_boy, 100, ust + yuk + bosluk)}" fill="{GRI}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img" aria-label="Eski Denizli">{"".join(parca)}</svg>'


def main():
    fk = Path(sys.argv[1])
    lato = sorted(str(p) for p in fk.glob("lato-latin*-400-normal.woff2"))
    img = ROOT / "static" / "img"
    (img / "logo.svg").write_text(rozet(lato), encoding="utf-8")
    (img / "logo-yazi.svg").write_text(rozet(lato, fotolu=False, adres=True), encoding="utf-8")   # kolajın ortası için
    (img / "logo-kucuk.svg").write_text(rozet(lato, fotolu=False, adres=False), encoding="utf-8")
    print("ok")


if __name__ == "__main__":
    main()
