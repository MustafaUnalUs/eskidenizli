"""eskidenizli.com: kitaplık (eski kitaplar ve belgeler, sayfa sayfa)."""
import json

KITAPLAR = [
    {"slug": "kucuk-denizli-tarihi", "ad": "Küçük Denizli Tarihi", "alt": "Yunanlılardan Osmanlılara, 1434 M. / 832 H.’ye kadar",
     "yazar": "F. Akçakoca Akça", "yil": "1945", "yayin": "Salih Kitapçıoğlu, Denizli · Birinci basım",
     "tanitim": ("İstiklal Savaşı’nın Denizlili kahramanlarından, Denizli milletvekili Fahri Akçakoca Akça’nın (1894–1955) "
                 "Denizli’nin adından ve yerinden başlayıp Laodikeia, Bizans, Selçuklu ve Osmanlı dönemlerine uzanan küçük tarih kitabı. "
                 "Eski Denizli sayfası için Mustafa Ünal tarafından taranmıştır."),
     "telif": "Yazar 1955’te öldüğü için eser, ölümünden 70 yıl sonra, 2026 itibarıyla kamu malıdır."},
    {"slug": "denizli-heyeti-milliyesi", "ad": "Milli Mücadelede Denizli Heyet-i Milliyesi", "alt": "Aydın cephesinin kurucusu",
     "yazar": "Dr. Lütfü Müftüler", "yil": "1947", "yayin": "Türkdili Basımevi, Balıkesir",
     "tanitim": ("İzmir’in işgalinden sonra Denizli’nin ayaklanmasını ve Müftü Ahmet Hulusi Efendi’nin başkanlığında kurulan Heyet-i Milliye’yi, "
                 "o günlere tanık olan yazarın kaleminden anlatan 32 sayfalık kitapçık: 16 Mayıs 1919 mitingi, heyetin şubeleri ve üyeleri, "
                 "Sivas Kongresi’ne giden Denizli temsilcileri ve dönemin belgeleri."),
     "telif": "Kitapçığın PDF’i de indirilebilir. Hak sahibi olduğunuzu düşünüyorsanız Künye sayfasından bize yazın.",
     "pdf": "/kitap/Denizli_heyeti_milliyesi.pdf", "metinsiz": "18–26. sayfaların yazılı hali eklenmemiştir; bu sayfalar yalnız görüntü olarak durmaktadır."},
]


YAYIN = "https://mustafaunal.tr"
YAYINLAR = [
    ("bana-koyunu-anlat", "Bana Köyünü Anlat", "Sabit Kızılhan · Editör: Mustafa Ünal", "Sözlü tarih",
     "Acıpayam köylerinde yaşamış ve yaşayan insanların ağzından, kendi cümleleriyle: yoksulluğun, emeğin, geleneğin ve değişimin izini süren bir sözlü tarih.", True),
    ("kelekcide-yasamak", "Kelekçi’de Yaşamak", "Dr. Oktar Öner · Yayına hazırlayan: Mustafa Ünal", "Hatıra kitabı",
     "Kelekçi kasabasına dair köşe yazıları, el yazması mektuplar ve fotoğraflardan derlenen bir hafıza kitabı; Oktar Öner’in vasiyeti üzerine yayına hazırlandı.", True),
    ("icimde-kalan-cocuk", "İçimde Kalan Çocuk", "Mustafa Ünal · US’lu Anlatılar I", "Anı",
     "Çocukluğun saf pusulasından vicdana uzanan ilk on dört yıl.", False),
    ("karanlik-odada-yedi-ay", "Karanlık Odada Yedi Ay", "Mustafa Ünal · US’lu Anlatılar II", "Anı",
     "1990’da Ankara-Akyurt’ta geçen yedi ay ve otuz beş yıl sonra yeniden açılan bir hayat.", False),
    ("uslu-dusler", "US’lu Düşler", "Mustafa Ünal · US’lu Anlatılar III", "Kısa yazılar",
     "Aç, oku, bitir: zihni dürtmeyi sürdüren küçük bir beyin jimnastiği.", False),
    ("adi-konmamis-islere-don-bicen-adam", "Adı Konmamış İşlere Don Biçen Adam", "Mustafa Ünal · US’lu Anlatılar IV", "Hazırlanıyor",
     "GAMEKS’in kuruluşundan internet, e-ticaret ve tarıma: denenen, sürdürülen ve yarım kalan işlerin birinci elden anlatısı.", False, 6),
    ("gonul-dostu", "Gönül Dostu: Sabit Kızılhan ile Yol Yürümek", "Mustafa Ünal · US’lu Anlatılar V", "Hazırlanıyor",
     "Sabit Kızılhan’ın kültürel miras ve memleket için yürüttüğü gönüllü çalışmaları, yıllarca yanında yürüyen Mustafa Ünal’ın tanıklığıyla anlatıyor.", False, 6),
    ("uslu-dimag", "US’lu Dimağ", "Mustafa Ünal · US’lu Anlatılar VI", "Hazırlanıyor",
     "Davranıştan zamana, güvenden vedaya uzanan doksan kısa öğreti; yaşadıkça biçimlenen düşüncelerin kaydı.", False, 6),
]


