#!/usr/bin/env python3
"""Eski Denizli rozeti: diyafram ve objektif çeşitlemeleri.

Kullanım: python3 tools/logo_kamera.py <lato-font-klasörü> <çıktı-klasörü>
Yazı Facebook logosundaki el yazısının izidir (tools/logo/yazi-izi.svg).
"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from logo import iz_yolu, yazi, metin_yolu, gomulu, LACI, BEYAZ, GRI  # noqa: E402

FOTOLAR = ["944878878930053", "737366083014668", "742406382510638", "1541444375940164", "629768059157334", "893761847375090"]


def merkez_yazi(lato, ic_r, renk=BEYAZ, adres_renk=GRI, adres=True):
    tr, yol, kutu = iz_yolu()
    gen = ic_r * (1.3 if adres else 1.42)
    _, yuk = yazi(tr, yol, kutu, 0, 0, gen, renk)
    bosluk, ab = ic_r * 0.2, ic_r * 0.125
    ust = 100 - (yuk + (bosluk if adres else 0)) / 2
    yz, yuk = yazi(tr, yol, kutu, 100 - gen / 2, ust, gen, renk)
    if not adres:
        return yz
    return yz + f'<path d="{metin_yolu(lato, "www.eskidenizli.com", ab, 100, ust + yuk + bosluk)}" fill="{adres_renk}"/>'


def kesisim(px, py, dx, dy, R, cx=100, cy=100):
    """(px,py)'den (dx,dy) yönündeki ışının R yarıçaplı daireyi kestiği nokta."""
    fx, fy = px - cx, py - cy
    a = dx * dx + dy * dy; b = 2 * (fx * dx + fy * dy); c = fx * fx + fy * fy - R * R
    t = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    return px + t * dx, py + t * dy


def bicaklar(n, r_ic, R=100, donme=-90):
    """Diyafram bıçakları: iç çokgenin her kenarı dışa uzatılır; iki uzantı ve dış yay arası bir bıçaktır."""
    V = [(100 + r_ic * math.cos(math.radians(donme + 360 * i / n)), 100 + r_ic * math.sin(math.radians(donme + 360 * i / n))) for i in range(n)]
    out = []
    for i in range(n):
        a, b = V[i], V[(i + 1) % n]
        pb = kesisim(b[0], b[1], b[0] - a[0], b[1] - a[1], R)            # kenar i'nin b ucundan dışa uzantısı
        c = V[(i - 1) % n]
        pa = kesisim(a[0], a[1], a[0] - c[0], a[1] - c[1], R)            # önceki kenarın a ucundan dışa uzantısı
        out.append(f"M{a[0]:.2f} {a[1]:.2f} L{b[0]:.2f} {b[1]:.2f} L{pb[0]:.2f} {pb[1]:.2f} A{R} {R} 0 0 0 {pa[0]:.2f} {pa[1]:.2f} Z")
    return out


def svg(ic):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img" aria-label="Eski Denizli">{ic}</svg>'


def diyafram_foto(lato):
    B = bicaklar(6, 80)
    defs = "".join(f'<clipPath id="b{i}"><path d="{d}"/></clipPath>' for i, d in enumerate(B))
    res = "".join(f'<image href="{gomulu(FOTOLAR[i])}" x="0" y="0" width="200" height="200" preserveAspectRatio="xMidYMid slice" clip-path="url(#b{i})"/>' for i in range(6))
    cizgi = "".join(f'<path d="{d}" fill="none" stroke="{BEYAZ}" stroke-width="2.4" stroke-linejoin="round"/>' for d in B)
    return svg(f'<defs>{defs}</defs>{res}<path d="{"".join(B)}" fill="{LACI}" opacity=".18"/>{cizgi}'
               f'<circle cx="100" cy="100" r="68" fill="{LACI}"/><circle cx="100" cy="100" r="68" fill="none" stroke="{BEYAZ}" stroke-width="2.4"/>{merkez_yazi(lato, 68)}')


