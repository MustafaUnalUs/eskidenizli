#!/usr/bin/env python3
"""Facebook albümündeki kitap taramasını siteye aktarır: sayfa görselleri + OCR metni.

Kullanım: python3 tools/kitap_oku.py <facebook.zip> <albumler.json(ham)> <albüm-no> <slug>
Çıktı: medya/kitap/<slug>/NN.jpg ve data/kitap-<slug>.json
"""
import io, json, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent


def isle(arg):
    i, data, hedef = arg
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    kayit = im.copy(); kayit.thumbnail((1100, 1500), Image.LANCZOS)
    kayit.save(hedef / f"{i + 1:02d}.jpg", quality=78, optimize=True, progressive=True)
    gri = ImageOps.autocontrast(im.convert("L"), cutoff=1)
    with tempfile.NamedTemporaryFile(suffix=".png") as t:
        gri.save(t.name)
        metin = subprocess.run(["tesseract", t.name, "-", "-l", "tur", "--psm", "6"], capture_output=True, text=True).stdout
    return i, kayit.size, metin


def temizle(m):
    satir = [s.rstrip() for s in m.splitlines()]
    out, par = [], ""
    for s in satir:
        s = s.strip()
        s = __import__("re").sub(r"^(?:[|\\/.,;:'\"\-–—_~*]+\s*|[A-Za-zıi]\s?[.|]\s+)", "", s).strip()
        if not s:
            if par: out.append(par); par = ""
            continue
        if sum(ch.isalpha() for ch in s) < max(3, len(s) * .5):
            continue  # gürültü
        if par.endswith("-"):
            par = par[:-1] + s
        else:
            par = (par + " " + s).strip()
    if par: out.append(par)
    return [p for p in out if len(p) > 2]


def main():
    z = zipfile.ZipFile(sys.argv[1]); A = json.load(open(sys.argv[2], encoding="utf-8"))
    a = A[int(sys.argv[3])]; slug = sys.argv[4]
    hedef = ROOT / "medya" / "kitap" / slug; hedef.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        S = sorted(ex.map(isle, [(i, z.read(p["uri"]), hedef) for i, p in enumerate(a["foto"])]))
    sayfalar = [{"no": i + 1, "w": w, "h": h, "metin": temizle(m)} for i, (w, h), m in S]
    (ROOT / "data" / f"kitap-{slug}.json").write_text(json.dumps(sayfalar, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(sayfalar), "sayfa;", sum(len(" ".join(s["metin"]).split()) for s in sayfalar), "sözcük")


if __name__ == "__main__":
    main()
