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
{__import__("sehir").dosya_seridi(E, yol)}
</article>"""
    write(yol, layout(yol, "Çaybaşı: güneşe hasret bir cadde", body,
                      desc="Çaybaşı’nın eski evleri nasıl yok oldu? 1935 fotoğrafları, 1983 sit raporu, imar kararları ve bugünkü durum: Eski Denizli araştırma dosyası.",
                      og=f"{H['ORIGIN']}{MEDYA}/b/{no_f['0025']['id']}.jpg" if "0025" in no_f else None, cls="sehir-s"))


KAYNAKLAR_ULU = [
    ("Denizli Haber, Kent Belleği, Hüsamettin Ataman, “Denizli Ulu Cami nasıl yıkıldı?” (1 Mayıs 2012)", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/denizli-ulu-cami-nasil-yikildi/"),
    ("Işıl Uçman (?), “Denizli Ulu Cami’nin Yıkımını Hafıza ve Kimlik Bağlamında Değerlendirmek”", "https://www.researchgate.net/publication/380485529_Denizli_Ulu_Cami-nin_Yikimini_Hafiza_ve_Kimlik_Baglaminda_Degerlendirmek"),
    ("Denizli Haber (Kent Belleği), “Denizli Ulu Cami nasıl yıkıldı?”", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/denizli-ulu-cami-nasil-yikildi/"),
    ("Denizli24 Haber, “Ulu Cami nasıl yıkıldı?”", "https://www.denizli24haber.com/amp/kultur-sanat/Ulu-Cami-Nasil-Yikildi/10185"),
    ("Seval Uysal, “Ulu Camii neden yıkıldı?” (2022)", "https://sevaluysal.com/2022/06/03/ulu-camii-neden-yikildi/"),
    ("Denizli Haber, Ali Aygören röportajı: “Ulu Cami’yi yıkmakla hata yaptım”", "https://arsiv.denizlihaber.com/ozgun/haftanin-roportaji/eski-denizli-belediye-baskani-ali-aygorenden-tas-binalarin-tartisildigi-bir-ortamda-gecmise-dair-bir-pismanlik-itirafi-geldi-ulu-camiyi-yikmakla-hata-yaptim/"),
    ("Denizli Haber, “Bu eserler yıkılmasa, Denizli belki de çok daha güzel olacaktı”", "https://arsiv.denizlihaber.com/yasam/gundem/bu-eserler-yikilmasa-denizli-belki-de-cok-daha-guzel-olacakti/"),
    ("Hürriyet, “Yola, meydana, baraja camimiz feda”", "https://www.hurriyet.com.tr/gundem/yola-meydana-baraja-camimiz-feda-24989743"),
    ("Mekan360, Denizli Ulu Camii (yapım tarihi bilgisi diğer kaynaklarla çelişiyor)", "https://mekan360.com/sanaltur_denizli-ulu-camii_364.html"),
    ("Facebook, “Yıkılan Eski Ulu Camii” sayfası", "https://www.facebook.com/denizlieskiulucami/"),
]

KAYNAKLAR_TABAKHANE = [
    ("Denizli Haber, Kent Belleği, Hüsamettin Ataman, “Vilayet konağı yıkılacak mı, yıkılmayacak mı?” (23 Ocak 2013)", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/denizli-vilayet-konagi-yikilacak-mi-yikilmayacak-mi/"),
    ("Denizli Haber, Kent Belleği, Hüsamettin Ataman, “Denizli’nin 1926 tarihli şehir planı” (24 Nisan 2012)", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/denizlinin-1926-tarihli-sehir-plani/"),
    ("Denizli İl Kültür ve Turizm Müdürlüğü, “Denizli’nin Kalemişi (Boyalı) Camileri”", "https://issuu.com/denizlikulturturizm/docs/denizlinin_kalemisi_camileri/40"),
    ("Denizli Haber, “Mimarlardan kalem işi cami gezisi”", "https://www.denizlihaber.com/kent/mimarlardan-kalem-isi-cami-gezisi/"),
    ("DRT TV, “Denizli’de tarihi camiler yıllara meydan okuyor”", "https://www.drttv.com/denizlide-tarihi-camiler-yillara-meydan-okuyor"),
    ("Devlet Arşivleri, “Denizli Talebe Yurdu binasına ait fotoğraf ve projeler” (sitede: C.H.P. Denizli Talebe Yurdu albümü)", "/fotograflar/chp-denizli-talebe-yurdu/"),
]


def _ortak(H):
    E, MEDYA = H["E"], H["MEDYA"]
    no_f = {f["no"]: f for f, a in H["TEKIL"]}

    def foto(no, alt, genis=False):
        f = no_f.get(no)
        if not f:
            return ""
        return (f'<figure class="ar-foto{" ar-genis" if genis else ""}"><a href="/foto/{no}/"><img src="{MEDYA}/b/{f["id"]}.jpg" alt="{E(alt)}" '
                f'width="{f["w"]}" height="{f["h"]}" loading="lazy"></a><figcaption>{E(alt)} <a href="/foto/{no}/">No. {no}</a></figcaption></figure>')

    def ikili(*x):
        return '<div class="ar-ikili">' + "".join(x) + "</div>"

    def kaynakca(L):
        return "".join(f'<li><a href="{u}"{" rel=\"noopener\"" if u.startswith("http") else ""}>{E(t)}</a></li>' for t, u in L)
    return E, MEDYA, no_f, foto, ikili, kaynakca


def build_ulu(H):
    E, MEDYA, no_f, foto, ikili, kaynakca = _ortak(H)
    yol = "/arastirma/ulu-cami/"
    body = f"""<article class="arastirma">
<header class="sayfa-bas">
  <p class="dosya"><a href="/kaybolan-denizli/">Şehrin hafızası</a> · Araştırma dosyası</p>
  <h1>Ulu Cami: <em>bir gecede</em> silinen yedi yüz yıl</h1>
  <p class="giris">Denizli’de Türklerin ilk yerleştiği Kaleiçi’nin yanı başında, yüzyıllar boyunca şehrin en eski camilerinden biri olarak bilinen Ulu Cami, Haziran 2002’de bir gece yıkıldı. Arşivdeki fotoğraflar, eski şehir planları ve yayımlanmış araştırmalarla caminin hikâyesini ve yıkılışını bir araya getirdik.</p>
  <p class="ar-not">Kaynaklar arasında çelişen bilgiler var; bunları ayrı ayrı belirttik. Kesin olmayan bilgiler öyle yazıldı. Bildiğiniz bir şey varsa fotoğrafların sayfasından ya da <a href="/gonder/">buradan</a> yazın.</p>
</header>

<section class="bolum ar-bolum">
<h2>1. Şehrin ilk mührü</h2>
<p>Araştırmacı yazar Hüsamettin Ataman’a göre Türklerin Denizli kent merkezine yerleşmesi 13. yüzyıl başlarındadır; Kaleiçi denilen kale 1236–1246 yılları arasında yapılmış ya da baştan esaslı bir onarım görmüştür. Kalenin hemen dışında pazar kurulur, pazarın yanında da bir hamam, bir çeşme ve bir cami yapılırdı: Ulu Cami ve Vakıf Hamamı böyle doğdu. Cami geniş bir avlunun içindeydi; bugünkü Babadağlılar Çarşısı’nın yerinde Ahi Toman (Duman) Tekkesi ve bir çeşme vardı. Eski Denizli okurlarının ve yerel yazarların ortak kanaati, Ulu Cami’nin Türklerin Denizli’deki ilk mührü olduğu yönünde.</p>
<p>Caminin yapım tarihi konusunda kaynaklar birbirini tutmuyor. Yerel basında Selçuklu yapısı olduğunu gösteren raporlardan söz ediliyor; bir başka kaynak ise yapıyı 1368’de Germiyanoğlu Süleyman Şah’a bağlıyor. Yıkıldığında camide okunması güç, satırlar halinde Osmanlıca bir kitabe vardı; bu kitabenin bir onarım kaydı olduğu düşünülüyor ama metni henüz okunamadı. Kitabeyi okuyabilen ya da elinde okunmuş metni olan bize yazsın.</p>
{ikili(foto("0210", "Yıkılan Ulu Cami’nin kitabesi."), foto("0582", "Ulu Cami’nin üst kat kapısı ve basamağın arkasında kalmış kitabe; arkada Özel İdare İşhanı."))}
<p>Eski şehir planlarında caminin yeri açıkça görülüyor: 1910’da açılan İstasyon Caddesi’nin planında ve 1926 tarihli Denizli şehir planında Ulu Cami işaretli.</p>
{ikili(foto("2446", "1910’da açılan İstasyon Caddesi’nin planında Ulu Cami."), foto("2449", "1926 tarihli Denizli şehir planında Ulu Cami’nin yeri."))}
</section>

<section class="bolum ar-bolum">
<h2>2. Fotoğraflarda Ulu Cami: 1950–2002</h2>
<p>1950’de Fransızca-Türkçe L’Illustration de l’Orient dergisinin Denizli özel sayısı, Ulu Cami’yi şehrin turistik değerleri arasında gösteriyordu. 1950’ler ve 60’lardan havadan çekilmiş fotoğraflarda cami, otobüs garajının ve Vakıf Hamamı’nın yanında, kiremit çatılı ve tek minareli haliyle görülüyor.</p>
{ikili(foto("2835", "L’Illustration de l’Orient, 1950: Denizli’nin camileri sayfası; Ulu Cami fotoğrafıyla."), foto("3375", "1955: Ulu Cami ve zamanın otobüs garajı."))}
{ikili(foto("0424", "1956: ortada Ulu Cami."), foto("0099", "1960: Vali Konağı ve Ulu Cami."))}
{ikili(foto("0507", "Altmışlarda Ulu Cami, müze, Vakıflar Hamamı ve eski garaj."), foto("3302", "Vakıf Hamamı önünden Ulu Cami’ye bakış, 1974–1980."))}
<p>Son yıllarına ait fotoğraflarda caminin çevresi tamamen değişmiş: arkasında çok katlı işhanları, önünde otoparklar. Caminin içinden yalnız birkaç kare kalmış: mihrap ve oymalı ahşap minber.</p>
{ikili(foto("0420", "Ulu Cami’nin mihrabı. Fotoğraf: Süleyman Boz."), foto("0404", "Ulu Cami’nin minberi. Bugün nerede olduğu bilinmiyor."))}
{ikili(foto("0211", "Yıkılmadan önce Ulu Cami."), foto("0174", "Şubat 2002: Ulu Cami ve arkasında yeni yapılan cami."))}
</section>

