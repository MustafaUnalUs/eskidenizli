"""eskidenizli.com: 'Tanıyor musunuz?' (açıklama bekleyen fotoğraflar) ve Denizli vekilleri sayfaları."""
import json


def build_taniyor(H):
    E, kare, MEDYA, nokta, L = H["E"], H["kare"], H["MEDYA"], H["nokta"], H["L"]
    bos = [(f, a) for a in H["ALB"] for f in a["foto"] if not f["a"]]
    (H["OUT"] / "veri" / "taniyor.json").write_text(
        json.dumps([[f["no"], f["id"], a["ad"]] for f, a in bos], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    gruplar = {}
    for f, a in bos:
        gruplar.setdefault(a["slug"], (a, []))[1].append(f)
    acilir = "".join(
        f'<details class="tn-album"><summary><b>{E(a["ad"])}</b><span>{len(F)} fotoğraf</span></summary>'
        f'<div class="album-sayfa">{"".join(kare(f, a) for f in F)}</div></details>'
        for a, F in sorted(gruplar.values(), key=lambda x: -len(x[1])))
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Dosya 09 · Katkı</p>
  <h1>Bunları <em>tanıyor musunuz?</em></h1>
  <p class="giris">Arşivdeki {nokta(len(bos))} fotoğrafın henüz açıklaması yok: yeri, yılı, içindekiler bilinmiyor. Birini tanırsanız fotoğrafa dokunun, numarasıyla bize yazın. Bilgiyi adınızla fotoğrafın altına ekleriz.</p>
  <p class="dugmeler"><a class="dugme dugme-wa" href="{L['whatsapp']}" rel="noopener" target="_blank">{H['WA_IC']}<span>WhatsApp’tan yazın</span></a></p>
</header>
<section class="bolum ust-yok">
  <h2 class="onyil-bas">Bugünün soruları</h2>
  <p class="kucuk">Her gün 12 yeni fotoğraf. Başka fotoğraflar için düğmeye basın.</p>
  <div class="album-sayfa" id="tn-gun" data-medya="{MEDYA}"></div>
  <p class="ortala"><button type="button" class="dugme dugme-cizgi" id="tn-baska">12 fotoğraf daha</button></p>
  <h2 class="onyil-bas">Albümlere göre</h2>
  {acilir}
</section>"""
    H["write"]("/taniyor-musunuz/", H["layout"]("/taniyor-musunuz/", "Tanıyor musunuz?", body,
                                                desc=f"Açıklaması olmayan {nokta(len(bos))} eski Denizli fotoğrafı. Yerini, yılını ya da içindekileri tanıyorsanız bize yazın.",
                                                cls="taniyor-s"))
    return len(bos)


def build_vekiller(H):
    p = H["DATA"] / "vekiller.json"
    if not p.exists():
        return 0
    E, MEDYA, nokta = H["E"], H["MEDYA"], H["nokta"]
    V = [v for v in json.loads(p.read_text(encoding="utf-8")) if v["ad"] or v["ozgecmis"]]
    kartlar = []
    for v in V:
        ara = " ".join([v["ad"], v["parti"], v["donem"], v["dogum_yeri"], v["ozgecmis"]])
        kartlar.append(f"""<li class="vk" data-ara="{E(ara)}">
  <details><summary>
    <img src="{MEDYA}/v/{v['id']}.jpg" alt="{E(v['ad'] or 'Milletvekili kartı')}" loading="lazy" width="{v['w']}" height="{v['h']}">
  </summary>
  <div class="vk-metin"><b>{E(v['ad'])}</b>{f" · {E(v['parti'])}" if v['parti'] else ""}<p>{E(v['ozgecmis'])}</p>{f"<p class=kucuk>Ölüm tarihi: {E(v['olum'])}</p>" if v['olum'] else ""}</div>
  </details></li>""")
    body = f"""<header class="sayfa-bas">
  <p class="dosya"><a href="/fotograflar/">Albüm</a> · Tarih, belge ve basın</p>
  <h1>Denizli’nin vekilleri, <em>1920–2020</em></h1>
  <p class="giris">Yüz yılda Denizli’yi Meclis’te temsil eden milletvekillerinin {nokta(len(kartlar))} kartı: fotoğrafı, partisi, doğum yeri, okulu, mesleği, dönemi. Ad, ilçe, parti ya da meslek yazarak arayın; karta dokununca yazılı hali açılır.</p>
  <form class="foto-ara" role="search" onsubmit="return false"><label for="vq">Vekillerde ara</label>
    <div><input id="vq" type="search" placeholder="Örn. Acıpayam, DP, avukat, IX. Dönem" autocomplete="off"></div></form>
  <p class="sayac" id="vsayac" aria-live="polite">{nokta(len(kartlar))} kart</p>
</header>
<section class="bolum ust-yok"><ol class="vk-liste" id="vliste">{"".join(kartlar)}</ol>
<p class="kucuk">Kartlar Eski Denizli sayfasında “Denizli’nin 100 yıllık tüm vekilleri ve özgeçmişleri 1920–2020” albümüyle paylaşıldı. Yazılı metinler kartlardan otomatik okunmuştur; küçük okuma hataları olabilir, asıl bilgi kartın kendisidir. Hata görürseniz yazın.</p></section>"""
    H["write"]("/vekiller/", H["layout"]("/vekiller/", "Denizli’nin vekilleri 1920–2020", body,
                                         desc="Denizli milletvekilleri 1920–2020: fotoğrafları, partileri, doğum yerleri, meslekleri ve dönemleri. Aranabilir arşiv.",
                                         cls="vekil-s"))
    return len(kartlar)
