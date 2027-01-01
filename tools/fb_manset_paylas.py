#!/usr/bin/env python3
"""Günün manşetini Eski Denizli Facebook sayfasında paylaşır (GitHub Actions her sabah çalıştırır).

- Resim: eskidenizli.com ana sayfasındaki "Manşeti paylaş" düğmesinin hazırladığı gazete sayfası (Europe/Istanbul tarihiyle).
- Açıklama: tarih, sayı, manşet başlığı, alt yazı ve fotoğrafın bağlantısı. Emoji yok.
- Anahtar: FB_SAYFA_ANAHTARI ortam değişkeni (GitHub deposunun gizli anahtarı). Bu dosya anahtar içermez.
- Hikâye: aynı sayfa 9:16 boyutunda Facebook sayfa hikâyesi olarak da paylaşılır.
- Instagram: IG_HESAP (Instagram işletme hesabının kimliği) tanımlıysa 4:5 gönderi ve 9:16 hikâye olarak paylaşılır.
- Deneme: DENE=1 ise hiçbir yere gönderilmez; resimler ve metin manset.jpg, hikaye.jpg, instagram.jpg, manset.txt olarak kaydedilir.
"""
import asyncio, io, json, os, re, sys, urllib.error, urllib.parse, urllib.request, uuid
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
    import time
    for deneme in range(3):  # Meta ara sıra "geçici hata" (500, is_transient) veriyor: 20 ve 40 sn sonra yeniden dener
        istek = urllib.request.Request(GRAPH + yol, data=b"".join(parca), headers={"Content-Type": f"multipart/form-data; boundary={sinir}"}, method="POST")
        try:
            return json.load(urllib.request.urlopen(istek, timeout=120))
        except urllib.error.HTTPError as e:
            govde = e.read()[:400].decode("utf-8", "replace")
            # Yayınlayan çağrılar yeniden denenmez: Meta 500 verip yine de yayınlayabiliyor (çift paylaşım olmasın)
            yayinlar = yol.endswith(("media_publish", "photo_stories", "video_stories"))
            if deneme < 2 and not yayinlar and (e.code >= 500 or '"is_transient":true' in govde):
                print(f"Geçici Meta hatası ({e.code}), {20 * (deneme + 1)} sn sonra yeniden denenecek: {govde[:160]}")
                time.sleep(20 * (deneme + 1)); continue
            raise RuntimeError(f"Facebook reddetti ({e.code}): {govde}")


def _al(yol, **q):
    return json.load(urllib.request.urlopen(GRAPH + yol + "?" + urllib.parse.urlencode(q), timeout=60))


def yayinsiz_yukle(resim, anahtar):
    """Resmi sayfaya yayınlamadan yükler; (foto kimliği, herkese açık adresi) döndürür."""
    fid = _istek(f"/{SAYFA}/photos", {"access_token": anahtar, "published": "false"}, resim)["id"]
    resimler = _al(f"/{fid}", fields="images", access_token=anahtar).get("images") or []
    return fid, (max(resimler, key=lambda r: r.get("width", 0))["source"] if resimler else None)


def hikaye_videosu(resim, bilgi):
    """45 saniyelik sesli hikâyeyi üretir; hata sessiz videoya dönüşmez."""
    import tempfile
    try:
        import anlatimli_hikaye
        kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with tempfile.TemporaryDirectory(prefix="ed-hikaye-") as d:
            sayfa = os.path.join(d, "sayfa.jpg")
            cikti = os.path.join(d, "hikaye.mp4")
            with open(sayfa, "wb") as f:
                f.write(resim)
            anlatimli_hikaye.uret(sayfa, cikti, os.path.join(kok, "static", "img", "logo-objektif-512.webp"), bilgi,
                                  model_dir=os.environ.get("ED_TTS_MODEL") or None)
            with open(cikti, "rb") as f:
                return f.read()
    except Exception as e:
        print("Sesli hikâye üretilemedi; bu koşuda hikâye paylaşılmayacak:", e)
        return None