<section class="bolum ar-bolum">
<h2>3. Yıkım: 13–14 Haziran 2002 gecesi</h2>
<p>Yayımlanmış araştırma ve haberlerin anlattığı sıra şöyle:</p>
<ul class="ar-liste">
  <li><b>1986:</b> Denizli Belediyesi, “Ulu Cami Cuma ve bayram namazları için küçük kalıyor, yıkılıp yerine daha büyük bir cami yapılmalı” diyerek yıkımı uygun bulan bir karar aldı. Ardından eski caminin hemen arkasına büyük bir cami yapıldı ve ona da Ulu Cami adı verildi. (Belediye Başkanı Ziya Tıkıroğlu, Vali Necati Bilican.)</li>
  <li><b>Kitabe:</b> Caminin kitabesine göre son büyük onarımını, 1896 depreminden 24 yıl sonra, Topal Ömer oğlu Hacı Salih bin Muhammed yaptırmıştı.</li>
  <li><b>Koruma kararı yoktu:</b> Cami için alınmış bir tescil ya da koruma kararı bulunmadığı için Mimarlar Odası’nın ve yerel basının itirazlarının hukuki dayanağı olmadı.</li>
  <li><b>Çelişen yazışmalar:</b> Bir kaynağa göre belediyenin Mart 2002 tarihli bir yazısında yıkımdan vazgeçilip binanın müze olarak kullanılacağı belirtilmişti. Vakıflar’ın da talimat gelinceye kadar yapıya dokunulmaması yönünde bir yazısı olduğu, yıkımdan haberi olmadığını söylediği aktarılıyor.</li>
  <li><b>Yıkım emri:</b> Kaynaklara göre Belediye Başkanı Ali Aygören, yetkisini başkan vekili Sait Portakal’a bırakmıştı; yıkım emrini başkan vekili verdi ve işin aynı gece bitirilmesi istendi.</li>
  <li><b>13–14 Haziran 2002 gecesi:</b> Cami bir gecede yıkıldı. Minaresi iki gece sonra indirildi; enkaz bir hafta içinde kaldırıldı.</li>
  <li><b>Valinin sözü:</b> Hüsamettin Ataman’ın aktardığına göre zamanın valisi bir gazeteciye, turistlerin yeni cami yerine eski Ulu Cami’nin “kötü görüntülerini” çektiğini söylemişti. Caminin sahibi konumundaki Vakıflar Müdürlüğü yıkımdan haberi olmadığını açıkladı; şikâyetler ve davalardan sonuç alınamadı.</li>
  <li><b>Sonrası:</b> Ali Aygören yıllar sonra bir röportajda “Ulu Cami’yi yıkmakla hata yaptım” dedi; yıkılacağını bildiğini, ancak bir gecede yapılacağını bilmediğini söyledi. Mimarlar Odası Denizli Şubesi bundan sonra Denizli’deki dini yapıları belgeleme çalışması başlattı.</li>
</ul>
{foto("0208", "Haziran 2002: solda cami yıkılmış, minaresi ayakta; sağda minare de yıkılmış, enkaz halinde.", True)}
</section>

<section class="bolum ar-bolum">
<h2>4. Bugün</h2>
<p>Caminin yerinde bugün yeşil alan ve altında bir umumi tuvalet bulunuyor. Okurlarımız yıllardır en azından kitabesinin ve bir anma düzenlemesinin yapılmasını istiyor. Minberin ve kitabenin nereye götürüldüğü bilinmiyor.</p>
{foto("1867", "Dün ve bugün: Ulu Cami’nin yerindeki umumi tuvalet.", True)}
</section>

<section class="bolum ar-bolum">
<h2>5. Hâlâ bilinmeyenler</h2>
<ul class="ar-liste">
  <li>Ulu Cami ne zaman, kimin tarafından yapıldı? Selçuklu mu, Germiyanoğulları dönemi mi?</li>
  <li>Kitabede ne yazıyordu? Kitabe bugün nerede?</li>
  <li>Oymalı ahşap minber nereye götürüldü?</li>
  <li>Yıkım kararının resmi yazışmaları kimde?</li>
</ul>
<p>Elinde belge, fotoğraf ya da hatıra olanlar <a href="/gonder/">bize gönderebilir</a>; ekledikçe bu dosyayı güncelleyeceğiz.</p>
</section>

<section class="bolum ar-bolum ar-kaynak">
<h2>Kaynaklar</h2>
<ol>{kaynakca(KAYNAKLAR_ULU)}</ol>
<p class="kucuk">Basın ve araştırma kaynaklarından aktarılan bilgiler bu kaynakların özetlerine dayanır; ayrıntı için kaynağın kendisine bakınız. Fotoğraflar: Eski Denizli arşivi.</p>
</section>
{__import__("sehir").dosya_seridi(E, yol)}
</article>"""
    og = f"{H['ORIGIN']}{MEDYA}/b/{no_f['0211']['id']}.jpg" if "0211" in no_f else None
    H["write"](yol, H["layout"](yol, "Ulu Cami: bir gecede silinen yedi yüz yıl", body,
               desc="Denizli Ulu Cami’nin hikâyesi ve 13–14 Haziran 2002 gecesi yıkılışı: eski planlar, fotoğraflar, kitabe, minber ve kaynaklar.", og=og, cls="sehir-s"))


def build_tabakhane(H):
    E, MEDYA, no_f, foto, ikili, kaynakca = _ortak(H)
    yol = "/arastirma/tabakhane-camii/"
    body = f"""<article class="arastirma">
<header class="sayfa-bas">
  <p class="dosya"><a href="/kaybolan-denizli/">Şehrin hafızası</a> · Araştırma dosyası</p>
  <h1>Tabakhane Camii: <em>boyalı</em> bir cami</h1>
  <p class="giris">Bugünkü Pamukkale Kaymakamlığı’nın (eski Vilayet binası) hemen arkasında duran, dış duvarları baştan sona boyalı desenlerle kaplı küçük bir cami. Bugün yok. Arşivde dışını ve boyalı revakını gösteren altı fotoğrafı, 1938’de Fevzi Çakmak’ın “Kültür müzesi”ne girişini gösteren bir kare ve 1944–45 inşaat fotoğrafları kaldı.</p>
  <p class="ar-not">Tabakhane Camii hakkında yazılı kaynak bulamadık. Aşağıdakiler fotoğrafların incelenmesine dayanıyor. Caminin yapım ve yıkım tarihini bilen, iç süslemelerinin fotoğrafı olan <a href="/gonder/">bize yazsın</a>.</p>
</header>

<section class="bolum ar-bolum">
<h2>1. Asıl fotoğraf</h2>
<p>Caminin en iyi fotoğrafları eski bir albüm sayfasında, alt alta iki kare olarak duruyor. Sayfanın üstünde el yazısıyla “Denizli Müze deposu” yazıyor; demek ki cami bir dönem müze deposu olarak kullanılmış. Sayfadaki “III A 0056” işareti bir arşiv numarası olmalı.</p>
{foto("0388", "Tabakhane Camii; albüm sayfasında “Denizli Müze deposu” notuyla iki fotoğraf.", True)}
</section>

<section class="bolum ar-bolum">
<h2>2. Boyalı ve nakışlı ayrıntılar</h2>
<p>Arşivde caminin dışını gösteren genel fotoğrafların yanında, son cemaat yerini (revaklı giriş önü) yakından gösteren iki kare daha var. Hepsinin arkasında “Denizli müze deposu” yazıyor. Elimizdeki en büyük kopyalar 1280 piksel genişliğinde; aşağıdaki ayrıntılar bunlardan büyütüldü.</p>
{ikili(foto("0339", "Caminin genel görünüşü: boyalı yan duvar, revak ve minare."), foto("0427", "Aynı açıdan ikinci bir kare; önde taş eserler."))}
{ikili(foto("0425", "Son cemaat yeri, yakından: boyalı panolar ve kemerler."), foto("0426", "Revakın bütünü: beş sütun, kaş kemerler, iç duvardaki panolar."))}

<h3>Dış duvarlar</h3>
<p>Yan duvarlar saçak altından pencere hizasına kadar koyu zemin üzerine açık renkli, sıra sıra küçük yuvarlaklarla (benek desen) boyanmış. Desen duvarın tamamını bir kumaş gibi sarıyor. Alt kısım boyasız, kaba taş.</p>
<figure class="ar-foto ar-genis"><img src="/img/arastirma/tabakhane-detay.jpg?v=1" alt="Tabakhane Camii’nin büyütülmüş ayrıntıları" width="1400" height="2192" loading="lazy"><figcaption>Fotoğraf No. 0388’den büyütülmüş ayrıntılar: son cemaat yeri, boyalı dış duvar, kemer köşelikleri.</figcaption></figure>

