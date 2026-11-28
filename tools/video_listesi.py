#!/usr/bin/env python3
"""Facebook sayfa videolarından YouTube'a yüklenecek seçkiyi ve önerilen başlıkları hazırlar.

Kullanım: python3 tools/video_listesi.py <facebook-ikinci.zip> <çıktı.html>
Ayrıca data/videolar.json yazar (site için: id, başlık, açıklama, tarih).
"""
import datetime, html, json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# telif riski yüksek (film, TV, şarkı, başkasının kanalı) ya da arşivle ilgisiz (kutlama, gündem)
DISARIDA = {3, 21, 24, 27, 28, 29, 30, 31, 40, 43, 52, 59, 60, 62, 63, 66, 70, 78, 80, 84, 85, 86, 89, 94, 135, 137,
            150, 151, 152, 11, 12, 13, 14, 15, 16, 79, 122}
ELLE = {  # açıklaması olmayan ya da çok uzun olanlara elle başlık
    0: "Masıt kırığı böyle oynanır: Hayri Dev çalıyor, Masıt köyü 1998",
    8: "Denizli’nin geçmişine zaman yolculuğu",
    18: "1956 yılında Denizli (anlatımlı)",
    19: "1956 yılında Denizli: vilayet, belediye ve taş yapılar",
    38: "Eski Denizli’de 8 dakikalık bir gezi",
    47: "Eski Acıpayam fotoğrafları",
    54: "Denizli depremi, 19 Ağustos 1976: Cengiz Bektaş’ın fotoğrafları",
    58: "19. yüzyıldan Denizli ve çevresi gravürleri",
    95: "1950’de Denizli: 73 yıl önce çekilen tanıtım filmi",
    100: "1950–60’larda Denizli’nin önemli yerleri: kısa tanıtım filmi",
    104: "Mayıs 1969: TCDD’nin Pamukkale–Selçuk gezisinden Denizli görüntüleri",
    109: "1964 Denizli tanıtımı: 8. Pamukkale Şenliği filmi",
    113: "1965 Denizli tanıtımı: 9. Pamukkale Şenliği filmi",
    117: "1968’de çekilmiş kısa bir Pamukkale filmi",
    131: "Sultan Abdülhamid albümünden Denizli",
    164: "Milli Mücadelede Denizli hareketi",
    179: "Denizli Ulu Cami’nin ibretlik hikâyesi",
    4: "Coşkun Önen’in Eski Denizli fotoğrafları, Talip Özkan’ın sazı ve sesiyle",
    5: "Efsane bir vali: Recep Yazıcıoğlu’nun bir hatırası",
    17: "O bina yandı: Hüdai Oral evi",
    37: "Gurbetteki iki Acıpayamlı eğitimciden bir özlem şiiri",
    39: "Yüz yıl önceki Denizli çocukları",
    44: "1945: Denizli eski vilayet binası yapılırken",
    45: "“Burası Denizli’dir kardeşim”: Tahir Kutsi Makal kendi sesinden",
    48: "TBMM 1. Dönem Denizli milletvekilleri, 1920–1923",
    53: "Çivril Cabar köyü: Yunan katliamı ve mezalimi",
    69: "Karakekik yaylasında yaşayan 8 yaşındaki Gün Ahmet",
    73: "Denizli, 1956",
    76: "Dr. Hamdi Berkman’ın evi, Gazi Mustafa Kemal Bulvarı",
    121: "Denizli denince",
    125: "Bozkurt ilçesi: Hamidiye ve Mahmudiye köyleri",
    142: "Bedri Rahmi Eyüpoğlu, 1954",
    143: "Bedri Rahmi Eyüpoğlu: Denizli Destanı, 1954",
    144: "Meserret Kahvesi (şiir: Ramazan Kuzgun)",
    145: "Ramazan Kuzgun’dan bir Denizli şiiri",
    161: "Eski Denizli ve Meserret Oteli, yapay zekâ ile canlandırıldı",
    185: "Eski Denizli evleri: Ziya Yazıcı’nın fotoğrafları canlanıyor",
}


def fix(o):
    if isinstance(o, dict): return {k: fix(v) for k, v in o.items()}
    if isinstance(o, list): return [fix(v) for v in o]
    if isinstance(o, str):
        try: return o.encode("latin1").decode("utf8")
        except Exception: return o
    return o


def baslik(d):
    d = re.sub(r"@\[\d+:\d+:([^\]]+)\]", r"\1", d)
    d = re.sub(r"#\S+|www\.\S+|https?://\S+", "", d).strip()
    ilk = re.split(r"(?<=[.!?…])\s|\n", d)[0].strip(" .-–")
    if len(ilk) > 95:
        ilk = ilk[:95].rsplit(" ", 1)[0] + "…"
    if ilk.isupper():  # TAMAMI BÜYÜK: Türkçe kurallarla küçült
        ilk = ilk.replace("I", "ı").replace("İ", "i").lower()
    bas = ilk[:1]
    return ("İ" if bas == "i" else bas.upper()) + ilk[1:]


