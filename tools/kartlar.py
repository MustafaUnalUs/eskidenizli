#!/usr/bin/env python3
"""Facebook/Instagram paylaşım kartları (1080×1080) ve haftalık paylaşım planı.

Kullanım: python3 tools/kartlar.py [hafta-sayısı]
Çıktı: medya/kart/<no>.jpg ve data/paylasim-plani.json
Her hafta: 2 "Tanıyor musunuz?" (açıklamasız) + 1 "Arşivden" (açıklamalı) fotoğraf.
"""
import hashlib, importlib.util, json, sys
from datetime import date, timedelta
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
INTER = "/usr/share/fonts/opentype/inter/"
SERIF = "/usr/share/fonts/truetype/crosextra/"
F = lambda p, s: ImageFont.truetype(p, s)  # noqa: E731
KAGIT, MUREKKEP, VURGU, LACI = (239, 230, 212), (31, 38, 48), (168, 67, 42), (29, 51, 73)
UYGUN = ("okul-hatiralari", "gundelik-hayat", "bayram-toren-secim", "cemiyet-ve-ticaret", "manzara-ve-mimari", "denizli-lisesi-19-mayis",
         "denizlispor-ve-spor", "otomobil-otobus-kamyon", "zehra-yetimalar", "besim-yazici", "kasikci-ailesi", "acipayam-ve-cameli",
         "cal-baklan-bekilli", "babadag", "tavas-kale-beyagac", "buldan-ve-guney", "kartpostallar", "pamukkale-ve-antik-kentler")


def satirla(d, metin, font, genislik):
    sozler, satir, out = metin.split(), "", []
    for s in sozler:
        dene = (satir + " " + s).strip()
        if d.textlength(dene, font=font) <= genislik:
            satir = dene
        else:
            out.append(satir); satir = s
    if satir:
        out.append(satir)
    return out


def kart(f, tur, hedef):
    W = 1080
    im = Image.new("RGB", (W, W), KAGIT)
    d = ImageDraw.Draw(im)
    foto = Image.open(ROOT / "medya" / "b" / f"{f['id']}.jpg").convert("RGB")
    ust, alt = 150, 190
    kutu_w, kutu_h = W - 140, W - ust - alt
    r = min((kutu_w - 28) / foto.width, (kutu_h - 28) / foto.height)
    foto = foto.resize((round(foto.width * r), round(foto.height * r)), Image.LANCZOS)
    baski = Image.new("RGB", (foto.width + 28, foto.height + 28), (251, 247, 238))
    baski.paste(foto, (14, 14))
    golge = Image.new("RGBA", (baski.width + 60, baski.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(golge).rectangle((30, 36, baski.width + 30, baski.height + 36), fill=(40, 30, 10, 90))
    golge = golge.filter(ImageFilter.GaussianBlur(14))
    aci = -1.6 if int(f["no"]) % 2 else 1.3
    baski_r = baski.convert("RGBA").rotate(aci, expand=True, resample=Image.BICUBIC)
    golge_r = golge.rotate(aci, expand=True, resample=Image.BICUBIC)
    x = (W - baski_r.width) // 2; y = ust + (kutu_h - baski_r.height) // 2
    im.paste(golge_r, (x - 30, y - 30), golge_r)
    im.paste(baski_r, (x, y), baski_r)
    # üst başlık
    if tur == "taniyor":
        d.text((70, 52), "TANIYOR MUSUNUZ?", font=F(INTER + "Inter-Bold.otf", 30), fill=VURGU)
        d.text((70, 92), "Yeri, yılı, içindekiler… Bilen yorumlara yazsın.", font=F(INTER + "Inter-Medium.otf", 26), fill=(95, 89, 77))
    else:
        d.text((70, 52), "ESKİ DENİZLİ ARŞİVİNDEN", font=F(INTER + "Inter-Bold.otf", 30), fill=VURGU)
        fnt = F(SERIF + "Caladea-Italic.ttf", 34)
        s = satirla(d, f["a"].replace("\n", " "), fnt, W - 140)[:1]
        if s:
            d.text((70, 90), s[0] + ("…" if len(satirla(d, f["a"], fnt, W - 140)) > 1 else ""), font=fnt, fill=MUREKKEP)
    # alt bant
    d.rectangle((0, W - 120, W, W), fill=LACI)
    d.text((70, W - 86), f"Fotoğraf No. {f['no']}", font=F(INTER + "Inter-Bold.otf", 34), fill=(243, 236, 223))
    d.text((W - 70, W - 86), "eskidenizli.com", font=F(SERIF + "Caladea-Bold.ttf", 40), fill=(233, 196, 120), anchor="ra")
    im.save(hedef, quality=86, optimize=True, progressive=True)


def main():
    hafta = int(sys.argv[1]) if len(sys.argv) > 1 else 26
    spec = importlib.util.spec_from_file_location("b", ROOT / "build.py"); b = importlib.util.module_from_spec(spec)
    sys.argv = ["build.py"]; spec.loader.exec_module(b)
    karis = lambda f: hashlib.md5(("kart" + f["id"]).encode()).hexdigest()  # noqa: E731
    bos = sorted([(f, a) for f, a in b.TEKIL if not f["a"] and a["slug"] in UYGUN and f["w"] >= 700 and 1.15 <= f["w"] / f["h"] <= 1.8],
                 key=lambda x: karis(x[0]))
    dolu = sorted([(f, a) for f, a in b.TEKIL if f["a"] and 25 <= len(f["a"]) <= 160 and "?" not in f["a"] and "bilgi" not in f["a"].lower() and "bilen" not in f["a"].lower() and f["w"] >= 700 and 1.15 <= f["w"] / f["h"] <= 1.8],
                  key=lambda x: karis(x[0]))
    (ROOT / "medya" / "kart").mkdir(parents=True, exist_ok=True)
    bas = date(2026, 11, 30)  # pazartesi
    plan = []
    for h in range(hafta):
        secim = [("taniyor", *bos[2 * h]), ("arsiv", *dolu[h]), ("taniyor", *bos[2 * h + 1])]
        gunler = [bas + timedelta(weeks=h, days=g) for g in (0, 2, 4)]  # pazartesi, çarşamba, cuma
        for (tur, f, a), g in zip(secim, gunler):
            kart(f, tur, ROOT / "medya" / "kart" / f"{f['no']}.jpg")
            url = f"https://eskidenizli.com/foto/{f['no']}/"
            if tur == "taniyor":
                metin = (f"🔎 TANIYOR MUSUNUZ? Fotoğraf No. {f['no']}\n\nBu fotoğraf “{a['ad']}” albümümüzde ama yeri, yılı ve içindekiler henüz bilinmiyor. "
                         f"Tanıdığınız bir yüz, bir sokak, bir dükkân var mı? Yorumlara yazın, bilgiyi adınızla arşive ekleyelim.\n\n📷 {url}\n\n#eskidenizli #denizli #tanıyormusunuz")
            else:
                metin = (f"📜 ESKİ DENİZLİ ARŞİVİNDEN · Fotoğraf No. {f['no']}\n\n{f['a']}\n\n"
                         f"Bu fotoğrafın büyüğü, aynı albümdeki diğerleri ve 3.000 eski Denizli fotoğrafı sitemizde:\n📷 {url}\n\n#eskidenizli #denizli #nostalji")
            plan.append({"tarih": g.isoformat(), "tur": tur, "no": f["no"], "album": a["ad"], "metin": metin})
    (ROOT / "data" / "paylasim-plani.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(plan), "paylaşım;", hafta, "hafta")


if __name__ == "__main__":
    main()
