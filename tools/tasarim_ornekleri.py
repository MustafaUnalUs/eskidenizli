#!/usr/bin/env python3
"""Ana sayfa için dört tasarım örneği üretir: docs/_ornek/{a,b,c,d}.html (yalnızca karşılaştırma için)."""
import importlib.util, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("b", ROOT / "build.py"); b = importlib.util.module_from_spec(spec)
sys.argv = ["build.py"]; spec.loader.exec_module(b)

HERO = "515344380599703"; GUN = "742406382510638"
ALB = [a for a in b.ALB if a["slug"] in ("manzara-ve-mimari", "okul-hatiralari", "pamukkale-ve-antik-kentler", "gundelik-hayat")]
kap = lambda a: next((f for f in a["foto"] if f["w"] >= f["h"]), a["foto"][0])["id"]  # noqa: E731
M = "/medya"
ICERIK = dict(
    albumler="".join(f'<a class="alb" href="#"><img src="{M}/k/{kap(a)}.webp" alt=""><b>{a["ad"]}</b><small>{len(a["foto"])} fotoğraf</small></a>' for a in ALB),
    hero=f"{M}/b/{HERO}.jpg", gun=f"{M}/b/{GUN}.jpg",
    serit="".join(f'<img src="{M}/k/{i}.webp" alt="">' for i in ["895763337174941", "629768059157334", "739386982812578", "720346404716636", "515306430603498", "742406382510638"]),
)

GOVDE = """<header class="ust"><a class="logo" href="#">{logo}</a><nav><a>Albüm</a><a>Mekânlar</a><a>Yıllar</a><a>Eski ve yeni</a><a>Kitaplık</a></nav></header>
{kapak}
<section class="sayi"><div><b>2.988</b><span>eski fotoğraf</span></div><div><b>44</b><span>albüm</span></div><div><b>50.000+</b><span>takipçi</span></div></section>
<section class="gun"><img src="{gun}" alt=""><div><p class="k">Bugün arşivden · 28 Kasım</p><h2>1955 yılındaki Delikliçınar meydanı</h2><p class="n">Fotoğraf No. 0169 · Manzara ve mimari yapılar</p><a class="btn">Fotoğrafın sayfası →</a></div></section>
<section class="albler"><p class="k">Albüm</p><h2>Burası neresi, bu kim, hangi yıl?</h2><div class="izgara">{albumler}</div></section>
<footer class="alt"><b>eskidenizli.com</b><span>Denizli’nin topluluk fotoğraf arşivi</span></footer>"""