def diyafram_metal(lato):
    B = bicaklar(7, 82)
    tonlar = ["#22344B", "#2A3F59", "#1A2A3E", "#30476A", "#203148", "#2C4260", "#1D2D42"]
    bic = "".join(f'<path d="{d}" fill="{tonlar[i]}" stroke="#0F1B2B" stroke-width="1.6" stroke-linejoin="round"/>' for i, d in enumerate(B))
    return svg(f'<defs><radialGradient id="p" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>'
               f'<circle cx="100" cy="100" r="100" fill="#0F1B2B"/>{bic}<circle cx="100" cy="100" r="100" fill="url(#p)"/>'
               f'<circle cx="100" cy="100" r="99" fill="none" stroke="#6FD0C9" stroke-width="2"/>'
               f'<circle cx="100" cy="100" r="66" fill="{LACI}"/><circle cx="100" cy="100" r="66" fill="none" stroke="#6FD0C9" stroke-width="1.4"/>{merkez_yazi(lato, 66)}')


def olcek(lato, R, renk, boy=7, yillar=(1880, 1900, 1920, 1940, 1960, 1980)):
    """Objektifin mesafe ölçeği yerine onyıllar: halkaya dizilmiş küçük rakamlar ve çentikler."""
    out = []
    n = len(yillar); acilar = [-62 + 124 * i / (n - 1) for i in range(n)]  # üst yayda, soldan sağa
    acilar = [a for a in acilar]
    for y, a in zip(yillar, acilar):
        d = metin_yolu(lato, str(y), boy, 0, 0)
        out.append(f'<g transform="rotate({a:.1f} 100 100) translate(100 {100 - R:.2f})"><path d="{d}" fill="{renk}"/></g>')
    for k in range(0, 360, 6):
        L = 3.6 if k % 30 == 0 else 2
        out.append(f'<line x1="100" y1="{100 - R - 10:.2f}" x2="100" y2="{100 - R - 10 + L:.2f}" stroke="{renk}" stroke-width=".7" transform="rotate({k} 100 100)"/>')
    return "".join(out)


def objektif(lato):
    tirtik = "".join(f'<rect x="99" y="1" width="2" height="9" fill="#2A3240" transform="rotate({k} 100 100)"/>' for k in range(0, 360, 5))
    return svg(f'<defs><radialGradient id="cam" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#2E4A6B"/><stop offset=".55" stop-color="{LACI}"/><stop offset="1" stop-color="#0A1320"/></radialGradient>'
               f'<linearGradient id="yansima" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6FD0C9" stop-opacity=".55"/><stop offset=".45" stop-color="#9B7BFF" stop-opacity=".25"/><stop offset="1" stop-color="#6FD0C9" stop-opacity="0"/></linearGradient></defs>'
               f'<circle cx="100" cy="100" r="100" fill="#11161D"/>{tirtik}'
               f'<circle cx="100" cy="100" r="89" fill="#1A2029"/><circle cx="100" cy="100" r="89" fill="none" stroke="#3A4452" stroke-width="1"/>'
               f'{olcek(lato, 78, "#C9D2DC")}'
               f'<circle cx="100" cy="100" r="72" fill="#0C1118"/><circle cx="100" cy="100" r="70" fill="url(#cam)"/>'
               f'<path d="M48 70 A58 58 0 0 1 112 42" fill="none" stroke="url(#yansima)" stroke-width="5" stroke-linecap="round"/>'
               f'<circle cx="100" cy="100" r="70" fill="none" stroke="#6FD0C9" stroke-width=".8" opacity=".6"/>{merkez_yazi(lato, 64)}')


def objektif_foto(lato):
    tirtik = "".join(f'<rect x="99" y="1" width="2" height="9" fill="#2A3240" transform="rotate({k} 100 100)"/>' for k in range(0, 360, 5))
    return svg(f'<defs><clipPath id="cam2"><circle cx="100" cy="100" r="70"/></clipPath>'
               f'<radialGradient id="vin" r="60%"><stop offset=".45" stop-color="{LACI}" stop-opacity=".55"/><stop offset="1" stop-color="#0A1320" stop-opacity=".95"/></radialGradient></defs>'
               f'<circle cx="100" cy="100" r="100" fill="#11161D"/>{tirtik}'
               f'<circle cx="100" cy="100" r="89" fill="#1A2029"/>{olcek(lato, 78, "#C9D2DC")}'
               f'<circle cx="100" cy="100" r="72" fill="#0C1118"/>'
               f'<g clip-path="url(#cam2)"><image href="{gomulu("742406382510638", 360)}" x="30" y="30" width="140" height="140" preserveAspectRatio="xMidYMid slice"/>'
               f'<circle cx="100" cy="100" r="70" fill="url(#vin)"/></g>'
               f'<path d="M48 70 A58 58 0 0 1 112 42" fill="none" stroke="#9FE3DE" stroke-opacity=".45" stroke-width="4" stroke-linecap="round"/>{merkez_yazi(lato, 64)}')