def _ham_yukle(url, veri, anahtar, ek_baslik=None):
    """Meta'nın yükleme sunucusuna (rupload) videoyu tek parça gönderir."""
    b = {"Authorization": f"OAuth {anahtar}", "offset": "0", "file_size": str(len(veri)), "Content-Type": "application/octet-stream"}
    b.update(ek_baslik or {})
    try:
        return json.load(urllib.request.urlopen(urllib.request.Request(url, data=veri, headers=b, method="POST"), timeout=300))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Yükleme reddedildi ({e.code}): {e.read()[:400].decode('utf-8', 'replace')}")


def fb_video_hikaye(video, anahtar):
    """Videoyu Facebook hikâyesi olarak gönderir ve Facebook işleyip yayınlayana kadar bekler.
    "Video is Processing" cevabı yayınlandı demek değil; işleme hata verirse istisna atar (resimli hikâyeye dönülür)."""
    import time
    bas = _istek(f"/{SAYFA}/video_stories", {"access_token": anahtar, "upload_phase": "start"})
    _ham_yukle(bas["upload_url"], video, anahtar)
    son = _istek(f"/{SAYFA}/video_stories", {"access_token": anahtar, "upload_phase": "finish", "video_id": bas["video_id"]})
    durum = {}
    for _ in range(30):  # en çok ~5 dk
        time.sleep(10)
        try:
            durum = _al(f"/{bas['video_id']}", fields="status", access_token=anahtar).get("status") or {}
        except Exception as e:
            print("Video durumu okunamadı:", e); continue
        vs = durum.get("video_status"); yay = (durum.get("publishing_phase") or {}).get("status")
        if vs == "error" or yay == "error" or (durum.get("processing_phase") or {}).get("status") == "error":
            raise RuntimeError(f"Facebook videoyu işleyemedi: {json.dumps(durum)[:300]}")
        if vs == "ready" and yay in (None, "complete"):
            print("Facebook video hikâyesi yayında."); return son
    print("Facebook video hikâyesi hâlâ işleniyor (5 dk doldu); durum:", json.dumps(durum)[:300])
    return son


def ig_video_hikaye(video, anahtar):
    import time
    kap = _istek(f"/{IG}/media", {"access_token": anahtar, "media_type": "STORIES", "upload_type": "resumable"})
    _ham_yukle(kap.get("uri") or f"https://rupload.facebook.com/ig-api-upload/v21.0/{kap['id']}", video, anahtar)
    for _ in range(40):  # Instagram videoyu işleyene kadar bekle (en çok ~4 dk)
        durum = _al(f"/{kap['id']}", fields="status_code", access_token=anahtar).get("status_code")
        if durum == "FINISHED":
            break
        if durum == "ERROR":
            raise RuntimeError("Instagram videoyu işleyemedi")
        time.sleep(6)
    return _istek(f"/{IG}/media_publish", {"access_token": anahtar, "creation_id": kap["id"]})