TASARIM = {
"a": ("Eski gazete", "<span class=ad>ESKİ DENİZLİ</span><span class=alt-ad>Topluluk Fotoğraf Arşivi · Sayı: 2.988 fotoğraf</span>",
 """<section class="kapak"><p class="manset-k">MANŞET</p><h1>Şehrin hafızası<br>sayfa sayfa açılıyor</h1><figure><img src="{hero}" alt=""><figcaption>Candoğan (Orkul) Parkı. Fotoğraf No. 0001</figcaption></figure>
<div class="sutun"><p>Sokaklardan, mahallelerden, düğünlerden ve pazar yerlerinden binlerce fotoğraf, 50.000’i aşkın takipçinin aile albümlerinden bu arşivde buluştu.</p><p><a class="btn">Albümü açın →</a></p></div></section>""",
 """
body{background:#efebe1;color:#141414;font:17px/1.55 'Liberation Serif',serif}
.ust{border-bottom:3px double #141414;padding:14px 16px 8px;text-align:center}
.logo{display:block;text-decoration:none;color:inherit}.ad{display:block;font:700 34px/1 'Liberation Serif',serif;letter-spacing:.06em}
.alt-ad{display:block;font:italic 13px 'Liberation Serif';border-top:1px solid #141414;border-bottom:1px solid #141414;margin-top:8px;padding:3px 0}
nav{display:flex;gap:14px;justify-content:center;font:600 12px 'Liberation Sans',sans-serif;text-transform:uppercase;letter-spacing:.06em;padding-top:8px;overflow:auto}
.kapak{padding:14px 16px}.manset-k{font:700 12px 'Liberation Sans';color:#b0201c;letter-spacing:.2em;margin:0}
h1{font:700 40px/1.02 'Liberation Serif';margin:4px 0 12px;letter-spacing:-.01em}
figure{margin:0}figure img{width:100%;filter:grayscale(1) contrast(1.1)}figcaption{font:italic 13px 'Liberation Serif';border-bottom:1px solid #141414;padding:4px 0}
.sutun{column-count:1;margin-top:10px}.sutun p:first-child::first-letter{float:left;font:700 54px/.85 'Liberation Serif';margin:4px 6px 0 0}
.btn{display:inline-block;font:700 13px 'Liberation Sans';text-transform:uppercase;letter-spacing:.08em;border:2px solid #141414;padding:8px 12px;color:#141414;text-decoration:none}
.sayi{display:flex;border-top:3px double #141414;border-bottom:3px double #141414;margin:0 16px}.sayi div{flex:1;text-align:center;padding:8px 0;border-right:1px solid #141414}.sayi div:last-child{border:0}
.sayi b{display:block;font:700 24px 'Liberation Serif'}.sayi span{font:11px 'Liberation Sans';text-transform:uppercase}
.gun,.albler{padding:16px}.gun img{width:100%;filter:grayscale(1)}.k{font:700 11px 'Liberation Sans';text-transform:uppercase;letter-spacing:.15em;color:#b0201c;margin:10px 0 4px}
h2{font:700 26px/1.1 'Liberation Serif';margin:0 0 6px}.n{font:italic 14px 'Liberation Serif';margin:0 0 10px}
.izgara{display:grid;grid-template-columns:1fr 1fr;gap:12px;border-top:1px solid #141414;padding-top:12px}.alb{color:inherit;text-decoration:none}.alb img{width:100%;aspect-ratio:4/3;object-fit:cover;filter:grayscale(1)}
.alb b{display:block;font:700 16px 'Liberation Serif'}.alb small{font:11px 'Liberation Sans'}
.alt{border-top:3px double #141414;margin:16px;padding:10px 0;text-align:center}.alt b{display:block;font:700 22px 'Liberation Serif'}.alt span{font:italic 13px 'Liberation Serif'}
@media(min-width:900px){.kapak{display:grid;grid-template-columns:2fr 1fr;gap:24px;max-width:1180px;margin:auto}.kapak h1{grid-column:1/-1;font-size:64px}.izgara{grid-template-columns:repeat(4,1fr)}.gun{display:grid;grid-template-columns:2fr 1fr;gap:24px;max-width:1180px;margin:auto}.albler,.sayi{max-width:1180px;margin-left:auto;margin-right:auto}.ad{font-size:56px}}
"""),
"e": ("Gazete + karanlık oda", "<span class=ad>ESKİ DENİZLİ</span><span class=alt-ad>Topluluk Fotoğraf Arşivi · Sayı: 2.988 fotoğraf</span>",
 """<section class="kapak"><p class="manset-k">MANŞET</p><h1>Şehrin hafızası<br>sayfa sayfa açılıyor</h1><div class="serit">{serit}</div><figure><img src="{hero}" alt=""><figcaption>Candoğan (Orkul) Parkı. Fotoğraf No. 0001</figcaption></figure>
<div class="sutun"><p>Sokaklardan, mahallelerden, düğünlerden ve pazar yerlerinden binlerce fotoğraf, 50.000’i aşkın takipçinin aile albümlerinden bu arşivde buluştu.</p><p><a class="btn">Albümü açın →</a></p></div></section>""",
 """
.serit{display:flex;gap:5px;overflow:hidden;padding:7px 0;margin:0 0 12px;background:#141414;border-top:5px dotted #5a5045;border-bottom:5px dotted #5a5045}
.serit img{height:58px;width:78px;object-fit:cover;filter:grayscale(1)}
body.koyu{background:#100d0b;color:#efe6d4}
body.koyu .ust,body.koyu .sayi,body.koyu .alt{border-color:#d9b26f}body.koyu .alt-ad,body.koyu figcaption,body.koyu .izgara{border-color:#5a4c3c}
body.koyu .ad,body.koyu .alt b{color:#d9b26f}body.koyu .manset-k,body.koyu .k{color:#d9b26f}
body.koyu .sayi div{border-color:#3a3029}body.koyu .sayi b{color:#d9b26f}
body.koyu figure img,body.koyu .gun img,body.koyu .alb img,body.koyu .serit img{filter:sepia(.6) brightness(.9)}
body.koyu .btn{border-color:#d9b26f;color:#d9b26f}body.koyu .serit{background:#000;border-color:#3a3029}
"""),
"b": ("Müze galerisi", "Eski Denizli",
 """<section class="kapak"><img src="{hero}" alt=""><div class="yazi"><h1>Eski Denizli</h1><p>Bir şehrin hafızası,<br>2.988 fotoğrafta.</p><a class="btn">Koleksiyonu gezin</a></div></section>""",
 """
body{background:#fff;color:#111;font:300 17px/1.6 Inter,sans-serif}
.ust{display:flex;justify-content:space-between;align-items:center;padding:18px 16px;flex-wrap:wrap;gap:8px}.logo{font:500 15px Inter;letter-spacing:.32em;text-transform:uppercase;color:#111;text-decoration:none}
nav{display:flex;gap:16px;font:400 13px Inter;overflow:auto;width:100%;color:#555}
.kapak img{width:100%;height:62vh;object-fit:cover;display:block}.yazi{padding:28px 16px}
h1{font:200 46px/1 Inter;letter-spacing:-.02em;margin:0 0 12px}.yazi p{font:300 20px/1.4 Inter;color:#555;margin:0 0 20px}
.btn{display:inline-block;border-bottom:1px solid #111;padding-bottom:3px;color:#111;text-decoration:none;font:400 14px Inter;letter-spacing:.1em;text-transform:uppercase}
.sayi{display:flex;gap:32px;padding:24px 16px;border-top:1px solid #eee;border-bottom:1px solid #eee}.sayi b{display:block;font:200 32px Inter}.sayi span{font:400 11px Inter;letter-spacing:.15em;text-transform:uppercase;color:#888}
.gun,.albler{padding:40px 16px}.gun img{width:100%}.k{font:400 11px Inter;letter-spacing:.2em;text-transform:uppercase;color:#888;margin:16px 0 8px}
h2{font:200 30px/1.15 Inter;margin:0 0 8px}.n{color:#888;font-size:13px;margin:0 0 14px}
.izgara{display:grid;grid-template-columns:1fr 1fr;gap:24px 12px}.alb{color:#111;text-decoration:none}.alb img{width:100%;aspect-ratio:1;object-fit:cover}.alb b{display:block;font:400 15px/1.3 Inter;margin-top:8px}.alb small{color:#888;font-size:12px}
.alt{padding:40px 16px;border-top:1px solid #eee}.alt b{display:block;font:500 13px Inter;letter-spacing:.3em;text-transform:uppercase}.alt span{color:#888;font-size:13px}
@media(min-width:900px){.kapak{display:grid;grid-template-columns:1.6fr 1fr;align-items:end}.kapak img{height:80vh}.yazi{padding:48px}h1{font-size:72px}.izgara{grid-template-columns:repeat(4,1fr)}.gun{display:grid;grid-template-columns:2fr 1fr;gap:48px;align-items:end}.gun,.albler,.sayi{max-width:1240px;margin:auto}}
"""),
"c": ("Pamukkale ferahlığı", "<span class=nokta></span>Eski Denizli",
 """<section class="kapak"><div class="resim"><img src="{hero}" alt=""><div class="ust-yazi"><span class="cip">2.988 fotoğraf · 44 albüm</span><h1>Denizli’nin eski günleri, hepimizin albümü</h1></div></div>
<div class="yazi"><p>Sokaklar, okullar, düğünler, Pamukkale… Topluluğun birlikte büyüttüğü arşiv.</p><a class="btn">Albümü açın</a><a class="btn ikinci">Fotoğraf gönderin</a></div></section>""",
 """
body{background:#f3f9f8;color:#17323a;font:16px/1.6 Inter,sans-serif}
.ust{display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;align-items:center;padding:14px 16px;background:#fff;box-shadow:0 1px 0 #dbeceb}
.logo{font:700 19px Inter;color:#17323a;text-decoration:none;display:flex;align-items:center;gap:8px}.nokta{width:22px;height:22px;border-radius:50%;background:linear-gradient(135deg,#7fd3d0,#0e7c86);display:inline-block}
nav{display:flex;gap:6px;overflow:auto;width:100%}nav a{background:#e6f4f3;color:#0e5f67;padding:6px 12px;border-radius:99px;font:600 13px Inter;white-space:nowrap}
.kapak{padding:14px}.resim{position:relative;border-radius:22px;overflow:hidden}.resim img{width:100%;height:56vh;object-fit:cover;display:block}
.ust-yazi{position:absolute;inset:auto 0 0 0;padding:20px;background:linear-gradient(transparent,rgba(10,40,45,.85));color:#fff}
.cip{display:inline-block;background:rgba(255,255,255,.2);backdrop-filter:blur(6px);padding:5px 10px;border-radius:99px;font:600 12px Inter}
h1{font:800 31px/1.12 Inter;margin:10px 0 0;letter-spacing:-.02em}.yazi{padding:16px 4px}.yazi p{margin:0 0 14px;color:#3d5a61}
.btn{display:inline-block;background:#0e7c86;color:#fff;padding:12px 18px;border-radius:14px;font:700 15px Inter;text-decoration:none;margin:0 8px 8px 0}.btn.ikinci{background:#fff;color:#0e7c86;box-shadow:inset 0 0 0 2px #0e7c86}
.sayi{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;padding:0 14px}.sayi div{background:#fff;border-radius:16px;padding:12px;text-align:center;box-shadow:0 2px 10px rgba(14,124,134,.08)}
.sayi b{display:block;font:800 22px Inter;color:#0e7c86}.sayi span{font:500 12px Inter;color:#5d7a80}
.gun,.albler{margin:16px 14px;padding:14px;background:#fff;border-radius:22px;box-shadow:0 2px 14px rgba(14,124,134,.08)}.gun img{width:100%;border-radius:14px}
.k{font:700 12px Inter;color:#d9653b;text-transform:uppercase;letter-spacing:.08em;margin:12px 0 4px}h2{font:800 24px/1.2 Inter;margin:0 0 6px;letter-spacing:-.01em}.n{color:#5d7a80;font-size:14px;margin:0 0 12px}
.izgara{display:grid;grid-template-columns:1fr 1fr;gap:12px}.alb{color:inherit;text-decoration:none}.alb img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:16px}.alb b{display:block;font:700 15px/1.3 Inter;margin-top:6px}.alb small{color:#5d7a80}
.alt{margin:16px 14px 24px;padding:18px;border-radius:22px;background:#0e7c86;color:#fff}.alt b{display:block;font:800 20px Inter}.alt span{opacity:.85;font-size:14px}
@media(min-width:900px){.kapak{display:grid;grid-template-columns:1.5fr 1fr;gap:24px;align-items:center;max-width:1240px;margin:auto}.resim img{height:70vh}h1{font-size:44px}.izgara{grid-template-columns:repeat(4,1fr)}.gun{display:grid;grid-template-columns:2fr 1fr;gap:24px;align-items:center}.gun,.albler,.sayi,.alt{max-width:1212px;margin-left:auto;margin-right:auto}}
"""),
"d": ("Karanlık oda", "Eski <i>Denizli</i>",
 """<section class="kapak"><div class="serit">{serit}</div><h1>Bir şehrin<br><i>sepya hafızası</i></h1><p>2.988 fotoğraf. Her biri bir sokak, bir yüz, bir yıl.</p><a class="btn">Arşive girin</a><img class="buyuk" src="{hero}" alt=""></section>""",
 """
body{background:#100d0b;color:#efe6d4;font:16px/1.6 Inter,sans-serif}
.ust{display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;padding:16px;border-bottom:1px solid #2a231d}.logo{font:700 22px 'Caladea',serif;color:#efe6d4;text-decoration:none}.logo i{color:#d9b26f}
nav{display:flex;gap:16px;overflow:auto;width:100%;font:500 13px Inter;color:#a99f8d}
.kapak{padding:18px 16px 8px}.serit{display:flex;gap:6px;overflow:hidden;padding:10px 0;margin:0 -16px 18px;background:#000;border-top:6px dotted #3a3029;border-bottom:6px dotted #3a3029}
.serit img{height:70px;width:94px;object-fit:cover;filter:sepia(.7) brightness(.85)}
h1{font:700 42px/1.02 'Caladea',serif;margin:0 0 12px}h1 i{color:#d9b26f;font-weight:400}.kapak p{color:#a99f8d;margin:0 0 16px}
.btn{display:inline-block;border:1px solid #d9b26f;color:#d9b26f;padding:10px 18px;text-decoration:none;font:600 14px Inter;letter-spacing:.08em;text-transform:uppercase}
.buyuk{width:100%;margin-top:20px;filter:sepia(.55) contrast(1.05);box-shadow:0 20px 50px rgba(0,0,0,.6)}
.sayi{display:flex;justify-content:space-around;padding:18px 16px;border-top:1px solid #2a231d;border-bottom:1px solid #2a231d;margin-top:18px}.sayi b{display:block;font:700 26px 'Caladea';color:#d9b26f;text-align:center}.sayi span{font:500 11px Inter;letter-spacing:.12em;text-transform:uppercase;color:#a99f8d}
.gun,.albler{padding:24px 16px}.gun img{width:100%;filter:sepia(.55)}.k{font:600 11px Inter;letter-spacing:.2em;text-transform:uppercase;color:#d9b26f;margin:14px 0 6px}
h2{font:700 28px/1.12 'Caladea';margin:0 0 6px}.n{color:#a99f8d;font-size:14px;margin:0 0 12px}
.izgara{display:grid;grid-template-columns:1fr 1fr;gap:14px}.alb{color:inherit;text-decoration:none}.alb img{width:100%;aspect-ratio:4/5;object-fit:cover;filter:sepia(.6) brightness(.9)}.alb b{display:block;font:700 17px 'Caladea';margin-top:6px}.alb small{color:#a99f8d}
.alt{padding:24px 16px;border-top:1px solid #2a231d;text-align:center}.alt b{display:block;font:700 24px 'Caladea';color:#d9b26f}.alt span{color:#a99f8d;font-size:13px}
@media(min-width:900px){.kapak{max-width:1180px;margin:auto;display:grid;grid-template-columns:1fr 1.3fr;gap:0 40px;align-items:center}.serit{grid-column:1/-1;margin:0 0 24px}.buyuk{grid-column:2;grid-row:2/5;margin:0}h1{font-size:64px}.izgara{grid-template-columns:repeat(4,1fr)}.gun{display:grid;grid-template-columns:2fr 1fr;gap:32px;align-items:center}.gun,.albler,.sayi{max-width:1180px;margin-left:auto;margin-right:auto}}
"""),
}

# birleşim: gazete (A) düzeni ve renkleri + koyu temada karanlık oda (D) renkleri
TASARIM["e"] = TASARIM["e"][:3] + (TASARIM["a"][3] + TASARIM["e"][3],)
out = ROOT / "docs" / "_ornek"; out.mkdir(parents=True, exist_ok=True)
for k, (ad, logo, kapak, css) in TASARIM.items():
    govde = GOVDE.format(logo=logo, kapak=kapak.format(**ICERIK), **ICERIK)
    (out / f"{k}.html").write_text(f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{ad}</title><style>*{{box-sizing:border-box}}body{{margin:0}}img{{display:block;max-width:100%}}a{{cursor:pointer}}nav a{{white-space:nowrap}}{css}</style></head><body>{govde}</body></html>""", encoding="utf-8")
    print(k, ad)