<h3>Son cemaat yerinin iç duvarı (“iç balkon”)</h3>
<p>Revakın arkasındaki duvar baştan sona boyalı. Duvar, ince çerçevelerle dikey panolara bölünmüş; her pano ayrı bir desen taşıyor:</p>
<div class="ar-ikili ar-dar">
<figure class="ar-foto"><img src="/img/arastirma/tb-vazo.jpg" alt="Vazo içinde çiçek demeti" width="480" height="1240" loading="lazy"><figcaption><b>Vazoda çiçek:</b> Ayaklı, ince boyunlu bir vazodan yükselen demet. Ortada iri, yuvarlak bir çiçek (gül ya da şakayık olabilir), çevresinde yapraklar; yanlardan sarkan salkımlar; en üstte yelpaze gibi açılan uzun saplı çiçekler. Pano ince bir çiçek bordürüyle çerçeveli. (No. 0425)</figcaption></figure>
<figure class="ar-foto"><img src="/img/arastirma/tb-kafes.jpg" alt="Çapraz kafes desenli pano" width="480" height="1200" loading="lazy"><figcaption><b>Çiçekli kafes:</b> Yanındaki pano çapraz çizgilerle baklava biçiminde bölünmüş; çizgilerin kesiştiği yerlerde küçük çiçek ya da yaprak motifleri var. Uzaktan hasır örgü gibi görünüyor. (No. 0425)</figcaption></figure>
</div>
<figure class="ar-foto ar-genis"><img src="/img/arastirma/tb-revak.jpg" alt="Revakın iç duvarı" width="1200" height="725" loading="lazy"><figcaption>Revakın iç duvarı: soldaki karanlık bölümde de boyalı panolar seçiliyor; birinde vazo, birinde iri yapraklı bir dal. Sütunların önünde, duvara asılı koyu renkli bir eşya (askı) duruyor. (No. 0425)</figcaption></figure>
<ul class="ar-liste">
  <li><b>Kutu frizi:</b> Panoların altında, duvarı boydan boya dolaşan bir bant var. Bu bant açık-koyu boyanmış dikdörtgenlerden oluşuyor ve uzaktan sıra sıra çıkıntılı küçük kutular gibi görünüyor. Bu, düz duvara üç boyutlu görünüm veren bir boya oyunu.</li>
  <li><b>Alt panolar:</b> Bandın altında duvar, çerçeveli düz dikdörtgen panolara bölünmüş; bazılarının üzerine ince, uzun servi ağacı çizilmiş. Sağ taraftaki panolarda çapraz (X) çizgiler var.</li>
  <li><b>Sütunlar:</b> Revakta beş ince sütun var. Sütunların gövdesi de lekeli, damarlı görünecek biçimde boyanmış; mermer taklidi olabilir.</li>
</ul>

<h3>Kemerler ve köşelikler</h3>
<figure class="ar-foto ar-dar"><img src="/img/arastirma/tb-kemer.jpg" alt="Kemer köşeliği" width="640" height="572" loading="lazy"><figcaption>Kemer köşeliği: ortada aşağı doğru açılan bir demet ya da sorguç biçiminde motif, çevresinde dağınık yapraklar. Kemerin kenarı noktalı şeritlerle çevrili. (No. 0425)</figcaption></figure>
<p>Sütunlar dalgalı, kaş biçimli kemerlerle birbirine bağlanıyor. Kemerlerin kenarları iki-üç sıra noktalı şeritle çevrelenmiş. Kemerlerin arasındaki köşeliklerde birer büyük bitki motifi, çevresinde küçük yapraklar ve çiçekler var. Saçağın altında ince bir bordür dolaşıyor. Saçak tavanı ahşap çıtalı.</p>
<figure class="ar-foto ar-genis"><img src="/img/arastirma/tb-revak2.jpg" alt="Revakın bütünü" width="1200" height="587" loading="lazy"><figcaption>Revakın bütünü; boyalı köşelikler, kutu frizi, servili alt panolar ve korkuluklar. (No. 0426)</figcaption></figure>
<p>Vazodan çıkan çiçek demetleri, servi ağaçları ve üç boyutlu görünen bantlar 18. ve 19. yüzyıl Anadolu kalem işi camilerinde sık görülen motiflerdir. Denizli’de bugün tescilli on beş kadar kalem işi cami olduğu, bunların bitki boyalarıyla yapılmış duvar resimleri taşıdığı biliniyor. Tabakhane Camii bu geleneğin şehir merkezindeki örneklerinden biriydi. Fotoğraflar siyah-beyaz olduğu için renkler bilinmiyor; caminin içini gösteren bir fotoğraf da bulamadık. Denizli’nin öteki boyalı camileri ve evlerin renkleri için: <a href="/arastirma/denizlinin-renkleri/">Siyah-beyazın altındaki renkler</a>.</p>
</section>

<section class="bolum ar-bolum">
<h2>3. Fevzi Çakmak müzenin kapısında (1938)</h2>
<p>Arşivde “Mareşal Fevzi Çakmak Denizli’de 1938” notuyla gelen bir albüm fotoğrafının altında “Mareşalımızın Kültür müzesine girişi” yazıyor. Fotoğrafta mareşal üniformalı biri, elinde bastonla, yanındakilerle birlikte bir yapının girişine doğru yürüyor.</p>
{foto("0376", "“Mareşalımızın Kültür müzesine girişi”, 1938.", True)}
<p>Arkadaki yapı Tabakhane Camii’nin son cemaat yeriyle birebir örtüşüyor: tuğla ayaklı giriş, ahşap parmaklıklı korkuluk, revakın içindeki çapraz kafes desenli boyalı pano ve kutu frizi. Önde, öteki fotoğraflarda da görülen taş eserler (sütun başlıkları, mezar taşları) yerde duruyor. Yani cami 1938’de “Kültür müzesi” olarak kullanılıyordu ve Fevzi Çakmak burayı ziyaret etmiş. Fotoğraf merdivenin üstünden değil, girişe yürürken çekilmiş.</p>
<p>Fotoğrafın elimizdeki kopyası küçük (480 piksel). Daha büyük bir kopyası ya da aynı ziyaretin başka kareleri olan <a href="/gonder/">bize göndersin</a>.</p>
</section>

<section class="bolum ar-bolum">
<h2>4. Yeri: Vilayet binasının arkası</h2>
<p>Caminin adı mahallesinden geliyor. Hüsamettin Ataman’ın 1926 tarihli şehir planına dayanarak yazdığına göre, bugünkü eski Vilayet binasının yerinde o yıllarda <b>tabakhane</b> vardı; Başpınar’dan çıkıp şehri dolaşan ve 17 değirmeni çeviren su, tabakhanenin ortasından, yani bugünkü binanın altından geçiyordu. Tabakhane taşınınca boş kalan arsayı tabakhane esnafı bağışladı; mimar Sabri Oran’ın projesiyle C.H.P. Talebe Yurdu’nun temeli 24 Temmuz 1943’te bu arsada atıldı. Bina yıllarca yarım kaldı, 1952’de Vilayet Konağı yapılmasına karar verildi ve 1953’te tamamlandı.</p>
<p>1944–45’te C.H.P. Denizli Talebe Yurdu olarak yapılan, sonra Vilayet binası olan yapının inşaat fotoğraflarında cami binanın hemen arkasında görünüyor. Yurdun 1944 tarihli krokisinde de “yanındaki cami” işaretli. En açık kare, yurt binasının yan görünüşünü gösteren 25 Kasım 1945 tarihli fotoğraf: solda caminin kiremit çatısı, kemerli revakı ve şerefeli minaresi, sağda yükselen yeni bina bir arada.</p>
{foto("3462", "“C.H.P. Denizli yurt binasının yan görünüşü, 25 Kasım 1945 günkü durumu.” Solda Tabakhane Camii.", True)}
<figure class="ar-foto ar-genis"><img src="/img/arastirma/tb-vilayet.jpg" alt="Cami ile inşaat halindeki bina" width="1000" height="725" loading="lazy"><figcaption>Aynı fotoğraftan büyütme: caminin revakı, çatısı ve minaresi; sağda yurt (Vilayet) binası. (No. 3462)</figcaption></figure>
{ikili(foto("3467", "Aynı günden ikinci bir kare."), foto("3361", "1945: inşaat halindeki bina ve arkada minare."))}
{ikili(foto("3469", "Yurt binasının son durumu, 30 Aralık 1945; arkada minare."), foto("3426", "1944 krokisi: binanın bölümleri ve yanındaki cami."))}
</section>

<section class="bolum ar-bolum">
<h2>5. Hâlâ bilinmeyenler</h2>
<ul class="ar-liste">
  <li>Tabakhane Camii ne zaman yapıldı, kim yaptırdı?</li>
  <li>Ne zaman ve neden yıkıldı? Yerinde bugün ne var?</li>
  <li>İçinde de kalem işi süsleme var mıydı? Mihrabı, minberi, kitabesi neredeydi?</li>
  <li>Müze deposu ve “Kültür müzesi” olarak hangi yıllarda kullanıldı? 1938’de müzeydi; sonrası?</li>
  <li>Duvar resimleri hangi renklerdeydi?</li>
</ul>
<p>Hatırlayanlar, fotoğrafı olanlar <a href="/gonder/">bize yazabilir</a>; ekledikçe bu dosyayı güncelleyeceğiz.</p>
</section>

