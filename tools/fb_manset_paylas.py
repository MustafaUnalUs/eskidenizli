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
        bilgi["gun"] = await pg.evaluate(r"""async () => {
          const t = (s, k = document) => ((k.querySelector(s) || {}).textContent || "").replace(/\s+/g, " ").trim();
          const j = (u) => fetch(u).then((r) => r.ok ? r.json() : null).catch(() => null);
          const b = new Date(), iso = b.getFullYear() + "-" + String(b.getMonth() + 1).padStart(2, "0") + "-" + String(b.getDate()).padStart(2, "0");
          const tk = document.querySelector("[data-gz-takvim]"), hv = document.querySelector("[data-gz-hava]"), mk = document.querySelector(".df-liste li:not(.df-bos)");
          const bl = document.querySelector("[data-gz-bilmece]:not([hidden])");
          return { iso,
            tarihte_bugun: tk && !tk.hidden ? { ust: t("[data-tk-ust]", tk), baslik: t("[data-tk-baslik]", tk), metin: t("[data-tk-not]", tk) } : null,
            hava: hv && !hv.hidden ? { ...hv.dataset, metin: t("[data-gz-hava]") } : null,
            gundem: await j("/api/gundem"), fiyat: await j("/api/fiyat"),
            defter: mk ? { metin: (mk.childNodes[0] || {}).textContent || "", kim: t(".df-kim", mk) } : null,
            okura_soru: bl ? t("[data-bl-no]", bl) : null };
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


def arsivle(bilgi, resim):
    """Günün sayfasını kitap ve "Geçmiş sayılar" için saklar: static/manset-arsiv/<gün>.jpg (+ küçük resim) ve data/manset-arsiv/<gün>.json.
    Ayın ilk günü, önceki ayın sayfalarından 13,5 x 21 cm oranında bir PDF üretir."""
    import datetime, glob
    kok = os.environ.get("DEPO", ".")
    g = bilgi["gun"]; iso = g["iso"]
    rd, dd = os.path.join(kok, "static", "manset-arsiv"), os.path.join(kok, "data", "manset-arsiv")
    os.makedirs(os.path.join(rd, "k"), exist_ok=True); os.makedirs(dd, exist_ok=True)
    im = Image.open(io.BytesIO(resim)).convert("RGB")
    im.save(os.path.join(rd, iso + ".jpg"), "JPEG", quality=84, optimize=True)
    k = im.copy(); k.thumbnail((300, 470)); k.save(os.path.join(rd, "k", iso + ".webp"), "WEBP", quality=72)
    kayit = {k2: bilgi[k2] for k2 in ("tarih", "sayi", "baslik", "alt", "no", "link")} | {k2: v for k2, v in g.items() if k2 != "iso"}
    kayit["gun"] = iso
    json.dump(kayit, open(os.path.join(dd, iso + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    gun = datetime.date.fromisoformat(iso)
    if gun.day == 1:  # geçen ayın PDF'i
        once = gun - datetime.timedelta(days=1); ay = f"{once.year}-{once.month:02d}"
        sayfalar = [Image.open(f).convert("RGB") for f in sorted(glob.glob(os.path.join(rd, ay + "-*.jpg")))]
        if sayfalar:
            os.makedirs(os.path.join(rd, "pdf"), exist_ok=True)
            # 1080 piksel genişlik = 13,5 cm → yaklaşık 203 dpi
            sayfalar[0].save(os.path.join(rd, "pdf", ay + ".pdf"), "PDF", save_all=True, append_images=sayfalar[1:], resolution=203.2)
    print("Arşive kaydedildi:", iso)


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
        json.dump(bilgi, open("manset.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Deneme: Facebook'a gönderilmedi.")
        return
    try:
        arsivle(bilgi, resim)  # önce arşiv: paylaşım aksasa da günün sayfası kaybolmasın
    except Exception as e:
        print("Arşive kaydedilemedi:", e)
    gonder(resim, yazi)


if __name__ == "__main__":
    sys.exit(main())
