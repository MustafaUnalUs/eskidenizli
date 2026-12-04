"""eskidenizli.com/yeni/ ve /rss.xml: topluluktan gelen bilgiler ve yeni bölümler."""
import json
from datetime import date
from email.utils import format_datetime
from datetime import datetime, timezone

AY = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def build(H):
    E, MEDYA, ORIGIN, kisalt = H["E"], H["MEDYA"], H["ORIGIN"], H["kisalt"]
    p = H["DATA"] / "degisiklikler.json"
    G = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    bp = H["DATA"] / "bilgiler-onay.json"  # panelden onaylanan okur bilgileri
    if bp.exists():
        G = G + [{"tarih": b["tarih"], "tur": "bilgi", "no": b["no"], "id": b["id"], "metin": b["metin"], "gonderen": b.get("gonderen", "")}
                 for b in json.loads(bp.read_text(encoding="utf-8"))]
        G.sort(key=lambda g: g["tarih"], reverse=True)
    gp = H["DATA"] / "gelen-onay.json"  # panelden yayına alınan okur fotoğrafları
    if gp.exists():
        G = G + [{"tarih": r["tarih"], "tur": "foto", "no": r["no"], "id": r["id"], "metin": r["a"], "gonderen": r.get("gonderen", "")}
                 for r in json.loads(gp.read_text(encoding="utf-8"))]
        G.sort(key=lambda g: g["tarih"], reverse=True)
    tekrar = json.loads((H["DATA"] / "tekrarlar.json").read_text(encoding="utf-8")) if (H["DATA"] / "tekrarlar.json").exists() else {}
    # silinmiş ya da yayımlanmayan fotoğrafa ait kayıtlar listelenmez (kırık bağlantı olmasın)
    yayinda = {f["no"] for f, a in H["TEKIL"]} if H.get("TEKIL") else None
    if yayinda is not None:
        G = [g for g in G if g["tur"] not in ("bilgi", "foto") or tekrar.get(g["no"], g["no"]) in yayinda]
    satirlar, ogeler, son = [], [], None
    for g in G[:200]:
        d = date.fromisoformat(g["tarih"])
        gun = f"{d.day} {AY[d.month - 1]} {d.year}"
        if gun != son:
            satirlar.append(f'<h2 class="onyil-bas">{gun}</h2>'); son = gun
        if g["tur"] == "foto":
            yol = f"/foto/{g['no']}/"
            baslik = f"Fotoğraf No. {g['no']}: okurdan yeni fotoğraf"
            kim = f'<p class="kucuk">Gönderen: {E(g["gonderen"])}</p>' if g.get("gonderen") else ""
            satirlar.append(f'<article class="yn"><a href="{yol}" aria-label="Fotoğraf No. {E(g['no'])}"><img src="{MEDYA}/k/{E(g["id"])}.webp" alt="" loading="lazy"></a>'
                            f'<div><p class="dosya">Okurdan yeni fotoğraf</p><h3><a href="{yol}">Fotoğraf No. {g["no"]}</a></h3><p>{E(g["metin"])}</p>{kim}</div></article>')
            aciklama = g["metin"]
        elif g["tur"] == "bilgi":
            no = tekrar.get(g["no"], g["no"])
            yol = f"/foto/{no}/"
            baslik = f"Fotoğraf No. {no}: yeni bilgi"
            kim = f'<p class="kucuk">Gönderen: {E(g["gonderen"])}</p>' if g.get("gonderen") else ""
            satirlar.append(f'<article class="yn"><a href="{yol}" aria-label="Fotoğraf No. {E(g['no'])}"><img src="{MEDYA}/k/{E(g["id"])}.webp" alt="" loading="lazy"></a>'
                            f'<div><p class="dosya">Topluluktan bilgi</p><h3><a href="{yol}">Fotoğraf No. {no}</a></h3><p>“{E(g["metin"])}”</p>{kim}</div></article>')
            aciklama = g["metin"] + (f" (Gönderen: {g['gonderen']})" if g.get("gonderen") else "")
        else:
            yol = g["yol"]
            baslik = g["baslik"]
            satirlar.append(f'<article class="yn yn-duyuru"><div><p class="dosya">Yeni bölüm</p><h3><a href="{E(yol)}">{E(baslik)}</a></h3><p>{E(g.get("metin", ""))}</p></div></article>')
            aciklama = g.get("metin", "")
        zaman = format_datetime(datetime(d.year, d.month, d.day, 9, 0, tzinfo=timezone.utc))
        ogeler.append(f"<item><title>{E(baslik)}</title><link>{ORIGIN}{E(yol)}</link><guid isPermaLink=\"false\">{E(g['tarih'] + yol + g.get('metin', '')[:40])}</guid>"
                      f"<pubDate>{zaman}</pubDate><description>{E(aciklama)}</description></item>")
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Yeni eklenenler</p>
  <h1>Arşivde <em>neler değişti?</em></h1>
  <p class="giris">Topluluktan gelen bilgiler, yeni fotoğraflar ve yeni bölümler. Siz de bir fotoğraf hakkında bilgi verirseniz adınızla burada görünür.</p>
  <p class="dugmeler"><a class="dugme dugme-cizgi" href="/rss.xml">RSS ile takip edin</a> <a class="dugme" href="/taniyor-musunuz/">Bilgi verebileceğiniz fotoğraflar</a></p>
</header>
<section class="bolum ust-yok yeni-liste">{"".join(satirlar) or "<p>Henüz bir değişiklik yok.</p>"}</section>"""
    H["write"]("/yeni/", H["layout"]("/yeni/", "Yeni eklenenler", body, desc="Eski Denizli arşivinde son değişiklikler: topluluktan gelen bilgiler ve yeni bölümler.", cls="yeni-s"))
    (H["OUT"] / "rss.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Eski Denizli · Yeni eklenenler</title><link>{ORIGIN}/yeni/</link>
<description>Eski Denizli fotoğraf arşivinde son değişiklikler.</description><language>tr</language>
{"".join(ogeler)}
</channel></rss>
""", encoding="utf-8")
