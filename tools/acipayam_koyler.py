#!/usr/bin/env python3
"""Eski Denizli fotoğraflarını acipayam.com köy (mahalle) sayfalarıyla eşleştirir.

Kullanım: python3 tools/acipayam_koyler.py <acipayam-site klasörü>
Çıktılar:
  - <acipayam-site>/data/eskidenizli-koyler.json  {köy adı: [[no, id, açıklama], ...]}  (acipayam.com köy sayfaları okur)
  - data/acipayam-koyler.json                     {fotoğraf no: [[köy adı, acipayam.com adresi], ...]}  (eskidenizli.com fotoğraf sayfaları okur)
"""
import importlib.util, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
# yaygın sözcük olan ya da başka ilçelerde de bulunan köy adları: yalnızca Acıpayam bağlamında say
BELIRSIZ = {"Yukarı", "Aşağı", "Yeni", "Çamlık", "Gümüş", "Gölcük", "Kuyucak", "Avşar", "Akşar", "Apa", "Köke", "Pınarbaşı",
            "Eskiköy", "Yeniköy", "Örenköy", "Gedikli", "Kırca", "Kurtlar", "Ovayurt", "Yazır", "Benlik", "Corum", "Hisarköy",
            "Güneyköy", "Uçarı", "Çakırköy", "Oğuzköy", "Yeşildere", "Akalan", "Bademli", "Alcı"}
TAKMA = {"Yeşilyuva": ["Gaysar", "Kayser"], "Dodurga": ["Dodurgalar"], "Karahüyük": ["Karahöyük"], "Corum": ["Çorum"],
         "Yassıhüyük": ["Yassıhöyük"], "Kelekçi": ["Kelekci"]}
OZEL = {"Gümüş": ["gümüş köy", "gümüşköy", "gümüş mahalle"]}  # sıradan sözcükle karışanlar: yalnız bu kalıplar
HARIC = {"Acıpayam", "Yukarı", "Aşağı", "Yeni", "Çamlık"}  # ilçe merkezi ve merkez mahalleleri: ayrı eşleştirme yapma


def kucuk(s):
    return (s or "").replace("I", "ı").replace("İ", "i").lower()


def main():
    acp = Path(sys.argv[1])
    pins = list(json.loads((acp / "data" / "harita-koyler.json").read_text(encoding="utf-8")))
    sluglar = {p.name for p in (acp / "docs" / "mahalle").iterdir()}
    spec = importlib.util.spec_from_file_location("b", ROOT / "build.py"); b = importlib.util.module_from_spec(spec)
    sys.argv = ["build.py"]; spec.loader.exec_module(b)
    tr = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    koy_foto, foto_koy = {}, {}
    for f, a in b.TEKIL:
        c = kucuk(f["a"])
        acipayam_baglami = "acıpayam" in c or a["slug"] == "acipayam-ve-cameli"
        for pin in pins:
            if pin in HARIC:
                continue
            if pin in OZEL:
                if not any(x in c for x in OZEL[pin]):
                    continue
            adlar = [pin] + TAKMA.get(pin, [])
            if not any(re.search(r"(?<![a-zçğıöşü])" + re.escape(kucuk(x)) + r"(?![a-zçğıöşü])", c) for x in adlar):
                continue
            if pin in BELIRSIZ and not acipayam_baglami:
                continue
            slug = next((s for s in sluglar if s == pin.lower().translate(tr) or s.startswith(kucuk(pin).translate(tr) + "-")), None)
            if not slug:
                slug = next((s for s in sluglar if s.startswith(re.sub(r"[^a-z]", "", kucuk(pin).translate(tr)))), None)
            koy_foto.setdefault(pin, []).append([f["no"], f["id"], f["a"][:200]])
            if slug:
                foto_koy.setdefault(f["no"], []).append([pin, f"https://acipayam.com/mahalle/{slug}/"])
    (acp / "data" / "eskidenizli-koyler.json").write_text(json.dumps(koy_foto, ensure_ascii=False, indent=0), encoding="utf-8")
    (ROOT / "data" / "acipayam-koyler.json").write_text(json.dumps(foto_koy, ensure_ascii=False, indent=0), encoding="utf-8")
    for k, v in sorted(koy_foto.items(), key=lambda x: -len(x[1])):
        print(len(v), k)


if __name__ == "__main__":
    main()
