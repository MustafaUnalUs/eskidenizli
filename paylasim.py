"""eskidenizli.com/paylasim/: yöneticinin haftalık Facebook paylaşım planı (arama motorlarına kapalı, menüde yok)."""
import json
from datetime import date


def build(H):
    E, MEDYA = H["E"], H["MEDYA"]
    p = H["DATA"] / "paylasim-plani.json"
    if not p.exists():
        return
    P = json.loads(p.read_text(encoding="utf-8"))
    GUN = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
    haftalar = {}
    for x in P:
        d = date.fromisoformat(x["tarih"])
        pzt = date.fromordinal(d.toordinal() - d.weekday())
        haftalar.setdefault(pzt.isoformat(), []).append((d, x))
    bloklar = []
    for i, (pzt, xs) in enumerate(sorted(haftalar.items())):
        kartlar = "".join(f"""<li class="pl-kart" data-tarih="{x['tarih']}">
  <img src="{MEDYA}/kart/{x['no']}.jpg" alt="Paylaşım kartı, fotoğraf {x['no']}" loading="lazy" width="1080" height="1080">
  <div><p class="dosya">{GUN[d.weekday()]} · {d.day}.{d.month:02d}.{d.year} · {'Tanıyor musunuz?' if x['tur'] == 'taniyor' else 'Arşivden'}</p>
  <textarea readonly rows="7">{E(x['metin'])}</textarea>
  <p class="dugmeler"><button type="button" class="dugme" data-paylas="{MEDYA}/kart/{x['no']}.jpg">Paylaş</button>
    <button type="button" class="dugme dugme-cizgi" data-metin>Metni kopyala</button>
    <a class="dugme dugme-cizgi" href="{MEDYA}/kart/{x['no']}.jpg" download="eskidenizli-{x['no']}.jpg">Görseli indir</a></p></div>
</li>""" for d, x in xs)
        bloklar.append(f'<section class="pl-hafta" data-hafta="{pzt}"><h2>{i + 1}. hafta · {date.fromisoformat(pzt).day}.{date.fromisoformat(pzt).month:02d}.{date.fromisoformat(pzt).year}</h2><ul>{kartlar}</ul></section>')
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Yönetici · Paylaşım planı</p>
  <h1>Haftalık <em>Facebook</em> paylaşımları</h1>
  <p class="giris">Her hafta 3 paylaşım: pazartesi ve cuma “Tanıyor musunuz?”, çarşamba “Arşivden”. <b>Paylaş</b> düğmesi metni panoya kopyalar ve görseli telefonun paylaşım menüsüyle açar; Facebook’u seçin, metni yapıştırın. Bu sayfa arama motorlarına kapalıdır.</p>
  <p class="kucuk">Gelen yorumlardaki bilgileri “No. ….: bilgi – gönderen” biçiminde iletin; arşive işlenir.</p>
  <p class="dugmeler"><a class="dugme dugme-cizgi" href="{MEDYA}/afis/eski-denizli-afis.pdf" download>QR kodlu afiş (A4, PDF)</a>
    <a class="dugme dugme-cizgi" href="{MEDYA}/kitap-pdf/eski-denizli-albumu-taslak.pdf?v=2" download>Fotoğraf kitabımız “Bir Şehrin Albümü” (PDF, 25 MB)</a>
    <a class="dugme dugme-cizgi" href="/paylasim/youtube/">YouTube başlık ve açıklamaları</a></p>
</header>
<section class="bolum ust-yok pl">{"".join(bloklar)}</section>"""
    H["write"]("/paylasim/", H["layout"]("/paylasim/", "Paylaşım planı", body, desc="Yönetici sayfası.", cls="paylasim-s", ek_bas='<meta name="robots" content="noindex, nofollow">'))
    H["PAGES"].remove("/paylasim/")
