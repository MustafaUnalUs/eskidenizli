#!/usr/bin/env python3
"""Günün manşetini Eski Denizli Facebook sayfasında paylaşır (GitHub Actions her sabah çalıştırır).

- Resim: eskidenizli.com ana sayfasındaki "Manşeti paylaş" düğmesinin hazırladığı gazete sayfası (Europe/Istanbul tarihiyle).
- Açıklama: tarih, sayı, manşet başlığı, alt yazı ve fotoğrafın bağlantısı. Emoji yok.
- Anahtar: FB_SAYFA_ANAHTARI ortam değişkeni (GitHub deposunun gizli anahtarı). Bu dosya anahtar içermez.
- Hikâye: aynı sayfa 9:16 boyutunda Facebook sayfa hikâyesi olarak da paylaşılır.
- Instagram: IG_HESAP (Instagram işletme hesabının kimliği) tanımlıysa 4:5 gönderi ve 9:16 hikâye olarak paylaşılır.
- Deneme: DENE=1 ise hiçbir yere gönderilmez; resimler ve metin manset.jpg, hikaye.jpg, instagram.jpg, manset.txt olarak kaydedilir.
"""
import asyncio, io, json, os, sys, urllib.error, urllib.parse, urllib.request, uuid
from PIL import Image, ImageDraw, ImageFont
from playwright.async_api import async_playwright

SAYFA = os.environ.get("FB_SAYFA_NO", "720341061383837")
ADRES = os.environ.get("SITE", "https://eskidenizli.com").rstrip("/")
DENE = os.environ.get("DENE") == "1"
IG = os.environ.get("IG_HESAP", "").strip()
GRAPH = "https://graph.facebook.com/v21.0"
KAGIT, LACI = (245, 240, 227), (27, 36, 54)


def _font(boy, kalin=False):
    for y in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if kalin else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",):
        if os.path.exists(y):
            return ImageFont.truetype(y, boy)
    return ImageFont.load_default()


def cerceve(resim, en, boy, ust="", alt=""):
    """Gazete sayfasını istenen ölçüdeki zeminin ortasına yerleştirir (hikâye 1080x1920, Instagram 1080x1350)."""
    sayfa = Image.open(io.BytesIO(resim)).convert("RGB")
    pay_ust, pay_alt = (150, 170) if ust or alt else (36, 36)
    olcek = min((en - 72) / sayfa.width, (boy - pay_ust - pay_alt) / sayfa.height)
    s2 = sayfa.resize((round(sayfa.width * olcek), round(sayfa.height * olcek)), Image.LANCZOS)
    zemin = Image.new("RGB", (en, boy), LACI if ust or alt else (233, 226, 208))
    x, y = (en - s2.width) // 2, pay_ust + (boy - pay_ust - pay_alt - s2.height) // 2
    ImageDraw.Draw(zemin).rectangle([x + 8, y + 10, x + s2.width + 8, y + s2.height + 10], fill=(10, 14, 22) if ust or alt else (200, 192, 172))
    zemin.paste(s2, (x, y))
    c = ImageDraw.Draw(zemin)
    if ust:
        f = _font(40, True); w = c.textlength(ust, font=f); c.text(((en - w) / 2, 62), ust, font=f, fill=(245, 197, 24))
    if alt:
        f = _font(34); w = c.textlength(alt, font=f); c.text(((en - w) / 2, boy - 110), alt, font=f, fill=KAGIT)
    b = io.BytesIO(); zemin.save(b, "JPEG", quality=90); return b.getvalue()