<section class="bolum ar-bolum ar-kaynak">
<h2>Kaynaklar</h2>
<ol>{kaynakca(KAYNAKLAR_TABAKHANE)}</ol>
<p class="kucuk">Tabakhane Camii’ne özel yazılı bir kaynak bulunamadı; dosya, arşivdeki fotoğrafların incelenmesine dayanır. Kalem işi camilerle ilgili genel bilgiler yukarıdaki kaynaklardandır.</p>
</section>
{__import__("sehir").dosya_seridi(E, yol)}
</article>"""
    og = f"{H['ORIGIN']}{MEDYA}/b/{no_f['0388']['id']}.jpg" if "0388" in no_f else None
    H["write"](yol, H["layout"](yol, "Tabakhane Camii: boyalı bir cami", body,
               desc="Denizli’de Vilayet binasının arkasındaki, dış duvarları boyalı desenlerle kaplı Tabakhane Camii: fotoğraflar, büyütülmüş ayrıntılar ve bilinmeyenler.", og=og, cls="sehir-s"))


KAYNAKLAR_RENK = [
    ("Gündem Gazetesi, “Tarihi evlerin rengi tartışma konusu oldu” (Buldan, oksit sarı ve çivit mavisi)", "https://www.gundemgazetesi.net/tarihi-evlerin-rengi-tartisma-konusu-oldu-52343h.htm"),
    ("Atılgan blog, “Kent mektupları” (kireç badanaya toz boya katılması)", "http://atilganblog.blogspot.com/2015/06/kent-mektuplar-eski-biryeldegirmenliye.html"),
    ("Anadolu Ajansı, “Denizli’nin asırlık renkli camilerinin duvarları çiçekli bahçeleri andırıyor”", "https://www.aa.com.tr/tr/kultur/denizlinin-asirlik-renkli-camilerinin-duvarlari-cicekli-bahceleri-andiriyor/3498177"),
    ("Hürriyet Seyahat, “Duvarları sanki resim galerisi” (Yazır Camii)", "https://www.hurriyet.com.tr/seyahat/duvarlari-sanki-resim-galerisi-23372940"),
    ("Yeni Asır, “Osmanlı’dan eşsiz örnekler barındıran Denizli’nin camileri yıllara meydan okuyor”", "https://www.yeniasir.com.tr/galeri/yasam/osmanlidan-essiz-ornekler-barindiran-denizlinin-camileri-yillara-meydan-okuyor"),
    ("Gazete Şehir, “Denizli’de ahşap direkli ve kalem işi camiler beğeni topladı”", "https://gazetesehir.com/haber/26528247/denizlide-ahsap-direkli-ve-kalem-isi-camiler-begeni-topladi"),
    ("Acıpayam Belediyesi, “Yazır Camii”", "https://www.acipayam.bel.tr/yazir-camii/"),
    ("Denizli İl Kültür ve Turizm Müdürlüğü, “Camiler”", "https://denizli.ktb.gov.tr/TR-211828/camiler.html"),
    ("“Denizli Kalem İşi Süslemeli Cami Motiflerinin Buldan Dokumasıyla Sembolik Etkileşimi” (makale)", "https://www.researchgate.net/publication/346086211_Denizli_Kalem_Isi_Suslemeli_Cami_Motiflerinin_Buldan_Dokumasiyla_Sembolik_Etkilesimi"),
    ("“Cumhuriyet Dönemi Sonrası Kalemişi Süsleme Geleneğini Devam Ettiren Denizli-Çameli Sarıkavak ve Akpınar Camileri” (makale)", "https://www.researchgate.net/publication/377085563_Cumhuriyet_Donemi_Sonrasi_Kalemisi_Susleme_Gelenegini_Devam_Ettiren_Denizli-Cameli_Sarikavak_ve_Akpinar_Camileri"),
]


def build_renkler(H):
    E, MEDYA, no_f, foto, ikili, kaynakca = _ortak(H)
    yol = "/arastirma/denizlinin-renkleri/"
    body = f"""<article class="arastirma">
<header class="sayfa-bas">
  <p class="dosya"><a href="/arastirma/">Araştırma dosyaları</a> · Şehrin hafızası</p>
  <h1>Siyah-beyazın altındaki <em>renkler</em></h1>
  <p class="giris">Eski fotoğraflarda Denizli evleri bembeyaz, camiler gri görünür. Oysa şehir renkliydi: evler saman sarısı ve çivit mavisiyle boyanır, camilerin duvarları çiçekli nakışlarla süslenirdi. Bu dosyada o renkleri bugün ayakta kalan, aslına uygun onarılmış yapılarla gösteriyoruz.</p>
</header>

<section class="bolum ar-bolum">
<h2>1. Fotoğraflar neden yanıltıyor?</h2>
<p>Eski siyah-beyaz filmler renkleri griye çevirir. Özellikle maviyi neredeyse beyaz, açık sarıyı da açık gri gösterir. Bu yüzden çivit mavisi ya da saman sarısı boyanmış bir ev, eski fotoğrafta beyaz badanalı gibi görünür. Arşivimizdeki <a href="/arastirma/tabakhane-camii/">Tabakhane Camii</a> fotoğraflarında da durum bu: nakışlar seçiliyor ama renkler bilinmiyor.</p>
</section>

<section class="bolum ar-bolum">
<h2>2. Saman sarısı ve çivit mavisi evler</h2>
<p>Eski Denizlililerin anlattığına göre Denizli evleri ağırlıklı olarak iki renge boyanırdı: <b>saman sarısı</b> ve <b>çivit mavisi</b>. Boya, kireç badanasına toz boya katılarak yapılırdı. Bu renkler bugün de, aslına uygun onarılan evlerde görülebiliyor. 2013’te Buldan’da restore edilen tarihi evlerde dış cephe için yine oksit sarı ve çivit mavisi seçilmişti.</p>
{ikili(foto("1898", "Konyalıoğlu Evi, “Mavi Ev”; Merkezefendi, Altıntop Mahallesi. Çivit mavisi cephe."), foto("1899", "Osman Bey Konağı (1903); Merkezefendi, Altıntop Mahallesi. Sarı cephe, yeşil pencere çerçeveleri."))}
{ikili(foto("1900", "Balcı Evi; Pamukkale, 15 Mayıs Mahallesi. Sarı cephe."), foto("1896", "Sürücü Evi (1908); Pamukkale, Fesleğen Mahallesi. Koyu mavi alt kat."))}
{ikili(foto("1895", "Atalar Mahallesi, İstiklal Caddesi’ndeki Denizli Evi. Cephede kabartma süsler."), foto("1897", "Abdüllüoğlu Evi; Atalar Kentsel Sit Alanı’nın altında."))}
<p class="ar-not">Çaybaşı çevresindeki sokaklarda restore edilen evlerin renkli fotoğrafları arşivimizde henüz yok. Çeken ya da elinde olan <a href="/gonder/">bize göndersin</a>; bu bölüme ekleyelim.</p>
</section>

<section class="bolum ar-bolum">
<h2>3. Boyalı, nakışlı camiler</h2>
<p>Denizli ve ilçeleri, duvarları kalem işi (boyalı nakış) ile süslenmiş camiler bakımından çok zengindi. Bu camilerin çoğu 18. ve 19. yüzyılda yapıldı; duvarlarında bitki boyalarıyla çizilmiş vazolar, çiçek demetleri, servi ağaçları, kandiller ve geometrik bantlar var. İl Kültür ve Turizm Müdürlüğü’ne göre ilde bugün 15 tescilli kalem işi cami var; küçük mescitlerle sayı 20’yi buluyor.</p>
<p>Ayakta kalan ve bilinen örneklerden bazıları:</p>
<ul class="ar-liste">
  <li><b>Yazır Camii</b> (Acıpayam, Yazır): 1797–99’da Hacı Ömer Ağa yaptırmış. İlin en bilinen boyalı camisi; duvarları baştan sona çiçek ve gül nakışlı. Ayakta kalan ve onarılan örneklerin başında geliyor.</li>
  <li><b>Boğaziçi Camii</b> (Baklan): Tavanı, kemerleri ve minberindeki kalem işleriyle tanınıyor. Kaynaklarda yapım tarihi 1771 olarak geçiyor.</li>
  <li><b>Savranşah Camii</b> (Çivril, Savran): 1882’de yapılmış; mihrabında ve direklerinde kalem işi var.</li>
  <li><b>Belenardıç / Akköy</b> camisi: son cemaat yeri ve harim duvarlarının tamamı nakışlı.</li>
  <li><b>Bayat</b> (Çivril) camisi: araştırmalarda kalem işi örnekler arasında anılıyor.</li>
  <li><b>Sarıkavak ve Akpınar camileri</b> (Çameli): Cumhuriyet’ten sonra da kalem işi geleneğinin sürdüğünü gösteren örnekler.</li>
</ul>
{ikili(foto("1901", "Savranşah Camii (1882), Çivril: boyalı son cemaat yeri, yeşil direkler."), foto("2931", "Güney, Eziler köyü camisi, 1975: boyalı mihrap ve kilimler (Josephine Powell)."))}
</section>

<section class="bolum ar-bolum">
<h2>4. Yıkılanlar, viran olanlar</h2>
<p>Bu camilerin pek azı bugüne sağlam ulaşabildi. Bir kısmı onarıldı, ama çoğu ya viraneye döndü ya da Tabakhane Camii gibi tamamen yok oldu. Denizli’nin hemen her ilçesinde, pek çok köyünde hâlâ boyalı nakışlı bir cami var. Çoğu ibadete kapalı. Bazıları yeni yapılan kubbeli camilerin hemen yanında, damı çökmüş, nakışları dökülmüş hâlde duruyor. Hikâyelerini bilen de pek kalmadı.</p>
<p>Kültür Müdürlüğü, Honaz’daki Sultan Murat Camii’nin oldukça harap olduğunu belirtiyor. Onarımların kendisi de tartışma konusu olabiliyor: Yazır Camii’nin onarımında özgün kalem işlerinin zarar gördüğü yazıldı, başka haberlerde ise onarımın aslına uygun yapıldığı söylendi. Hangisinin doğru olduğunu yerinde görenler bize yazabilir.</p>
<p>Köyünüzdeki eski camiyi, nakışlarını, bir zamanlar nasıl olduğunu biliyorsanız; fotoğrafı varsa <a href="/gonder/">gönderin</a>. Kaybolmadan kayda geçirelim.</p>
</section>

