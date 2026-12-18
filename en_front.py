"""English edition of the same Eski Denizli daily front page."""
from datetime import date
import json
import re
import arastirma
import en_archive
import en_timeline

HED = {key: (title, sub) for key,title,sub in (line.split("|", 2) for line in """0724|Atatürk at Denizli station|4 February 1931
1385|Nazif, the carriage driver|With his carriage in İstiklal neighbourhood
0310|Meserret Hotel|The old hotel and its distinctive sign
0325|Delikliçınar Square|1952
0680|To weddings and picnics in the back of a lorry|Public transport in old Denizli
0253|Denizli from the air|1956, Coşkun Önen archive
0267|Delikliçınar Square and Yeni Cami|1961
0319|Bayramyeri Square|1935
0324|Selçuk Caddesi|1935
0316|From Delikliçınar to Lise Caddesi|1945
0323|İstasyon Caddesi|1952
0329|Around Çaybaşı Mosque|1935
0330|Around Hacılar Mosque|1935
0327|Inns in Bayramyeri|1935
0331|Memleket Hospital and its fountain|Old Denizli
0313|Denizli’s first ambulance|Outside Memleket Hospital
0258|The old hospital|1950
0257|Denizli High School|1950
0260|Outside Denizli High School|1935–1940
0246|Goca Mektep|1928
0491|From Denizli High School towards Çaybaşı|1928
0266|A surviving Denizli house|1928
0264|Çaybaşı Mosque|1956
0274|Dr Hamdi Berkman’s hospital|1940
0249|Candoğan Park and Koru Motel|1973
0349|Babadağlılar İşhanı under construction|1973–1974
0355|Atatürk Boulevard|1970s
0379|İstiklal Caddesi|The governor’s residence is on the right
0382|The old post office|Old Denizli
0386|A view over Denizli|1960s
0410|Fatma Hoca Mosque|Before the demolition that made way for Yeni Cami
2222|Bekilli Hunters’ Club|Can you recognise anyone in this photograph?
0419|Çaybaşı Mosque|1970
1962|An old wedding in Yassıhöyük|Acıpayam. Can you recognise anyone?
0732|The rooster statue in Delikliçınar|Outside Yeni Cami, 1965
0482|Denizli bus garage near Ulu Cami|1961
0489|Memleket Hospital|1928
0507|Ulu Cami, the museum and Vakıflar Hamamı|1960s
0521|Denizli Government House|1928
0540|Yeni Cami in Delikliçınar|1961
0557|The entrance to Doktorlar Caddesi|1948
0580|The old Bayramyeri Mosque|1940s
0589|Delikliçınar Square and Lise Caddesi|1965
0619|The entrance to Cem Cinema|1959
0629|Çamlık|1955
0635|Lise Caddesi, Çatalçeşme|1965–1966
0652|Denizli’s love of pigeons|Old Denizli
0668|A roadside stop on the Çameli service|Old Denizli
0671|A grocer’s shop in Babadağ|From the archive
0753|Zafer soft drinks transported by donkey|Old Denizli
0766|ESOT municipal water service|1968
0782|A Denizli musical ensemble|1940
0786|Denizli Hospital|1927
0768|Işık Cinema|From the days of Denizli’s old cinemas
1073|Seeing off pilgrims in Delikliçınar|1963
1077|Denizli’s 1935 elections|The mayor casting his vote
1080|İsmet İnönü in Denizli|19 October 1949
1097|The tenth anniversary of the Republic|29 October 1933
1117|Denizli High School’s bugle corps|1959
1152|Denizlispor’s founding squad|1966
1166|Secondary-school pupils with bicycles|1930
1171|Çaybaşı neighbourhood|1929
1256|The Denizli–İzmir Chevrolet|1960s, Tahir Erbek archive
1395|Municipal bus No. 15|1968
1767|The ancient theatre at Hierapolis|1928
1798|Pamukkale|1928
1788|Pamukkale|1957
2082|Bales of woven cloth in Babadağ|Outside the Ashaplar shop, 1950
1370|Republic Day in the Ford Falcon years|1966
2241|The Honaz cherry festival|1975
2242|Republic Day in Honaz Market Square|1968
2274|Tavas|1939
3205|A national holiday in Çivril|23 April 1935
3212|Lake Işıklı, Çivril|1935–1940
3222|A photograph from the year of the alphabet reform|22 May 1928
3251|An aeroplane comes to Denizli|1930s
3252|Snow in Denizli|Old Denizli
3253|Denizli from the high school|1930s
3359|The entrance to Demirciler Caddesi|Bayramyeri in the 1970s
3364|Köprübaşı|1973, Hikmet Omca
3371|Denizli High School’s drummers|29 October 1936
3375|Ulu Cami and the bus garage|1955
3376|An aerial view of Denizli|A city many of us never saw
3276|An Eid al-Adha outing to Çamlık|1939
1960|Outside the Acıpayam People’s House|1930""".splitlines())}