def yayinlar_html(E):
    def kart(slug, ad, kim, tur, metin, buyuk, kapak_surumu=None):
        u = f"{YAYIN}/kitaplar/{slug}/"
        kapak = (f"{YAYIN}/img/kapak/{slug}.webp?v={kapak_surumu}" if kapak_surumu
                 else f"/img/yayin/{slug}.webp?v=1")
        dugme = "Kitabı tanı →" if kapak_surumu else "Oku, dinle, indir →"
        return (f'<article class="yy-kart{" yy-buyuk" if buyuk else ""}"><a class="yy-kapak" href="{u}" rel="noopener" tabindex="-1" aria-hidden="true">'
                f'<img src="{kapak}" alt="" loading="lazy" width="400" height="620"></a>'
                f'<div class="yy-yazi"><p class="yy-tur">{E(tur)}</p><h3><a href="{u}" rel="noopener">{E(ad)}</a></h3><p class="yy-kim">{E(kim)}</p>'
                f'<p>{E(metin)}</p><p class="yy-git"><a href="{u}" rel="noopener">{E(dugme)}</a></p></div></article>')
    yerel = "".join(kart(*x) for x in YAYINLAR if x[5])
    seri = "".join(kart(*x) for x in YAYINLAR if not x[5])
    return f"""<section class="bolum yayinlar" id="yayinlarimiz" aria-labelledby="yy-b">
  <div class="yy-bas"><p class="dosya">Bizim yayınlarımız</p><h2 id="yy-b">Mustafa Ünal’ın kitapları</h2>
  <h3 class="yy-ara" id="kurucumuz">Kurucumuz Mustafa Ünal kimdir?</h3>
  <p class="yy-bio">Eski Denizli’nin kurucusu Mustafa Ünal, 1969’da Tavas’ın Balkıca köyünde doğdu. Çocukluğu Hisar, Alcı ve Kelekçi’de geçti; öğrencilik yıllarında Denizli’de Vakıflar Öğrenci Yurdu’nda kaldı. 1990’ların başında Ankara’nın Akyurt ilçesinde bir kuluçkahane için yazılım geliştirdi, ardından GAMEKS’i kurdu. 2004’te Acıpayam.com’u, 2014’te Eski Denizli’yi kurdu. Bu iki çalışmada, yöreyi yaşayanların fotoğraflarını, belgelerini ve kendi sesleriyle anlattıkları hatıraları bir araya getiriyor.</p>
  <p class="yy-bio"><strong>“Us” onun için ne demek?</strong> Ünal, “us”u merak etmek, alışılmış cevapları sorgulamak, yanıldığını ve bilmediğini kabul edebilmek olarak anlatıyor. Bunları yaparken vicdanı gözden kaçırmamayı önemsiyor. Çocuklarına kendi doğrularını ezberletmek yerine, yaşadıklarını ve yanılgılarını da anlatarak kendi fikirlerini kurmalarına alan bırakmak istiyor. <a href="{YAYIN}/kitaplar/icimde-kalan-cocuk/bolum/03/" rel="noopener">“US Nedir?” bölümünü okuyun →</a></p>
  <p class="yy-bio"><strong>Kitapları neden yazdı?</strong> <em>İçimde Kalan Çocuk</em>’ta bir orman lojmanını, okul yollarını ve bir yurttaki hayatı hatırlarken, merakının ve adalet duygusunun nereden geldiğine bakıyor. <em>Karanlık Odada Yedi Ay</em>, eski disketlerden çıkardığı gençlik yazılımını yıllar sonra yeniden açınca doğdu. Geri gelen yalnız program değildi; onu yazdığı odanın sesi ve o günlerin çalışma hayatı da geri geldi. <em>US’lu Düşler</em> ise yapay zekâyla sohbetlerden doğdu. Bu kez gerçek anıları kurmacayla yan yana getirerek insan hafızası, makine belleği ve gerçeklik üzerine sorular soruyor. <a href="{YAYIN}/kitaplar/karanlik-odada-yedi-ay/bolum/01/" rel="noopener">Karanlık Odada Yedi Ay’ın önsözü</a> · <a href="{YAYIN}/kitaplar/uslu-dusler/bolum/23/" rel="noopener">US’lu Düşler’in yazar notu</a></p>
  <p class="yy-bio">Hazırlanan üç kitap, bu anlatının başka yönlerini açıyor: <em>Adı Konmamış İşlere Don Biçen Adam</em> denenen ve yarım kalan işleri de kapsayan bir çalışma hayatı; <em>Gönül Dostu</em> Sabit Kızılhan’la dostluğun ve birlikte yürütülen gönüllü işlerin tanıklığı; <em>US’lu Dimağ</em> ise yıllar içinde oluşan düşünceler üzerine doksan kısa metin. Başkalarının hatıralarını da aynı özenle kayda geçirmeye çalışıyor: Sabit Kızılhan’ın <em>Bana Köyünü Anlat</em> kitabının editörlüğünü yaptı, Dr. Oktar Öner’in <em>Kelekçi’de Yaşamak</em> kitabını yayına hazırladı.</p>
  <p class="yy-bio"><strong>Fotoğraf, çevre ve yerel kültür.</strong> Yıllar boyunca Gireniz’in doğasını ve Acıpayam köylerinin gündelik hayatını fotoğrafladı. Dalaman Çayı’nın kirliliği ve Zeytin Yaylası’nın suyunun korunması için yürütülen yerel çevre çalışmalarına katıldı. <em>Memleket Kokusu</em> kanalında ise köy belgesellerini, yerel geleneklere dair kayıtları ve şiirlerini paylaşıyor. <a href="{YAYIN}/#fotograflar" rel="noopener">Fotoğraf seçkisi</a> · <a href="{YAYIN}/#doga" rel="noopener">Doğa ve çevre çalışmaları</a></p>
  <p class="yy-bio"><a href="{YAYIN}/#hakkimda" rel="noopener">Mustafa Ünal hakkında daha fazla →</a></p>
  <p>Eski Denizli’yi hazırlayan Mustafa Ünal’ın yazdığı ve yayına hazırladığı kitaplar. Yayımlanmış kitaplar ücretsiz okunabilir ve PDF olarak indirilebilir; sesli sürümü bulunan kitaplar ayrıca dinlenebilir. Hazırlanan kitapların tanıtımlarını da burada bulabilirsiniz.</p></div>
  <h3 class="yy-ara">Denizli’nin hafızası</h3>
  <div class="yy-liste yy-iki"><article class="yy-kart yy-buyuk" id="yayin-hatirla-ey-denizli"><a class="yy-kapak" href="/kitaplik/#hatirla-ey-denizli" tabindex="-1" aria-hidden="true"><img src="/img/hatirla-ey-denizli-on.webp?v=20261224" alt="Hatırla Ey Denizli kitabının yeni kapağı" loading="lazy" width="1029" height="1600"></a>
  <div class="yy-yazi"><p class="yy-tur" style="color:#27834e;font-weight:700">Araştırma kitabı · YAYINDA</p><h3><a href="/kitaplik/#hatirla-ey-denizli">Hatırla Ey Denizli</a></h3><p class="yy-kim">Yayına hazırlayan: Mustafa Ünal</p><p>Denizli’nin ortak hafızası; 29 bölüm, 713 sayfa. Fotoğraflar, belgeler ve araştırmalarla hazırlanan canlı kitap. Son güncelleme: 27 Aralık 2026.</p><p class="yy-git"><a href="/kitaplik/#hatirla-ey-denizli">Kitabı oku ve indir →</a></p></div></article></div>
  <h3 class="yy-ara">Acıpayam’ın hafızası</h3>
  <div class="yy-liste yy-iki">{yerel}</div>
  <h3 class="yy-ara">US’lu Anlatılar · Altı kitaplık seri</h3>
  <div class="yy-liste">{seri}</div>
  <p class="dugmeler"><a class="dugme" href="{YAYIN}/#kitaplar" rel="noopener">Bütün kitaplar mustafaunal.tr’de</a></p>
</section>"""