<section class="bolum ar-bolum ar-kaynak">
<h2>Kaynaklar</h2>
<ol>{kaynakca(KAYNAKLAR_RENK)}</ol>
<p class="kucuk">Evlerin renklerine dair bilgiler büyük ölçüde sözlü anlatıma dayanır. Renkli fotoğraflar arşivimizdeki “Eski yapılar bugün” albümündendir.</p>
</section>
{__import__("sehir").dosya_seridi(E, yol)}
</article>"""
    og = f"{H['ORIGIN']}{MEDYA}/b/{no_f['1898']['id']}.jpg" if "1898" in no_f else None
    H["write"](yol, H["layout"](yol, "Siyah-beyazın altındaki renkler", body,
               desc="Denizli evlerinin saman sarısı ve çivit mavisi renkleri, ilin boyalı nakışlı camileri: ayakta kalanlar ve kaybolanlar.", og=og, cls="sehir-s"))


KAYNAKLAR_TAS = [
    ("Denizli Haber, Seval Uysal, “Taş atölyelerin dili olsa anlatsa…” (8 Nisan 2015)", "https://arsiv.denizlihaber.com/yazarlar/seval-uysal/tas-atolyelerin-dili-olsa-anlatsa/"),
    ("Denizli Haber, Seval Uysal, “Zorlu Müzesi ne oldu?” (25 Ekim 2013)", "https://arsiv.denizlihaber.com/yazarlar/seval-uysal/zorlu-muzesi-ne-oldu/"),
    ("BirGün, “Mücadele sonuç verdi: Taş atölyeler kent müzesi olacak”", "https://www.birgun.net/haber/mucadele-sonuc-verdi-tas-atolyeler-kent-muzesi-olacak-336428"),
    ("Arkitera, “Taş binalar yıkılmayacak”", "https://www.arkitera.com/haber/tas-binalar-yikilmayacak/"),
    ("Arkitera, “Denizli’deki Taş Atölyeler müze olacak”", "https://www.arkitera.com/haber/denizlideki-tas-atolyeler-muze-olacak/"),
    ("İstanbul Bilgi Üniversitesi KPY, “Denizli’deki Taş Atölyeler müze olacak”", "https://kpy.bilgi.edu.tr/tr/haber/denizli-deki-tas-atolyeler-muze-olacak/861"),
    ("Hürriyet Ege, “Denizli’de taş binalar için süpürgeli eylem”", "https://www.hurriyet.com.tr/ege/denizli-de-tas-binalar-icin-supurgeli-eylem-28703838"),
    ("Haberler.com, “Denizli’de taş binalar şimdilik kurtuldu”", "https://www.haberler.com/guncel/denizli-de-tas-binalar-simdilik-kurtuldu-5665876-haberi/"),
    ("Mimarlar Odası Denizli Şubesi, “Taş Atölyeler Kent Müzesi değerlendirme toplantısı”", "https://www.denizlimimarlarodasi.org.tr/haber-detay-TAS-ATOLYELER-KENT-MUZESI-DEGERLENDIRME-TOPLANTISI.html"),
    ("Mimarlar Odası Denizli Şubesi, Mimarın Gündemi 2021/1", "https://www.denizlimimarlarodasi.org.tr/uploads/mimaringundemi/mimarin_gundemi_2021-1.pdf"),
    ("Evrensel, “Mimarlar Odası Denizli Şubesi, Taş Atölyelerin Kent Müzesi olmasındaki emeğinin yok sayılmasını eleştirdi”", "https://www.evrensel.net/haber/513887/mimarlar-odasi-denizli-subesi-tas-atolyelerin-kent-muzesi-olmasindaki-emeginin-yok-sayilmasini-elestirdi"),
    ("D20 Haber, Yaşar Tok, “Taş atölyeleri kim kurtardı?”", "https://d20haber.com/yazarlar/yasar-tok/tas-atolyeleri-kim-kurtardi/"),
    ("Denizli Büyükşehir Belediyesi, “Denizli’nin ilk ve tek Kent Müzesi açıldı”", "https://www.denizli.bel.tr/Default.aspx?k=haber-detay&id=22712"),
    ("Türkiye Müzeleri, “Denizli Kent Müzesi”", "https://www.turkishmuseums.com/museum/detail/22363-denizli-kent-muzesi/22363/1"),
]


def build_tas(H):
    E, MEDYA, no_f, foto, ikili, kaynakca = _ortak(H)
    yol = "/arastirma/tas-atolyeler/"
    body = f"""<article class="arastirma">
<header class="sayfa-bas">
  <p class="dosya"><a href="/arastirma/">Araştırma dosyaları</a> · Şehrin hafızası</p>
  <h1>Taş Atölyeler: <em>yıkımdan</em> müzeye</h1>
  <p class="giris">Vilayetin hemen yanındaki eski Erkek Sanat Okulu’nun, sonraki adıyla Endüstri Meslek Lisesi’nin taş atölye binaları yıkılmak istendi. Mimarlar, okulun eski öğrencileri ve Denizlililer yıllarca direndi; mahkeme binaları korudu. Bugün bu taş binalar Denizli Kent Müzesi.</p>
  <p class="ar-not">Kaynaklar arasında bazı tarihler farklı veriliyor; bunları ayrıca belirttik. Okulda okumuş, atölyelerde çalışmış olanlar hatıralarını <a href="/gonder/">bize yazabilir</a>.</p>
</header>

<section class="bolum ar-bolum">
<h2>1. Okul ve atölyeler</h2>
<p>Taş atölyeler, Erkek Sanat Okulu’nun uygulama binalarıydı. Okul, binası olmadan açılmış; ilk yıllarında geçici öğrenci yurdunun binasında ders vermişti. Okul daha sonra Endüstri Meslek Lisesi, en son Yusuf Batur Endüstri Meslek Lisesi adını aldı. Yığma taş duvarlı, kiremit çatılı, geniş pencereli bu binalarda tesviye, metal, elektrik gibi bölümlerin atölyeleri vardı. Kuşaklar boyunca Denizli’nin ustaları, teknisyenleri burada yetişti; Eski Denizli sayfasının kurucusu Mustafa Ünal da bu okulun öğrencisiydi.</p>
<h3>Mimarı ve ustaları</h3>
<p>Gazeteci Seval Uysal’ın 2015’te Denizli Haber’de yayımlanan araştırmasına göre taş atölyelerin mimarı <b>Selçuk Milar</b>’dır. 1917 İstanbul doğumlu Milar, Güzel Sanatlar Akademisi’nden sonra Ankara’da Erkek Teknik Öğretim Müşavirliği’nin mimari bürosunda Alman mimar Paul Bonatz’la birlikte çalıştı. Denizli Erkek Sanat Okulu’nun projesini 1943–45 arasında çizdi, inşaatın kontrolörlüğünü de yaptı; benzerini Malatya Erkek Sanat Okulu için de tasarladı. 1950 seçimlerindeki ünlü “Yeter! Söz milletindir” afişini hazırlayan da odur.</p>
<p>Atölyeler 1945’te bitti. Aynı adadaki Vilayet binası 1953’te, Kız Meslek Lisesi 1957’de tamamlandı; üçü birlikte Birinci Cumhuriyet dönemi mimarisinin Denizli’deki örnekleriydi. Birbirine paralel, iç avlularla bağlanan üç taş binada torna, tesviye ve motor atölyeleri vardı. Mimar Cengiz Bektaş binaları “çağının en iyi örneklerinden biri” diye tanımlıyor.</p>
<p>İnşaatı çocukken izleyenler arasında sanayici Esat Sivri ve Cengiz Bektaş da vardı. Mimar Süleyman Boz, babasının Çamlık dağından eşeklerle taş taşıdığını anlatır. Yapımda Denizli’deki Ermeni ve Yahudi taş ustalarının, Hitler Almanyası’ndan kaçıp Türkiye’ye sığınan ustaların da çalıştığı söylenir; bunu doğrulayan bir belge bulamadık.</p>
<p class="ar-not">Arşivimizdeki bir fotoğraf “otuzlu yıllar” notuyla geliyor; kaynaklara göre binalar 1943–45’te yapıldığı için bu tarih yanlış olabilir. Bilen yazsın.</p>
{ikili(foto("0524", "Erkek Sanat Okulu’nun taş binaları; arkada Gazi İlkokulu ve Karcı Dağı. Otuzlu yıllar."), foto("0507", "Altmışlarda Ulu Cami, müze, Vakıflar Hamamı, eski garaj ve taş atölyeler."))}
{ikili(foto("0886", "Endüstri Meslek Lisesi, metal işleri atölyesi, 1979."), foto("0586", "Endüstri Meslek Lisesi; sağda metal işleri atölyesi."))}
{ikili(foto("0887", "1984–85: okul bahçesinde 1-N Elektrik sınıfı; arkada eski Vilayet binası."), foto("0802", "Elektrik atölyesinin önü, 1986."))}
</section>

<section class="bolum ar-bolum">
<h2>2. Yıkım kararı</h2>
<p>Vilayet binasının yanındaki bu alana bir arkeoloji müzesi yapılması planlandı. İş insanı Ahmet Nazif Zorlu ile Kültür ve Turizm Bakanlığı arasında 22 Eylül 2012’de Laodikeia’da bir protokol imzalandı; mimar Kayhan Çakanel’in projesiyle Valilik binasının arkasına 14 bin metrekarelik bir “Zorlu Denizli Arkeoloji Müzesi” yapılacaktı. Taş atölyelerin yıkılması bu müzeye yer açmak içindi; müze ise hiç yapılmadı. Aydın Kültür Varlıklarını Koruma Bölge Kurulu 2010’da binaların tescilini kaldırdı; “tarihî değeri yok” denilerek yıkılmalarının önü açıldı. Okulun öteki binaları zamanla yıkıldı.</p>
{foto("0798", "Yıkılan Endüstri Meslek Lisesi’nin giriş kapısı, 1986.", True)}
</section>

<section class="bolum ar-bolum">
<h2>3. Mücadele</h2>
<p>Dava sürerken binalar kendi hâline bırakıldı; Seval Uysal’ın deyişiyle “terk et, yak, yık” politikası işlemeye başladı. Mimarlar Odası Denizli Şubesi taş atölyelerin korunması için mücadele başlattı. Binaların önünde eylemler yapıldı; basına “süpürgeli eylem” diye yansıyan bir eylem de bunlardan biriydi.</p>
<ul class="ar-liste">
  <li><b>31 Ocak 2014:</b> Mimarlar Odası, yıkımın durdurulması için Denizli İdare Mahkemesi’nde dava açtı.</li>
  <li><b>6 Şubat 2014:</b> Mahkeme yürütmeyi durdurma kararı verdi. Dava süresince iki kez bilirkişi keşfi yapıldı, farklı tarihlerde beş ayrı yürütmeyi durdurma kararı verildi.</li>
  <li><b>18 Eylül 2015:</b> Mahkeme binaların tescil edilip korunmasına karar verdi. Kararda binaların mimarisi ve depreme dayanıklılığı da gerekçe olarak anıldı. (Karar basına 2016 başında yansıdı.)</li>
  <li><b>2019:</b> Karar kesinleşti; taş atölyelerin olduğu gibi korunarak müze olarak kullanılmasının yolu açıldı.</li>