def ekler(resim, yazi, anahtar, bilgi, sadece_hikaye=False):
    """Mevcut Meta hedefleri. Ses üretilemezse ana gönderi korunur; hikâye atlanır."""
    hedef = os.environ.get("HIKAYE_HEDEF", "ikisi")
    video = hikaye_videosu(resim, bilgi)
    if video and (not sadece_hikaye or hedef != "instagram"):
        try:
            print("Facebook video hikâyesi:", fb_video_hikaye(video, anahtar))
        except Exception as e:
            print("Facebook sesli hikâyesi doğrulanamadı:", e)
    if (sadece_hikaye and hedef == "facebook") or not IG:
        return
    if not sadece_hikaye:
        try:
            _, ig_url = yayinsiz_yukle(cerceve(resim, 1080, 1350), anahtar)
            kap = _istek(f"/{IG}/media", {"access_token": anahtar, "image_url": ig_url, "caption": yazi.replace("Fotoğrafın sayfası, bilgisi ve yorumları: ", "Fotoğrafın sayfası: ")})
            print("Instagram gönderisi:", _istek(f"/{IG}/media_publish", {"access_token": anahtar, "creation_id": kap["id"]}))
        except Exception as e:
            print("Instagram gönderisi paylaşılamadı:", e)
    if video:
        try:
            print("Instagram video hikâyesi:", ig_video_hikaye(video, anahtar))
        except Exception as e:
            print("Instagram sesli hikâyesi doğrulanamadı:", e)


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
          const agiz = document.querySelector("[data-gz-agiz]:not([hidden])");
          const kaynak = agiz?.querySelector("[data-gz-dil-kaynak]");
          const surmanset = t("[data-gz-surmanset]:not([hidden])");
          return { iso, surmanset,
            denizli_agzi: kaynak ? {kelime:t("[data-gz-kelime]", agiz), anlam:t("[data-gz-anlam]", agiz).replace(/^:\s*/, ""), url:kaynak.href, kaynak:kaynak.title} : null,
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
        odak = await pg.evaluate("window.edGazeteOdak || null")
        if isinstance(odak, dict) and odak.get("gun") == bilgi["gun"]["iso"]:
            bilgi["gun"]["odak"] = odak.get("kutular", {})
        await b.close()
    return bilgi, resim


def metin(b):
    return (f"Eski Denizli · {b['tarih']} · {b['sayi']}\n\n"
            f"Günün manşeti: {b['baslik']}\n{b['alt'].rstrip('.')}.\n\n"
            f"Fotoğrafın sayfası, bilgisi ve yorumları: {b['link']}\n"
            f"Her gün arşivden yeni bir manşet: {ADRES}/")


def gonder(resim, yazi, bilgi):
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
    ekler(resim, yazi, anahtar, bilgi)


def gundem_suz(gundem):
    """Eski/bozuk RSS önbelleğinden menü başlıklarının arşive girmesini engeller."""
    if not isinstance(gundem, dict):
        return None
    sonuc = dict(gundem)
    for bolge in ("denizli", "turkiye"):
        temiz = []
        for h in gundem.get(bolge, []):
            if not isinstance(h, dict) or not h.get("kaynak"):
                continue
            baslik = h.get("baslik", "")
            if not baslik or re.search(r"yeni bildiriminiz yok|anasayfa|ana sayfa|bildirimlerim|çerez tercihleri|giriş yap|üye ol|abonelik işlemleri|tüm haberler", baslik, re.I):
                continue
            url = urllib.parse.urlsplit(h.get("url", ""))
            if url.scheme != "https" or not url.netloc or url.path in ("", "/"):
                continue
            temiz.append(h)
        sonuc[bolge] = temiz
    return sonuc


def arsivle(bilgi, resim):
    """Günün sayfasını kitap ve "Geçmiş sayılar" için saklar: static/manset-arsiv/<gün>.jpg (+ küçük resim) ve data/manset-arsiv/<gün>.json.
    Ayın ilk günü, önceki ayın sayfalarından 13,5 x 21 cm oranında bir PDF üretir."""
    import datetime, glob
    kok = os.environ.get("DEPO", ".")
    g = dict(bilgi["gun"]); iso = g["iso"]
    g["gundem"] = gundem_suz(g.get("gundem"))
    rd, dd = os.path.join(kok, "static", "manset-arsiv"), os.path.join(kok, "data", "manset-arsiv")
    os.makedirs(os.path.join(rd, "k"), exist_ok=True); os.makedirs(dd, exist_ok=True)
    # A complete curator-approved daily issue can be published before this scheduled job.
    # Never replace its source-checked two columns, caption and 1080x1680 page.
    mevcut_jpg = os.path.join(rd, iso + ".jpg")
    mevcut_k = os.path.join(rd, "k", iso + ".webp")
    mevcut_json = os.path.join(dd, iso + ".json")
    onayli_koru = False
    if all(os.path.isfile(x) for x in (mevcut_jpg, mevcut_k, mevcut_json)):
        try:
            with open(mevcut_json, encoding="utf-8") as f:
                onayli = json.load(f)
            with Image.open(mevcut_jpg) as im0:
                boyut_ok = im0.size == (1080, 1680)
            tam = (onayli.get("gun") == iso and boyut_ok
                   and all(onayli.get(x) for x in ("tarih", "sayi", "baslik", "alt", "no", "link"))
                   and all(onayli.get("denizli_agzi", {}).get(x) for x in ("kelime", "anlam", "kaynak", "url"))
                   # A documented definition is valid even when the source has no sample sentence.
                   # Do not invent an example or overwrite the checked page just for this.
                   and all(onayli.get("sol_haber", {}).get(x) for x in ("baslik", "kaynak", "url", "ses_metni"))
                   and all(onayli.get("sag_haber", {}).get(x) for x in ("baslik", "kaynak", "url", "ses_metni"))
                   and onayli.get("odak"))
            if tam:
                print("Önceden hazırlanmış kaynaklı manşet korunuyor:", iso)
                onayli_koru = True
        except (OSError, ValueError, TypeError, KeyError):
            pass
    if not onayli_koru:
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
    # Normal FB/IG posts should use the same immutable checked page, not a later RSS screenshot.
    if onayli_koru:
        with open(mevcut_jpg, "rb") as f:
            resim = f.read()
        for alan in ("tarih", "sayi", "baslik", "alt", "no", "link"):
            bilgi[alan] = onayli[alan]
    return resim


def yalniz_hikaye():
    """Günün arşivdeki sayfasından yalnız Facebook ve Instagram hikâyelerini (müzikli video) paylaşır; gönderi ve arşiv yok."""
    import datetime
    iso = (datetime.datetime.utcnow() + datetime.timedelta(hours=3)).date().isoformat()
    yol = os.path.join(os.environ.get("DEPO", "."), "static", "manset-arsiv", iso + ".jpg")
    if not os.path.exists(yol):
        raise SystemExit("Bugünün sayfası arşivde yok: " + yol)
    anahtar = os.environ.get("FB_SAYFA_ANAHTARI", "").strip()
    kok = os.environ.get("DEPO", ".")
    with open(os.path.join(kok, "data", "manset-arsiv", iso + ".json"), encoding="utf-8") as f:
        bilgi = json.load(f)
    with open(yol, "rb") as f:
        ekler(f.read(), "", anahtar, bilgi, sadece_hikaye=True)


def kontrol():
    """Yalnız okur: sayfanın son hikâyelerini ve durumlarını yazar; hiçbir şey paylaşmaz."""
    anahtar = os.environ.get("FB_SAYFA_ANAHTARI", "").strip()
    try:
        print("Facebook sayfa hikâyeleri:", json.dumps(_al(f"/{SAYFA}/stories", access_token=anahtar), ensure_ascii=False)[:1500])
    except Exception as e:
        print("Facebook hikâyeleri okunamadı:", e)
    if IG:
        try:
            print("Instagram hikâyeleri:", json.dumps(_al(f"/{IG}/stories", fields="id,media_type,timestamp", access_token=anahtar), ensure_ascii=False)[:800])
            print("Instagram son gönderiler:", json.dumps(_al(f"/{IG}/media", fields="id,timestamp,caption", limit=3, access_token=anahtar), ensure_ascii=False)[:800])
        except Exception as e:
            print("Instagram okunamadı:", e)


def main():
    if not DENE and os.environ.get("KONTROL") == "1":
        return kontrol()
    if not DENE and os.environ.get("YALNIZ_HIKAYE") == "1":
        return yalniz_hikaye()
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
        v = hikaye_videosu(resim, bilgi)
        if not v:
            raise SystemExit("Deneme: sesli hikâye üretilemedi. Hiçbir paylaşım yapılmadı.")
        with open("hikaye.mp4", "wb") as f:
            f.write(v)
        json.dump(bilgi, open("manset.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Deneme: Facebook'a gönderilmedi.")
        return
    try:
        resim = arsivle(bilgi, resim)  # kaynaklı mevcut sayfayı normal gönderide de koru
        yazi = metin(bilgi)
    except Exception as e:
        print("Arşive kaydedilemedi:", e)
    gonder(resim, yazi, bilgi)


if __name__ == "__main__":
    sys.exit(main())
