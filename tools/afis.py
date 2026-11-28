#!/usr/bin/env python3
"""A4 QR kodlu duyuru afişi: "Dedenizin fotoğrafı burada olabilir."

Kullanım: python3 tools/afis.py   →  medya/afis/eski-denizli-afis.pdf ve .png
(Playwright + Chromium ile HTML'den basılır.)
"""
import base64, importlib.util, io, subprocess, sys, tempfile
from pathlib import Path
import qrcode

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
HEDEF = "https://eskidenizli.com/taniyor-musunuz/"
FOTO = ["515344380599703", "895763337174941", "629768059157334", "739386982812578", "720346404716636", "515306430603498"]


def qr_svg(url):
    q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(url); q.make(fit=True)
    m = q.get_matrix(); n = len(m)
    yol = "".join(f"M{x},{y}h1v1h-1z" for y, sat in enumerate(m) for x, v in enumerate(sat) if v)
    return f'<svg viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><path d="{yol}" fill="#1d3349"/></svg>'


def main():
    spec = importlib.util.spec_from_file_location("b", ROOT / "build.py"); b = importlib.util.module_from_spec(spec)
    sys.argv = ["build.py"]; spec.loader.exec_module(b)
    toplam, bos = len(b.TEKIL), sum(1 for f, a in b.TEKIL if not f["a"])
    nokta = lambda n: f"{n:,}".replace(",", ".")  # noqa: E731
    img = "".join(f'<img src="file://{ROOT}/medya/b/{i}.jpg">' for i in FOTO)
    html = f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><style>
@font-face {{ font-family: S; src: url(file:///usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf); font-weight: 700; }}
@font-face {{ font-family: S; src: url(file:///usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf); font-style: italic; }}
@font-face {{ font-family: I; src: url(file:///usr/share/fonts/opentype/inter/Inter-Regular.otf); }}
@font-face {{ font-family: I; src: url(file:///usr/share/fonts/opentype/inter/Inter-Bold.otf); font-weight: 700; }}
@page {{ size: A4; margin: 0; }}
html, body {{ margin: 0; }}
body {{ width: 210mm; height: 297mm; background: #efe6d4; color: #1f2630; font-family: I; position: relative; overflow: hidden; }}
.ust {{ padding: 16mm 16mm 0; }}
.etiket {{ font: 700 11pt I; letter-spacing: .12em; color: #a8432a; text-transform: uppercase; }}
h1 {{ font: 700 44pt/1.02 S; margin: 4mm 0 0; letter-spacing: -.01em; }}
h1 em {{ color: #a8432a; font-style: italic; font-weight: 400; }}
.kolaj {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 5mm 4mm; padding: 9mm 16mm 0; }}
.kolaj img {{ width: 100%; aspect-ratio: 4/3; object-fit: cover; border: 2.4mm solid #fbf7ee; box-shadow: 0 1.5mm 4mm rgba(40,30,10,.35); filter: sepia(.15); }}
.kolaj img:nth-child(odd) {{ transform: rotate(-1.6deg); }} .kolaj img:nth-child(even) {{ transform: rotate(1.3deg); }}
.metin {{ display: grid; grid-template-columns: 1fr 52mm; gap: 9mm; padding: 11mm 16mm 0; align-items: center; }}
.metin p {{ font: 13.5pt/1.5 I; margin: 0 0 4mm; }}
.metin b {{ color: #a8432a; }}
.qr {{ background: #fbf7ee; padding: 4mm; box-shadow: 0 1mm 3mm rgba(0,0,0,.2); text-align: center; }}
.qr svg {{ width: 44mm; height: 44mm; display: block; margin: 0 auto 2.5mm; }}
.qr span {{ font: 700 9.5pt I; color: #1d3349; }}
.alt {{ position: absolute; left: 0; right: 0; bottom: 0; background: #1d3349; color: #f3ecdf; padding: 7mm 16mm; display: flex; justify-content: space-between; align-items: center; }}
.alt b {{ font: 700 24pt S; color: #e9c478; }}
.alt span {{ font: 11pt/1.4 I; }}
</style></head><body>
<div class="ust"><div class="etiket">Eski Denizli · Topluluk fotoğraf arşivi</div>
<h1>Dedenizin fotoğrafı<br><em>burada olabilir.</em></h1></div>
<div class="kolaj">{img}</div>
<div class="metin"><div>
<p>Eski Denizli arşivinde <b>{nokta(toplam)} eski fotoğraf</b> var: sokaklar, okullar, düğünler, bayramlar, dükkânlar, köyler.</p>
<p><b>{nokta(bos)} fotoğrafın</b> altında hâlâ ne olduğu yazmıyor. Bir yeri, bir yüzü, bir yılı tanırsanız bize yazın; adınızla arşive ekleyelim.</p>
<p>Telefonunuzun kamerasını yandaki koda tutun.</p></div>
<div class="qr">{qr_svg(HEDEF)}<span>Tanıyor musunuz?</span></div></div>
<div class="alt"><b>eskidenizli.com</b><span>facebook.com/eskidenizli<br>50.000+ takipçili topluluk</span></div>
</body></html>"""
    out = ROOT / "medya" / "afis"; out.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as t:
        t.write(html); yol = t.name
    js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:794,height:1123}},deviceScaleFactor:2}});
await p.goto('file://{yol}',{{waitUntil:'load'}});await p.waitForTimeout(500);
await p.pdf({{path:'{out}/eski-denizli-afis.pdf',format:'A4',printBackground:true,preferCSSPageSize:true}});
await p.screenshot({{path:'{out}/eski-denizli-afis.png',fullPage:false}});await b.close();}})();"""
    subprocess.run(["node", "-e", js], check=True)
    print(out / "eski-denizli-afis.pdf")


if __name__ == "__main__":
    main()