def site_logolari(lato):
    """Seçilen logo (2b): static/img/logo.svg (adresli), logo-yazi.svg (girişte), logo-kucuk.svg (başlık, sekme)."""
    img = Path(__file__).resolve().parent.parent / "static" / "img"
    tam = d_turkuaz(lato)
    (img / "logo.svg").write_text(tam, encoding="utf-8")
    (img / "logo-yazi.svg").write_text(tam, encoding="utf-8")
    (img / "logo-kucuk.svg").write_text(d_turkuaz(lato, adres=False), encoding="utf-8")


def main():
    if len(sys.argv) == 2:
        site_logolari(sorted(str(p) for p in Path(sys.argv[1]).glob("lato-latin*-400-normal.woff2"))); print("site logoları yazıldı"); return
    lato = sorted(str(p) for p in Path(sys.argv[1]).glob("lato-latin*-400-normal.woff2"))
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    for ad, f in (("diyafram-foto", diyafram_foto), ("diyafram-metal", diyafram_metal), ("objektif", objektif), ("objektif-foto", objektif_foto)):
        (out / f"logo-{ad}.svg").write_text(f(lato), encoding="utf-8")
    print("ok")



# ---- 2 ve 3'ün çeşitlemeleri ----
def _bic(n, r_ic, tonlar, kenar, kalin=1.4, donme=-90):
    B = bicaklar(n, r_ic, donme=donme)
    return "".join(f'<path d="{d}" fill="{tonlar[i % len(tonlar)]}" stroke="{kenar}" stroke-width="{kalin}" stroke-linejoin="round"/>' for i, d in enumerate(B))


def d_celik(lato):
    """Diyafram: gümüş çelik bıçaklar, lacivert iç."""
    t = ["#C9D1DA", "#AEB8C4", "#D8DEE5", "#9FAAB7", "#BCC5CF", "#E3E8ED", "#A7B2BE"]
    return svg(f'<circle cx="100" cy="100" r="100" fill="#8C97A4"/>{_bic(7, 80, t, "#6E7986")}'
               f'<circle cx="100" cy="100" r="98.5" fill="none" stroke="{LACI}" stroke-width="3"/>'
               f'<circle cx="100" cy="100" r="66" fill="{LACI}"/>{merkez_yazi(lato, 66)}')


def d_turkuaz(lato, adres=True):
    """Diyafram: lacivert ve turkuaz dönüşümlü altı bıçak (sitenin logosu, 2b)."""
    t = ["#1D2B3E", "#2F8F8B", "#24364D", "#3AA19C", "#1A2738", "#2B8580"]
    return svg(f'{_bic(6, 80, t, "#F3F5F4", 2.2)}<circle cx="100" cy="100" r="66" fill="{LACI}"/>'
               f'<circle cx="100" cy="100" r="66" fill="none" stroke="#F3F5F4" stroke-width="2.2"/>{merkez_yazi(lato, 66, adres=adres)}')


def d_dar(lato):
    """Diyafram: dokuz ince bıçak, daha gerçekçi ve sık; dış halka ince turkuaz."""
    t = ["#22344B", "#2A3F59", "#1D2D42", "#30476A", "#253951"]
    return svg(f'<circle cx="100" cy="100" r="100" fill="#0F1B2B"/>{_bic(9, 76, t, "#0B1522", 1.2, donme=-80)}'
               f'<circle cx="100" cy="100" r="96" fill="none" stroke="#6FD0C9" stroke-width="1.2"/>'
               f'<circle cx="100" cy="100" r="66" fill="{LACI}"/><circle cx="100" cy="100" r="66" fill="none" stroke="#6FD0C9" stroke-width="1"/>{merkez_yazi(lato, 66)}')