TEXT = {
    "Eski Denizli’yi 90 saniyede keşfet": "Discover Eski Denizli in 90 seconds",
    "Tanıtım filmini izle · Türkçe seslendirme": "Watch the film · Turkish narration",
    "Müzik:": "Music:", "(kısaltıldı ve miksaj yapıldı)": "(shortened and mixed)",
    "Kuruluşu":"Founded", "2 Kasım":"2 November", "Arşivde":"In the archive", "fotoğraf":"photographs",
    "Denizli’nin ortak hafızası":"Denizli’s shared memory", " · Fotoğraf, hatıra ve havadis":" · Photographs, memories and news",
    "Günün fotoğrafı · ":"Photograph of the day · ", ". Her gün arşivden başka bir fotoğraf manşette.":". A different photograph from the archive makes the front page each day.",
    "Fotoğraf Albümleri":"Photo albums", "Fotoğraf Ekleyin":"Share a photograph", "Manşeti paylaş":"Share the front page",
    "Bu sayıyı yazdır":"Print this issue", "Geçmiş sayılar":"Past issues", "Önceki sayıların manşetleri":"Front pages from past issues", "Bütün sayılar →":"All issues →",
    "Önceki gazete sayfası":"Previous front page", "Sonraki gazete sayfası":"Next front page",
    "Kartları yana kaydırın":"Swipe to browse", "Yatay kaydırılabilir gazete sayfaları":"Scrollable newspaper front pages",
    "Ziyaretçi defteri":"Guestbook", "Okuyucu Mektupları":"Letters from readers", "Mesajlar yükleniyor…":"Loading messages…",
    "Bütün mesajlar":"All messages", "Deftere yazın":"Sign the guestbook", "Mesajınız":"Your message",
    "Hatıranız, selamınız, teşekkürünüz…":"A memory, a greeting or a thank you…", "Adınız ":"Your name ", "(isteğe bağlı)":"(optional)", "Nereden ":"Where you are from ",
    "Web sitesi":"Website", "Mesajınız hemen yayımlanır. Bağlantı ve kaba söz içeren mesajlar kabul edilmez.":"Messages appear immediately. Please do not include links or offensive language.",
    "Gönder":"Send", "Takvimden bir yaprak":"From the city timeline", "Kaynak: Vikipedi":"Source: Wikipedia",
    "Okura soru":"Question for readers", "Bu fotoğraf hangi yıllardan?":"When was this photograph taken?", "Yılı bilinmeyen fotoğraf":"Photograph with no recorded date",
    "Sizce hangi yıllar?":"Which decade do you think it is?",
    " Bu fotoğrafın yılı bilinmiyor. Tahmininizi tek dokunuşla verin; okurların çoğunun dediği onaylanınca fotoğrafa yazılır.":" The date is unknown. Vote for a decade; the most widely supported estimate can be added after review.",
    "Yerini ya da içindekileri biliyorum":"I recognise the place or people", "Başka sorular":"More photographs to identify",
    "Sahibi ve yazı işleri: Mustafa Ünal · Acıpayam Kültür Yayınları · Kuruluşu 2 Kasım 2014, Denizli · Fotoğraflar okurlarımızın aile albümlerinden derlenmiştir.":"Publisher and editor: Mustafa Ünal · Acıpayam Kültür Yayınları · Founded on 2 November 2014 in Denizli · Photographs from our readers’ family albums.",
    "Arşive yeni girenler":"New in the archive", "Bütün albümler →":"All albums →", "Arşivden bir albüm":"An album from the archive",
    "Sayfayı her yenilediğinizde arşivden farklı bir albüm görün.":"Refresh to discover a different album.",
    " fotoğrafı görün":" photographs to explore",
    "Bu hafta en çok bakılanlar":"Most viewed this week", "Ziyaretçilerin son yedi günde en çok açtığı fotoğraflar.":"The photographs readers opened most in the past seven days.",
    "Önceki fotoğraf":"Previous photograph", "Sonraki fotoğraf":"Next photograph", "Yatay kaydırılabilir popüler fotoğraflar":"Scrollable popular photographs",
    "Şehrin hafızası":"The city’s memory", "Kaybolan Denizli":"Lost Denizli", "Yıkılan camiler, hanlar, okullar, konaklar":"Lost mosques, inns, schools and houses",
    "Zaman çizelgesi":"Timeline", "1250’lerden bugüne şehrin önemli anları":"The city’s history from the 1250s onwards",
    "Eski adlar":"Historic names", "Orkul Parkı, Şeytan Pazarı ve bugünkü adları":"Orkul Parkı, Şeytan Pazarı and their present-day names",
    "Çarşı ve esnaf":"Markets and trades", "Sinemalar, pazarlar, oteller, kahveler":"Cinemas, markets, hotels and coffeehouses",
    "Albümler":"Albums", "Mekânlar":"Places", "Bütün mekânlar, ilçeler ve harita":"All places, districts and the map",
    "Bizim kitabımız · Hazırlanıyor":"Our photo book · In preparation", "Kitap hakkında":"About the book", "Fotoğrafınızla katkıda bulunun":"Contribute a photograph",
    "Eski Denizli arşivinden seçilmiş fotoğraflarla Denizli’nin albümü hazırlanıyor: meydanlar, çarşılar, okullar, Pamukkale, ilçeler, kaybolan yapılar ve devlet arşivinden belgeler; yıllarıyla, yerleriyle ve eski-yeni karşılaştırmalarıyla. Derleyen: Mustafa Ünal.":"Mustafa Ünal is compiling a photo book from the archive: squares, bazaars, schools, Pamukkale, districts, lost buildings and state archive documents, with dates, places and then-and-now photographs.",
    "Kitap kapağı":"Book cover", "Arka kapak":"Back cover", "Arka kapağı görün":"View the back cover", "Kitap kapağını büyütün":"Enlarge the book cover",
    "Derleyen: Mustafa Ünal · Hazırlanıyor":"Compiled by Mustafa Ünal · In preparation", "Derleyen: Mustafa Ünal · Ücretsizdir, satılamaz":"Compiled by Mustafa Ünal · Free, not for resale",
    "Eski Denizli: Denizli’nin Ortak Hafızası kitabının kapağı":"Cover of Eski Denizli: Denizli’nin Ortak Hafızası",
    "Eski Denizli: Denizli’nin Ortak Hafızası · arka kapak":"Eski Denizli: Denizli’nin Ortak Hafızası · back cover",
    "Ad, köy ya da ilçe":"Name, village or district", "Örneğin Tavas ya da Kızılhisar":"For example Tavas or Kızılhisar", "Ara":"Search",
    "Çekmecede bir fotoğraf mı var?":"Is there a photograph in your drawer?",
    "Evinizde eski bir aile, okul ya da düğün fotoğrafı varsa telefonla çekip bize gönderin. Fotoğrafı, bildiklerinizle birlikte adınızla arşive ekleyelim.":"Photograph or scan an old family, school or wedding print and send it to us. Tell us what you know, and we will credit you if it is added to the archive.",
    "Fotoğraflarda tanıdığınız biri ya da bir yer varsa ":"If you recognise someone or somewhere, see ",
    "Tanıyor musunuz?":"Do you recognise it?", " sayfasına bakın.":".",
    "Siteden gönderin":"Send online", "WhatsApp’tan gönderin":"Send on WhatsApp", "Facebook grubu":"Facebook group",
    "Mustafa Ünal’ın kitapları":"Mustafa Ünal’s books", "Kitaplık":"Library", "Yayınlar":"Publications",
    "Araştırma kitabı · Hazırlanıyor":"Research book in preparation", "Kitap tanıtımı":"Book preview",
    "Mustafa Ünal’ın okumaya açık kitapları ve hazırlık aşamasındaki çalışmaları.":"Mustafa Ünal’s books available to read and works in progress.",
    "Yayımlanan kitapların tamamı ücretsiz: PDF olarak indirin veya sesli kitap olarak dinleyin.":"All published books are free: download the PDFs or listen to the audiobooks.",
    "Kitap listesi ":"View the book list ",
    "Kitaplığın hepsi →":"Full library →",
    "Mustafa Ünal’ın kitapları ve hazırlanan çalışmalar. Yayımlanan kitapların tamamı ücretsiz: PDF olarak indirin veya sesli kitap olarak dinleyin.":"Books by Mustafa Ünal and works in preparation, in Turkish. All published books are free to download as PDFs or to listen to as audiobooks.",
    "Eski Denizli araştırma dosyaları, fotoğraf ve belgeleriyle bir kitapta toplanıyor.":"A book in Turkish that brings together the Eski Denizli research files with their photographs and documents.",
    "Fotoğraf albümü · Hazırlanıyor":"Photo album in preparation",
    "Arşivden seçilmiş fotoğraflarla Denizli’nin albümü. Derleyen: Mustafa Ünal.":"A photo album of Denizli drawn from the archive, compiled by Mustafa Ünal.",
    "Albüm hakkında":"About the album", "Albüm kapağı":"Album cover", "Albüm kapağını büyütün":"Enlarge the album cover",
    "Eski Denizli: Denizli’nin Ortak Hafızası albümünün kapağı":"Cover of the photo album Eski Denizli: Denizli’nin Ortak Hafızası",
    "Okumaya açık kitaplar ve hazırlık aşamasındaki çalışmalar.":"Books available to read, in Turkish, and works in progress.",
    "Kitap listesi":"Book list",
}
ALBUM_NAMES={"okurlardan":"From our readers"}
MONTHS="January February March April May June July August September October November December".split()
DAYS="Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()

