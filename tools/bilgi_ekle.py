#!/usr/bin/env python3
"""Topluluktan gelen bilgiyi bir fotoğrafa ekler ve 'Yeni eklenenler' günlüğüne yazar.

Kullanım:
  python3 tools/bilgi_ekle.py 0169 "Delikliçınar 1955, solda Meserret Oteli" "Ali Veli"
  python3 tools/bilgi_ekle.py --duyuru "Yeni bölüm: Videolar" "/videolar/" "Açıklama metni"
Bilgi fotoğrafın sayfasında 'Topluluktan bilgiler' altında, gönderenin adıyla görünür.
Fotoğrafın hiç açıklaması yoksa bu bilgi açıklama olarak da kullanılır.
"""
import json, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUNLUK = ROOT / "data" / "degisiklikler.json"


def gunluge(kayit):
    G = json.loads(GUNLUK.read_text(encoding="utf-8")) if GUNLUK.exists() else []
    G.insert(0, kayit)
    GUNLUK.write_text(json.dumps(G, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    bugun = date.today().isoformat()
    if sys.argv[1] == "--duyuru":
        baslik, yol, metin = sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else ""
        gunluge({"tarih": bugun, "tur": "duyuru", "baslik": baslik, "yol": yol, "metin": metin})
        print("duyuru eklendi"); return
    no, metin = sys.argv[1].zfill(4), sys.argv[2].strip()
    gonderen = sys.argv[3].strip() if len(sys.argv) > 3 else ""
    p = ROOT / "data" / "albumler.json"
    A = json.loads(p.read_text(encoding="utf-8"))
    tekrar = json.loads((ROOT / "data" / "tekrarlar.json").read_text(encoding="utf-8"))
    no = tekrar.get(no, no)  # birleştirilmiş tekrarsa tutulan fotoğrafa yaz
    hedef = next((f for a in A for f in a["foto"] if f.get("no") == no), None)
    if not hedef:
        sys.exit(f"Fotoğraf No. {no} bulunamadı")
    hedef.setdefault("ek", []).append({"metin": metin, "gonderen": gonderen, "tarih": bugun})
    p.write_text(json.dumps(A, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    gunluge({"tarih": bugun, "tur": "bilgi", "no": no, "id": hedef["id"], "metin": metin, "gonderen": gonderen})
    print(f"No. {no}: bilgi eklendi ({len(hedef['ek'])}. bilgi)")


if __name__ == "__main__":
    main()