</ul>
</section>

<section class="bolum ar-bolum">
<h2>4. Kent Müzesi</h2>
<p>Şubat 2021’de Kültür ve Turizm Bakanlığı, Denizli Valiliği ve Denizli Büyükşehir Belediyesi arasında taş atölyelerin Kent Müzesi olarak kullanılması için protokol imzalandı (kaynaklarda 5 ve 10 Şubat olarak iki farklı tarih geçiyor). Binaları Büyükşehir Belediyesi restore etti.</p>
<p><b>Denizli Kent Müzesi 13 Mart 2024’te açıldı.</b> Yaklaşık 2.500 metrekare kapalı alanda dokuz sergi salonu var: kent tarihi, kentleşme ve ticaret, dokumacılık, tarım ve sanayi, Millî Mücadele, Denizli’de müzik, gündelik yaşam ve resim. Resim salonu Denizlili ressam İbrahim Çallı’nın adını taşıyor.</p>
<p>Açılıştan sonra Mimarlar Odası Denizli Şubesi, binaların kurtarılmasında on yılı aşan emeğinin anılmamasını eleştirdi. Taş atölyeleri kimin kurtardığı yerel basında da tartışıldı.</p>
<p class="ar-not">Aynı yıllarda yanı başındaki Kız Meslek Lisesi’nin binası yıkıldı. Okulun öteki binaları da bugün yok; geriye yalnızca taş atölyeler kaldı.</p>
</section>

<section class="bolum ar-bolum">
<h2>5. Hâlâ bilinmeyenler</h2>
<ul class="ar-liste">
  <li>Atölyeler tam olarak hangi yıl, kimin projesiyle yapıldı?</li>
  <li>Hangi binada hangi atölye vardı?</li>
  <li>Okulun yıkılan öteki binalarının fotoğrafları kimde var?</li>
</ul>
<p>Okulun öğrencileri, öğretmenleri ve mücadeleye katılanlar <a href="/gonder/">bize yazabilir</a>; ekledikçe bu dosyayı güncelleyeceğiz.</p>
</section>

<section class="bolum ar-bolum ar-kaynak">
<h2>Kaynaklar</h2>
<ol>{kaynakca(KAYNAKLAR_TAS)}</ol>
</section>
{__import__("sehir").dosya_seridi(E, yol)}
</article>"""
    og = f"{H['ORIGIN']}{MEDYA}/b/{no_f['0524']['id']}.jpg" if "0524" in no_f else None
    H["write"](yol, H["layout"](yol, "Taş Atölyeler: yıkımdan müzeye", body,
               desc="Denizli’de Erkek Sanat Okulu’nun taş atölyeleri: yıkım kararı, Mimarlar Odası’nın davası ve Denizli Kent Müzesi.", og=og, cls="sehir-s"))


KAYNAKLAR_HOYRAT = [
    ("Denizli Haber, Kent Belleği, Hüsamettin Ataman, “Türkler Denizli’ye ne zaman geldi?” (31 Ağustos 2012)", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/turkler-denizliye-ne-zaman-geldi-3/"),
    ("Denizli Haber, Kent Belleği, Hüsamettin Ataman, “Denizli’nin 1926 tarihli şehir planı” (24 Nisan 2012)", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/denizlinin-1926-tarihli-sehir-plani/"),
    ("Denizli Haber, Kent Belleği, Hüsamettin Ataman, “Denizli Ulu Cami nasıl yıkıldı?” (1 Mayıs 2012)", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/denizli-ulu-cami-nasil-yikildi/"),
    ("Denizli Haber, Kent Belleği, Hüsamettin Ataman, “Delikliçınar Yeni Cami nasıl yapıldı?” (4 Haziran 2012)", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/deliklicinar-yeni-cami-nasil-yapildi/"),
    ("Denizli Haber, Seval Uysal, “Şehir hakkı için Koca Mektep’e dokunma!” (27 Mart 2015)", "https://arsiv.denizlihaber.com/yazarlar/seval-uysal/sehir-hakki-icin-koca-mektepe-dokunma/"),
    ("Denizli Haber, Seval Uysal, “Zorlu Müzesi ne oldu?” (25 Ekim 2013)", "https://arsiv.denizlihaber.com/yazarlar/seval-uysal/zorlu-muzesi-ne-oldu/"),
    ("TDV İslâm Ansiklopedisi, “Denizli”", "https://islamansiklopedisi.org.tr/denizli"),
    ("“Denizli ve Çevresinde Avşar Türkmenleri” (makale, DergiPark)", "https://dergipark.org.tr/en/download/article-file/2891880"),
    ("Vikipedi, “Kaleiçi, Merkezefendi”", "https://tr.wikipedia.org/wiki/Kalei%C3%A7i,_Merkezefendi"),
    ("Kültür Envanteri, “Kaleiçi Surları, Denizli”", "https://kulturenvanteri.com/en/yer/kaleici-surlari-denizli/"),
    ("“Tarihi Çevrede Morfolojik Analiz; Kaleiçi, Denizli Örneği” (makale)", "https://gcris.pau.edu.tr/bitstream/11499/25994/2/Tarihi%20%c3%87evrede%20Morfolojik%20Analiz%3b%20Kalei%c3%a7i%2c%20Denizli%20%c3%96rne%c4%9fi.pdf"),
    ("Haber Kaos, “Denizli’nin tarihi pazar yeri: Kaleiçi Çarşısı”", "https://www.haberkaos.com/denizlinin-tarihi-pazar-yeri-kaleici-carsisi/"),
    ("Denizli 24 Haber, “Kaleiçi Kapalı Pazar Yeri yıkılıyor”", "https://www.denizli24haber.com/denizli/denizlide-kaleici-kapali-pazar-yeri-yikiliyor-izin-cikti/75894"),
    ("Denizli 24 Haber, “Denizli’de yıllarca hizmet veren bina yıkılıyor” (Özel İdare İşhanı)", "https://denizli24haber.com/denizli/denizlide-yillarca-hizmet-veren-bina-yikiliyor/78950"),
    ("“Ekonomik Gelişmişliğin Göçler Üzerindeki Etkisi: Denizli Örneği” (makale)", "https://www.researchgate.net/publication/338383198_Ekonomik_Gelismisligin_Gocler_Uzerindeki_Etkisi_Denizli_Ornegi"),
    ("Ege Coğrafya Dergisi, cilt 27 (2), 2018", "https://dergipark.org.tr/en/download/article-file/600635"),
    ("Arkitera, “Denizli kentsel mekânında değişim”", "https://www.arkitera.com/gorus/denizli-kentsel-mekaninda-degisim/"),
    ("Evrensel, “Sarayın koleksiyonu mu, halkın gölgesi mi” (İstiklal Caddesi’nin genişletilmesi)", "https://www.evrensel.net/yazi/99850/sarayin-koleksiyonu-mu-halkin-golgesi-mi"),
    ("Denizli Haber, “Belleğini yitiren kent: Denizli”", "https://arsiv.denizlihaber.com/ozgun/kahve-sohbetleri/bellegini-yitiren-kent-denizli/"),
    ("Denizli Haber, “Kimliğini arayan şehir…”", "https://arsiv.denizlihaber.com/ozgun/isin-asli/kimligini-arayan-sehir/"),
    ("Denizli Haber, “Denizli’nin Vilayet binasıyla imtihanı”", "https://www.denizlihaber.com/ozgun/isin-asli/denizlinin-vilayet-binasiyla-imtihani/"),
    ("Denizli Haber, Kent Belleği, Hüsamettin Ataman, “Vilayet konağı yıkılacak mı, yıkılmayacak mı?” (23 Ocak 2013)", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/denizli-vilayet-konagi-yikilacak-mi-yikilmayacak-mi/"),
    ("Haber Acıpayam, “Valilik taşındı” (Mayıs 2013)", "https://www.haberacipayam.com/haber/VALiLiK-TAsINDI-3399"),
    ("EMO Denizli Şubesi, “Kız Meslek Lisesi yıkımı ile ilgili savcılığa suç duyurusu”", "https://www.emo.org.tr/genel/bizden_detay.php?kod=77179&tipi=2&sube=3"),
    ("Denizli Post, “Denizli’de bir tarih daha yıkıldı”", "https://denizlipost.com/kent/denizlide-bir-tarih-daha-yikildi/"),
    ("Hürriyet Ege, “Taş binalara yıkım kararı”", "https://www.hurriyet.com.tr/ege/tas-binalara-yikim-karari-25302572"),
    ("Yaşayan bellekte Denizli (tez, YÖK Açık Bilim)", "https://acikbilim.yok.gov.tr/handle/20.500.12812/235029"),
]


def build_hoyrat(H):
    E, MEDYA, no_f, foto, ikili, kaynakca = _ortak(H)
    yol = "/arastirma/hoyratca-yasanan-sehir/"
    body = f"""<article class="arastirma">
<header class="sayfa-bas">
  <p class="dosya"><a href="/arastirma/">Araştırma dosyaları</a> · Şehrin hafızası</p>
  <h1>Hoyratça <em>yaşanan</em> bir şehir</h1>
  <p class="giris">1950’lerden sonra Denizli öyle bir hoyratlıkla yaşandı ki bugün eski olan hemen her şey yıkılmış bir şehirde oturuyoruz. Kalanların çoğu davalarla, itirazlarla, büyük zorluklarla korunabildi; çoğu da yetmedi, gitti. Bu yazı, şehrin ilk çekirdeği Kaleiçi’nden bugünkü Valilik binasına kadar neyin, ne zaman, nasıl kaybolduğunu anlatıyor.</p>
  <p class="ar-not">Yazı, Eski Denizli’nin kurucusu Mustafa Ünal’ın anlattıklarıyla arşivimizdeki fotoğrafları ve yayımlanmış kaynakları birleştiriyor. Kaynağı olan bilgiler sonda sıralandı; kesin olmayanlar öyle yazıldı.</p>
</header>

