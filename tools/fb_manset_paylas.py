#!/usr/bin/env python3
"""Günün manşetini Eski Denizli Facebook sayfasında paylaşır (GitHub Actions her sabah çalıştırır).

- Resim: eskidenizli.com ana sayfasındaki "Manşeti paylaş" düğmesinin hazırladığı gazete sayfası (Europe/Istanbul tarihiyle).
- Açıklama: tarih, sayı, manşet başlığı, alt yazı ve fotoğrafın bağlantısı. Emoji yok.
- Anahtar: FB_SAYFA_ANAHTARI ortam değişkeni (GitHub deposunun gizli anahtarı). Bu dosya anahtar içermez.
- Deneme: DENE=1 ise Facebook'a gönderilmez; resim ve metin manset.jpg / manset.txt olarak kaydedilir.
"""
import asyncio, json, os, sys, urllib.error, urllib.request, uuid
from playwright.async_api import async_playwright

SAYFA = os.environ.get("FB_SAYFA_NO", "720341061383837")
ADRES = os.environ.get("SITE", "https://eskidenizli.com").rstrip("/")
DENE = os.environ.get("DENE") == "1"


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


def main():
    bilgi, resim = asyncio.run(hazirla())
    if not bilgi["baslik"] or len(resim) < 50000:
        raise SystemExit("Manşet ya da resim alınamadı: " + json.dumps(bilgi, ensure_ascii=False))
    yazi = metin(bilgi)
    print(yazi)
    if DENE:
        open("manset.jpg", "wb").write(resim)
        open("manset.txt", "w", encoding="utf-8").write(yazi)
        print("Deneme: Facebook'a gönderilmedi.")
        return
    gonder(resim, yazi)


if __name__ == "__main__":
    sys.exit(main())
