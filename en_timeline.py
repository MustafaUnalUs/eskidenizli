"""English edition of the public Denizli chronology."""
import en_archive
import sehir

EVENTS=[
("1250s","A Turkish settlement in Denizli","Settlement in Kaleiçi, near Ulu Cami and the marketplace."),
("1874","The Rüştiye school opens","The school stood on the site of today’s Çatalçeşme Park and is an early predecessor of Denizli High School."),
("1881","Denizli Municipality is established","The chronology gives 1881 rather than the frequently cited 1876."),
("1899","The Aydın–Denizli earthquake","Mosques, homes and neighbourhoods were destroyed in Denizli and Sarayköy."),
("1915","The first electricity: a dynamo at Zeybek Mill","Mayor Hacı Tevfik Bey had a small water-driven dynamo installed. It was inadequate for the city’s needs, and additions kept it going for several years."),
("1924–27","The Goca Mektep school building is built","The archive attributes the construction of the Denizli High School building to Governor Mithat Kalabalık."),
("1925","The Republican People’s Party building","The building was subsequently used as a museum."),
("1926–30","An aircraft built in Denizli","The archive says Mehmet Sulu sold a field, built a plane and lifted it around one metre off the ground in front of spectators at the site of the later stadium. It records only four cars in Denizli at the time."),
("1928","The Government House and Memleket Hospital","Neither of these buildings survives."),
("1929","Permission to sell the Karaman mosques","Permission was given to sell the derelict Karaman and Küçük Karaman mosques and two smaller places of worship."),
("1931","Atatürk visits Denizli","He arrived by special train on 4 February 1931."),
("1932","The municipality obtains the Gökpınar power concession","Denizli Municipality received a 60-year concession to generate electricity from the waters of Gökpınar."),
("1933","The People’s House and the tenth anniversary of the Republic","The Halkevi building was constructed. A market for goods made in Türkiye opened on 1 November."),
("1934","Urban planner Hermann Jansen in Denizli","The photographs show the German architect with prominent local figures."),
("1934","The Hulusi Oral House is built","This two-storey house in Mollabağ had a rooftop lookout, the only known example of its kind in Denizli. Two columns and three onion arches marked the entrance. The lower floor had a wooden frame with adobe infill and the upper floor used lath and plaster. It was listed in 1984. A 1991 plan to restore it as a restaurant was not carried out. A betting shop occupied the ground floor until 2002; the house then stood empty. An appeal by the heirs in 2011 led to no restoration, and a 2018 study reported that the building was derelict and at risk of collapse. It is popularly called the Hüdai Oral House after Hulusi’s son, a deputy and former energy minister. In November 2026, Seval Uysal wrote that the building had passed to the municipality after an heir donated a share and that a museum was planned. This entry reports the plan, not its completion."),
("1937","Permission to excavate at Aphrodisias","The Italian archaeologist Prof. G. Jacopi received permission to excavate between Denizli and Nazilli and at Aphrodisias."),
("1937","A new generator for Republic Day","The municipality’s new 100-horsepower engine was installed on 29 October 1937. Its trial run lit the streets on Republic Day."),
("1939","Work starts on the Gökpınar hydroelectric plant","The foundation was laid on 29 October 1939. Contractor Mehmet Dağdelen had a 2,800-metre tunnel dug to bring water from the Derindere springs to Gökpınar Lake."),
("1940","Flooding in Çukur village","The archive records twenty deaths in the flood of 12 July 1940."),
("1941","Fire at the municipal power and flour mill","A fire in January left the city without electricity for an extended period. The engine and dynamo were recovered."),
("1944–45","A student dormitory, later the provincial government building","Built as the CHP Denizli Student Dormitory, the building later housed the provincial government and is now used by the office of the Pamukkale district governor. The minaret in the background belongs to the former Tabakhane Mosque."),
("1948","The Gökpınar I hydroelectric station begins operating","Hungarian specialists installed the plant. When there were too few bulbs, Mehmet Dağdelen brought 500 from İzmir. The area around Gökpınar Lake was lit first."),
("1949","İsmet İnönü visits","19 October 1949."),
("1951","A fire",""),
("1953","Fatma Hoca Mosque is demolished","It was demolished on 3 September 1953 to make way for Delikliçınar Yeni Cami."),
("1954","The Gökpınar II power station opens","The foundations were laid in 1949. President Celal Bayar opened the plant on 26 September 1954. The year before, the new Sümerbank spinning mill had required the city’s entire electricity supply."),
("1960s","Kaleiçi changes and Delikliçınar is transformed","Atatürk Caddesi had not opened when these photographs were taken."),
("1962","Hamdi Berkman’s hospital is demolished",""),
("1966","Denizlispor is founded","Photographs show members of the original squad and prominent local figures."),
("1970s","Atatürk Caddesi opens","The avenue was cut downhill from Delikliçınar Yeni Cami. On both sides it changed a neighbourhood of tiled roofs and gardens."),
("1973–74","New shopping and office buildings go up","Construction of Babadağlılar İşhanı and Özel İdare İşhanı."),
("1976","The Denizli earthquake",""),
("1980s","Bayramyeri is remodelled","A local story says a jar full of gold was found during construction."),
("2002","Ulu Cami is demolished","The centuries-old mosque was demolished at night. The linked research file sets out the evidence and uncertainties."),
("2011","The Vakıflar Student Dormitory is demolished",""),
("2019","Özel İdare İşhanı is demolished",""),
]
ELECTRIC={4,16,17,19,21,25}
BOOKS={
3:"denizlinin-deprem-tarihi",
5:"denizli-lisesi",
8:"memleket-hastanesi",
28:"denizlispor",
31:"denizlinin-deprem-tarihi",
32:"kaleici-ve-bayramyeri",
33:"ulu-cami",
}
def build(H):
    E,M=H["E"],H["MEDYA"]
    orig=sehir.veri(H["DATA"])["zaman"]
    bul=sehir._bul(H)
    items=[]
    # Accept English descriptions only while the original event and position match.
    for i,x in enumerate(orig):
        tr=x["yil"]
        date=tr.replace("’ler","s").replace("’lar","s")
        if i < len(EVENTS) and date == EVENTS[i][0]:
            date,title,desc=EVENTS[i]
            title=E(title)
            description=f'<p>{E(desc)}</p>' if desc else ""
            if i in ELECTRIC:
                description+='<p class="kucuk">Source: Ercan Haytoğlu, “Denizli Kentinin Elektrik Tarihine Bir Bakış (1924–1954),” <em>Belgi</em>, no. 16 (2018).</p>'
            if i==14:
                description+='<p class="kucuk">Sources: H. H. Halaç, Ö. C. Yıldırım and M. Kalak, “Denizli Hulusi Oral Evi,” <em>Al-Farabi Uluslararası Sosyal Bilimler Dergisi</em>, vol. 1, no. 1 (2018); Seval Uysal, Denizli Düşünce Kulübü (November 2026).</p>'
            if i in BOOKS:
                description+=f'<p><a href="/en/research/{BOOKS[i]}/">Read the research file →</a></p>'
        else:
            title=f'<span lang="tr">{E(x["baslik"])}</span>'
            description=f'<p lang="tr">{E(x["not"])}</p>'
        thumbs="".join(f'<a href="/en/photo/{f["no"]}/"><img src="{M}/k/{f["id"]}.webp" '
                       f'alt="Photograph No. {f["no"]}" loading="lazy"></a>' for f,a in bul(x["foto"]))
        items.append(f'<li><span class="zc-yil">{E(date)}</span><div><h2>{title}</h2>{description}<div class="sh-kucuk">{thumbs}</div></div></li>')
    body=f"""<header class="sayfa-bas"><p class="dosya">Memory of the city</p><h1>A <em>timeline</em> of Denizli</h1>
<p class="giris">Snapshots of Denizli’s history, from the old settlement at Kaleiçi to the changes of the twenty-first century. These entries follow the archive; linked research files discuss evidence and disputed details.</p></header>
<section class="bolum ust-yok"><ol class="zc">{''.join(items)}</ol></section>"""
    en_archive.render(H,"/en/timeline/","/zaman-cizelgesi/","Timeline of Denizli",body,
                      "A photographic chronology of the city of Denizli.",cls="sehir-s")
