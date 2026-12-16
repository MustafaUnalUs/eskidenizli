#!/usr/bin/env python3
"""Bütün fotoğrafların filigranını yeni, küçük daktilo yazısıyla yeniden basar (Aralık 2026).
Asıllar git geçmişinden (213b4b6) alınır; eski 'eskidenizli' yazısı olanlara hiçbir şey eklenmez.
Panelden gelenlerin medya/b dosyaları silinir; build.py (gelen_isle) asıllarından yeniden üretir.
data/filigran.json: id → "yazi" (yeni yazı basıldı) | "eski" (eski yazısı var, eklenmedi)."""
import io, json, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import filigran
from filigransiz import filigransiz_idler
ASIL = "213b4b6"


def git(yol):
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{ASIL}:{yol}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def isle(a):
    fid, haric = a
    bv = git(f"medya/b/{fid}.jpg")
    if bv is None: return fid, None
    im = Image.open(io.BytesIO(bv)).convert("RGB")
    eski = haric or filigran.eski_var(im)
    (im if eski else filigran.bas(im)).save(ROOT / "medya" / "b" / f"{fid}.jpg", quality=82, optimize=True, progressive=True)
    tv = git(f"medya/t/{fid}.webp")
    if tv is not None:
        t = Image.open(io.BytesIO(tv)).convert("RGB")
        (t if eski else filigran.bas(t)).save(ROOT / "medya" / "t" / f"{fid}.webp", "WEBP", quality=78, method=5)
    return fid, ("haric" if haric else "eski" if eski else "yazi")


def main():
    haric = filigransiz_idler()
    gelen = {r["id"] for r in json.loads((ROOT / "data" / "gelen-onay.json").read_text(encoding="utf-8"))}
    for fid in gelen:  # build sırasında asılından yeni filigranla üretilsin
        (ROOT / "medya" / "b" / f"{fid}.jpg").unlink(missing_ok=True)
    ids = [p.stem for p in (ROOT / "medya" / "b").glob("*.jpg")]
    kayit, say = {}, {}
    with ProcessPoolExecutor(6) as ex:
        for i, (fid, d) in enumerate(ex.map(isle, [(f, f in haric) for f in ids], chunksize=16)):
            say[d] = say.get(d, 0) + 1
            if d in ("yazi", "eski"): kayit[fid] = d
            if i % 500 == 0: print(i, "/", len(ids), flush=True)
    (ROOT / "data" / "filigran.json").write_text(json.dumps(kayit, separators=(",", ":")), encoding="utf-8")
    print(say)


if __name__ == "__main__":
    raise SystemExit("Arşiv görsellerine site filigranı ekleme devre dışı.")
