#!/usr/bin/env python3
"""'ESKİ DENİZLİ · Denizli’nin Ortak Hafızası' ön kapağı (A4). Kitap PDF'i (kitap_pdf.py), dış kapak (kapak_baski.py)
ve sitedeki kapak görseli (static/img/kitap-kapak.jpg) aynı tasarımı kullanır.
Kullanım: python3 tools/kapak_on.py  →  static/img/kitap-kapak.jpg ve önizleme
Tasarım: koyu karton zemin; üstte bir hafıza duvarı gibi dağılmış eski baskılar (kenarlara doğru soluyor),
altta büyük ESKİ DENİZLİ, turkuaz italik alt başlık, derleyenin adı."""
import base64, io, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
# (fotoğraf no, sol mm, üst mm, genişlik mm, eğim)
DUVAR = [("0324", -6, 10, 70, -5), ("0211", 58, 4, 40, 3), ("0756", 96, 14, 66, -2), ("0619", 156, 6, 62, 4),
         ("0293", 4, 62, 60, 3), ("0447", 60, 54, 58, -4), ("0265", 116, 60, 50, 2), ("0489", 160, 66, 58, -3),
         ("0331", 8, 106, 52, -2), ("0182", 64, 100, 64, 2), ("0441", 126, 108, 52, -5)]


def foto(no, boy=900):
    import json
    sys.path.insert(0, str(ROOT / "tools")); import kitap_pdf
    A = json.loads((ROOT / "data/albumler.json").read_text(encoding="utf-8"))
    fid = next(f["id"] for a in A for f in a["foto"] if f["no"] == no)
    im = Image.open(kitap_pdf.asil(ROOT / "medya/b" / f"{fid}.jpg")).convert("L")
    im = ImageOps.autocontrast(im, cutoff=1); im.thumbnail((boy, boy), Image.LANCZOS)
    im = ImageOps.colorize(im, (34, 30, 26), (246, 238, 222))  # sıcak, eski baskı tonu
    b = io.BytesIO(); im.save(b, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


CSS = """
.onk { position: relative; width: 210mm; height: 297mm; overflow: hidden; color: #EDE6D6; text-align: center;
  background: #2A2622 radial-gradient(#37322c 1px, transparent 1.2px) 0 0 / 2.2mm 2.2mm; font-family: "Old Standard", serif; }
.onk .duvar { position: absolute; left: 0; top: 0; width: 210mm; height: 160mm;
  -webkit-mask-image: linear-gradient(#000 55%, transparent 100%), radial-gradient(ellipse at 50% 40%, #000 55%, transparent 85%);
  -webkit-mask-composite: source-in; mask-composite: intersect; }
.onk .duvar .p { position: absolute; background: #F4EEE2; padding: 2.2mm 2.2mm 5mm; box-shadow: 0 1.4mm 3mm rgba(0,0,0,.55); }
.onk .duvar .p img { display: block; width: 100%; filter: contrast(1.02); }
.onk .duvar .p.bantli::before { content: ""; position: absolute; top: -2.6mm; left: 50%; width: 18mm; height: 5mm; margin-left: -9mm;
  background: rgba(168,221,216,.85); transform: rotate(-4deg); }
.onk .yazi { position: absolute; left: 0; right: 0; top: 163mm; }
.onk .ust { font: 9pt Daktilo; letter-spacing: .42em; color: #A8DDD8; text-transform: uppercase; margin: 0 0 6mm; }
.onk h1 { margin: 0; font: 700 64pt/0.92 Oswald; letter-spacing: .07em; text-transform: uppercase; color: #F2EBDD; }
.onk .cizgi { display: flex; align-items: center; justify-content: center; gap: 5mm; margin: 7mm auto 6mm; width: 150mm; }
.onk .cizgi i { flex: 1; height: .35mm; background: #6FD0C9; opacity: .7; }
.onk .cizgi b { width: 2.4mm; height: 2.4mm; border-radius: 50%; background: #6FD0C9; }
.onk h2 { margin: 0; font: italic 400 25pt/1.1 "Old Standard", serif; color: #6FD0C9; letter-spacing: .01em; }
.onk .alt { position: absolute; left: 0; right: 0; bottom: 13mm; display: flex; flex-direction: column; align-items: center; gap: 4mm; }
.onk .alt small { font: 8.5pt Daktilo; letter-spacing: .3em; color: #9C9381; text-transform: uppercase; }
.onk .alt strong { font: 700 15pt Oswald; letter-spacing: .22em; text-transform: uppercase; color: #EDE6D6; }
.onk .alt .logo { width: 13mm; height: 13mm; margin-top: 4mm; }
.onk .alt .site { font: 700 8.5pt Oswald; letter-spacing: .35em; color: #6FD0C9; text-transform: uppercase; }
"""


def govde(logo_uri, sayi="", boy=900):
    duvar = "".join(f'<div class="p{" bantli" if i % 3 == 1 else ""}" style="left:{x}mm;top:{y}mm;width:{w}mm;transform:rotate({e}deg)"><img src="{foto(n, boy)}"></div>'
                    for i, (n, x, y, w, e) in enumerate(DUVAR))
    return (f'<div class="onk"><div class="duvar">{duvar}</div><div class="yazi"><p class="ust">Fotoğraflarla bir şehir{" · " + sayi if sayi else ""}</p>'
            f'<h1>Eski Denizli</h1><div class="cizgi"><i></i><b></b><i></i></div><h2>Denizli’nin Ortak Hafızası</h2></div>'
            f'<div class="alt"><small>Derleyen</small><strong>Mustafa Ünal</strong><img class="logo" src="{logo_uri}"><span class="site">eskidenizli.com</span></div></div>')


def main():
    logo = (ROOT / "static/img/logo.svg").as_uri()
    html = f"""<!doctype html><html lang="tr"><meta charset="utf-8"><link rel="stylesheet" href="{(ROOT / 'assets/fonts/fonts.css').as_uri()}">
<style>@page {{ size: 210mm 297mm; margin: 0; }} body {{ margin: 0; }} {CSS}</style><body>{govde(logo, "237 kare")}</body></html>"""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as t:
        t.write(html); yol = t.name
    png = Path(tempfile.gettempdir()) / "kapak-on.png"
    js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:794,height:1123}},deviceScaleFactor:2}});
await p.goto('file://{yol}',{{waitUntil:'load'}});await p.waitForTimeout(1500);await p.screenshot({{path:'{png}'}});await b.close();}})();"""
    subprocess.run(["node", "-e", js], check=True)
    im = Image.open(png).convert("RGB")
    im.resize((1158, 1638), Image.LANCZOS).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/kapak-buyuk.jpg", quality=90)
    im.resize((579, 819), Image.LANCZOS).save(ROOT / "static/img/kitap-kapak.jpg", quality=86, optimize=True, progressive=True)
    print("tamam")


if __name__ == "__main__":
    main()
