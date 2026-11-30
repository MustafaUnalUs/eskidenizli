#!/usr/bin/env python3
"""Fotoğraflara Eski Denizli filigranı (A · lacivert şerit, silik) basar.

- Varsayılan köşe sol alt. Sol altta eski "eskidenizli" filigranı varsa (OCR ile bakılır) sağ alt kullanılır.
- Asıl (filigransız) dosyalar git geçmişinde durur; bu araç medya/b ve medya/t dosyalarının üstüne yazar.
- data/filigran.json: hangi fotoğrafa hangi köşeye basıldığı (tekrar çalıştırınca ikinci kez basılmaz).
Kullanım: python3 tools/filigran.py [--dene <id>...]
"""
import json, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ROZET = ROOT / "tools" / "logo" / "filigran-rozet.png"
FONT = str(ROOT / "tools" / "logo" / "Inter-SemiBold.otf")  # depoda: Cloudflare kurulumunda da bulunsun (OFL lisanslı)
LACI = (29, 43, 62)
SAYDAMLIK = 0.58  # 1 = tam görünür


def eski_filigran(im, sol):
    """Alt köşede eski 'eskidenizli' yazısı var mı? (OCR)"""
    W, H = im.size
    k = im.crop((0, int(H * .82), int(W * .45), H) if sol else (int(W * .55), int(H * .82), W, H)).convert("L")
    k = ImageOps.autocontrast(k.resize((k.width * 2, k.height * 2)))
    with tempfile.NamedTemporaryFile(suffix=".png") as t:
        k.save(t.name)
        y = subprocess.run(["tesseract", t.name, "-", "--psm", "11"], capture_output=True, text=True,
                           env={"OMP_THREAD_LIMIT": "1", "PATH": "/usr/bin"}).stdout.lower()
    return bool(re.search(r"esk[il1]\s*den|den[il1]z[il1]|www\.|\.com", y))


def bas(im, sol=True, a=SAYDAMLIK):
    im = im.convert("RGBA"); W, H = im.size
    s = max(34, int(min(W, H) * .13)); m = int(s * .22); y = H - s - m
    f = ImageFont.truetype(FONT, max(11, int(s * .22))); t = "eskidenizli.com"
    kat = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(kat)
    tw = d.textlength(t, font=f); bh = int(s * .42); gen = int(s / 2 + tw + s * .32)
    if sol:
        x = m; bx0, bx1 = x + s // 2, x + s // 2 + gen; tx, anc = x + s + int(s * .14), "lm"
    else:
        x = W - m - s; bx0, bx1 = x + s // 2 - gen, x + s // 2; tx, anc = x - int(s * .14), "rm"
    d.rounded_rectangle((bx0, y + s // 2 - bh // 2, bx1, y + s // 2 + bh // 2), radius=bh // 2, fill=LACI + (215,))
    d.text((tx, y + s // 2), t, font=f, fill=(255, 255, 255, 245), anchor=anc)
    kat.alpha_composite(Image.open(ROZET).convert("RGBA").resize((s, s), Image.LANCZOS), (x, y))
    kat.putalpha(kat.split()[3].point(lambda v: int(v * a)))
    im.alpha_composite(kat)
    return im.convert("RGB")


def isle(fid):
    b = ROOT / "medya" / "b" / f"{fid}.jpg"
    im = Image.open(b)
    sol = not eski_filigran(im, True)
    bas(im, sol).save(b, quality=82, optimize=True, progressive=True)
    t = ROOT / "medya" / "t" / f"{fid}.webp"
    if t.exists():
        bas(Image.open(t), sol).save(t, "WEBP", quality=78, method=5)
    return fid, "sol" if sol else "sag"


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--dene":
        for fid in sys.argv[2:]:
            im = Image.open(ROOT / "medya" / "b" / f"{fid}.jpg"); sol = not eski_filigran(im, True)
            bas(im, sol).save(f"/tmp/filigran-{fid}.jpg", quality=88); print(fid, "sol" if sol else "sağ")
        return
    kayit_yolu = ROOT / "data" / "filigran.json"
    kayit = json.loads(kayit_yolu.read_text()) if kayit_yolu.exists() else {}
    sys.path.insert(0, str(ROOT / "tools"))
    from filigransiz import filigransiz_idler
    haric = filigransiz_idler()  # resmi belgeler ve özel arşivler: filigran yok (data/filigransiz.json)
    ids = [p.stem for p in (ROOT / "medya" / "b").glob("*.jpg") if p.stem not in kayit and p.stem not in haric]
    with ProcessPoolExecutor(4) as ex:
        for i, (fid, kose) in enumerate(ex.map(isle, ids, chunksize=16)):
            kayit[fid] = kose
            if i % 500 == 0:
                print(i, "/", len(ids), flush=True)
    kayit_yolu.write_text(json.dumps(kayit, separators=(",", ":")), encoding="utf-8")
    print(len(kayit), "fotoğraf;", sum(1 for v in kayit.values() if v == "sag"), "tanesinde sağ alt")


if __name__ == "__main__":
    main()
