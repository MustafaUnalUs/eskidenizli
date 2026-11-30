"""Filigran basılmayacak fotoğraflar: data/filigransiz.json'daki albümlerde (panelde taşınanlar dahil) bulunanlar.
filigransiz_idler() → dosya kimlikleri kümesi. Doğrudan çalıştırılırsa bu fotoğrafların medya/b ve medya/t
dosyalarını filigransız asıllarıyla (git geçmişi, 213b4b6) değiştirir; panelden yüklenenleri yeniden üretir."""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASIL = "213b4b6"  # filigrandan önceki son sürüm


def J(p, v=None):
    p = ROOT / "data" / p
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else v


def albumler():
    return set(J("filigransiz.json", {}).get("albumler", []))


def filigransiz_idler():
    S = albumler()
    ad = {o["eski"]: o["slug"] for o in J("album-adlari.json", [])}
    Y = J("yonetim.json", {}).get("foto", {})
    out = set()
    for a in J("albumler.json", []):
        for f in a["foto"]:
            alb = (Y.get(f.get("no", ""), {}) or {}).get("album") or ad.get(a["slug"], a["slug"])
            if alb in S: out.add(f["id"])
    for r in J("gelen-onay.json", []):
        alb = (Y.get(r["no"], {}) or {}).get("album") or r["album"]
        if alb in S: out.add(r["id"])
    return out


if __name__ == "__main__":
    ids = filigransiz_idler()
    gelen = {r["id"]: r for r in J("gelen-onay.json", [])}
    say = {"git": 0, "gelen": 0, "yok": 0}
    for fid in sorted(ids):
        if fid in gelen:
            for alt, uz in (("b", "jpg"), ("k", "webp")):
                (ROOT / "medya" / alt / f"{fid}.{uz}").unlink(missing_ok=True)
            say["gelen"] += 1; continue
        ok = False
        for alt, uz in (("b", "jpg"), ("t", "webp")):
            yol = f"medya/{alt}/{fid}.{uz}"
            r = subprocess.run(["git", "-C", str(ROOT), "show", f"{ASIL}:{yol}"], capture_output=True)
            if r.returncode == 0:
                (ROOT / yol).write_bytes(r.stdout); ok = ok or alt == "b"
        say["git" if ok else "yok"] += 1
    print(len(ids), say)
