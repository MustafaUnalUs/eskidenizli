#!/usr/bin/env python3
"""Logo, uygulama simgeleri ve paylaşım kartını üretir: python3 tools/gorseller.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "static" / "img"
src = Image.open(ROOT / "tools" / "logo-kaynak.jpg").convert("RGB")
NAVY = (29, 51, 73)
INTER = "/usr/share/fonts/opentype/inter/"
SERIF = "/usr/share/fonts/truetype/crosextra/"
F = lambda p, s: ImageFont.truetype(p, s)

src.save(IMG / "eski-denizli-960.jpg", quality=82, optimize=True, progressive=True)
src.resize((480, 480), Image.LANCZOS).save(IMG / "eski-denizli-480.jpg", quality=80, optimize=True, progressive=True)

# simge: ortadaki lacivert yuvarlak (yazılı rozet)
rozet = src.crop((236, 236, 724, 724))
for n in (512, 192, 180):
    im = Image.new("RGB", (n, n), NAVY)
    r = rozet.resize((int(n * .98), int(n * .98)), Image.LANCZOS)
    m = Image.new("L", r.size, 0); ImageDraw.Draw(m).ellipse((r.width * .04, r.height * .04, r.width * .96, r.height * .96), fill=255)
    im.paste(r, ((n - r.width) // 2, (n - r.height) // 2), m)
    im.save(IMG / f"simge-{n}.png", optimize=True)
fav = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(fav)
d.ellipse((0, 0, 63, 63), fill=NAVY)
d.text((32, 33), "ED", font=F(INTER + "Inter-Bold.otf", 28), fill=(255, 255, 255), anchor="mm")
fav.save(IMG / "favicon.png")

# paylaşım kartı 1200x630
og = Image.new("RGB", (1200, 630), NAVY)
og.paste(src.resize((630, 630), Image.LANCZOS), (0, 0))
d = ImageDraw.Draw(og)
d.rectangle((630, 0, 1200, 630), fill=NAVY)
d.text((680, 150), "TOPLULUK FOTOĞRAF ARŞİVİ", font=F(INTER + "Inter-Bold.otf", 22), fill=(233, 196, 120))
d.text((676, 190), "Eski", font=F(SERIF + "Caladea-Bold.ttf", 96), fill=(250, 244, 232))
d.text((676, 290), "Denizli", font=F(SERIF + "Caladea-Bold.ttf", 96), fill=(250, 244, 232))
f2 = F(INTER + "Inter-Medium.otf", 28)
for i, s in enumerate(["Sokaklar, mahalleler, insanlar:", "şehrin hafızası fotoğraflarla."]):
    d.text((680, 420 + i * 40), s, font=f2, fill=(205, 214, 226))
d.text((680, 545), "eskidenizli.com", font=F(INTER + "Inter-Bold.otf", 26), fill=(233, 196, 120))
og.save(IMG / "paylas-eski-denizli.jpg", quality=86, optimize=True)

# şehit sayfası kartı
k = Image.open(IMG / "kapak-sehit-bilgi-kapisi.jpg").convert("RGB")
og = Image.new("RGB", (1200, 630), (150, 20, 28))
kk = k.resize((473, 630), Image.LANCZOS); og.paste(kk, (0, 0))
d = ImageDraw.Draw(og)
d.text((530, 150), "DENİZLİ · 1853–1928", font=F(INTER + "Inter-Bold.otf", 22), fill=(255, 214, 200))
d.text((526, 190), "Şehit Bilgi", font=F(SERIF + "Caladea-Bold.ttf", 84), fill=(255, 255, 255))
d.text((526, 280), "Kapısı", font=F(SERIF + "Caladea-Bold.ttf", 84), fill=(255, 255, 255))
for i, s in enumerate(["3.290 Denizlili şehidimiz:", "adına, köyüne, ilçesine, savaşa göre arayın."]):
    d.text((530, 410 + i * 40), s, font=f2, fill=(255, 226, 220))
d.text((530, 545), "eskidenizli.com", font=F(INTER + "Inter-Bold.otf", 26), fill=(255, 214, 200))
og.save(IMG / "paylas-sehit-bilgi-kapisi.jpg", quality=86, optimize=True)
k.resize((450, 600), Image.LANCZOS).save(IMG / "kapak-sehit-450.jpg", quality=80, optimize=True, progressive=True)
print("tamam")

# logodaki 6 fotoğraf: albüm için ayrı ayrı kes
PARCA = {"otel-meserret": (0, 0, 236, 440), "vilayet-konagi": (292, 0, 690, 236),
         "minareli-cami": (728, 0, 960, 470), "horoz": (0, 488, 238, 960),
         "carsi-dukkan": (290, 726, 692, 960), "tarihi-bina": (734, 490, 960, 960)}
for ad, kutu in PARCA.items():
    p = src.crop(kutu)
    p.save(IMG / "arsiv" / f"{ad}.jpg", quality=84, optimize=True, progressive=True)
print("parçalar tamam")