def ana_yayinlar_html():
    """Ana sayfadaki tek Kitaplık bölümü: araştırma kitabı, fotoğraf albümü ve kitap listesi yan yana."""
    return """<section class="ana-blok ana-kitaplik" id="mustafa-unal-kitaplari" aria-labelledby="ana-yayinlar-baslik">
  <div class="ar-ana-bas"><h2 id="ana-yayinlar-baslik">Kitaplık</h2><a href="/kitaplik/">Kitaplığın hepsi →</a></div>
  <p class="ak-giris">Mustafa Ünal’ın kitapları ve hazırlanan çalışmalar. Yayımlanan kitapların tamamı ücretsiz: PDF olarak indirin veya sesli kitap olarak dinleyin.</p>
  <div class="ak-izgara">
    <article class="ak-kart" id="ana-hatirla-sevgili-denizli">
      <a class="ak-kapak" href="/kitaplik/#hatirla-ey-denizli" tabindex="-1" aria-hidden="true"><img src="/img/hatirla-ey-denizli-on.webp?v=20261224" alt="" width="1029" height="1600" loading="lazy"></a>
      <div class="ak-yazi"><p class="dosya" style="color:#27834e;font-weight:700">Araştırma kitabı · YAYINDA</p>
        <h3 lang="tr"><a href="/kitaplik/#hatirla-ey-denizli">Hatırla Ey Denizli</a></h3>
        <p>29 bölüm, 713 sayfa. Denizli’nin ortak hafızası güncellenen dijital sürümüyle ücretsiz okunabilir.</p>
        <p class="ak-git"><a href="/kitaplik/#hatirla-ey-denizli">Kitabı okuyun →</a></p></div>
    </article>
    <article class="ak-kart" id="ana-sahsiyetler">
      <a class="ak-kapak" href="/kitaplik/#denizlinin-iz-birakan-sahsiyetleri" tabindex="-1" aria-hidden="true"><img src="/img/sahsiyetler-on-20261229.webp" alt="" width="1085" height="1531" loading="lazy"></a>
      <div class="ak-yazi"><p class="dosya">Araştırma kitabı · Hazırlanıyor</p><h3 lang="tr"><a href="/kitaplik/#denizlinin-iz-birakan-sahsiyetleri">Denizli’nin İz Bırakan Şahsiyetleri</a></h3>
      <p>Bir şehrin insan hafızası. Mustafa Ünal’ın hazırladığı bağımsız, canlı kitap.</p><p class="ak-git"><a href="/kitaplik/#denizlinin-iz-birakan-sahsiyetleri">Kapaklar ve tanıtım →</a></p></div>
    </article>
    <article class="ak-kart" id="ana-ortak-hafiza">
      <button type="button" class="ak-kapak" data-buyut="/img/kitap-kapak-buyuk.jpg?v=1" data-no="Albüm kapağı" data-ad="Eski Denizli: Denizli’nin Ortak Hafızası" data-bilgi="Derleyen: Mustafa Ünal · Hazırlanıyor" aria-label="Albüm kapağını büyütün"><img src="/img/kitap-kapak.jpg?v=6" alt="Eski Denizli: Denizli’nin Ortak Hafızası albümünün kapağı" width="579" height="819" loading="lazy"></button>
      <div class="ak-yazi"><p class="dosya">Fotoğraf albümü · Hazırlanıyor</p>
        <h3 lang="tr"><a href="/kitaplik/#kitabimiz">Eski Denizli: Denizli’nin Ortak Hafızası</a></h3>
        <p>Arşivden seçilmiş fotoğraflarla Denizli’nin albümü. Derleyen: Mustafa Ünal.</p>
        <p class="ak-git"><a href="/kitaplik/#kitabimiz">Albüm hakkında</a></p></div>
    </article>
    <article class="ak-kart">
      <a class="ak-kapak ak-portre" href="/kitaplik/#yayinlarimiz" tabindex="-1" aria-hidden="true"><img src="/img/yayin/mustafa-unal-portre.webp?v=1" alt="" width="520" height="520" loading="lazy"></a>
      <div class="ak-yazi"><p class="dosya">Yayınlar</p>
        <h3><a href="/kitaplik/#yayinlarimiz">Mustafa Ünal’ın kitapları</a></h3>
        <p>Okumaya açık kitaplar ve hazırlık aşamasındaki çalışmalar.</p>
        <p class="ak-git"><a href="/kitaplik/#yayinlarimiz">Kitap listesi</a></p></div>
    </article>
  </div>
</section>"""


