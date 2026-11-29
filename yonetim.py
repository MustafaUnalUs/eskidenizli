"""eskidenizli.com/yonetim/: yönetim paneli (yalnız yönetici; giriş functions/yonetim/_middleware.js).
Panelin sayfası ve betiği yonetim/ klasöründen kopyalanır; panelin okuduğu veri (veri.json) burada üretilir."""
import json
import shutil


def build(H, GRUPLAR, YONETIM_SILINEN, BOS_ALBUM=()):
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
        "foto": [[f["no"], f["id"], a["slug"], f["a"], f["w"], f["h"]] for f, a in TEKIL],
        "cop": [list(x) for x in YONETIM_SILINEN],
        "gecmis": (json.loads(gp.read_text(encoding="utf-8")) if gp.exists() else [])[:150],
    }
    (hedef / "veri.json").write_text(json.dumps(veri, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
