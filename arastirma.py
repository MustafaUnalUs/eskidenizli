"""eskidenizli.com/arastirma/...: arşivdeki belge ve fotoğraflara dayanan dosya yazıları."""

KAYNAKLAR_CAYBASI = [
    ("Hüsrev Tayla, Gayrimenkul Eski Eserler ve Anıtlar Yüksek Kurulu’na rapor, 21 Ağustos 1983", "/foto/3558/"),
    ("Gayrimenkul Eski Eserler ve Anıtlar Yüksek Kurulu kararı, 11 Haziran 1983, No. A-4418", "/foto/3562/"),
    ("Kültür ve Turizm Bakanlığı yazısı, “Denizli SİT alanları”, 26 Temmuz 1983", "/foto/3561/"),
    ("Arkitera, “Denizli’nin Sivil Mimarlık Mirası Üzerine Bir Değerlendirme”", "https://www.arkitera.com/gorus/denizlinin-sivil-mimarlik-mirasi-uzerine-bir-degerlendirme/"),
    ("Arkitera, “Denizli Kentsel Mekânında Değişim”", "https://www.arkitera.com/gorus/denizli-kentsel-mekaninda-degisim/"),
    ("DergiPark, Denizli’nin geleneksel konut dokusu üzerine makale (2014)", "https://dergipark.org.tr/tr/download/article-file/25537"),
    ("Belleten, “Yok Olan Kültür Varlıklarımızdan Denizli’deki Kurşunluoğlu Konağı”", "https://belleten.gov.tr/tam-metin/100/tur"),
    ("Denizli Haber, “Yıktıkça güzelleşen şehir” (köşe yazısı)", "https://arsiv.denizlihaber.com/ozgun/isin-asli/yiktikca-guzellesen-sehir/"),
    ("Denizli Haber, Ali Aygören röportajı: “Ulu Cami’yi yıkmakla hata yaptım”", "https://arsiv.denizlihaber.com/ozgun/haftanin-roportaji/eski-denizli-belediye-baskani-ali-aygorenden-tas-binalarin-tartisildigi-bir-ortamda-gecmise-dair-bir-pismanlik-itirafi-geldi-ulu-camiyi-yikmakla-hata-yaptim/"),
    ("Denizli Haber, Çaybaşı Camisi’nin tescil sürecinde yürütmeyi durdurma kararı", "https://www.denizlihaber.com/kent/denizlide-caybasi-camisinin-tescil-surecinde-mahkemeden-yurutmeyi-durdurma-karari/"),
    ("Denizli Aktüel, “Çaybaşı Camii yeniden koruma altında”", "https://www.denizliaktuel.com/caybasi-camii-yeniden-koruma-altinda"),
    ("Pamukkale Haber, “Çaybaşı’nda ‘Yıkıldı Yıkılacak’ Alarmı”", "https://www.pamukkalehaber.com/caybasinda-yikildi-yikilacak-alarmi"),
]


