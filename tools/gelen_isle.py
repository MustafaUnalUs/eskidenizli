"""Panelden onaylanan fotoğraflar (data/gelen-onay.json + gelen/ klasöründeki asılları) için site görsellerini üretir.
build.py içinden çağrılır; Cloudflare'deki kurulumda da çalışır (Pillow requirements.txt ile kurulur).
- medya/b/<id>.jpg: en uzun kenar 1280 px, filigranlı (sol alt; yeni gelen fotoğrafta eski filigran olmaz, OCR gerekmez)
- medya/k/<id>.webp: 420 px küçük
Dosya zaten varsa yeniden üretilmez."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def kayitlar():
    p = ROOT / "data" / "gelen-onay.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def isle(r):
    """Bir kaydın görsellerini üretir; (genişlik, yükseklik) döndürür."""
    b = ROOT / "medya" / "b" / f"{r['id']}.jpg"
    k = ROOT / "medya" / "k" / f"{r['id']}.webp"
    from PIL import Image, ImageOps
    if b.exists() and k.exists():
        with Image.open(b) as im:
            return im.size
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import filigran
    im = ImageOps.exif_transpose(Image.open(ROOT / r["kaynak"])).convert("RGB")
    im.thumbnail((1280, 1280), Image.LANCZOS)
    b.parent.mkdir(parents=True, exist_ok=True); k.parent.mkdir(parents=True, exist_ok=True)
    import filigransiz
    if not hasattr(isle, "_haric"): isle._haric = filigransiz.filigransiz_idler()
    (im if r["id"] in isle._haric else filigran.bas(im, True)).save(b, quality=82, optimize=True, progressive=True)
    kk = im.copy(); kk.thumbnail((420, 420), Image.LANCZOS); kk.save(k, "WEBP", quality=78, method=5)
    return im.size