def hatirla_tanitim(english=False):
    """Digital release: full downloadable PDF and same-site inline reading."""
    title = "Hatırla Ey Denizli"
    if english:
        label = "RESEARCH BOOK · AVAILABLE NOW"
        subtitle = "Research files on Denizli"
        credit = "Prepared for publication by Mustafa Ünal"
        summary = "Twenty-nine research chapters bring together the photographs, documents and testimonies of Eski Denizli. From old neighbourhoods and schools to factories, transport and vanished buildings, the 713-page Turkish digital edition includes chapter sources, a chronology and indexes of people, places, images and institutions."
        state = "First published 24 December 2026 · Updated 27 December 2026 · 29 chapters · 713 pages · 17 × 24 cm · Free of charge (Turkish)."
        history = "Release history: 24 December 2026 — 721 pages · 25 December 2026 — 725 pages · 26 December 2026 — 527 pages (layout, typography, back cover, foreword, afterword, acknowledgements, portrait and indexes updated) · 27 December 2026 — 677 pages (new research, image curation, acknowledgements and updated indexes) · 27 December 2026 — 688 pages (expanded shrine research, Eskiköy, acknowledgements and updated indexes) · 27 December 2026 — 713 pages (historic markets, chronology and four indexes). A living digital book until the first printed edition."
        caption = "Cover: Lise Caddesi, Çatalçeşme, 1965–1966. Türkay Arkadaş archive; the boy at right is Türkay Arkadaş, an Eski Denizli editor."
        cover, back, read, download, full, research, film = "Front cover", "Back cover", "Read online", "Download web PDF (62 MB)", "Download full-quality PDF (146 MB)", "Explore research files", "Watch the 30-second introduction"
        research_url = "/en/research/"
    else:
        label = "ARAŞTIRMA KİTABI · YAYINDA"
        subtitle = "Denizli üzerine araştırma dosyaları"
        credit = "Yayına hazırlayan: Mustafa Ünal"
        summary = "Eski Denizli’de yayımlanan araştırmalar, fotoğraflar, belgeler ve tanıklıklar 29 bölüm, 713 sayfalık bir kitapta toplandı. Kaleiçi’nden eski mahallelere, okullardan fabrikalara, ulaşım tarihinden kaybolan yapılara kadar şehrimizin hafızası; kaynakçalar, kronoloji ve kişi, yer, görsel, kurum ve işletme dizinleriyle birlikte."
        state = "İlk yayın 24 Aralık 2026 · Güncelleme 27 Aralık 2026 · 29 bölüm · 713 sayfa · 17 × 24 cm · Ücretsiz."
        history = "Sürüm geçmişi: 24.12.2026 — 721 sayfa · 25.12.2026 — 725 sayfa · 26.12.2026 — 527 sayfa (yeni mizanpaj, tipografi, arka kapak, önsöz, sonsöz, teşekkür, portre ve dizinler) · 27.12.2026 — 677 sayfa (esnaf, kebap, türbe, özgün görsel seçkisi ve teşekkür; dizinler güncellendi) · 27.12.2026 — 688 sayfa (türbe araştırması, Eskiköy Müderris Süleyman Efendi, teşekkür ve dizinler) · 27.12.2026 — 713 sayfa (tarihî pazarlar, kronoloji ve dört dizin). Birinci baskıya kadar canlı dijital kitap."
        caption = "Kapak fotoğrafı: Lise Caddesi, Çatalçeşme, 1965–1966. Türkay Arkadaş arşivi (No. 0635); sağdaki çocuk Eski Denizli editörü Türkay Arkadaş’ın kendisi."
        cover, back, read, download, full, research, film = "Ön kapak", "Arka kapak", "Çevrimiçi oku", "Web PDF indir (62 MB)", "Tam kalite PDF indir (146 MB)", "Araştırma dosyaları", "30 saniyelik sesli tanıtım"
        research_url = "/arastirma/"
    return f"""<div id="hatirla-sevgili-denizli" aria-hidden="true"></div>
<section class="bolum kitabimiz" id="hatirla-ey-denizli" aria-labelledby="hatirla-baslik">
<div class="kapak-kutu" style="display:grid;grid-template-columns:minmax(0,1fr);gap:1rem;align-content:start">
<figure style="margin:0">
<a class="kitabimiz-kapak" href="/img/hatirla-ey-denizli-3b.webp?v=20261224" aria-label="{title} · {cover}"><img src="/img/hatirla-ey-denizli-3b.webp?v=20261224" alt="{title} · {cover}" width="1440" height="1440" loading="lazy" style="width:100%;height:auto;border-radius:.4rem"></a>
</figure>
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.6rem">
<figure style="margin:0"><a href="/img/hatirla-ey-denizli-on.webp?v=20261224"><img src="/img/hatirla-ey-denizli-on.webp?v=20261224" alt="{title} · {cover}" width="1029" height="1600" loading="lazy" style="width:100%;height:auto"></a><figcaption style="font-size:.8rem;color:var(--soluk)">{cover}</figcaption></figure>
<figure style="margin:0"><a href="/img/hatirla-ey-denizli-arka-20261227-713.png"><img src="/img/hatirla-ey-denizli-arka-20261227-713.png" alt="{title} · {back}" width="1253" height="1769" loading="lazy" style="width:100%;height:auto"></a><figcaption style="font-size:.8rem;color:var(--soluk)"><a href="/img/hatirla-ey-denizli-arka-20261227-713.png">{back}</a></figcaption></figure>
</div>
<p style="font-size:.82rem;line-height:1.45;color:var(--soluk);margin:0">{caption}</p>
</div><div><p class="dosya" style="color:#27834e;font-weight:700">{label}</p><h2 id="hatirla-baslik" lang="tr">{title}</h2>
<p><strong>{subtitle}</strong><br>{credit}</p>
<p>{summary}</p><p style="font-weight:700;color:#27834e">{state}</p>
<p style="font-size:.88rem">{history}</p>
<p class="dugmeler" style="display:flex;flex-wrap:wrap;gap:.65rem"><a class="dugme" href="/api/kitap-hatirla?v=20261227-713" target="_blank" rel="noopener">{read}</a><a class="dugme dugme-cizgi" href="https://mustafaunal.tr/kitaplar/hatirla-ey-denizli/ara/">{("Search the book (Turkish)" if english else "Kitabın tamamında ara")}</a><a class="dugme dugme-cizgi" href="/api/kitap-hatirla?download=web&amp;v=20261227-713">{download}</a><a class="dugme dugme-cizgi" href="/api/kitap-hatirla?download=full&amp;v=20261227-713">{full}</a></p>
<div style="margin:1rem 0;max-width:48rem"><h3 lang="tr" style="font-size:1.1rem;margin-bottom:.45rem">{film}</h3><video controls playsinline preload="metadata" poster="/img/hatirla-ey-denizli-3b.webp?v=20261224" width="1280" height="720" style="width:100%;height:auto;background:#171b1c;border-radius:.4rem" aria-label="{film}"><source src="/filmler/hatirla-ey-denizli-tanitim.mp4" type="video/mp4"></video></div>
<p><a href="{research_url}">{research} →</a></p>
</div></section>"""