def main():
    z = zipfile.ZipFile(sys.argv[1])
    vv = fix(json.loads(z.read("this_profile's_activity_across_facebook/posts/videos.json")))["videos_v2"]
    boyut = {i.filename: i.file_size for i in z.infolist()}
    gorulen, secki = {}, []
    for k, v in enumerate(vv):
        if k in DISARIDA or boyut.get(v["uri"], 0) < 300_000:
            continue
        d = (v.get("description") or "").strip()
        anahtar = d[:60] or v["uri"]
        if anahtar in gorulen:  # aynı açıklamalı tekrarlar: en büyüğünü tut
            j = gorulen[anahtar]
            if boyut[v["uri"]] > boyut[secki[j]["uri"]]:
                secki[j].update(uri=v["uri"], k=k)
            continue
        b = ELLE.get(k) or (baslik(d) if d else "")
        if not b:
            continue  # açıklamasız ve elle adı konmamış: atla
        gorulen[anahtar] = len(secki)
        secki.append({"k": k, "uri": v["uri"], "id": Path(v["uri"]).stem, "baslik": b,
                      "aciklama": re.sub(r"@\[\d+:\d+:([^\]]+)\]", r"\1", d),
                      "tarih": datetime.date.fromtimestamp(v["creation_timestamp"]).isoformat()})
    for s in secki:
        s["mb"] = round(boyut[s["uri"]] / 1e6, 1)
    # daha önce işlenmiş YouTube kimliklerini ve yalnız YouTube'da olan videoları koru
    yol = ROOT / "data" / "videolar.json"
    eski = {v["id"]: v for v in json.loads(yol.read_text(encoding="utf-8"))} if yol.exists() else {}
    for s in secki:
        s["youtube"] = eski.get(s["id"], {}).get("youtube", "")
    yalniz_yt = [v for k, v in eski.items() if k.startswith("yt-")]
    yol.write_text(json.dumps(
        [{"id": s["id"], "baslik": s["baslik"], "aciklama": s["aciklama"], "tarih": s["tarih"], "youtube": s["youtube"]} for s in secki] + yalniz_yt,
        ensure_ascii=False, indent=1), encoding="utf-8")
    kanalda = [s for s in secki if s["youtube"]]
    secki = [s for s in secki if not s["youtube"]]
    E = lambda x: html.escape(x or "")
    satirlar = "".join(
        f"<tr><td>{i + 1}</td><td><code>{E(s['id'])}.mp4</code><br><small>{s['mb']} MB · {s['tarih']}</small></td>"
        f"<td><b>{E(s['baslik'])}</b><details><summary>Açıklama</summary><pre>{E(s['aciklama'] + chr(10) + chr(10) + 'Eski Denizli fotoğraf arşivi: https://eskidenizli.com')}</pre></details></td></tr>"
        for i, s in enumerate(secki))
    toplam = sum(s["mb"] for s in secki)
    Path(sys.argv[2]).write_text(f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Eski Denizli YouTube yükleme listesi</title><style>
body{{font:16px/1.5 system-ui,sans-serif;margin:0;padding:16px;background:#f6f1e6;color:#1f2630}}h1{{font-size:1.5rem}}
table{{border-collapse:collapse;width:100%;background:#fff}}td{{border-bottom:1px solid #ddd;padding:.6rem;vertical-align:top}}
code{{background:#eee;padding:.1em .3em;font-size:.95em}}pre{{white-space:pre-wrap;font:14px/1.4 system-ui;background:#f6f6f6;padding:.6rem}}small{{color:#666}}
</style></head><body><h1>Eski Denizli · YouTube’a yüklenecek {len(secki)} video</h1>
<p><b>Zaten kanalda olan {len(kanalda)} video bu listede yok:</b> {", ".join(E(s["baslik"]) for s in kanalda)}.</p>
<p>Toplam yaklaşık {round(toplam)} MB. Dosyalar Facebook arşivinin ikinci zip’inde, <code>this_profile's_activity_across_facebook/posts/media/videos/</code> klasöründe.
Dosya adını YouTube’da başlık olarak bırakabilirsiniz; siteye eklerken başlıkları ben düzenlerim. İsterseniz buradaki başlık ve açıklamayı kopyalayıp yapıştırın.</p>
<table>{satirlar}</table></body></html>""", encoding="utf-8")
    print(len(secki), "video,", round(toplam), "MB")


if __name__ == "__main__":
    main()
