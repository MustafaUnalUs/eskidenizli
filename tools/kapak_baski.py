#!/usr/bin/env python3
"""Matbaa için dış kapak (arka + sırt + ön, tek parça, 3 mm taşma paylı) ve kapaksız iç sayfalar.
Kullanım: python3 tools/kapak_baski.py <klasör> [sırt_mm]
Sırt kalınlığı kâğıda göre değişir; matbaanın söylediği değer verilmeli (varsayılan 8 mm ≈ 130 sayfa, 115 g mat kuşe)."""
import base64, io, subprocess, sys, tempfile
from pathlib import Path
import qrcode
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import kitap_pdf  # asil(): filigransız asıllar

OUT = Path(sys.argv[1]); SIRT = float(sys.argv[2]) if len(sys.argv) > 2 else 8.0
TASMA, EN, BOY = 3, 210, 297
TOPLAM_EN = TASMA * 2 + EN * 2 + SIRT


def resim(yol, boy=1600):
    im = Image.open(kitap_pdf.asil(yol)).convert("RGB"); im.thumbnail((boy, boy), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    on = "data:image/jpeg;base64," + base64.b64encode((ROOT / "static/img/giris-catalcesme.jpg").read_bytes()).decode()
    logo = (ROOT / "static/img/logo.svg").as_uri()
    kucuk = [resim(ROOT / "medya/b" / f"{i}.jpg", 900) for i in ("737366083014668", "944878878930053", "893761847375090")]
    qb = io.BytesIO(); qrcode.make("https://eskidenizli.com/", border=1, box_size=8).save(qb, format="PNG")
    qr = "data:image/png;base64," + base64.b64encode(qb.getvalue()).decode()
    html = f"""<!doctype html><html lang="tr"><meta charset="utf-8"><link rel="stylesheet" href="{(ROOT / 'assets/fonts/fonts.css').as_uri()}"><style>
@page {{ size: {TOPLAM_EN}mm {BOY + 2 * TASMA}mm; margin: 0; }}
body {{ margin: 0; width: {TOPLAM_EN}mm; height: {BOY + 2 * TASMA}mm; display: grid; grid-template-columns: {TASMA + EN}mm {SIRT}mm {EN + TASMA}mm;
  background: #2E2A26 radial-gradient(#3b3631 1px, transparent 1.2px) 0 0 / 2.2mm 2.2mm; color: #EDE6D6; font-family: "Old Standard", serif; }}
.baski {{ position: relative; display: inline-block; background: #fff; padding: 3mm; box-shadow: 0 1.5mm 4mm rgba(0,0,0,.45); }}
.baski img {{ display: block; }}
.bant {{ position: absolute; top: -3mm; left: 50%; width: 26mm; height: 7mm; margin-left: -13mm; background: #A8DDD8; transform: rotate(-3deg); }}
/* arka kapak */
.arka {{ padding: {TASMA + 26}mm 24mm 0 {TASMA + 24}mm; position: relative; }}
.arka h2 {{ font: 700 22pt/1.1 Oswald; text-transform: uppercase; margin: 0 0 6mm; color: #6FD0C9; letter-spacing: .02em; }}
.arka p {{ font: italic 12.5pt/1.65 "Old Standard", serif; color: #DCD3C1; margin: 0 0 4mm; text-align: justify; }}
.ucfoto {{ position: relative; height: 72mm; margin-top: 10mm; }}
.ucfoto .baski {{ position: absolute; }} .ucfoto img {{ width: 62mm; }}
.alt {{ position: absolute; left: {TASMA + 24}mm; right: 24mm; bottom: {TASMA + 20}mm; display: flex; align-items: flex-end; justify-content: space-between; }}
.alt .qr {{ display: flex; gap: 4mm; align-items: center; font: 9pt/1.5 Daktilo; color: #CFC6B2; }}
.alt .qr img {{ width: 24mm; height: 24mm; background: #fff; padding: 1.5mm; }}
.barkod {{ width: 48mm; height: 28mm; background: #fff; color: #999; font: 7pt Daktilo; display: grid; place-items: center; text-align: center; }}
/* sırt */
.sirt {{ display: flex; flex-direction: column; align-items: center; justify-content: space-between; padding: {TASMA + 14}mm 0 {TASMA + 12}mm; border-left: .2mm solid #3d3832; border-right: .2mm solid #3d3832; }}
.sirt .y {{ writing-mode: vertical-rl; font: 700 {min(11, SIRT * 1.25):.1f}pt Oswald; letter-spacing: .12em; text-transform: uppercase; white-space: nowrap; }}
.sirt .y b {{ color: #6FD0C9; font-weight: 700; }}
.sirt img {{ width: {max(5, SIRT - 2):.1f}mm; }}
/* ön kapak */
.on {{ display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 9mm; padding-right: {TASMA}mm; text-align: center; }}
.on img.logo {{ width: 26mm; }}
.etiket {{ background: #EDE6D6; color: #2B2620; padding: 9mm 14mm 7mm; transform: rotate(-1.4deg); box-shadow: 0 3mm 7mm rgba(0,0,0,.45); }}
.etiket small {{ font: 9pt Daktilo; letter-spacing: .18em; color: #2F8F8B; }}
.etiket h1 {{ font: 700 40pt/1 "Old Standard", serif; margin: 3mm 0 2mm; }}
.etiket p {{ font: 10.5pt Daktilo; margin: 0; }}
.etiket p.haz {{ margin-top: 4mm; font: 700 10pt Oswald; letter-spacing: .22em; text-transform: uppercase; color: #2F8F8B; }}
.on .baski {{ width: 128mm; transform: rotate(2.2deg); }} .on .baski img {{ width: 100%; }}
.on .adres {{ font: 700 10pt Oswald; letter-spacing: .3em; color: #6FD0C9; text-transform: uppercase; }}
{__import__("kapak_on").CSS}
.on {{ display: block; padding: {TASMA}mm {TASMA}mm {TASMA}mm 0; overflow: hidden; }} .on .onk {{ margin: 0; }}
</style><body>
<div class="arka">
  <h2>Denizli’nin ortak hafızası</h2>
  <p>Bir düğün sabahı, bir okul bahçesi, artık yerinde olmayan bir otel… Eski Denizli, 2014’ten bu yana binlerce Denizlilinin aile albümlerinden, çekmecelerinden çıkardığı fotoğraflarla büyüyen bir topluluk arşivi.</p>
  <p>Bu kitap o arşivden seçilmiş 237 kareyi ve belgeyi; meydanları, çarşıları, okulları, Pamukkale’yi, ilçeleri, kaybolan yapıları ve devlet arşivinden belgeleri bir araya getiriyor. Her fotoğrafın numarasıyla eskidenizli.com’da büyüğünü görebilir, bildiklerinizi ekleyebilirsiniz.</p>
  <div class="ucfoto">
    <div class="baski" style="left:0;top:4mm;transform:rotate(-4deg)"><i class="bant"></i><img src="{kucuk[0]}"></div>
    <div class="baski" style="left:56mm;top:18mm;transform:rotate(3deg)"><i class="bant"></i><img src="{kucuk[1]}"></div>
    <div class="baski" style="left:112mm;top:2mm;transform:rotate(-2deg);"><i class="bant"></i><img src="{kucuk[2]}" style="width:46mm"></div>
  </div>
  <div class="alt"><div class="qr"><img src="{qr}"><span>eskidenizli.com<br>facebook.com/eskidenizli<br>Derleyen: Mustafa Ünal<br><b style="color:#6FD0C9;font-family:Oswald;letter-spacing:.12em">ÜCRETSİZDİR · SATILAMAZ</b></span></div><div class="barkod">ISBN / barkod alanı<br>(matbaa yerleştirir)</div></div>
</div>
<div class="sirt"><img src="{logo}"><div class="y"><b>Eski Denizli</b> · Denizli’nin Ortak Hafızası · Mustafa Ünal</div><img src="{logo}" style="opacity:0"></div>
<div class="on">{__import__("kapak_on").govde(logo, "237 kare", 1400)}</div>
</body></html>"""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as t:
        t.write(html); yol = t.name
    hedef = OUT / f"eski-denizli-DIS-KAPAK-sirt{SIRT:g}mm.pdf"
    js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{yol}',{{waitUntil:'load'}});await p.waitForTimeout(1200);
await p.pdf({{path:'{hedef}',printBackground:true,preferCSSPageSize:true}});await p.setViewportSize({{width:1640,height:1146}});
await p.screenshot({{path:'{OUT}/dis-kapak-onizleme.png'}});await b.close();}})();"""
    subprocess.run(["node", "-e", js], check=True)
    # kapaksız iç sayfalar: matbaa sürümünün ilk (kapak) ve son (arka kapak) sayfası çıkarılır
    ic = OUT / "eski-denizli-bir-sehrin-albumu-MATBAA.pdf"
    if ic.exists():
        n = int(next(l.split()[-1] for l in subprocess.run(["pdfinfo", str(ic)], capture_output=True, text=True).stdout.splitlines() if l.startswith("Pages")))
        with tempfile.TemporaryDirectory() as g:
            subprocess.run(["pdfseparate", "-f", "2", "-l", str(n - 1), str(ic), f"{g}/s-%04d.pdf"], check=True)
            parcalar = sorted(Path(g).glob("s-*.pdf"))
            subprocess.run(["pdfunite", *map(str, parcalar), str(OUT / "eski-denizli-IC-SAYFALAR.pdf")], check=True)
        print("iç sayfalar:", n - 2)
    print("dış kapak:", hedef, f"{TOPLAM_EN} × {BOY + 2 * TASMA} mm")


if __name__ == "__main__":
    main()
