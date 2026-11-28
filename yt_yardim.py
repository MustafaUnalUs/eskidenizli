"""eskidenizli.com/paylasim/youtube/: YouTube Studio'da başlık ve açıklama girerken kopyala-yapıştır yardımcısı.
Arama motorlarına kapalı, menüde yok."""
import json


def build(H):
    E = H["E"]
    p = H["DATA"] / "videolar.json"
    if not p.exists():
        return
    V = [v for v in json.loads(p.read_text(encoding="utf-8")) if not v["id"].startswith("yt-")]
    satirlar = []
    for v in V:
        aciklama = (v["aciklama"].strip() + "\n\n" if v["aciklama"].strip() else "") + \
            "Eski Denizli fotoğraf arşivi: https://eskidenizli.com\nFacebook: https://www.facebook.com/eskidenizli\n#eskidenizli #denizli"
        durum = '<span class="yt-var">Kanalda ✓</span>' if v.get("youtube") else ""
        satirlar.append(f"""<li class="yt" data-ara="{E(v['id'] + ' ' + v['baslik'])}">
  <p class="dosya">Dosya: <b>{E(v['id'])}.mp4</b> {durum}</p>
  <label>Başlık<textarea readonly rows="2">{E(v['baslik'][:100])}</textarea></label>
  <button type="button" class="dugme dugme-cizgi" data-kopya="0">Başlığı kopyala</button>
  <label>Açıklama<textarea readonly rows="5">{E(aciklama)}</textarea></label>
  <button type="button" class="dugme dugme-cizgi" data-kopya="1">Açıklamayı kopyala</button>
</li>""")
    body = f"""<header class="sayfa-bas">
  <p class="dosya"><a href="/paylasim/">Yönetici</a> · YouTube</p>
  <h1>YouTube <em>başlık ve açıklamaları</em></h1>
  <p class="giris">YouTube Studio’da videonun dosya adındaki numarayı aşağıya yazın; başlığı ve açıklamayı kopyalayıp yapıştırın. Başlıklar YouTube sınırı olan 100 karakteri geçmez.</p>
  <form class="foto-ara" onsubmit="return false"><label for="ytq">Dosya numarası ya da başlık</label><div><input id="ytq" type="search" inputmode="numeric" placeholder="Örn. 968577330776476" autocomplete="off"></div></form>
</header>
<section class="bolum ust-yok"><ol class="yt-liste" id="ytliste">{"".join(satirlar)}</ol></section>"""
    H["write"]("/paylasim/youtube/", H["layout"]("/paylasim/youtube/", "YouTube yardımcısı", body, desc="Yönetici sayfası.",
                                                 cls="yt-s", ek_bas='<meta name="robots" content="noindex, nofollow">'))
    H["PAGES"].remove("/paylasim/youtube/")
