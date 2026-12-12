#!/usr/bin/env python3
"""Günün gazete sayfasından 45 saniyelik dikey hikâye videosu (1080x1920) üretir.

Önce sayfanın tamamı görünür; kamera yakınlaşıp başlığa, manşet fotoğrafına, sağ sütuna (tarihte bugün, hava, fiyatlar),
defter ve okura soruya, canlı gündem şeridine iner; sonra yeniden bütün sayfayı gösterir ve
"eskidenizli.com" kapanış kartıyla biter. Altına tools/muzik/hikaye.m4a çalar (Meta Ses Koleksiyonu, "Getting Worried"; yalnız Facebook ve Instagram için lisanslı). MUZIK ortam değişkeniyle başka dosya verilebilir.

Kullanım: python hikaye_video.py sayfa.jpg cikti.mp4
"""
import io, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SURE = 1080, 1920, 30, 45.0
LACI, KAGIT, SARI = (27, 36, 54), (245, 240, 227), (245, 197, 24)
# (saniye, sayfa merkez x, sayfa merkez y, ölçek) — sayfa 1080x1680 piksel varsayılır, oranla ölçeklenir
KAREL = [(0.0, 540, 850, 0.93), (3.0, 540, 850, 0.93), (4.6, 540, 850, 0.98),   # açılış kartı, sonra sayfanın tamamı
         (5.6, 540, 330, 1.55), (7.4, 540, 340, 1.65),            # başlık ve manşet (kısa kayma ile)
         (8.4, 360, 760, 1.55), (10.6, 360, 790, 1.65),           # fotoğraf
         (11.6, 815, 640, 1.70), (13.8, 815, 660, 1.80),          # tarihte bugün
         (14.8, 815, 960, 1.70), (17.0, 815, 990, 1.80),          # hava ve fiyatlar
         (18.0, 360, 1160, 1.55), (20.2, 360, 1180, 1.65),        # ziyaretçi defteri
         (21.2, 815, 1230, 1.70), (23.2, 815, 1240, 1.80),        # okura soru
         (24.2, 330, 1455, 1.45), (26.6, 350, 1455, 1.55),        # canlı gündem: Denizli
         (27.6, 750, 1455, 1.45), (30.0, 730, 1455, 1.55),        # canlı gündem: Türkiye
         (31.2, 540, 850, 0.93), (40.6, 540, 850, 0.98)]          # yeniden sayfanın tamamı
ACILIS, KAPANIS = 3.0, 41.0   # baştaki ve sondaki "eskidenizli.com" kartı


def _yumusak(a):
    return a * a * (3 - 2 * a)


def kamera(t):
    if t <= KAREL[0][0]:
        return KAREL[0][1:]
    for (t0, *a), (t1, *b) in zip(KAREL, KAREL[1:]):
        if t0 <= t <= t1:
            k = _yumusak((t - t0) / (t1 - t0)) if t1 > t0 else 1
            return [x + (y - x) * k for x, y in zip(a, b)]
    return KAREL[-1][1:]


def _font(boy, kalin=False):
    for y in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if kalin else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",):
        if os.path.exists(y):
            return ImageFont.truetype(y, boy)
    return ImageFont.load_default()


AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def kapanis_karti(logo=None, gun=None):
    im = Image.new("RGB", (W, H), LACI); c = ImageDraw.Draw(im)
    y = 640
    if gun is not None:  # açılış kartı: tarih en üstte, büyük
        y0 = 300
        for metin, f, renk, ara in ((str(gun.day), _font(260, True), SARI, 300), (f"{AYLAR[gun.month - 1].upper()} {gun.year}", _font(70, True), KAGIT, 96),
                                    (GUNLER[gun.weekday()], _font(48), (174, 183, 196), 0)):
            w = c.textlength(metin, font=f); c.text(((W - w) / 2, y0), metin, font=f, fill=renk); y0 += ara
        c.rectangle([(W - 160) // 2, y0 + 92, (W + 160) // 2, y0 + 98], fill=(179, 38, 30))
        y = y0 + 160
        logo = None if y + 700 > H else logo
    if logo is not None:
        lg = logo.convert("RGBA").resize((220, 220)); im.paste(lg, ((W - 220) // 2, y), lg); y += 270
    for metin, f, renk, ara in (("Eski Denizli", _font(84, True), KAGIT, 110), ("Günün sayısı her sabah", _font(40), SARI, 150),
                                ("eskidenizli.com", _font(64, True), KAGIT, 90), ("Bağlantı profilde", _font(38), (174, 183, 196), 0)):
        w = c.textlength(metin, font=f); c.text(((W - w) / 2, y), metin, font=f, fill=renk); y += ara
    return im


def uret(sayfa_yolu, cikti, logo_yolu=None, gun=None):
    import datetime
    sayfa = Image.open(sayfa_yolu).convert("RGB")
    oran = sayfa.width / 1080
    logo = Image.open(logo_yolu) if logo_yolu and os.path.exists(logo_yolu) else None
    if gun is None:
        gun = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).date()
    son = kapanis_karti(logo)
    ilk = kapanis_karti(logo, gun)
    muzik = os.environ.get("MUZIK") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "muzik", "hikaye.m4a")
    ses = ["-i", muzik] if muzik and os.path.exists(muzik) else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
    af = f"afade=t=in:d=0.3,afade=t=out:st={SURE - 3}:d=3,volume=0.9" if ses[0] == "-i" else "anull"
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          *ses, "-t", str(SURE), "-af", af, "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", cikti], stdin=subprocess.PIPE)
    for i in range(int(SURE * FPS)):
        t = i / FPS
        cx, cy, s = kamera(t)
        s /= oran; cx *= oran; cy *= oran
        kw, kh = W / s, H / s                     # sayfada görünen alan (sayfa pikseli)
        # yakın planda kenarlarda boşluk kalmasın: kamera sayfanın içinde kalır
        cx = min(max(cx, kw / 2), sayfa.width - kw / 2) if kw < sayfa.width else sayfa.width / 2
        cy = min(max(cy, kh / 2), sayfa.height - kh / 2) if kh < sayfa.height else sayfa.height / 2
        x0, y0 = cx - kw / 2, cy - kh / 2
        kare = Image.new("RGB", (W, H), LACI)
        # görünen kısmı kırp ve ölçekle (sayfa dışı lacivert kalır)
        sx0, sy0 = max(0, x0), max(0, y0); sx1, sy1 = min(sayfa.width, x0 + kw), min(sayfa.height, y0 + kh)
        if sx1 > sx0 and sy1 > sy0:
            parca = sayfa.crop((int(sx0), int(sy0), int(math.ceil(sx1)), int(math.ceil(sy1))))
            pw, ph = max(1, round((sx1 - sx0) * s)), max(1, round((sy1 - sy0) * s))
            kare.paste(parca.resize((pw, ph), Image.BILINEAR), (round((sx0 - x0) * s), round((sy0 - y0) * s)))
        if t < ACILIS:  # açılış kartı, sonra sayfaya geçiş
            a = 1.0 if t < ACILIS - 0.7 else (ACILIS - t) / 0.7
            kare = Image.blend(kare, ilk, a)
        elif t >= KAPANIS:
            a = min(1.0, (t - KAPANIS) / 0.6)
            kare = Image.blend(kare, son, a)
        p.stdin.write(kare.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode:
        raise RuntimeError("video üretilemedi")
    return cikti


if __name__ == "__main__":
    import datetime
    uret(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None,
         datetime.date.fromisoformat(sys.argv[4]) if len(sys.argv) > 4 else None)
