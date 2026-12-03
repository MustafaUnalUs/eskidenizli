#!/usr/bin/env python3
"""Facebook grup paylaşımlarından seçilen fotoğrafları "Grup paylaşımlarından" albümüne ekler.
Kullanım: python3 tools/grup_aktar.py <secim.json>
secim.json: [{"dosya": "...jpg|avif", "t": unix-zaman, "a": "açıklama", "id": "facebook-dosya-no"}, ...]
Fotoğraflar 1280 px JPEG (medya/b) ve 420 px WebP (medya/k) olur; EXIF/konum bilgisi taşınmaz; filigran basılır."""
import json, sys
from pathlib import Path
from PIL import Image, ImageOps
sys.path.insert(0, str(Path(__file__).resolve().parent))
import filigran

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"
SLUG_ESKI, SLUG, AD = "grup-paylasimlarindan", "grup-paylasimlarindan", "Grup paylaşımlarından"

def main():
    secim = json.load(open(sys.argv[1], encoding="utf-8"))
    albumler = json.loads((D / "albumler.json").read_text(encoding="utf-8"))
    n = max(int(f["no"]) for a in albumler for f in a["foto"] if f.get("no"))
    go = D / "gelen-onay.json"  # panelden yayına alınanların numaraları da dolu sayılır
    if go.exists(): n = max([n] + [int(r["no"]) for r in json.loads(go.read_text(encoding="utf-8"))])
    alb = next((a for a in albumler if a["slug"] == SLUG_ESKI), None)
    if not alb:
        alb = {"slug": SLUG_ESKI, "ad": AD, "aciklama": "Eski Denizli ve Eski Pamukkale Facebook gruplarında paylaşılan, sayfanın albümlerinde olmayan fotoğraflar.", "foto": []}
        albumler.append(alb)
    var = {f["id"] for f in alb["foto"]}
    kayit = json.loads((D / "filigran.json").read_text())
    for s in secim:
        if s["id"] in var: continue
        im = ImageOps.exif_transpose(Image.open(s["dosya"])).convert("RGB")
        im.thumbnail((1280, 1280), Image.LANCZOS)
        eski = filigran.eski_var(im)
        (im if eski else filigran.bas(im)).save(ROOT / "medya" / "b" / f"{s['id']}.jpg", quality=82, optimize=True, progressive=True)
        k = im.copy(); k.thumbnail((420, 420), Image.LANCZOS); k.save(ROOT / "medya" / "k" / f"{s['id']}.webp", "WEBP", quality=78, method=5)
        kayit[s["id"]] = "eski" if eski else "yazi"
        n += 1
        alb["foto"].append({"id": s["id"], "w": im.width, "h": im.height, "t": s["t"], "a": s["a"], "no": f"{n:04d}"})
    (D / "albumler.json").write_text(json.dumps(albumler, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (D / "filigran.json").write_text(json.dumps(kayit, separators=(",", ":")), encoding="utf-8")
    adlar = json.loads((D / "album-adlari.json").read_text(encoding="utf-8"))
    if not any(o["eski"] == SLUG_ESKI for o in adlar):
        adlar.insert(2, {"eski": SLUG_ESKI, "slug": SLUG, "ad": AD, "grup": "sehir"})
        (D / "album-adlari.json").write_text(json.dumps(adlar, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(alb["foto"]), "fotoğraf; son numara", n)

if __name__ == "__main__":
    main()