def sahsiyet_tanitim(english=False):
    """Independent book announcement only; no PDF or text is published."""
    if english:
        return """<section class="bolum kitabimiz" id="denizlinin-iz-birakan-sahsiyetleri"><div><div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.7rem;align-items:start"><figure style="margin:0"><a href="/img/sahsiyetler-on-20261229.webp"><img src="/img/sahsiyetler-on-20261229.webp" alt="Denizli’nin İz Bırakan Şahsiyetleri ön kapak" width="1085" height="1531" loading="lazy" style="display:block;width:100%;height:auto;border-radius:.3rem"></a><figcaption>Front cover</figcaption></figure><figure style="margin:0"><a href="/img/sahsiyetler-arka-20261229.webp"><img src="/img/sahsiyetler-arka-20261229.webp" alt="Denizli’nin İz Bırakan Şahsiyetleri arka kapak" width="1085" height="1531" loading="lazy" style="display:block;width:100%;height:auto;border-radius:.3rem"></a><figcaption>Back cover</figcaption></figure></div></div><div><p class="dosya">RESEARCH BOOK · IN PREPARATION</p><h2 lang="tr">Denizli’nin İz Bırakan Şahsiyetleri</h2><p><b>Mustafa Ünal</b> · A city’s human memory</p><p>Biographical stories of people who left their mark on Denizli, from antiquity to today, with photographs, documentary sources and local testimony. A companion to Hatırla Ey Denizli.</p><p><b>In preparation. Not yet published.</b> A living digital book until the first printed edition; the selection will grow as new names are verified. Current selection: 259 people.</p><section aria-label="30-second narrated introduction (Turkish)" style="margin:1.2rem auto;max-width:440px"><h3 style="margin:0 0 .65rem;font-size:1.1rem">30-second narrated introduction (Turkish)</h3><video controls playsinline preload="none" width="1080" height="1920" poster="/img/sahsiyetler-on-20261229.webp" style="display:block;width:100%;height:auto;max-height:76vh;object-fit:contain;background:#101a20;border-radius:.35rem" aria-label="Denizli’nin İz Bırakan Şahsiyetleri tanıtım videosu"><source src="/filmler/denizli-sahsiyetleri-tanitim-20261229.mp4" type="video/mp4">Tarayıcınız video oynatmayı desteklemiyor.</video></section></div></section>"""
    return """<section class="bolum kitabimiz" id="denizlinin-iz-birakan-sahsiyetleri" aria-labelledby="sahsiyet-baslik"><div><div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.7rem;align-items:start"><figure style="margin:0"><a href="/img/sahsiyetler-on-20261229.webp"><img src="/img/sahsiyetler-on-20261229.webp" alt="Denizli’nin İz Bırakan Şahsiyetleri ön kapak" width="1085" height="1531" loading="lazy" style="display:block;width:100%;height:auto;border-radius:.3rem"></a><figcaption>Ön kapak</figcaption></figure><figure style="margin:0"><a href="/img/sahsiyetler-arka-20261229.webp"><img src="/img/sahsiyetler-arka-20261229.webp" alt="Denizli’nin İz Bırakan Şahsiyetleri arka kapak" width="1085" height="1531" loading="lazy" style="display:block;width:100%;height:auto;border-radius:.3rem"></a><figcaption>Arka kapak</figcaption></figure></div></div><div><p class="dosya">Araştırma kitabı · Hazırlanıyor</p><h2 id="sahsiyet-baslik">Denizli’nin İz Bırakan Şahsiyetleri</h2><p><b>Mustafa Ünal</b> · Bir şehrin insan hafızası</p><p>Antik çağdan günümüze Denizli’ye iz bırakmış insanların yaşam öyküleri; arşiv fotoğrafları, belgeler, yazılı kaynaklar ve yerel tanıklıklarla. Hatırla Ey Denizli’nin tamamlayıcı eseri.</p><p class="hazirlaniyor">İlk basılı baskıya kadar canlı dijital kitap olarak geliştirilecek; güncel seçki yeni doğrulanmış isimlerle genişleyecek. Güncel seçki: 259 şahsiyet. Henüz yayımlanmadı; şimdilik yalnızca kapaklar ve tanıtım yayımlanıyor.</p><section aria-label="30 saniyelik sesli tanıtım" style="margin:1.2rem auto;max-width:440px"><h3 style="margin:0 0 .65rem;font-size:1.1rem">30 saniyelik sesli tanıtım</h3><video controls playsinline preload="none" width="1080" height="1920" poster="/img/sahsiyetler-on-20261229.webp" style="display:block;width:100%;height:auto;max-height:76vh;object-fit:contain;background:#101a20;border-radius:.35rem" aria-label="Denizli’nin İz Bırakan Şahsiyetleri tanıtım videosu"><source src="/filmler/denizli-sahsiyetleri-tanitim-20261229.mp4" type="video/mp4">Tarayıcınız video oynatmayı desteklemiyor.</video></section></div></section>"""


