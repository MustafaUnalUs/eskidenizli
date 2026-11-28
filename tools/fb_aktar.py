#!/usr/bin/env python3
"""Facebook sayfa arşivindeki albümleri siteye aktarır.

Kullanım: python3 tools/fb_aktar.py <facebook.zip> <albumler.json> <medya-klasörü>
- Fotoğrafları 1280 px (büyük) ve 420 px (küçük) JPEG'e çevirir, EXIF/konum/IP bilgisi taşınmaz.
- data/albumler.json dosyasını (albüm adı, açıklama, fotoğraf açıklamaları) yazar.
Mesajlar ve diğer özel veriler hiç okunmaz.
"""
import hashlib, json, re, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
HARIC = {3, 17, 24, 29, 30, 33, 41}  # film kareleri, vekil kartları, karışık zaman tüneli, kapak/profil, kitap taraması

TR = str.maketrans("çğıöşüâîûÇĞİÖŞÜÂÎÛ", "cgiosuaiuCGIOSUAIU")
def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.translate(TR).lower()).strip("-")[:50]

def temiz(s):
    s = re.sub(r"Devamı için\s*:?\s*https?://\S+", "", s or "")
    s = re.sub(r"#\w+", "", s)
    return re.sub(r"[ \t]+", " ", s).strip()

def ad_duzelt(s):
    s = re.sub(r"\s+", " ", s).strip()
    if s.upper() == s:
        kucuk = s.replace("I", "ı").replace("İ", "i").lower()
        s = " ".join(w[:1].replace("i", "İ").upper() + w[1:] if w not in ("ve", "de", "da") else w for w in kucuk.split(" "))
    return s.replace("Eskifotoğrafları", "Eski Fotoğrafları")

ZIP = None
def isle(arg):
    uri, hedef = arg
    global ZIP
    if ZIP is None:
        ZIP = zipfile.ZipFile(sys.argv[1])
    b = Path(hedef) / "b" / (Path(uri).stem + ".jpg"); k = Path(hedef) / "k" / (Path(uri).stem + ".jpg")
    try:
        data = ZIP.read(uri)
        h = hashlib.md5(data).hexdigest()
        if b.exists() and k.exists():
            with Image.open(b) as im: return uri, h, im.size
        im = ImageOps.exif_transpose(Image.open(__import__("io").BytesIO(data))).convert("RGB")
        im.thumbnail((1280, 1280), Image.LANCZOS); im.save(b, quality=76, optimize=True, progressive=True)
        size = im.size
        im.thumbnail((420, 420), Image.LANCZOS); im.save(k, quality=72, optimize=True, progressive=True)
        return uri, h, size
    except Exception as e:  # noqa: BLE001
        return uri, None, str(e)

def main():
    albumler = json.load(open(sys.argv[2], encoding="utf-8"))
    hedef = Path(sys.argv[3]); (hedef / "b").mkdir(parents=True, exist_ok=True); (hedef / "k").mkdir(exist_ok=True)
    isler = [(p["uri"], str(hedef)) for a in albumler if a["no"] not in HARIC for p in a["foto"]]
    sonuc = {}
    with ProcessPoolExecutor() as ex:
        for i, (uri, h, size) in enumerate(ex.map(isle, isler, chunksize=16)):
            sonuc[uri] = (h, size)
            if i % 300 == 0: print(i, "/", len(isler), flush=True)
    gorulen, cikti = set(), []
    for a in albumler:
        if a["no"] in HARIC: continue
        fotos = []
        for p in a["foto"]:
            h, size = sonuc.get(p["uri"], (None, None))
            if not h or h in gorulen: continue
            gorulen.add(h)
            fotos.append({"id": Path(p["uri"]).stem, "w": size[0], "h": size[1], "t": p["t"], "a": temiz(p["d"])})
        if fotos:
            ad = ad_duzelt(a["ad"])
            cikti.append({"slug": slug(ad), "ad": ad, "aciklama": temiz(a["aciklama"]), "foto": fotos})
    (ROOT / "data" / "albumler.json").write_text(json.dumps(cikti, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("albüm:", len(cikti), "fotoğraf:", sum(len(a["foto"]) for a in cikti),
          "hata:", sum(1 for v in sonuc.values() if not v[0]))

if __name__ == "__main__":
    main()
