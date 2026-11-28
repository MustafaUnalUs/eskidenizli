#!/usr/bin/env python3
"""Üç sade/modern ana sayfa örneği: docs/_ornek/m1.html (galeri), m2.html (dergi), m3.html (sinema)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
M = "/medya"
HERO, GUN = "515344380599703", "742406382510638"
import importlib.util, sys
sys.path.insert(0, str(ROOT)); sys.argv = ["build.py"]
_s = importlib.util.spec_from_file_location("b", ROOT / "build.py"); _b = importlib.util.module_from_spec(_s); _s.loader.exec_module(_b)
ALB = [(a["ad"], len(a["foto"]), next((f for f in a["foto"] if f["w"] >= f["h"]), a["foto"][0])["id"])
       for a in _b.ALB if a["slug"] in ("manzara-ve-mimari", "okul-hatiralari", "pamukkale-ve-antik-kentler", "gundelik-hayat")]

GOVDE = """<header class="ust"><a class="logo">Eski Denizli</a><nav><a>Albüm</a><a>Mekânlar</a><a>Yıllar</a><a>Eski ve yeni</a><a>Kitaplık</a></nav></header>
<section class="kapak"><figure><img src="{M}/b/{HERO}.jpg" alt=""><figcaption>Candoğan Parkı · No. 0001</figcaption></figure>
<div class="yazi"><h1>Eski Denizli</h1><p>Bir şehrin hafızası, 2.988 fotoğrafta. Sokaklar, okullar, düğünler, Pamukkale — topluluğun birlikte büyüttüğü arşiv.</p><p class="d"><a class="btn">Arşive girin</a><a class="link">Fotoğraf gönderin →</a></p></div></section>
<section class="sayi"><div><b>2.988</b><span>fotoğraf</span></div><div><b>44</b><span>albüm</span></div><div><b>1.347</b><span>bilgi bekliyor</span></div></section>
<section class="gun"><p class="k">Bugün arşivden</p><img src="{M}/b/{GUN}.jpg" alt=""><h2>1955 yılındaki Delikliçınar meydanı</h2><p class="n">No. 0169 · Manzara ve mimari yapılar</p></section>
<section class="alb"><div class="bas"><h2>Albümler</h2><a class="link">Tümü →</a></div><div class="izgara">{ALB}</div></section>
<footer><span>Eski Denizli</span><span>eskidenizli.com</span></footer>"""

ORTAK = "*{box-sizing:border-box}body{margin:0}img{display:block;max-width:100%}a{color:inherit;text-decoration:none;cursor:pointer}nav a{white-space:nowrap}"
CSS = {
"m1": ("Galeri", """
body{background:#fff;color:#111;font:400 16px/1.6 Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.ust{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:10px 24px;padding:20px 20px 14px}
.logo{font:600 15px Inter;letter-spacing:-.01em}nav{display:flex;gap:20px;font:400 14px Inter;color:#777;overflow:auto;width:100%}
.kapak figure{margin:0}.kapak img{width:100%;height:58vh;object-fit:cover}.kapak figcaption{font:400 12px Inter;color:#999;padding:8px 20px}
.yazi{padding:28px 20px 8px}h1{font:600 44px/1 Inter;letter-spacing:-.04em;margin:0 0 14px}.yazi p{font-size:18px;line-height:1.5;color:#555;margin:0 0 22px;max-width:34em}
.d{display:flex;gap:20px;align-items:center}.btn{background:#111;color:#fff;padding:12px 18px;border-radius:999px;font:500 14px Inter}.link{font:500 14px Inter;color:#111}
.sayi{display:flex;gap:36px;padding:36px 20px;border-top:1px solid #eee;margin-top:28px}.sayi b{display:block;font:600 28px Inter;letter-spacing:-.03em}.sayi span{font-size:13px;color:#888}
.gun{padding:40px 20px;border-top:1px solid #eee}.k{font:500 12px Inter;color:#999;margin:0 0 14px}.gun img{width:100%}
h2{font:600 26px/1.15 Inter;letter-spacing:-.03em;margin:16px 0 6px}.n{font-size:13px;color:#999;margin:0}
.alb{padding:40px 20px;border-top:1px solid #eee}.bas{display:flex;justify-content:space-between;align-items:baseline}.bas h2{margin:0 0 18px}
.izgara{display:grid;grid-template-columns:1fr 1fr;gap:26px 14px}.izgara img{width:100%;aspect-ratio:1;object-fit:cover}.izgara b{display:block;font:500 15px/1.3 Inter;margin-top:10px}.izgara small{color:#999;font-size:13px}
footer{display:flex;justify-content:space-between;padding:28px 20px;border-top:1px solid #eee;font-size:13px;color:#999}
@media(min-width:900px){body{font-size:17px}.ust{padding:28px 48px 20px;flex-wrap:nowrap}nav{width:auto}.kapak{display:grid;grid-template-columns:1.7fr 1fr;align-items:end;gap:48px;padding:0 48px}.kapak img{height:78vh}.yazi{padding:0 0 30px}h1{font-size:72px}
.sayi,.gun,.alb,footer{padding-left:48px;padding-right:48px}.izgara{grid-template-columns:repeat(4,1fr)}.gun{display:grid;grid-template-columns:2fr 1fr;gap:48px;align-items:end}}
"""),
"m2": ("Dergi", """
body{background:#f5f1ea;color:#2a2622;font:400 17px/1.65 Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.ust{display:flex;flex-wrap:wrap;justify-content:center;gap:8px 22px;padding:22px 20px 16px;text-align:center;border-bottom:1px solid #e2dbcf}
.logo{width:100%;font:italic 400 28px "Playfair","Old Standard",Georgia,serif;letter-spacing:-.01em}nav{display:flex;gap:18px;justify-content:center;font:500 12px Inter;letter-spacing:.12em;text-transform:uppercase;color:#8a8173;overflow:auto;width:100%}
.kapak{padding:22px 20px 0}.kapak figure{margin:0}.kapak img{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:2px;filter:sepia(.18) saturate(.85)}
.kapak figcaption{font:italic 13px "Old Standard",Georgia,serif;color:#8a8173;padding:8px 0}
.yazi{padding:18px 0 0;text-align:center}h1{font:400 46px/1 "Old Standard",Georgia,serif;letter-spacing:-.02em;margin:0 0 14px}.yazi p{font:400 17px/1.6 Inter;color:#5d564c;margin:0 auto 22px;max-width:30em}
.d{display:flex;gap:20px;justify-content:center;align-items:center}.btn{border:1px solid #2a2622;padding:11px 20px;font:500 13px Inter;letter-spacing:.1em;text-transform:uppercase}.link{font:italic 15px "Old Standard",Georgia,serif;color:#8a6a3d}
.sayi{display:flex;justify-content:center;gap:40px;padding:40px 20px;margin-top:34px;border-top:1px solid #e2dbcf;border-bottom:1px solid #e2dbcf;text-align:center}.sayi b{display:block;font:400 30px "Old Standard",Georgia,serif}.sayi span{font:500 11px Inter;letter-spacing:.12em;text-transform:uppercase;color:#8a8173}
.gun{padding:44px 20px;text-align:center}.k{font:500 11px Inter;letter-spacing:.16em;text-transform:uppercase;color:#8a6a3d;margin:0 0 16px}.gun img{width:100%;filter:sepia(.18) saturate(.85)}
h2{font:400 28px/1.2 "Old Standard",Georgia,serif;margin:18px 0 6px}.n{font:italic 14px "Old Standard",Georgia,serif;color:#8a8173;margin:0}
.alb{padding:20px 20px 44px}.bas{display:flex;justify-content:space-between;align-items:baseline;border-top:1px solid #e2dbcf;padding-top:22px}.bas h2{margin:0 0 20px}.bas .link{font-size:14px}
.izgara{display:grid;grid-template-columns:1fr 1fr;gap:28px 16px}.izgara img{width:100%;aspect-ratio:3/4;object-fit:cover;filter:sepia(.18) saturate(.85)}.izgara b{display:block;font:400 17px/1.3 "Old Standard",Georgia,serif;margin-top:10px}.izgara small{font:500 11px Inter;letter-spacing:.1em;text-transform:uppercase;color:#8a8173}
footer{text-align:center;padding:30px 20px;border-top:1px solid #e2dbcf;font:italic 15px "Old Standard",Georgia,serif;color:#8a8173;display:flex;flex-direction:column;gap:4px}
@media(min-width:900px){.logo{font-size:40px}.kapak{display:grid;grid-template-columns:1fr 1fr;gap:64px;align-items:center;max-width:1180px;margin:auto;padding-top:48px}.yazi{text-align:left}.yazi p{margin-left:0}.d{justify-content:flex-start}h1{font-size:76px}
.gun{max-width:900px;margin:auto}.alb{max-width:1180px;margin:auto}.izgara{grid-template-columns:repeat(4,1fr)}}
"""),
"m3": ("Sinema", """
body{background:#0d0d0d;color:#f2f2f2;font:300 16px/1.6 Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.ust{position:absolute;left:0;right:0;top:0;z-index:2;display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px 24px;padding:18px 20px;background:linear-gradient(rgba(0,0,0,.65),transparent)}
.logo{font:600 15px Inter;letter-spacing:.2em;text-transform:uppercase}nav{display:flex;gap:18px;font:400 13px Inter;color:#bbb;overflow:auto;width:100%}
.kapak{position:relative}.kapak figure{margin:0}.kapak img{width:100%;height:92vh;object-fit:cover;filter:grayscale(.35) brightness(.72)}.kapak figcaption{position:absolute;right:16px;top:96px;font:400 11px Inter;color:#aaa}
.yazi{position:absolute;left:0;right:0;bottom:0;padding:28px 20px 32px;background:linear-gradient(transparent,rgba(0,0,0,.85))}
h1{font:200 52px/1 Inter;letter-spacing:-.04em;margin:0 0 12px}.yazi p{font:300 17px/1.5 Inter;color:#ccc;margin:0 0 20px;max-width:30em}
.d{display:flex;gap:20px;align-items:center}.btn{background:#f2f2f2;color:#0d0d0d;padding:12px 20px;border-radius:999px;font:500 14px Inter}.link{font:400 14px Inter;color:#ddd}
.sayi{display:flex;gap:36px;padding:36px 20px;border-bottom:1px solid #222}.sayi b{display:block;font:200 32px Inter}.sayi span{font-size:12px;color:#888;letter-spacing:.06em}
.gun{padding:44px 20px}.k{font:500 11px Inter;letter-spacing:.2em;text-transform:uppercase;color:#888;margin:0 0 16px}.gun img{width:100%}
h2{font:300 28px/1.15 Inter;letter-spacing:-.02em;margin:18px 0 6px}.n{font-size:13px;color:#888;margin:0}
.alb{padding:20px 20px 48px}.bas{display:flex;justify-content:space-between;align-items:baseline}.bas h2{margin:0 0 20px}
.izgara{display:grid;grid-template-columns:1fr 1fr;gap:4px}.izgara a{position:relative;display:block}.izgara img{width:100%;aspect-ratio:3/4;object-fit:cover;filter:brightness(.75)}
.izgara b{position:absolute;left:12px;right:12px;bottom:30px;font:500 15px/1.25 Inter}.izgara small{position:absolute;left:12px;bottom:10px;font-size:12px;color:#bbb}
footer{display:flex;justify-content:space-between;padding:26px 20px;border-top:1px solid #222;font-size:13px;color:#777}
@media(min-width:900px){.ust{padding:28px 48px;flex-wrap:nowrap}nav{width:auto}.yazi{padding:48px}h1{font-size:96px}.sayi,.gun,.alb,footer{padding-left:48px;padding-right:48px}.izgara{grid-template-columns:repeat(4,1fr)}.gun{display:grid;grid-template-columns:2fr 1fr;gap:48px;align-items:end}}
"""),
}
alb = "".join(f'<a><img src="{M}/k/{i}.webp" alt=""><b>{ad}</b><small>{n} fotoğraf</small></a>' for ad, n, i in ALB)
out = ROOT / "docs" / "_ornek"; out.mkdir(parents=True, exist_ok=True)
for k, (ad, css) in CSS.items():
    (out / f"{k}.html").write_text(f'<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{ad}</title>'
                                   f'<link rel="stylesheet" href="/assets/fonts/fonts.css"><style>{ORTAK}{css}</style></head><body>'
                                   + GOVDE.format(M=M, HERO=HERO, GUN=GUN, ALB=alb) + "</body></html>", encoding="utf-8")
    print(k, ad)