def ortak_hafiza_kapaklari(english=False):
    title = "Eski Denizli: Denizli’nin Ortak Hafızası"
    captions = ("Front cover", "Back cover") if english else ("Ön kapak", "Arka kapak")
    covers = (
        ("/img/kitap-kapak.jpg?v=6", "/img/kitap-kapak-buyuk.jpg?v=1", 579, 819),
        ("/img/kitap-arka-kapak.jpg?v=1", "/img/kitap-arka-kapak.jpg?v=1", 1158, 1638),
    )
    figures = []
    for (src, full, width, height), caption in zip(covers, captions):
        alt = f"{title} · {caption}"
        image = f'<img src="{src}" alt="{alt}" width="{width}" height="{height}" loading="lazy">'
        if english:
            control = f'<a class="kitabimiz-kapak" href="{full}">{image}</a>'
        else:
            control = f'<button type="button" class="kitabimiz-kapak" data-buyut="{full}" data-no="{caption}" data-ad="{alt}" data-bilgi="Derleyen: Mustafa Ünal · Hazırlanıyor" aria-label="{caption}: büyüt">{image}</button>'
        figures.append(f'<figure style="margin:0">{control}<figcaption style="margin-top:.45rem;font-size:.85rem;color:var(--soluk)">{caption}</figcaption></figure>')
    return '<div class="kapak-kutu" data-kapak-dizilimi="ortak-hafiza-alt-alta" style="display:grid;grid-template-columns:minmax(0,1fr);gap:1.15rem">' + "".join(figures) + '</div>'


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
  <p class="kucuk">{len(S)} sayfa · yaklaşık {nokta(sozcuk)} sözcük. Sayfaların altındaki yazılı metinler taramadan otomatik okunmuştur, hatalar olabilir; asıl metin sayfanın görüntüsüdür. {E(k.get('metinsiz', ''))} {E(k['telif'])}</p>
  {f'<p class="dugmeler"><a class="dugme" href="{k["pdf"]}" download>PDF olarak indirin</a></p>' if k.get('pdf') else ''}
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
{hatirla_tanitim()}
{sahsiyet_tanitim()}
<section class="bolum ust-yok kitabimiz" id="kitabimiz">{ortak_hafiza_kapaklari()}
<div><p class="dosya">Bizim kitabımız · Hazırlanıyor</p><h2>Eski Denizli: Denizli’nin Ortak Hafızası</h2><p>Eski Denizli arşivinden seçilmiş fotoğraflarla Denizli’nin albümü hazırlanıyor: meydanlar, çarşılar, okullar, Pamukkale, ilçeler, kaybolan yapılar ve devlet arşivinden belgeler; yıllarıyla, yerleriyle ve eski-yeni karşılaştırmalarıyla. Ücretsiz dağıtılacak. Derleyen: Mustafa Ünal.</p>
<p class="hazirlaniyor">Kitap üzerinde çalışma sürüyor; şimdilik yalnız tanıtımı yayımlanıyor. Çıktığında burada ve Eski Denizli sayfasında duyuracağız.</p>
<p class="dugmeler"><a class="dugme" href="/gonder/">Kitaba fotoğrafınızla katkıda bulunun</a></p></div></section>
{yayinlar_html(E)}
<section class="bolum"><h2>Denizli üzerine eski kitaplar</h2><div class="kt-liste">{"".join(kartlar)}</div></section>
<section class="bolum"><h2>Gazete, dergi ve belgeler</h2><div class="kt-liste">{belge_html}</div></section>"""
    write("/kitaplik/", layout("/kitaplik/", "Kitaplık", body,
                               desc="Eski Denizli kitaplığı: Küçük Denizli Tarihi (1945), İstiklal Harbi gazetesi, L’Illustration 1950, vekil kartları.",
                               cls="kitaplik-s"))
