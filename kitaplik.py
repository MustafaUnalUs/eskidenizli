"""eskidenizli.com: kitaplık (eski kitaplar ve belgeler, sayfa sayfa)."""
import json

KITAPLAR = [
    {"slug": "kucuk-denizli-tarihi", "ad": "Küçük Denizli Tarihi", "alt": "Yunanlılardan Osmanlılara, 1434 M. / 832 H.’ye kadar",
     "yazar": "F. Akçakoca Akça", "yil": "1945", "yayin": "Salih Kitapçıoğlu, Denizli · Birinci basım",
     "tanitim": ("İstiklal Savaşı’nın Denizlili kahramanlarından, Denizli milletvekili Fahri Akçakoca Akça’nın (1894–1955) "
                 "Denizli’nin adından ve yerinden başlayıp Laodikeia, Bizans, Selçuklu ve Osmanlı dönemlerine uzanan küçük tarih kitabı. "
                 "Eski Denizli sayfası için Mustafa Ünal tarafından taranmıştır."),
     "telif": "Yazar 1955’te öldüğü için eser, ölümünden 70 yıl sonra, 2026 itibarıyla kamu malıdır."},
]


def build(H):
    E, write, layout, MEDYA, nokta = H["E"], H["write"], H["layout"], H["MEDYA"], H["nokta"]
    kartlar = []
    for k in KITAPLAR:
        p = H["DATA"] / f"kitap-{k['slug']}.json"
        if not p.exists():
            continue
        S = json.loads(p.read_text(encoding="utf-8"))
        sozcuk = sum(len(" ".join(s["metin"]).split()) for s in S)
        icindekiler = "".join(f'<a href="#s{s["no"]}">{s["no"]}</a>' for s in S)
        sayfalar = "".join(f"""<section class="kt-sayfa" id="s{s['no']}">
  <figure><img src="{MEDYA}/kitap/{k['slug']}/{s['no']:02d}.jpg" alt="{E(k['ad'])}, sayfa {s['no']}" width="{s['w']}" height="{s['h']}" loading="{'eager' if s['no'] < 3 else 'lazy'}"><figcaption>Sayfa {s['no']} / {len(S)}</figcaption></figure>
  {f'<details class="kt-metin"><summary>Yazılı hali (otomatik okundu)</summary>{"".join(f"<p>{E(par)}</p>" for par in s["metin"])}</details>' if s["metin"] else ""}
</section>""" for s in S)
        body = f"""<header class="sayfa-bas">
  <p class="dosya"><a href="/kitaplik/">Kitaplık</a> · {E(k['yil'])}</p>
  <h1>{E(k['ad'])}</h1>
  <p class="giris"><b>{E(k['yazar'])}</b> · {E(k['alt'])} · {E(k['yayin'])}, {E(k['yil'])}.</p>
  <p>{E(k['tanitim'])}</p>
  <p class="kucuk">{len(S)} sayfa · yaklaşık {nokta(sozcuk)} sözcük. Sayfaların altındaki yazılı metinler taramadan otomatik okunmuştur, hatalar olabilir; asıl metin sayfanın görüntüsüdür. {E(k['telif'])}</p>
  <nav class="kt-icindekiler" aria-label="Sayfalar"><span>Sayfaya git:</span>{icindekiler}</nav>
</header>
<div class="kt-okuma">{sayfalar}</div>"""
        write(f"/kitaplik/{k['slug']}/", layout(f"/kitaplik/{k['slug']}/", f"{k['ad']} ({k['yil']})", body,
                                                 desc=f"{k['yazar']}, {k['ad']} ({k['yil']}). Sayfa sayfa tarama ve okunabilir metin. Eski Denizli kitaplığı.",
                                                 og=f"{H['ORIGIN']}{MEDYA}/kitap/{k['slug']}/01.jpg", cls="kitap-s"))
        kartlar.append(f'<a class="kt-kart" href="/kitaplik/{k["slug"]}/"><img src="{MEDYA}/kitap/{k["slug"]}/01.jpg" alt="" loading="lazy">'
                       f'<span><b>{E(k["ad"])}</b><small>{E(k["yazar"])} · {E(k["yil"])} · {len(S)} sayfa</small></span></a>')
    belge = [(a, n) for a in H["ALB"] for s, n in (("istiklal-harbi-gazetesi", "Gazete sayfaları"), ("l-illustration-1950", "Dergi sayısı"),
                                                    ("gazete-kupurleri", "Küpür ve ilanlar"), ("abdulhamid-albumleri", "Fotoğraf albümü"))
             if a["slug"] == s]
    belge_html = "".join(f'<a class="kt-kart" href="/fotograflar/{a["slug"]}/"><img src="{MEDYA}/k/{a["foto"][0]["id"]}.webp" alt="" loading="lazy">'
                         f'<span><b>{E(a["ad"])}</b><small>{E(n)} · {len(a["foto"])} görsel</small></span></a>' for a, n in belge)
    vp = H["DATA"] / "vekiller.json"
    if vp.exists():
        V = json.loads(vp.read_text(encoding="utf-8"))
        belge_html += (f'<a class="kt-kart" href="/vekiller/"><img src="{MEDYA}/v/{V[0]["id"]}.jpg" alt="" loading="lazy">'
                       f'<span><b>Denizli’nin vekilleri 1920–2020</b><small>{len(V)} özgeçmiş kartı, aranabilir</small></span></a>')
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Kitaplık</p>
  <h1>Eski Denizli <em>kitaplığı</em></h1>
  <p class="giris">Denizli üzerine eski kitaplar, gazeteler ve belgeler; sayfa sayfa, okunur ve aranabilir halde. Elinizde Denizli’yi anlatan eski bir kitap, dergi ya da gazete varsa taratıp ekleyelim.</p>
