"""eskidenizli.com/yonetim/: yönetim paneli (yalnız yönetici; giriş functions/yonetim/_middleware.js).
Panelin sayfası ve betiği yonetim/ klasöründen kopyalanır; panelin okuduğu veri (veri.json) burada üretilir."""
import json
import shutil


def build(H, GRUPLAR, YONETIM_SILINEN, BOS_ALBUM=(), mekan=None):
    ALB, TEKIL, OUT, DATA = H["ALB"], H["TEKIL"], H["OUT"], H["DATA"]
    hedef = OUT / "yonetim"
    hedef.mkdir(parents=True, exist_ok=True)
    for f in (H["ROOT"] / "yonetim").iterdir():
        shutil.copy(f, hedef / f.name)
    gp = DATA / "yonetim-gecmis.json"
    veri = {
        "m": H["MEDYA"],
        "gruplar": [[g, b] for g, b, _ in GRUPLAR],
        "albumler": [[a["slug"], a["ad"], a.get("grup", ""), a.get("aciklama", ""), len(a["foto"]), a.get("kapak", "")] for a in list(ALB) + list(BOS_ALBUM)],
        # no, id, albüm, açıklama, en, boy, yıl (elle ya da açıklamadan), mekânlar, elle mi (yıl, mekân), döndürme, kırpma, ek albümler
        "foto": [[f["no"], f["id"], a["slug"], f["a"], f["w"], f["h"],
                  (int(f["_yil"]) if str(f.get("_yil") or "").isdigit() else mekan.yil(f["a"])) or "",
                  [m["slug"] for m in H.get("foto_mekan", {}).get(f["id"], [])],
                  [int("_yil" in f), int("_mekan" in f)], f.get("_dondur", 0), f.get("_kirp"),
                  [slug for slug, _ in H["ALBUM_UYELIK"].get(f["no"], []) if slug != a["slug"]]] for f, a in TEKIL],
        "mekanlar": [[m["slug"], m["ad"]] for m in json.loads((DATA / "mekanlar.json").read_text(encoding="utf-8"))],
        "sesler": H.get("SES", []),
        "benzer": json.loads((DATA / "benzer.json").read_text(encoding="utf-8")) if (DATA / "benzer.json").exists() else [],
        "cop": [list(x) for x in YONETIM_SILINEN],
        "gecmis": (json.loads(gp.read_text(encoding="utf-8")) if gp.exists() else [])[:150],
        "videolar": [[v["youtube"], v["baslik"], v.get("aciklama", ""), v.get("id", "")] for v in json.loads((DATA / "videolar.json").read_text(encoding="utf-8")) if v.get("youtube") and not v.get("tekrar_of")] if (DATA / "videolar.json").exists() else [],
        "sehir": json.loads((DATA / "sehir.json").read_text(encoding="utf-8")) if (DATA / "sehir.json").exists() else {},
    }
    (hedef / "veri.json").write_text(json.dumps(veri, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
