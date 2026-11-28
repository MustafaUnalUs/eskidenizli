#!/usr/bin/env python3
"""'Denizli'nin 100 yıllık vekilleri' kartlarını OCR ile okur.

Kullanım: python3 tools/vekil_oku.py <facebook.zip> <albumler.json(ham)> <medya-klasörü>
Çıktı: data/vekiller.json  (kart görseli + okunan ad, parti, dönem, özgeçmiş)
Kart görselleri <medya>/v/ altına 900 px JPEG olarak yazılır.
"""
import io, json, re, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PARTI = r"(CHP|DP|AP|CKMP|MP|YTP|CGP|MHP|MSP|DSP|ANAP|DYP|SHP|RP|FP|AKP|AK PARTİ|AK Parti|HP|MDP|DTP|BAĞIMSIZ|Bağımsız|TBP|GP|SCF|HF|Müdafaa-i Hukuk|MÜDAFAA)"


def oku(arg):
    i, uri, data, hedef = arg
    im = Image.open(io.BytesIO(data)).convert("RGB")
    out = Path(hedef) / "v" / (Path(uri).stem + ".jpg")
    im.thumbnail((900, 900), Image.LANCZOS)
    im.save(out, quality=82, optimize=True, progressive=True)
    w, h = im.size
    b = im.split()[2]  # mavi kanal: altın renkli ad koyu görünür
    kirp = b.crop((int(w * .34), int(h * .06), w, int(h * .92)))
    kirp = kirp.resize((kirp.width * 2, kirp.height * 2), Image.LANCZOS)
    with tempfile.NamedTemporaryFile(suffix=".png") as t:
        kirp.save(t.name)
        metin = subprocess.run(["tesseract", t.name, "-", "-l", "tur", "--psm", "6"], capture_output=True, text=True).stdout
    return i, Path(uri).stem, im.size, metin


def ayristir(metin):
    satir = [s.strip(" |—-_<>") for s in metin.splitlines() if len(s.strip(" |—-_<>")) > 1]
    ad, parti, govde = [], "", satir
    # ad: ilk satırlarda BÜYÜK harfli soyadı (en az 3 büyük harf) geçen satır, varsa altındaki parantezli tam ad
    for j, s in enumerate(satir[:4]):
        if re.search(r"[A-ZÇĞİÖŞÜ]{3,}", s) and not re.fullmatch(PARTI + r"\.?", s.strip()):
            ad = [re.sub(r"^[^A-ZÇĞİÖŞÜa-zçğıöşü(]+|[^A-ZÇĞİÖŞÜa-zçğıöşü)]+$", "", s)]
            k = j + 1
            if k < len(satir) and satir[k].startswith("("):
                ad.append(satir[k]); k += 1
            govde = satir[k:]
            break
    # parti: adın hemen altındaki kısa satır ya da partinin açık adı
    if govde:
        ilk = govde[0].strip(" .")
        m = re.fullmatch(r"(?:[A-Za-z]{0,3}\s)?" + PARTI, ilk)
        uzun = re.fullmatch(r"(Cumhuriyet Halk Partisi|Adalet ve Kalkınma Partisi|Milliyetçi Hareket Partisi|İYİ Parti|Demokrat Parti|Adalet Partisi|Anavatan Partisi|Doğru Yol Partisi|Demokratik Sol Parti|Refah Partisi|Fazilet Partisi)", ilk)
        if m or uzun:
            parti = (m.group(1) if m else uzun.group(1)); govde = govde[1:]
    metin = " ".join(govde)
    metin = re.sub(r"-\s+(?=[a-zçğıöşü])", "", metin)  # satır sonu tirelerini birleştir
    metin = re.sub(r"\s+", " ", metin).strip()
    olum = re.search(r"Ölüm\s*Tarihi\s*:?\s*([\d.]+)", metin)
    metin = re.sub(r"Ölüm\s*Tarihi\s*:?\s*[\d.]+\.?", "", metin).strip()
    donem = re.findall(r"([IVXL]+\.?\s*(?:\([^)]*\)\s*)?Dönem)", metin)
    dogum = re.match(r"([^,]{2,40}?)\s*-\s*(1[89]\d\d)", metin)
    return {"ad": " ".join(ad).strip(), "parti": parti, "ozgecmis": metin,
            "olum": olum.group(1).strip(".") if olum else "", "donem": ", ".join(dict.fromkeys(d.replace(" ", " ") for d in donem)),
            "dogum_yeri": dogum.group(1).strip() if dogum else "", "dogum_yili": dogum.group(2) if dogum else ""}


def main():
    z = zipfile.ZipFile(sys.argv[1])
    A = json.load(open(sys.argv[2], encoding="utf-8"))
    hedef = Path(sys.argv[3]); (hedef / "v").mkdir(parents=True, exist_ok=True)
    fotos = A[17]["foto"]
    with ThreadPoolExecutor(4) as ex:
        sonuc = sorted(ex.map(oku, [(i, p["uri"], z.read(p["uri"]), str(hedef)) for i, p in enumerate(fotos)]))
    V = []
    for i, fid, (w, h), metin in sonuc:
        d = ayristir(metin)
        d.update({"id": fid, "w": w, "h": h, "sira": i, "ham": metin})
        V.append(d)
    (ROOT / "data" / "vekiller.json").write_text(json.dumps(V, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(V), "kart;", sum(1 for v in V if v["ad"]), "adı okunan;", sum(1 for v in V if v["parti"]), "partisi okunan")


if __name__ == "__main__":
    main()
