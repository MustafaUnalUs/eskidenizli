#!/usr/bin/env python3
"""Fotoğraflara Eski Denizli filigranı basar: sağ altta küçük, silik daktilo yazısı "eskidenizli.com".
Eski eskidenizli yazısı olan fotoğraflara hiçbir şey eklenmez (tools/filigran_yenile.py).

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


YAZI_FONT = str(ROOT / "tools" / "logo" / "SpecialElite-Regular.ttf")  # daktilo yazısı (Apache 2.0)


def eski_var(im):
    """Fotoğrafta (sol ya da sağ altta) eski 'eskidenizli' yazısı var mı?"""
    return eski_filigran(im, True) or eski_filigran(im, False)


def bas(im, sol=True, a=None):
    """Küçük, silik daktilo yazısı: sağ alt köşe, 'eskidenizli.com'. Zemin açıksa koyu, koyuysa açık yazılır.
    (sol ve a eski çağrılarla uyum için durur; kullanılmaz.)"""
    from PIL import ImageStat
    im = im.convert("RGBA"); W, H = im.size
    f = ImageFont.truetype(YAZI_FONT, max(10, int(min(W, H) * .019)))
    m = int(min(W, H) * .02); t = "eskidenizli.com"
    kat = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(kat)
    x0, y0, x1, y1 = d.textbbox((W - m, H - m), t, font=f, anchor="rs")
    acik = ImageStat.Stat(im.convert("L").crop((max(0, x0), max(0, y0), x1, y1))).mean[0] > 150
    if acik:
        d.text((W - m, H - m), t, font=f, fill=LACI + (120,), anchor="rs")
    else:
        d.text((W - m + 1, H - m + 1), t, font=f, fill=(0, 0, 0, 90), anchor="rs")
        d.text((W - m, H - m), t, font=f, fill=(255, 255, 255, 140), anchor="rs")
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
    raise SystemExit("Arşiv görsellerine site filigranı ekleme devre dışı.")