def _govde(lato, govde, halka, yazi_renk, tirtik_renk):
    tirtik = "".join(f'<rect x="99" y="1" width="2" height="9" fill="{tirtik_renk}" transform="rotate({k} 100 100)"/>' for k in range(0, 360, 5))
    return (f'<circle cx="100" cy="100" r="100" fill="{govde}"/>{tirtik}'
            f'<circle cx="100" cy="100" r="89" fill="{halka}"/>{olcek(lato, 78, yazi_renk)}')


def o_krom(lato):
    """Objektif: eski krom/gümüş gövde, lacivert cam."""
    return svg(f'<defs><linearGradient id="kr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#EEF1F4"/><stop offset=".5" stop-color="#A9B3BE"/><stop offset="1" stop-color="#DDE2E7"/></linearGradient>'
               f'<radialGradient id="cm" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#2E4A6B"/><stop offset=".55" stop-color="{LACI}"/><stop offset="1" stop-color="#0A1320"/></radialGradient></defs>'
               f'<circle cx="100" cy="100" r="100" fill="url(#kr)"/>'
               + "".join(f'<rect x="99" y="1" width="2" height="9" fill="#7D8895" transform="rotate({k} 100 100)"/>' for k in range(0, 360, 5)) +
               f'<circle cx="100" cy="100" r="89" fill="#1A2029"/>{olcek(lato, 78, "#E4E9EE")}'
               f'<circle cx="100" cy="100" r="72" fill="#C3CBD4"/><circle cx="100" cy="100" r="69" fill="url(#cm)"/>'
               f'<path d="M50 72 A56 56 0 0 1 110 44" fill="none" stroke="#6FD0C9" stroke-opacity=".5" stroke-width="4.5" stroke-linecap="round"/>{merkez_yazi(lato, 64)}')


def o_turkuaz(lato):
    """Objektif: siyah gövde, turkuaz onyıllar ve kırmızı yerine turkuaz nokta."""
    return svg(f'<defs><radialGradient id="cm" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#2E4A6B"/><stop offset=".55" stop-color="{LACI}"/><stop offset="1" stop-color="#0A1320"/></radialGradient></defs>'
               f'{_govde(lato, "#0C0F14", "#151A21", "#6FD0C9", "#232A33")}'
               f'<circle cx="100" cy="7" r="3" fill="#6FD0C9"/>'
               f'<circle cx="100" cy="100" r="72" fill="#06090D"/><circle cx="100" cy="100" r="70" fill="url(#cm)"/>'
               f'<circle cx="100" cy="100" r="70" fill="none" stroke="#6FD0C9" stroke-width=".9" opacity=".7"/>'
               f'<path d="M50 72 A56 56 0 0 1 110 44" fill="none" stroke="#B9F0EC" stroke-opacity=".35" stroke-width="4" stroke-linecap="round"/>{merkez_yazi(lato, 64)}')


def o_diyafram(lato):
    """Objektif + diyafram: merceğin camının içinde kapanmış diyafram bıçakları."""
    B = bicaklar(7, 60, R=70)
    t = ["#2E4766", "#3A5679", "#27405C", "#45638A", "#324D70", "#3D5B80", "#2A4463"]
    bic = "".join(f'<path d="{d}" fill="{t[i]}" stroke="#0A1320" stroke-width="1.2" stroke-linejoin="round"/>' for i, d in enumerate(B))
    return svg(f'{_govde(lato, "#11161D", "#1A2029", "#C9D2DC", "#2A3240")}'
               f'<circle cx="100" cy="100" r="72" fill="#0C1118"/><circle cx="100" cy="100" r="70" fill="#0F1B2B"/>{bic}'
               f'<circle cx="100" cy="100" r="56" fill="{LACI}"/><circle cx="100" cy="100" r="70" fill="none" stroke="#6FD0C9" stroke-width=".9" opacity=".7"/>'
               f'<path d="M44 76 A60 60 0 0 1 104 40" fill="none" stroke="#6FD0C9" stroke-opacity=".45" stroke-width="3.5" stroke-linecap="round"/>{merkez_yazi(lato, 56)}')


CESIT = [("2a · Çelik diyafram", d_celik), ("2b · Turkuaz diyafram", d_turkuaz), ("2c · İnce bıçaklı diyafram", d_dar),
         ("3a · Krom objektif", o_krom), ("3b · Turkuaz objektif", o_turkuaz), ("3c · Objektifin içinde diyafram", o_diyafram)]


if __name__ == "__main__":
    main()
