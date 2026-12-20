#!/usr/bin/env python3
"""Facebook sayfasındaki yeni yorumları çeker, süzer ve panelin onay kuyruğuna (data/fb-bekleyen.json) ekler.

Kullanım:  python3 tools/fb_yorum_cek.py            (kuyruğa yazar, data/fb-durum.json'u günceller)
           python3 tools/fb_yorum_cek.py --dene     (hiçbir dosyaya yazmaz, ne ekleneceğini gösterir)
           python3 tools/fb_yorum_cek.py --dene --son=2026-10-01   (deneme: başlangıç zamanını geriye al)

- Graph API anahtarı ortamın ağ ayarlarında tanımlıdır (graph.facebook.com); bu betik anahtar içermez.
- Yalnız data/fb-durum.json'daki "son" zamanından sonra yazılan yorumlara bakar; reddedilen yorumlar bir daha gelmez.
- Gönderi → fotoğraf eşleşmesi: önce fb-durum.json "gonderi", sonra gönderi ekinin kimliği (data/albumler.json, gelen-onay.json).
  Eşleşmeyen gönderilerin (video, albüm, arşivde olmayan fotoğraf) yorumları alınmaz; sayısı raporlanır.
- Panelden kalıcı silinmiş fotoğraflar (data/yonetim.json "sil") atlanır; birleştirilmiş tekrarlar tutulan numaraya gider.
- Hiçbir yorum onaysız yayımlanmaz: panelde Bilgiler sekmesinde "Facebook yorumu" olarak bekler.
"""
import json, os, re, ssl, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from fb_suzgec import neden  # noqa: E402

D = ROOT / "data"
GRAPH = "https://graph.facebook.com/v21.0/"
BEKLEYEN, DURUM = D / "fb-bekleyen.json", D / "fb-durum.json"
GONDEREN = "Facebook’ta bir takipçimiz"
DENE = "--dene" in sys.argv


def baglam():
    for ca in ("/root/.ccr/ca-bundle.crt", None):
        try:
            return ssl.create_default_context(cafile=ca) if ca and Path(ca).exists() else ssl.create_default_context()
        except Exception:  # noqa: BLE001
            continue


CTX = baglam()


ANAHTAR = os.environ.get("FB_SAYFA_ANAHTARI", "").strip()  # GitHub'da gizli anahtardan gelir; yerelde ortamın ağ ayarı kullanılır


