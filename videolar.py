"""eskidenizli.com/videolar/: Eski Denizli YouTube kanalındaki videolar.

data/videolar.json içinde 'youtube' kimliği dolu olanlar gösterilir. Oynatıcı yalnızca dokununca yüklenir
(youtube-nocookie), böylece sayfa hafif kalır ve ziyaretçi izlemeden YouTube'a veri gitmez.
"""
import json

KANAL = "https://www.youtube.com/@eskidenizli"


def build(H):
    E, nokta = H["E"], H["nokta"]
    p = H["DATA"] / "videolar.json"
    V = [v for v in json.loads(p.read_text(encoding="utf-8")) if v.get("youtube")] if p.exists() else []
    if not V:
        return
    V.sort(key=lambda v: v["tarih"])
    kartlar = "".join(f"""<figure class="vd">
  <button type="button" class="vd-oynat" data-yt="{E(v['youtube'])}" aria-label="Oynat: {E(v['baslik'])}">
    <img src="https://i.ytimg.com/vi/{E(v['youtube'])}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360"><span class="vd-ok" aria-hidden="true">▶</span>
  </button>
  <figcaption><b>{E(v['baslik'])}</b>{f'<details><summary>Açıklama</summary><p>{E(v["aciklama"])}</p></details>' if v['aciklama'] and v['aciklama'][:40] not in v['baslik'] else ''}
  <a class="kucuk" href="https://www.youtube.com/watch?v={E(v['youtube'])}" rel="noopener">YouTube’da aç</a></figcaption>
</figure>""" for v in V)
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Dosya 11 · Videolar</p>
  <h1>Hareketli <em>hatıralar</em></h1>
  <p class="giris">Eski Denizli YouTube kanalından {nokta(len(V))} video: eski görüntüler, fotoğraf derlemeleri ve hatıralar. Yeni videolar ekleniyor; videoya dokununca oynar.</p>
  <p class="dugmeler"><a class="dugme" href="{KANAL}" rel="noopener">YouTube kanalına abone olun</a></p>
</header>
<section class="bolum ust-yok"><div class="vd-liste">{kartlar}</div></section>"""
    H["write"]("/videolar/", H["layout"]("/videolar/", "Videolar", body,
                                         desc="Eski Denizli videoları: eski Denizli ve Pamukkale tanıtım filmleri, 1976 depremi, fotoğraf derlemeleri.",
                                         cls="video-s"))