</header>
<section class="bolum ust-yok kitabimiz" id="kitabimiz"><div class="kapak-kutu"><button type="button" class="kitabimiz-kapak" data-buyut="/img/kitap-kapak-buyuk.jpg?v=1" data-no="Kitap kapağı" data-ad="Eski Denizli: Denizli’nin Ortak Hafızası" data-bilgi="Derleyen: Mustafa Ünal · Hazırlanıyor" aria-label="Kitap kapağını büyütün"><img src="/img/kitap-kapak.jpg?v=6" alt="Eski Denizli: Denizli’nin Ortak Hafızası kitabının kapağı" width="579" height="819" loading="lazy"></button><button type="button" class="arka-kapak-ac" data-buyut="/img/kitap-arka-kapak.jpg?v=1" data-no="Arka kapak" data-ad="Eski Denizli: Denizli’nin Ortak Hafızası · arka kapak" data-bilgi="Derleyen: Mustafa Ünal · Ücretsizdir, satılamaz">Arka kapağı görün</button></div>
<div><p class="dosya">Bizim kitabımız · Hazırlanıyor</p><h2>Eski Denizli: Denizli’nin Ortak Hafızası</h2><p>Eski Denizli arşivinden seçilmiş fotoğraflarla Denizli’nin albümü hazırlanıyor: meydanlar, çarşılar, okullar, Pamukkale, ilçeler, kaybolan yapılar ve devlet arşivinden belgeler; yıllarıyla, yerleriyle ve eski-yeni karşılaştırmalarıyla. Ücretsiz dağıtılacak. Derleyen: Mustafa Ünal.</p>
<p class="hazirlaniyor">Kitap üzerinde çalışma sürüyor; şimdilik yalnız tanıtımı yayımlanıyor. Çıktığında burada ve Eski Denizli sayfasında duyuracağız.</p>
<p class="dugmeler"><a class="dugme" href="/gonder/">Kitaba fotoğrafınızla katkıda bulunun</a></p></div></section>
<section class="bolum"><h2>Kitaplar</h2><div class="kt-liste">{"".join(kartlar)}</div></section>
<section class="bolum"><h2>Gazete, dergi ve belgeler</h2><div class="kt-liste">{belge_html}</div></section>"""
    write("/kitaplik/", layout("/kitaplik/", "Kitaplık", body,
                               desc="Eski Denizli kitaplığı: Küçük Denizli Tarihi (1945), İstiklal Harbi gazetesi, L’Illustration 1950, vekil kartları.",
                               cls="kitaplik-s"))