def al(yol_ya_da_url, **q):
    u = yol_ya_da_url if yol_ya_da_url.startswith("http") else GRAPH + yol_ya_da_url + "?" + urllib.parse.urlencode(q)
    if ANAHTAR and "access_token=" not in u:
        u += ("&" if "?" in u else "?") + "access_token=" + urllib.parse.quote(ANAHTAR)
    for k in range(5):
        try:
            return json.load(urllib.request.urlopen(u, timeout=90, context=CTX))
        except urllib.error.HTTPError as e:
            govde = gizle(e.read()[:400].decode("utf-8", "replace"))
            if e.code in (400, 401, 403):
                raise SystemExit(f"Facebook isteği reddedildi ({e.code}): {govde}")
            print(f"Facebook hatası ({e.code}), {k + 1}. deneme: {govde[:300]}", flush=True)
            # Meta, ağır sorguda "Please reduce the amount of data you're asking for" (500) verir: sayfa boyutunu yarıya indir
            if "reduce the amount of data" in govde:
                u = re.sub(r"([?&]limit=)(\d+)", lambda m: m.group(1) + str(max(5, int(m.group(2)) // 2)), u)
            time.sleep(10 * (k + 1))
        except Exception as e:  # noqa: BLE001
            print(f"Bağlantı hatası, {k + 1}. deneme: {type(e).__name__}: {gizle(str(e))[:200]}", flush=True)
            time.sleep(10 * (k + 1))
    raise SystemExit("Facebook'a ulaşılamadı: " + u.split("access_token")[0][:120])


def gizle(metin):
    """Hata metinlerinde erişim anahtarı görünmesin."""
    if ANAHTAR:
        metin = metin.replace(ANAHTAR, "***").replace(urllib.parse.quote(ANAHTAR), "***")
    return re.sub(r"access_token=[^&\s\"']+", "access_token=***", metin)


def oku(p, varsayilan):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else varsayilan


def yaz(p, v):
    p.write_text(json.dumps(v, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def zaman(s):
    return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)


def main():
    durum = oku(DURUM, {"son": "2026-12-04T14:00:00+0000", "gonderi": {}})
    son = zaman(next((a.split("=", 1)[1] + "T00:00:00" for a in sys.argv if a.startswith("--son=")), durum["son"]))
    if any(a.startswith("--son=") for a in sys.argv) and not DENE:
        raise SystemExit("--son yalnız --dene ile kullanılır.")
    basla = datetime.now(timezone.utc)
    A = oku(D / "albumler.json", [])
    id_no = {f["id"]: f["no"] for a in A for f in a["foto"] if f.get("no")}
    for g in oku(D / "gelen-onay.json", []):
        id_no.setdefault(g["id"], g["no"])
    silinen = {no for no, v in oku(D / "yonetim.json", {}).get("foto", {}).items() if v.get("sil")}
    tekrar = oku(D / "tekrarlar.json", {})
    yayinda = {b["metin"].strip() for b in oku(D / "bilgiler-onay.json", [])}
    kuyruk = oku(BEKLEYEN, [])
    kuyrukta = {k["id"] for k in kuyruk} | {k["metin"].strip() for k in kuyruk}

    # 1) gönderiler: yalnız "son"dan sonra yorumu olabilecekler için yorumlara bakılır (bütün gönderiler taranır; yeni yorum eski gönderiye de gelir)
    sayac = {"gonderi": 0, "eslesmeyen_yorumlu": 0, "yeni_yorum": 0, "eklenen": 0, "elenen": {}, "silinmis_foto": 0}
    yeni_kayit = []
    u = GRAPH + "me/posts?" + urllib.parse.urlencode({"fields": "id,message,attachments{target{id},type},comments.limit(1).summary(true).order(reverse_chronological){created_time}", "limit": "25"})
    while u:
        d = al(u)
        for p in d.get("data", []):
            sayac["gonderi"] += 1
            c = p.get("comments", {})
            enyeni = (c.get("data") or [{}])[0].get("created_time")
            if not enyeni or zaman(enyeni) <= son:
                continue  # bu gönderiye son taramadan beri yorum gelmemiş
            no = durum["gonderi"].get(p["id"])
            if not no:
                t = (((p.get("attachments") or {}).get("data") or [{}])[0].get("target") or {}).get("id")
                no = id_no.get(t)
                if not no:  # günün manşeti gönderileri: yazıdaki eskidenizli.com/foto/NNNN/ bağlantısından
                    m_ = re.search(r"eskidenizli\.com/foto/(\d{4})/", p.get("message") or "")
                    no = m_.group(1) if m_ else None
                if no and not DENE:
                    durum["gonderi"][p["id"]] = no
            if not no:
                sayac["eslesmeyen_yorumlu"] += 1
                continue
            no = tekrar.get(no, no)
            if no in silinen:
                sayac["silinmis_foto"] += 1
                continue
            # 2) bu gönderinin son taramadan sonraki yorumları (yeniden eskiye)
            cu = GRAPH + p["id"] + "/comments?" + urllib.parse.urlencode({"fields": "id,message,created_time", "limit": "100", "order": "reverse_chronological", "filter": "toplevel"})
            while cu:
                cd = al(cu)
                eski = False
                for y in cd.get("data", []):
                    if zaman(y["created_time"]) <= son:
                        eski = True
                        break
                    sayac["yeni_yorum"] += 1
                    m = re.sub(r"[ \t]+", " ", y.get("message") or "").strip()
                    n = neden(m) if m else "boş"
                    if n:
                        sayac["elenen"][n] = sayac["elenen"].get(n, 0) + 1
                        continue
                    kid = "fb-" + y["id"]
                    if kid in kuyrukta or m in kuyrukta or m in yayinda:
                        continue
                    kuyrukta |= {kid, m}
                    yeni_kayit.append({"id": kid, "no": no, "metin": m, "ad": GONDEREN, "tarih": y["created_time"][:19] + "Z",
                                       "kaynak": "facebook", "gonderi": p["id"]})
                cu = None if eski else cd.get("paging", {}).get("next")
        u = d.get("paging", {}).get("next")

    sayac["eklenen"] = len(yeni_kayit)
    if not DENE:
        if yeni_kayit:
            yaz(BEKLEYEN, kuyruk + yeni_kayit)
        durum["son"] = basla.strftime("%Y-%m-%dT%H:%M:%S+0000")
        yaz(DURUM, durum)
    print(json.dumps(sayac, ensure_ascii=False))
    for k in yeni_kayit[:40]:
        print(f"  No. {k['no']}: {k['metin'][:150]}")
    if len(yeni_kayit) > 40:
        print(f"  … ve {len(yeni_kayit) - 40} yorum daha")


if __name__ == "__main__":
    main()