def build(H):
    E, MEDYA, write, layout = H["E"], H["MEDYA"], H["write"], H["layout"]
    no_f = {f["no"]: f for f, a in H["TEKIL"]}

    def foto(no, alt, genis=False):
        f = no_f.get(no)
        if not f:
            return ""
        return (f'<figure class="ar-foto{" ar-genis" if genis else ""}"><a href="/foto/{no}/"><img src="{MEDYA}/b/{f["id"]}.jpg" alt="{E(alt)}" '
                f'width="{f["w"]}" height="{f["h"]}" loading="lazy"></a><figcaption>{E(alt)} <a href="/foto/{no}/">No. {no}</a></figcaption></figure>')

    def ikili(*x):
        return '<div class="ar-ikili">' + "".join(x) + "</div>"

    kaynak = "".join(f'<li><a href="{u}"{" rel=\"noopener\"" if u.startswith("http") else ""}>{E(t)}</a></li>' for t, u in KAYNAKLAR_CAYBASI)
    yol = "/arastirma/caybasi/"
    body = f"""<article class="arastirma">
<header class="sayfa-bas">
  <p class="dosya"><a href="/kaybolan-denizli/">Şehrin hafızası</a> · Araştırma dosyası</p>
  <h1>Çaybaşı: <em>güneşe hasret</em> bir cadde</h1>
  <p class="giris">Bugün iki yanına yedi-sekiz katlı binaların karşılıklı dizildiği, gün ışığının zor ulaştığı dar bir cadde. Yüz yıl önce bahçeli, cumbalı, beyaz badanalı evlerin sıralandığı bir mahalle. Arşivdeki fotoğraflar, devlet belgeleri ve yayımlanmış araştırmalarla Çaybaşı’nda ne olduğunu bir araya getirdik.</p>
  <p class="ar-not">Bu dosya, elimizdeki belgelerin söylediklerini ve söylemediklerini ayırarak yazıldı. Kesin olmayan bilgiler öyle belirtildi. Bildiğiniz bir şey varsa fotoğrafların sayfasından ya da <a href="/gonder/">buradan</a> yazın; dosyayı birlikte tamamlayalım.</p>
</header>

<section class="bolum ar-bolum">
<h2>1. Eski Çaybaşı: 1920’ler–1950’ler</h2>
<p>Çaybaşı, adını Denizli’nin içinden akan derelerin başından alan eski mahallelerden biridir. Arşivdeki en eski fotoğraflar 1928–1935 yıllarından. Bunlarda tek ya da iki katlı, kerpiç ve ahşap, beyaz badanalı, çoğu cumbalı evler; evlerin arasında bahçeler, ağaçlar ve dar, taş döşeli sokaklar görülüyor. Mahallenin ortasında kubbeli, tek minareli Çaybaşı Camii duruyor.</p>
{ikili(foto("0023", "Çaybaşı, 1935."), foto("0025", "Çaybaşı, 1935: beyaz badanalı, cumbalı bir ev."))}
{ikili(foto("0329", "Çaybaşı Camii civarı, 1935."), foto("0491", "Denizli Lisesi’nden Çaybaşı’na doğru, 1928."))}
<p>1950’lerde havadan çekilmiş bir fotoğrafta Delikliçınar Yeni Cami, Goca Mektep ve sağ arkada Çaybaşı Camii seçiliyor. Camiin çevresi baştan sona kiremit çatılı, bahçeli evlerle dolu; o yıllarda Yeni Cami ile Kıbrıs Şehitleri Caddesi arasında hiç bina yokmuş. Okurlarımızın hatırladığına göre bu sokakların her birinden su akar, sular bahçelerin içinden geçerdi.</p>
{foto("3376", "1950’ler, kuşbakışı Denizli; sağ arkada Çaybaşı Camii.", True)}
{ikili(foto("0520", "Çaybaşı ve eski sokaklar, 1930–40’lar."), foto("0397", "Bir zamanlar Çaybaşı Caddesi."))}
{ikili(foto("0264", "Çaybaşı Camii, 1956."), foto("0419", "Çaybaşı Camii, 1970."))}
</section>

<section class="bolum ar-bolum">
<h2>2. Kırılma: 1982–1983 sit kararı ve Hüsrev Tayla raporu</h2>
<p>Bu hikâyenin en önemli belgeleri İstanbul Büyükşehir Belediyesi Atatürk Kitaplığı’ndaki bir dosyadan çıktı.</p>
<ul class="ar-liste">
  <li><b>13 Kasım 1982:</b> Gayrimenkul Eski Eserler ve Anıtlar Yüksek Kurulu, 3848 sayılı kararla Denizli’de üç adayı sit alanı olarak tescil eder. Bu alanlarda inşaat yasaklanır.</li>
  <li><b>1983 baharı:</b> Belediye ve halk karara tepki gösterir. Denizli Valiliği 23 Mayıs 1983’te Kültür Bakanlığı’na yazar. Hüsrev Tayla’nın Vali’den aldığı bilgiye göre, sit ilan edilen üç adada belediyece kesin inşaat yasağı getirilmiş, inşaatlar durdurulmuş, bitmiş binalara iskân izni verilmemiş; bu durum halk arasında “haklı olarak huzursuzluk yaratmış ve zarar görmelerine sebep olmuş.”</li>
  <li><b>11 Haziran 1983:</b> Kurul, A-4418 sayılı kararla, Denizli sit alanlarının Mimar Hüsrev Tayla başkanlığında bir heyetçe yerinde incelenmesine karar verir. Kararda Prof. Orhan Alsaç ve Prof. Doğan Kuban’ın da imzası var.</li>
  <li><b>21 Ağustos 1983:</b> Hüsrev Tayla raporunu yazar.</li>
</ul>
<blockquote class="ar-alinti">“Sit olarak ilân edilen üç ada da, kısa bir zaman içinde de olsa sokak sokak gezilerek yapılan tetkikte her üç adanın büyük bölümlerinin yeni yapılarla dolu olduğu görülmüş, ancak bazı kısımların da korunması gerekli evlerin bulunduğu tespit edilmiştir.”<br>
“Oldukça yoğun korunması gerekli olan <b>Çaybaşı caddesi ve etrafının</b> da sit sınırlarına alınması gerektiğini saygılarımla arz ederim.”<cite>Hüsrev Tayla, 21 Ağustos 1983</cite></blockquote>
<p>Rapor üç şey öneriyor: geçiş dönemi yapılaşma şartnamesi hazırlanıp inşaat yasağının kaldırılması, sit sınırlarının tek tek eser tespitiyle daraltılması ve <b>Çaybaşı Caddesi ile çevresinin sit sınırlarına alınması</b>. Raporun altındaki not da acı bir ayrıntı: sit alanlarındaki durumu belgelemek için çekilen film, İstanbul Arkeoloji Müzeleri Müdürlüğü’nün fotoğrafhanesinde yanlış yıkandığı için rapora fotoğraf eklenememiş.</p>
{ikili(foto("3558", "Hüsrev Tayla’nın raporu, 21 Ağustos 1983."), foto("3562", "Anıtlar Yüksek Kurulu kararı, 11 Haziran 1983."))}
{ikili(foto("3561", "Bakanlık yazısı: “Denizli SİT alanları”, 1983."), foto("3560", "Rapor dosyasının zarfı."))}
<p>Bu belgeler bir şeyi açıkça gösteriyor: 1983’te bir uzman, Çaybaşı Caddesi ve çevresinin yoğun biçimde korunması gerektiğini yazılı olarak bildirmiş. Bugünkü manzara, bu önerinin uygulanmadığını gösteriyor. Ancak öneriyi kimin, hangi kararla reddettiğini ya da sit sınırlarının sonradan nasıl çizildiğini gösteren belgeye henüz ulaşamadık.</p>
</section>

<section class="bolum ar-bolum">
<h2>3. Yıkım: 1970’ler ve 1980’lerin ikinci yarısı</h2>
<p>Yayımlanmış araştırmalar ve tanıklıklar aynı döneme işaret ediyor:</p>
<ul class="ar-liste">
  <li>Denizli’nin geleneksel konut dokusu üzerine 2014’te yayımlanan bir makaleye göre, Kaleiçi çevresine ek olarak önerilen <b>Çaybaşı–Çınar–Lise caddelerindeki yüksek yoğunluklu konut-ticaret bölgesi kararları</b>, geleneksel konut dokusunun yok olmasında çok etkili olmuş. Aynı çalışma, Çaybaşı Caddesi’ni çevreleyen yüksek duvarların eski cepheleri kapattığını yazıyor.</li>
  <li>Bir yerel köşe yazısına göre 80’lerin ikinci yarısından itibaren Çaybaşı, Değirmenönü ve Altıntop’taki eski doku “şehirleşme” adı altında yok edildi. (Görüş yazısıdır.)</li>
  <li>Eski belediye başkanlarından biri, 1970’lerde Saltak ve Çaybaşı’nda bulunan evlerden bugün iz kalmadığını söylüyor.</li>
  <li>1980’lerde ülke genelinde uygulanan konut stokunu artırma politikasının Denizli’de de çok sayıda yeni konut ve konut fazlası doğurduğu yazılıyor.</li>
  <li>Belleten’de yayımlanan bir makaleye göre bugün Musa, Çaybaşı ve Kayalık mahallelerinde çok az sayıda eski ev kalmış.</li>
</ul>
<p>Kısacası, Çaybaşı’ndaki evler büyük ölçüde 1980’lerin ikinci yarısında, bölgeye verilen yüksek yoğunluklu imar haklarıyla yıkılıp yerlerine çok katlı binalar yapıldı. Caddenin bugünkü genişliğine ne zaman getirildiği ve yedi-sekiz kata hangi plan kararıyla izin verildiği ise henüz belgelenemedi.</p>
</section>

<section class="bolum ar-bolum">
<h2>4. Bugün: kalan son yapılar</h2>
<p>Çaybaşı Camii, son yıllarda yeniden gündeme geldi. Basında yer alan haberlere göre Mimarlar Odası Denizli Şubesi’nin başvurusuyla cami tescil edildi ve çevresi sit alanı ilan edildi. Yedi ay sonra, camiye bitişik sekiz katlı binaların sahiplerinin itirazıyla sit kararı kaldırıldı. Mimarlar Odası’nın açtığı davada mahkeme yürütmeyi durdurdu ve cami yeniden koruma altına alındı. Davanın sonucu bu dosya yazılırken belli değildi.</p>
<p>Mahallede tescilli bir yapının yıkılma tehlikesi nedeniyle sokağın şeritle kapatıldığı da haberlere yansıdı. 1983’te “yoğun korunması gerekli” denilen caddeden bugün geriye kalan, birkaç tescilli yapı ve bir camidir.</p>
{ikili(foto("1171", "Çaybaşı Mahallesi, 1929."), foto("0767", "Çaybaşı Mahallesi’nde bir sünnet düğünü."))}
</section>

<section class="bolum ar-bolum">
<h2>5. Hâlâ bilinmeyenler</h2>
<ul class="ar-liste">
  <li>Çaybaşı Caddesi bugünkü genişliğine hangi yıl, hangi belediye döneminde getirildi?</li>
  <li>Hüsrev Tayla’nın 1983 önerisinden sonra Kurul’un aldığı karar neydi? Sit sınırları nasıl çizildi, Çaybaşı neden dışarıda kaldı?</li>
  <li>Yedi-sekiz katlı yapılaşmaya izin veren imar planı hangisi, kaç tarihli?</li>
  <li>Yıkılan evlerin fotoğrafı, sahiplerinin adı, hatırası olan var mı?</li>
</ul>
<p>Bu soruların cevabı Denizli Belediyesi’nin 1980’ler imar planlarında ve meclis kararlarında, Aydın Kültür Varlıklarını Koruma Bölge Kurulu’nun arşivinde ve o yılların Denizli gazetelerinde. Elinde belge, fotoğraf ya da hatıra olanlar <a href="/gonder/">bize gönderebilir</a>; ekledikçe bu dosyayı güncelleyeceğiz.</p>
</section>

<section class="bolum ar-bolum ar-kaynak">
<h2>Kaynaklar</h2>
<ol>{kaynak}</ol>
<p class="kucuk">Basın ve araştırma kaynaklarından aktarılan bilgiler bu kaynakların özetlerine dayanır; ayrıntı için kaynağın kendisine bakınız. Arşiv belgeleri: İstanbul Büyükşehir Belediyesi Atatürk Kitaplığı. Fotoğraflar: Eski Denizli arşivi.</p>
</section>
</article>"""
    write(yol, layout(yol, "Çaybaşı: güneşe hasret bir cadde", body,
                      desc="Çaybaşı’nın eski evleri nasıl yok oldu? 1935 fotoğrafları, 1983 sit raporu, imar kararları ve bugünkü durum: Eski Denizli araştırma dosyası.",
                      og=f"{H['ORIGIN']}{MEDYA}/b/{no_f['0025']['id']}.jpg" if "0025" in no_f else None, cls="sehir-s"))