def english_date(d, weekday=False):
    return (DAYS[d.weekday()]+", " if weekday else "")+f"{d.day} {MONTHS[d.month-1]} {d.year}"

def translation(f):
    return en_archive.translated(f).split("\n",1)[0].strip()

def research(H, photos):
    E,M=H["E"],H["MEDYA"]
    cards=[]
    for d in reversed(arastirma.OKU()):
        en=arastirma.en_source(d)
        src=arastirma.kart_gorseli(d.get("kart"), lambda n: f"{M}/k/{photos[n]['id']}.webp" if n in photos else None)
        if not (src and en): continue
        desc=en.get("aciklama",en.get("vurgu",""))
        title=en.get("baslik") or arastirma.EN_NAMES.get(d["ad"],d["baslik"])
        cards.append(f'<a class="ar-ana-kart" href="{arastirma.en_path(d)}"><img src="{E(src)}" alt="" loading="lazy"><span class="ar-ana-ic"><small>{E(arastirma.dosya_etiketi(arastirma.dosya_no(d), "en"))}</small><b>{E(title)}</b><span>{E(desc)}</span></span></a>')
    return f'<section class="ar-ana gz-arastirma" aria-labelledby="ar-baslik"><div class="ar-ana-bas"><h2 id="ar-baslik">Research files</h2><a href="/en/research/">All {len(cards)} files →</a></div><p class="ar-ana-giris">Lost buildings and changing streets, told through photographs, documents and research.</p><div class="ar-ana-gezinme" data-yatay-kontrol hidden><button type="button" data-ar-adim="-1" aria-controls="ar-kartlar" aria-label="Previous research file">←</button><span>Swipe to browse</span><button type="button" data-ar-adim="1" aria-controls="ar-kartlar" aria-label="Next research file">→</button></div><div class="ar-ana-kartlar" id="ar-kartlar" tabindex="0" role="group" aria-label="Scrollable research files">{"".join(cards)}</div></section>'

