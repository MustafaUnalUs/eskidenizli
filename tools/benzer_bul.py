#!/usr/bin/env python3
"""Birbirine çok benzeyen fotoğraf çiftlerini bulur (olası kopyalar) → data/benzer.json.
Yönetim panelindeki "Kopyalar" aracı bu listeyi gösterir; hangisinin kalacağına yönetici karar verir.
Kullanım: python3 tools/benzer_bul.py"""
import json, sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def dh(p, n=16):
    im = Image.open(p).convert("L").resize((n + 1, n), Image.LANCZOS); px = im.load(); v = 0
    for y in range(n):
        for x in range(n): v = (v << 1) | (px[x, y] > px[x + 1, y])
    return v


def main():
    import importlib.util
    spec = importlib.util.spec_from_file_location("b", ROOT / "build.py"); b = importlib.util.module_from_spec(spec)
    sys.argv = ["build.py"]; spec.loader.exec_module(b)
    F = [(f["no"], f["id"]) for f, a in b.TEKIL if (ROOT / "medya" / "k" / f"{f['id']}.webp").exists()]
    H = [(no, dh(ROOT / "medya" / "k" / f"{fid}.webp")) for no, fid in F]
    ciftler = []
    for i in range(len(H)):
        for j in range(i + 1, len(H)):
            d = bin(H[i][1] ^ H[j][1]).count("1")
            if d <= 22: ciftler.append([H[i][0], H[j][0], d])
    farkli = {tuple(sorted(c)) for c in json.loads((ROOT / "data" / "benzer-farkli.json").read_text(encoding="utf-8"))} if (ROOT / "data" / "benzer-farkli.json").exists() else set()
    ciftler = [c for c in ciftler if tuple(sorted(c[:2])) not in farkli]
    ciftler.sort(key=lambda x: x[2])
    (ROOT / "data" / "benzer.json").write_text(json.dumps(ciftler[:400]), encoding="utf-8")
    print(len(ciftler), "çift; ilk 400 yazıldı")


if __name__ == "__main__":
    main()