<section class="bolum ar-bolum">
<h2>1. Başlangıç: Kaleiçi</h2>
<p>Denizli’nin bugünkü yerinde ilk Türk yerleşimi Kaleiçi’dir. Türkler bu topraklarda ilk kez 1070’te göründü; Laodikeia bölgesi 1076–77’de alındı, Haçlı seferleriyle el değiştirdi ve 1206–1207’de kesin olarak Selçuklulara geçti. Türkler antik Laodikeia’ya yerleşmediler. Eski kent zamanla terk edildi; adı Türkçede “Lâdik” oldu. Yeni yerleşim, suyu bol olduğu için bugünkü Kaleiçi’nde kuruldu. 1333’te buradan geçen İbn Battuta, Lâdik’e “Donguzlu” da dendiğini yazar; şehrin adı zamanla Tonguzlu, sonra Denizli’ye döndü.</p>
<p>Kaleiçi Selçuklular, Lâdik (İnançoğulları) Beyliği, Germiyanoğulları ve Osmanlılar döneminde şehrin kalbi oldu. Surların 13. yüzyılda, 1236–1246 yılları arasında Selçuklu valisi Seyfeddin Karasungur tarafından yaptırıldığı ya da baştan onarıldığı yazılır. İbn Battuta Denizli’yi yedi camisi ve güzel çarşılarıyla Anadolu’nun en güzel şehirlerinden biri sayar. Aynı vali, Esedüddin Ayaz’ın temelini attığı hamamı 1246’da tamamlatmıştır; bugün “Germiyanoğulları Hamamı” diye bilinen bu yapı hâlâ ayakta. Türklerin şehirdeki ilk camilerinden Ulu Cami de Kaleiçi’nin hemen yanındaydı.</p>
{ikili(foto("0730", "Osmanlı döneminde Kaleiçi Çarşısı; kemerli bir kapı, dükkânlar ve kalabalık. Yılı bilinmiyor."), foto("1902", "Kaleiçi’nde 1246’da tamamlanan hamam, bugün Germiyanoğulları Hamamı."))}
</section>

<section class="bolum ar-bolum">
<h2>2. Kaleiçi’nin silinişi</h2>
<p>Kaynaklarda dış surların zamanla tamamen yok olduğu, iç surların ise ancak yer yer izlerinin kaldığı yazılır. Kaleiçi’nin asıl silinişi 1960’lar ve 1970’lerde oldu. Eski dükkânlar, kapılar, çeşmeler, hanlar birer birer yıkıldı; yerlerine beton işhanları yükseldi. Kaleiçi Çeşmesi bugünkü Babadağlılar İşhanı’nın orada duruyordu, o da gitti. Aynı yerde bir zamanlar şehrin yapılanmasına yön veren Ahi Toman (Duman) Tekkesi vardı.</p>
{ikili(foto("3325", "Kaleiçi Aydın Kapısı, 1974–1980. Hasan Gönüllü arşivi."), foto("3338", "Kaleiçi’nin alt tarafı, Ahi Sinan Caddesi’ne bakış: yıkım ve kamyon, 1974–1980. Hasan Gönüllü arşivi."))}
{ikili(foto("0349", "Babadağlılar İşhanı inşaatı, 1973–1974."), foto("0057", "Bugünkü Belediye İşhanı’nın temeli. Burada tarihi bir han vardı."))}
<p>Belediye İşhanı yapılmadan önce o alanda tarihi bir han olduğu biliniyor. Kaleiçi’nin son surlarının da orada olduğu anlatılır; ama bunu doğrulayan bir belge ya da fotoğraf bulamadık. Bilen yazsın.</p>
<h3>Kaleden kalan tek duvar</h3>
<p>Bugün Kaleiçi’nin arka tarafında, Eskipazar yerinin alt kısmında taştan bir duvar duruyor. Kaleden geriye kalan tek yapı olarak bu duvar gösterilebilir. Duvar zamanında üstündeki yapılara istinat duvarı ve temel olarak kullanıldığı için yıkılmadan kalmış. Kaynaklarda da Dört Çeşme tarafında sur duvarlarının açığa çıkarıldığı ve yer yer 3–4 metre yüksekliğe ulaştığı, kuzeybatı cephesindeki sur izleri boyunca bir park düzenlendiği yazıyor.</p>
{foto("1903", "Kaleiçi’nden kalan sur duvarı; üstünde evler. Duvar uzun süre istinat duvarı olarak kullanıldığı için ayakta kalmış.", True)}
<p>Kaleiçi 1991’den beri I. derece arkeolojik sit alanı. Ama koruma kararı geldiğinde korunacak pek bir şey kalmamıştı.</p>
</section>

<section class="bolum ar-bolum">
<h2>3. Hızla büyüyen şehir</h2>
<p>1920’lerden 1950’ye kadar sakin büyüyen Denizli, 1950’den sonra göçle hareketlendi. Karayolları gelişti, dokuma ve tekstil büyüdü, çevre köylerden ve ilçelerden şehre göç başladı. Sanayi şehrin içinde kurulduğu için bir yanda gecekondular, öte yanda yoğun apartmanlaşma başladı; eski şehir silueti kayboldu.</p>
<p>Hüsamettin Ataman’ın yazdığına göre Denizli çağdaş anlamda bir imar planına ancak 1970’lerde kavuştu; o zamana kadar belediye, 1926’da Fransız harita mühendisleriyle hazırlanan, Osmanlı harfleriyle yazılmış şehir planını kullandı. Bu plan, kaybolan şehrin en ayrıntılı belgesidir: 21 mezarlık, 17 değirmen, Kaleiçi’nin tek tek işaretlenmiş dükkânları. Bugünkü yeni Ulu Cami’nin, Borsa’nın ve çok katlı otoparkın yeri o planda şehrin en büyük mezarlığı Zeytinlik Mezarlığı’dır.</p>
<p>Bu dönemde yollar da genişledi. 1950’lerde Belediye Başkanı Turan Bahadır döneminde İstiklal Caddesi genişletilirken asırlık çınarlar kesildi; 1964’te yerlerine Antalya’dan getirilen palmiyeler dikildi. Delikliçınar’ın eski camisi Fatma Hoca Camii de bu genişletme sırasında, yerine Yeni Cami yapılırken yıkıldı; meydanın buluşma yeri Meserret Kıraathanesi ve Oteli de 1980’lerde gitti. 1960’ların imar planlarının eski sokakları korumayı öngördüğü, ama bunun uygulanamadığı, Mimarlar Odası’nın mücadelesinin de sonuç vermediği anlatılır. 1976 depremi şehrin dönüşümünde bir kırılma noktası oldu; depremler bahane edilerek sokak sokak tarihi çevrenin yok edildiği yazılır.</p>
{ikili(foto("0472", "1963: Vilayet ve Meslek Lisesi; ileride Ulu Cami’nin minaresi."), foto("0468", "Özel İdare İşhanı’nın temel kazısı, 1974. Bina 2019’da yıkıldı."))}
<h3>Asıl başrol: rant</h3>
<p>Bu yıkımda yalnızca yerel yönetimlerin rolü yok. Asıl başrolü, eski evini, dükkânını, hanını bir an önce yıkıp yerine kat çıkmak isteyen arsa sahiplerinin rant iştahı oynadı. Yap-sat ile yükselen her apartman, bir bahçeli evin, bir çeşmenin, bir sokağın sonu oldu. Yerel yönetimler ve kurullar bu iştahı çoğu zaman durdurmadı; kimi zaman yolunu açtı.</p>
</section>

<section class="bolum ar-bolum">
<h2>4. Birer birer giden yapılar</h2>
<p>Arşivimizden ve kaynaklardan derlediğimiz kayıplardan bazıları:</p>
<ul class="ar-liste">
  <li><b>1953:</b> Delikliçınar’daki Fatma Hoca Camii, Yeni Cami yapılırken yıkıldı.</li>
  <li><b>1962:</b> Türkiye’nin ilk özel hastanesi olarak anılan Dr. Hamdi Berkman’ın hastanesi yıkıldı.</li>
  <li><b>1960’lar–1970’ler:</b> Kaleiçi’nin büyük bölümü, Kaleiçi Çeşmesi, Belediye İşhanı’nın yerindeki tarihi han.</li>
  <li><b>1970’ler:</b> 1933’te Halkevi olarak yapılan, sonra belediye binası olan yapı yıkıldı; yerinde bugün Atatürk Parkı var. Bugünkü Cumhuriyet Parkı’nın yerindeki, 1884’te yapılan ilk Hükümet Konağı da 1970’lerde yıkıldı.</li>
  <li><b>1980’ler:</b> Delikliçınar’daki Meserret Kıraathanesi ve Oteli yıkıldı.</li>
  <li><b>1983 sonrası:</b> Bir uzman raporunda korunması önerilen <a href="/arastirma/caybasi/">Çaybaşı evleri</a> yıkıldı.</li>
  <li><b>2002:</b> Yıkımı için belediye 1986’da karar almıştı; 750 yılı aşkın <a href="/arastirma/ulu-cami/">Ulu Cami</a> Haziran 2002’de bir gece yıkıldı.</li>
  <li><b>18 Haziran 2010:</b> Kız Meslek Lisesi gece başlayan bir yıkımla yok edildi; Elektrik Mühendisleri Odası Denizli Şubesi savcılığa suç duyurusunda bulundu.</li>
  <li><b>2011:</b> Vakıflar Öğrenci Yurdu yıkıldı.</li>
  <li><b>2019:</b> Özel İdare İşhanı yıkıldı; arkasından Germiyanoğulları Hamamı yeniden göründü.</li>