def build(H, editions):
    E=H["E"]
    photos={f["no"]:f for f,a in H["TEKIL"]}
    titlemap=editions["titles"]
    full=(H["OUT"]/"index.html").read_text(encoding="utf-8")
    body=full.split('<main id="icerik">',1)[1].rsplit("</main>",1)[0]
    def replace_json(ident, fn):
        nonlocal body
        pattern=rf'(<script type="application/json" id="{ident}">)(.*?)(</script>)'
        m = re.search(pattern,body,flags=re.S)
        if not m: return
        value=fn(json.loads(m[2]))
        output=m[1]+json.dumps(value,ensure_ascii=False,separators=(",",":")).replace("</","<\\/")+m[3]
        body=re.sub(pattern,lambda _:output,body,count=1,flags=re.S)
    today=date.today()
    def front(L):
        nonlocal body
        for v in L:
            f=photos[v["no"]]
            b,k=HED.get(v["no"],(translation(f) or f'Photograph No. {v["no"]}',"From the photo archive"))
            v.update(b=b,k=k,a=translation(f) or b)
        row=L[(today-date(2026,1,1)).days%len(L)]
        for marker, val in (("data-gz-baslik",row["b"]),("data-gz-k",row["k"])):
            body=re.sub(rf'({marker}>)[^<]*(</)',lambda m:m[1]+E(val)+m[2],body,count=1)
        body=re.sub(r'(data-gz-link><img[^>]+alt=")[^"]*',lambda m:m[1]+E(row["a"]),body,count=1)
        return L
    replace_json("gz-veri",front)
    short={f["no"]:H["kisalt"](translation(f),80) for f,a in H["TEKIL"] if translation(f)}
    (H["OUT"]/"veri"/"en-basliklar.json").write_text(json.dumps(short,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    def rotating(L):
        nonlocal body
        for v in L:
            v["a"] = titlemap.get(v["s"],ALBUM_NAMES.get(v["s"],v["a"]))
            v["t"] = editions["albums"].get(v["s"],{}).get("intro","")
        v=L[0]
        body=re.sub(r'(data-va-ad>)[^<]*',lambda m:m[1]+E(v["a"]),body,count=1)
        body=re.sub(r'(data-va-t>)[^<]*',lambda m:m[1]+E(v["t"]),body,count=1)
        body=body.replace('href="/fotograflar/'+v["s"]+'/" data-va-link','href="/en/albums/'+v["s"]+'/" data-va-link')
        return L
    replace_json("va-veri",rotating)
    timeline={tr["baslik"]:en for tr,en in zip(json.loads((H["DATA"]/"sehir.json").read_text(encoding="utf-8"))["zaman"],en_timeline.EVENTS)}
    def extras(data):
        for v in data["zaman"]:
            d=timeline.get(v[1])
            if d: v[:3]=d
        # Use the same local date and image when there is a calendar entry, never an unrelated date.
        for v in data["takvim"]:
            v[5]=HED.get(v[3],(translation(photos[v[3]]) or "See the photograph in the archive",""))[0]
        for v in data["bilmece"]:
            v[2]=translation(photos[v[0]])[:110]
        return data
    replace_json("gz-ek",extras)
    body=re.sub(r'<section class="ar-ana gz-arastirma".*?</section>',lambda m:research(H,photos),body,count=1,flags=re.S)
    body=re.sub(r'(data-gz-tarih>)[^<]*',lambda m:m[1]+english_date(today,True),body,count=1)
    body=re.sub(r'(>(?:Arşivde|In the archive)</span><b>)([\d.]+)',lambda m:m[1]+m[2].replace(".",","),body)
    body=re.sub(r'(data-gz-yil>)Yıl ',r'\g<1>Year ',body,count=1)
    body=re.sub(r'(data-gz-sayi>)Sayı ([\d.]+)',lambda m:m[1]+"Issue "+m[2].replace(".",","),body,count=1)
    body=re.sub(r'(aria-labelledby="s-baslik">\s*<div>\s*<h2 id="s-baslik">)[^<]+(</h2>\s*<p>)[^<]+',lambda m:m[1]+"Denizli memorial records"+m[2]+"Search the original historical records by name, district or village.",body,count=1)
    body=re.sub(r'(>)(1920’ler ve öncesi|1990’lar ve sonrası|(\d{4})’l[ae]r)(</button>)',
                lambda m:m[1]+("1920s and earlier" if m[2].startswith("1920") else "1990s and later" if m[2].startswith("1990") else m[3]+"s")+m[4],body)
    body=re.sub(r'(href="/gecmis-sayilar/#(\d{4}-\d{2}-\d{2})"><img[^>]*alt=")[^"]*("[^>]*><small>)[^<]*(</small><span>)[^<]*',
                lambda m:m[1]+E("Eski Denizli front page, "+english_date(date.fromisoformat(m[2])))+m[3]+english_date(date.fromisoformat(m[2]))+m[4]+"Original issue in Turkish",body)
    def newest(m):
        no=m[2]; f=photos[no]
        a=next((a for q,a in H["TEKIL"] if q["no"]==no),None)
        n=titlemap.get(a["slug"],ALBUM_NAMES.get(a["slug"],a["ad"])) if a else ""
        return m[1]+E(n)+m[4]+E(H["kisalt"](translation(f), 80) or "Description available in Turkish")+m[6]
    body=re.sub(r'(<small>No\. (\d+) · )([^<]*)(</small><span>)([^<]*)(</span></a></li>)',newest,body)
    body=re.sub(r'(href="/fotograflar/([a-z0-9-]+)/"><img[^>]*>\s*<span class="ad">)[^<]+',
                lambda m:m[1]+E(titlemap.get(m[2],m[2])),body)
    body=re.sub(r'(>)([\d.]+) albümün hepsi(<)',lambda m:m[1]+"All "+m[2]+" albums"+m[3],body)
    body=re.sub(r'(\b(?:href|action)=")(/[^"#?]*)(?=[#?"])',
                lambda m:m[1]+H["english_counterpart"](m[2]) if H["english_counterpart"](m[2]) else m[0],body)
    for tr,en in TEXT.items():
        tr=E(tr)
        body=body.replace(">"+tr+"<",">"+E(en)+"<").replace('="'+tr+'"','="'+E(en)+'"')
    body=body.replace("> · Fotoğraf, hatıra ve havadis<","> · Photographs, memories and news<")
    body=body.replace(">Günün fotoğrafı · <",">Photograph of the day · <").replace("</span>. Her gün arşivden başka bir fotoğraf manşette.","</span>. A different photograph from the archive makes the front page each day.")
    body=body.replace("> fotoğrafı görün</span>","> photographs to explore</span>")
    body=body.replace("Fotoğraflarda tanıdığınız biri ya da bir yer varsa <","If you recognise someone or somewhere, see <").replace("</a> sayfasına bakın.","</a>.")
    body=body.replace(" Bu fotoğrafın yılı bilinmiyor. Tahmininizi tek dokunuşla verin; okurların çoğunun dediği onaylanınca fotoğrafa yazılır."," The date is unknown. Vote for a decade; the most widely supported estimate can be added after review.")
    H["write"]("/en/",H["layout"]("/en/","Old Denizli",body,lang="en",alternate_path="/",
              desc="Read the English edition of Eski Denizli: the daily photograph, the latest research and the city’s community archive.",cls="ana en-s"))

def past_issues(H):
    E=H["E"]
    base=H["OUT"]/"gecmis-sayilar"/"index.html"
    if not base.is_file():return
    body=base.read_text(encoding="utf-8").split('<main id="icerik">',1)[1].rsplit("</main>",1)[0]
    ranges={"Aralık":"December","Ocak":"January","Şubat":"February","Mart":"March","Nisan":"April","Mayıs":"May","Haziran":"June","Temmuz":"July","Ağustos":"August","Eylül":"September","Ekim":"October","Kasım":"November"}
    source=re.search(r'(<script type="application/json" id="gs-veri">)(.*?)(</script>)',body,re.S)
    rows=json.loads(source[2])
    if not rows:return
    for v in rows:
        v["t"]=english_date(date.fromisoformat(v["g"]))
        v["s"]=re.sub(r'Sayı ([\d.]+)',lambda m:"Issue "+m[1].replace(".",","),v["s"]).replace("Yıl ","Year ")
        no=re.search(r'/foto/(\d+)/',v["l"] or "")
        if no:
            v["l"]="/en/photo/"+no[1]+"/"
            v["b"]=HED.get(no[1],("See the archive photograph",""))[0]
        else:
            v["b"]="See the original Turkish front page"
    body=body[:source.start(2)]+json.dumps(rows,ensure_ascii=False,separators=(",",":")).replace("</","<\\/")+body[source.end(2):]
    for old,new in {
        "Gazete arşivi":"Newspaper archive",
        "Geçmiş ":"Past ",
        "sayılar":"issues",
        "Eski Denizli her sabah arşivden bir fotoğrafla yeni bir sayı çıkarıyor; o günün havası, gündemi ve fiyatlarıyla. Bütün sayılar burada. İleri geri gezebilir, istediğinizi indirebilirsiniz.":"Browse and download the original Eski Denizli front pages. The archive controls and dates are in English. The original newspaper images remain in Turkish.",
        "‹ Önceki gün":"‹ Previous day",
        "Sonraki gün ›":"Next day ›",
        "Bir önceki gün":"Previous day",
        "Bir sonraki gün":"Next day",
        "Manşet: ":"Headline: ",
        "Fotoğrafın sayfası":"Open the archival photograph",
        "Bu sayıyı indir":"Download this issue",
        "Ayın bütün sayıları (PDF)":"All issues for the month (PDF)",
        "Ayın PDF’i ay bitince hazırlanır":"Monthly PDF available at the end of the month",
    }.items():
        body=body.replace(">"+E(old)+"<",">"+E(new)+"<").replace('="'+E(old)+'"','="'+E(new)+'"')
    body=body.replace(">Manşet: <",">Headline: <")
    for k in ("tarih","sayi","manset"):
        key={"tarih":"t","sayi":"s","manset":"b"}[k]
        body=re.sub(rf'(data-gs-{k}>)[^<]*(</)',lambda m:m[1]+E(rows[0][key])+m[2],body,count=1)
    body=re.sub(r'(data-gs-foto href=")[^"]*',lambda m:m[1]+E(rows[0]["l"] or "#"),body,count=1)
    for tr,en in ranges.items(): body=re.sub(rf'({tr})(?=(?: |<))',en,body)
    body=re.sub(r'(data-gs-img [^>]*alt=")[^"]+',lambda m:m[1]+"Eski Denizli front page, "+rows[0]["t"],body,count=1)
    en_archive.render(H,"/en/issues/","/gecmis-sayilar/","Past issues",body,
                      "Read historic Eski Denizli front pages in their original Turkish newspaper format.",cls="gecmis-s")