def _istek(yol, alanlar, dosya=None):
    sinir = uuid.uuid4().hex
    parca = [f'--{sinir}\r\nContent-Disposition: form-data; name="{a}"\r\n\r\n{d}\r\n'.encode() for a, d in alanlar.items()]
    if dosya:
        parca.append(f'--{sinir}\r\nContent-Disposition: form-data; name="source"; filename="resim.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode() + dosya + b"\r\n")
    parca.append(f"--{sinir}--\r\n".encode())
    istek = urllib.request.Request(GRAPH + yol, data=b"".join(parca), headers={"Content-Type": f"multipart/form-data; boundary={sinir}"}, method="POST")
    try:
        return json.load(urllib.request.urlopen(istek, timeout=120))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Facebook reddetti ({e.code}): {e.read()[:400].decode('utf-8', 'replace')}")


def _al(yol, **q):
    return json.load(urllib.request.urlopen(GRAPH + yol + "?" + urllib.parse.urlencode(q), timeout=60))


def yayinsiz_yukle(resim, anahtar):
    """Resmi sayfaya yayınlamadan yükler; (foto kimliği, herkese açık adresi) döndürür."""
    fid = _istek(f"/{SAYFA}/photos", {"access_token": anahtar, "published": "false"}, resim)["id"]
    resimler = _al(f"/{fid}", fields="images", access_token=anahtar).get("images") or []
    return fid, (max(resimler, key=lambda r: r.get("width", 0))["source"] if resimler else None)


def ekler(resim, yazi, anahtar):
    """Ana paylaşımdan sonra: Facebook hikâyesi, Instagram gönderisi ve hikâyesi. Biri olmazsa diğerleri sürer."""
    hikaye = cerceve(resim, 1080, 1920, "GÜNÜN SAYISI", "eskidenizli.com")
    try:
        fid, hikaye_url = yayinsiz_yukle(hikaye, anahtar)
        print("Facebook hikâyesi:", _istek(f"/{SAYFA}/photo_stories", {"access_token": anahtar, "photo_id": fid}))
    except Exception as e:
        hikaye_url = None; print("Facebook hikâyesi paylaşılamadı:", e)
    if not IG:
        print("IG_HESAP tanımlı değil; Instagram atlandı."); return
    try:
        _, ig_url = yayinsiz_yukle(cerceve(resim, 1080, 1350), anahtar)
        kap = _istek(f"/{IG}/media", {"access_token": anahtar, "image_url": ig_url, "caption": yazi.replace("Fotoğrafın sayfası, bilgisi ve yorumları: ", "Fotoğrafın sayfası: ")})
        print("Instagram gönderisi:", _istek(f"/{IG}/media_publish", {"access_token": anahtar, "creation_id": kap["id"]}))
    except Exception as e:
        print("Instagram gönderisi paylaşılamadı:", e)
    try:
        if hikaye_url:
            kap = _istek(f"/{IG}/media", {"access_token": anahtar, "image_url": hikaye_url, "media_type": "STORIES"})
            print("Instagram hikâyesi:", _istek(f"/{IG}/media_publish", {"access_token": anahtar, "creation_id": kap["id"]}))
    except Exception as e:
        print("Instagram hikâyesi paylaşılamadı:", e)


async def hazirla():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1280, "height": 900}, timezone_id="Europe/Istanbul", locale="tr-TR", accept_downloads=True)
        pg = await ctx.new_page()
        await pg.goto(ADRES + "/", wait_until="networkidle", timeout=90000)
        await pg.wait_for_timeout(2500)
        bilgi = await pg.evaluate("""() => {
          const m = document.querySelector("[data-gz-manset]"), t = (s, k = document) => ((k.querySelector(s) || {}).textContent || "").trim();
          return { baslik: t("[data-gz-baslik]", m), alt: t("[data-gz-k]", m), no: t("[data-gz-no]", m),
                   link: m.querySelector("[data-gz-link]").href, tarih: t("[data-gz-tarih]"), sayi: t(".gz-sayi") };
        }""")
        async with pg.expect_download(timeout=60000) as d:
            await pg.click("[data-gz-paylas]")
        yol = await (await d.value).path()
        resim = open(yol, "rb").read()
        await b.close()
    return bilgi, resim


def metin(b):
    return (f"Eski Denizli · {b['tarih']} · {b['sayi']}\n\n"
            f"Günün manşeti: {b['baslik']}\n{b['alt'].rstrip('.')}.\n\n"
            f"Fotoğrafın sayfası, bilgisi ve yorumları: {b['link']}\n"
            f"Her gün arşivden yeni bir manşet: {ADRES}/")


def gonder(resim, yazi):
    anahtar = os.environ.get("FB_SAYFA_ANAHTARI", "").strip()
    if not anahtar:
        print("FB_SAYFA_ANAHTARI henüz tanımlı değil; bugün paylaşılmadı (GitHub deposunun gizli anahtarlarına eklenmeli).")
        return
    sinir = uuid.uuid4().hex
    parca = []
    for ad, deger in (("caption", yazi), ("access_token", anahtar), ("published", "true")):
        parca.append(f'--{sinir}\r\nContent-Disposition: form-data; name="{ad}"\r\n\r\n{deger}\r\n'.encode())
    parca.append(f'--{sinir}\r\nContent-Disposition: form-data; name="source"; filename="manset.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode() + resim + b"\r\n")
    parca.append(f"--{sinir}--\r\n".encode())
    istek = urllib.request.Request(f"https://graph.facebook.com/v21.0/{SAYFA}/photos", data=b"".join(parca),
                                   headers={"Content-Type": f"multipart/form-data; boundary={sinir}"}, method="POST")
    try:
        cevap = json.load(urllib.request.urlopen(istek, timeout=120))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Facebook paylaşımı reddetti ({e.code}): {e.read()[:400].decode('utf-8', 'replace')}")
    print("Paylaşıldı:", cevap)
    ekler(resim, yazi, anahtar)


def main():
    bilgi, resim = asyncio.run(hazirla())
    if not bilgi["baslik"] or len(resim) < 50000:
        raise SystemExit("Manşet ya da resim alınamadı: " + json.dumps(bilgi, ensure_ascii=False))
    yazi = metin(bilgi)
    print(yazi)
    if DENE:
        open("manset.jpg", "wb").write(resim)
        open("manset.txt", "w", encoding="utf-8").write(yazi)
        open("hikaye.jpg", "wb").write(cerceve(resim, 1080, 1920, "GÜNÜN SAYISI", "eskidenizli.com"))
        open("instagram.jpg", "wb").write(cerceve(resim, 1080, 1350))
        print("Deneme: Facebook'a gönderilmedi.")
        return
    gonder(resim, yazi)


if __name__ == "__main__":
    sys.exit(main())