</ul>
{ikili(foto("3363", "Halkevi, sonra Belediye binası: yıkılmadan önce ve sonra. Yanda Gazi İlkokulu ve çok sonra yıkılan Kız Meslek Lisesi."), foto("0631", "Kız Meslek Lisesi, 1965."))}
<p>Hüsamettin Ataman, 2013’te yazdığı bir yazıda Denizlililerin bir araya geldiğinde sıraladığı “keşke”leri şöyle aktarır: “Keşke Ulu Cami yıkılmasaydı, keşke Memleket Hastanesi yıkılmasaydı, keşke ilk Hükümet Konağı yıkılmasaydı, keşke İncilipınar’daki eski havuz parkın bir köşesinde korunsaydı, keşke Kız Meslek Lisesi yıkılmasaydı, keşke eski Vali Evi yıkılmasaydı, keşke Kurşunluoğlu Konağı yanmasaydı…” Ve ekler: “Bu keşkeler konusunda, birkaç olumlu girişim dışında, Denizli iyi bir sınav veremedi ne yazık ki.”</p>
<p>Tam liste ve fotoğraflar için: <a href="/kaybolan-denizli/">Kaybolan Denizli</a>.</p>
</section>

<section class="bolum ar-bolum">
<h2>5. Okulların yerine yeni Valilik</h2>
<p>Vilayetin çevresi bir zamanlar şehrin okul mahallesiydi: Gazi İlkokulu, Kız Meslek Lisesi, Erkek Sanat Okulu’nun (Endüstri Meslek Lisesi) taş binaları. 2009’da bu alan için bir yanda kent müzesi ve kent meydanı tartışılırken, öte yanda yeni Valilik binasının yapımına başlandı. Kız Meslek Lisesi 2010’da, “Hükümet Konağı ve dev meydan projesi” çerçevesinde yıkıldı. 2012’de Valilik binasının arkasına Zorlu Arkeoloji Müzesi yapılacağı açıklandı, taş atölyeler bunun için yıkılmak istendi; müze yapılmadı. 2015’te sıra şehrin en eski okul binalarından Koca Mektep’e (Denizli Lisesi) geldi: binanın belediyeye devri gündeme geldi, mezunları “Okuluma dokunma” diyerek karşı çıktı. Endüstri Meslek Lisesi’nin binaları da gitti. Valilik 7 Mayıs 2013’te yeni binasına taşındı.</p>
<p>Okulların yerinde bugün, şehrin hiçbir geçmişine benzemeyen ucube bir Valilik binası duruyor. Endüstri Meslek Lisesi’nin yalnızca taş atölyeleri, Mimarlar Odası’nın açtığı davalarla kurtarılabildi; bugün <a href="/arastirma/tas-atolyeler/">Denizli Kent Müzesi</a>.</p>
{foto("0529", "Sağda Sanat Okulu, karşıda yeni yıkılan Özel İdare İşhanı.", True)}
</section>

<section class="bolum ar-bolum">
<h2>6. Ne kaldı?</h2>
<p>Kaleiçi’nden bir hamam ve bir sur duvarı. Endüstri Meslek Lisesi’nden taş atölyeler. Çaybaşı’ndan birkaç ev. Şehrin dört bir yanında, aslına uygun onarılmış birkaç Denizli evi. Bunların her biri ya bir davayla, ya bir itirazla, ya da bir şans eseri kurtuldu.</p>
<p>Bu sitedeki fotoğraflar, artık var olmayan bir şehrin belgesidir. Kaybolanların yerini, yılını, hikâyesini bilenler <a href="/gonder/">bize yazsın</a>; en azından hafızası kalsın.</p>
<ul class="ar-liste">
  <li>Kaleiçi’nin son surları Belediye İşhanı’nın yerinde miydi?</li>
  <li>Belediye İşhanı’nın yerindeki tarihi hanın adı neydi, ne zaman yıkıldı?</li>
  <li>Kaleiçi Aydın Kapısı ne zaman yıkıldı?</li>
</ul>
</section>

<section class="bolum ar-bolum ar-kaynak">
<h2>Kaynaklar</h2>
<ol>{kaynakca(KAYNAKLAR_HOYRAT)}</ol>
<p class="kucuk">Fotoğraflar Eski Denizli arşivindendir. Kayıpların tarihleri arşivdeki fotoğraf açıklamalarından ve okur notlarından derlendi. “Asıl başrol: rant” bölümü Mustafa Ünal’ın değerlendirmesidir.</p>
</section>
{__import__("sehir").dosya_seridi(E, yol)}
</article>"""
    og = f"{H['ORIGIN']}{MEDYA}/b/{no_f['3338']['id']}.jpg" if "3338" in no_f else None
    H["write"](yol, H["layout"](yol, "Hoyratça yaşanan bir şehir", body,
               desc="Kaleiçi’nden yeni Valilik binasına: 1950’lerden sonra Denizli’de neyin, ne zaman, nasıl yıkıldığı.", og=og, cls="sehir-s"))


DOSYALAR = [("/arastirma/hoyratca-yasanan-sehir/", "Hoyratça yaşanan bir şehir", "3338", "Kaleiçi’nden yeni Valilik binasına: neyin, ne zaman, nasıl yıkıldığı."),
            ("/arastirma/caybasi/", "Çaybaşı: güneşe hasret bir cadde", "0025", "Eski evler nasıl yok oldu? 1935 fotoğrafları ve 1983 sit raporu."),
            ("/arastirma/ulu-cami/", "Ulu Cami: bir gecede silinen yedi yüz yıl", "0211", "Haziran 2002’de bir gece yıkılan caminin hikâyesi."),
            ("/arastirma/tabakhane-camii/", "Tabakhane Camii: boyalı bir cami", "0426", "Boyalı duvarları, 1938’de Fevzi Çakmak’ın ziyaret ettiği müze."),
            ("/arastirma/denizlinin-renkleri/", "Siyah-beyazın altındaki renkler", "1898", "Saman sarısı, çivit mavisi evler ve boyalı nakışlı camiler."),
            ("/arastirma/tas-atolyeler/", "Taş Atölyeler: yıkımdan müzeye", "0524", "Yıkılmak istenen okul atölyeleri bugün Kent Müzesi.")]



OKUMALAR = [
    ("Hüsamettin Ataman, Kent Belleği", [
        ("Türkler Denizli’ye ne zaman geldi?", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/"+"turkler-denizliye-ne-zaman-geldi-3/"),
        ("Denizli’nin 1926 tarihli şehir planı", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/"+"denizlinin-1926-tarihli-sehir-plani/"),
        ("Denizli Ulu Cami nasıl yıkıldı?", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/"+"denizli-ulu-cami-nasil-yikildi/"),
        ("Delikliçınar Yeni Cami nasıl yapıldı?", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/"+"deliklicinar-yeni-cami-nasil-yapildi/"),
        ("Delikliçınar adı ne zaman ve nasıl değiştirildi?", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/"+"deliklicinar-adi-ne-zaman-ve-nasil-degistirildi/"),
        ("Vilayet konağı yıkılacak mı, yıkılmayacak mı?", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/"+"denizli-vilayet-konagi-yikilacak-mi-yikilmayacak-mi/"),
        ("Tanzimat’tan bu yana Denizli’de eğitim", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/"+"tanzimattan-bu-yana-denizlide-egitim-husamettin-ataman/"),
        ("Denizli’nin tramvay meselesi", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/"+"denizlinin-tramvay-meselesi/"),
        ("Denizli’de ilk futbol", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/"+"denizlide-ilk-futbol/"),
        ("Belediye başkanı Atatürk Anıtı’na neden muhalefet etti?", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/"+"belediye-baskani-denizli-ataturk-anitina-neden-muhalefet-etti/"),
        ("1935 tarihli Babadağ şehir planı", "https://arsiv.denizlihaber.com/ozgun/kent-bellegi/"+"1935-tarihli-babadag-sehir-plani/"),
    ]),
    ("Seval Uysal", [
        ("Taş atölyelerin dili olsa anlatsa…", "https://arsiv.denizlihaber.com/yazarlar/seval-uysal/"+"tas-atolyelerin-dili-olsa-anlatsa/"),
        ("Şehir hakkı için Koca Mektep’e dokunma!", "https://arsiv.denizlihaber.com/yazarlar/seval-uysal/"+"sehir-hakki-icin-koca-mektepe-dokunma/"),
        ("Zorlu Müzesi ne oldu?", "https://arsiv.denizlihaber.com/yazarlar/seval-uysal/"+"zorlu-muzesi-ne-oldu/"),
    ]),
]


def build_dizin(H):
    E, MEDYA, no_f, foto, ikili, kaynakca = _ortak(H)
    kart = "".join(f'<a class="sh-kart ar-kart" href="{u}"><img src="{MEDYA}/k/{no_f[n]["id"]}.webp" alt="" loading="lazy"><b>{E(t)}</b><span>{E(a)}</span></a>'
                   for u, t, n, a in DOSYALAR if n in no_f)
    okuma = "".join(f'<h3>{E(b)}</h3><ul>' + "".join(f'<li><a href="{u}" rel="noopener" target="_blank">{E(t)}</a></li>' for t, u in L) + "</ul>" for b, L in OKUMALAR)
    body = f"""<header class="sayfa-bas"><p class="dosya">Şehrin hafızası</p><h1>Araştırma <em>dosyaları</em></h1>
<p class="giris">Kaybolan yapıların ve değişen sokakların hikâyesi; arşivdeki fotoğraflar, devlet belgeleri ve yayımlanmış kaynaklarla.</p></header>
<section class="bolum ust-yok"><div class="ar-dizin">{kart}</div></section>
<section class="bolum arastirma"><h2>Denizli Haber arşivinden okumalar</h2>
<p>Bu dosyaları hazırlarken Denizli Haber’in arşivinden çok yararlandık. Araştırmacı yazar Hüsamettin Ataman’ın “Kent Belleği” yazıları ve gazeteci Seval Uysal’ın şehrin kaybolan yapıları için yazdıkları, eski Denizli’yi merak edenler için değerli bir kaynak.</p>
{okuma}</section>"""
    H["write"]("/arastirma/", H["layout"]("/arastirma/", "Araştırma dosyaları", body, desc="Eski Denizli araştırma dosyaları: Çaybaşı, Ulu Cami, Tabakhane Camii, Denizli’nin renkleri, Taş Atölyeler.", cls="sehir-s"))


_eski_build = build


def build(H):  # noqa: F811
    _eski_build(H)
    build_ulu(H)
    build_tabakhane(H)
    build_renkler(H)
    build_tas(H)
    build_hoyrat(H)
    build_dizin(H)
