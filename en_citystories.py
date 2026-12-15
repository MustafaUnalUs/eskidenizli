"""Curated English guides to places lost and to historical commerce."""
import en_archive
import en_city
import sehir

LOST = {
"Ulu Cami": ("Ulu Cami", "Kaleiçi", "The centuries-old mosque was demolished one night in 2002. The archive says its minaret was removed two days later and the whereabouts of its pulpit are unknown. A public toilet now stands on the site.", "ulu-cami"),
"Kaleiçi ve Kaleiçi Çeşmesi": ("Kaleiçi and its fountain", "Kaleiçi", "Much of the old quarter was lost in the 1960s. The fountain stood near today’s Babadağlılar İşhanı and was demolished as well. The bathhouse survives.", "kaleici-ve-bayramyeri"),
"Fatma Hoca Camii": ("Fatma Hoca Mosque", "Delikliçınar", "The mosque was demolished as Yeni Cami was being built. The archive identifies one photograph as showing the demolition on 3 September 1953.", None),
"Halkevi, sonra Belediye binası": ("Halkevi, later the town hall", "Beside Gazi Primary School, now Atatürk Park", "Built as a People’s House in 1933 under Necip Ali Küçüka, it later housed the municipality until the 1970s before being demolished. Atatürk Park occupies the site.", None),
"Eski Hükümet Konağı": ("The old Government House", "Beside the Central Bank, Cumhuriyet Park", "The Government House in photographs from 1928 stood where Cumhuriyet Park adjoins the Central Bank. Local people called it Eski Hükümet. It was later demolished.", None),
"Memleket Hastanesi": ("Memleket Hospital", "At the top of Doktorlar Caddesi", "Part of the hospital garden was lost to road widening. Health Centre No. 1 occupies the former hospital site. An archive photograph shows what is identified as Denizli’s first ambulance outside the hospital.", "memleket-hastanesi"),
"Dr. Hamdi Berkman’ın hastanesi": ("Dr Hamdi Berkman’s hospital", "Enver Paşa Caddesi, now Gazi Mustafa Kemal Bulvarı", "Described in the archive as Türkiye’s first private hospital, the building was demolished in 1962.", None),
"İsmet Paşa İlk Mektebi": ("İsmet Paşa Primary School", "On the site of today’s Hürriyet school", "It is said to have been demolished after being damaged in the 1976 earthquake.", "denizlinin-deprem-tarihi"),
"Delikliçınar Polis Karakolu": ("Delikliçınar police station", "On the left going uphill towards Delikliçınar", "In its final years the building housed the police unit for children, before being demolished.", None),
"Eski Bayramyeri Camii": ("The old Bayramyeri Mosque", "Bayramyeri", "The mosque was demolished after 1950. Its site was incorporated into the grounds of the current Bayramyeri Mosque.", None),
"Allı Cami": ("Allı Cami", "İstiklal", "According to the archive, the mosque was demolished and rebuilt three times in fifty years. The photograph shows how it looked in 1955.", None),
"Eski Kurşunlu Cami": ("The old Kurşunlu Mosque", "Saltak Caddesi", "The small mosque was demolished and replaced by a larger one. The photograph is dated 1961–62.", None),
"Tabakhane Camii": ("Tabakhane Mosque", "Behind the provincial government building", "A small mosque with a portico and painted circular patterns covering its exterior walls. The building once served as a museum store and no longer stands.", "tabakhane-camii"),
"Kız Meslek Lisesi": ("Girls’ Vocational High School", "Beside Gazi Primary School", "The school was demolished long after the former town hall.", None),
"Endüstri Meslek Lisesi’nin taş binaları": ("Stone buildings of the industrial vocational school", "", "Most of the school’s buildings were demolished. Former pupils described it as the loss of their memories. A lengthy legal effort saved the stone workshops, which have housed Denizli City Museum since 2024.", "tas-atolyeler"),
"Vakıflar Öğrenci Yurdu": ("Vakıflar Student Dormitory", "Behind the stadium", "The dormitory was demolished in 2011. A playground occupies the site.", None),
"Özel İdare İşhanı": ("Özel İdare İşhanı", "", "Foundations were excavated in 1974. The building was demolished in 2019.", None),
"Tarihi han": ("A historic inn", "On the site of today’s Belediye İşhanı", "A historic inn stood here when construction of Belediye İşhanı began.", None),
"Mimar Ali Usta’nın evi": ("The home of master builder Ali", "At Doktorlar Caddesi, on the corner now occupied by Konak İşhanı", "Ali Kömürcüoğlu, known as Mimar Ali Usta, built the Gazi school. His house was demolished and replaced in 1953. The site now holds a commercial building.", None),
"1899 depreminde yıkılanlar": ("Buildings lost in the 1899 earthquake", "Denizli and Sarayköy", "The Aydın–Denizli earthquake destroyed mosques, a church, houses and neighbourhoods. The photographs come from the archive of Sultan Abdülhamid II.", "denizlinin-deprem-tarihi"),
"Çaybaşı evleri": ("The houses of Çaybaşı", "Çaybaşı Caddesi and its surroundings", "The district was lined with whitewashed houses with gardens and bay windows. A 1983 report called for strong conservation protection, but high-density planning decisions in the latter half of the 1980s led to their replacement by seven- and eight-storey buildings.", "caybasi"),
}
MARKETS={
"Sinemalar":("Cinemas","Cem, Venüs, Işık, İstiklal and Himaye-i Etfal cinemas, and the summer open-air cinemas.","yazlik-sinemalar"),
"Pazarlar ve çarşılar":("Markets and bazaars","Kadınlar Pazarı, Çatalçeşme Pazarı, Şeytan Pazarı, the cheese market and district markets.","kaleici-ve-bayramyeri"),
"Oteller, kahveler, lokantalar":("Hotels, coffeehouses and restaurants","Meserret Hotel and coffeehouse, the Emniyet and Şehir hotels, Hilal restaurant, Melek patisserie and Şirinköy coffeehouse.",None),
"Esnaf ve zanaatkârlar":("Shops and craftspeople","Bayramyeri blacksmiths, a farrier, barbers, grocers, saddle makers and weavers.",None),
"Fabrikalar":("Factories","Bir-Emek television factory, Emsan, flour mills, Basma Sanayi and Zafer soft drinks.",None),
"Hanlar ve işhanları":("Inns and commercial buildings","",None),
}
def more(k):
    return f'<p><a href="/en/research/{k}/">Read the research file →</a></p>' if k else ""

def build(H):
    E,M=H["E"],H["MEDYA"]
    data=sehir.veri(H["DATA"])
    bul=sehir._bul(H)
    items=[]
    for x in data["kaybolan"]:
        photos=bul(x["foto"])
        if not photos:
            continue
        f,a=photos[0]
        title,where,body,link=LOST.get(x["ad"],(x["ad"],x["yer"],x["not"],None))
        language='' if x["ad"] in LOST else ' lang="tr"'
        date=x["yil"].replace("’ler","s").replace("’lar","s").replace(" sonrası"," and later")
        chip=f'<span class="sh-yil">{E(date)}</span>' if date else ""
        thumbs="".join(f'<a href="/en/photo/{g["no"]}/"><img src="{M}/k/{g["id"]}.webp" alt="Photograph No. {g["no"]}" loading="lazy"></a>' for g,a in photos[1:9])
        items.append(f"""<article class="kb">
<a class="kb-resim" href="/en/photo/{f['no']}/"><img src="{M}/b/{f['id']}.jpg" alt="{E(title)}" loading="lazy" width="{f['w']}" height="{f['h']}"></a>
<div class="kb-yazi"{language}>{chip}<h2>{E(title)}</h2><p class="kb-yer">{E(where)}</p><p>{E(body)}</p>{more(link)}
<div class="sh-kucuk">{thumbs}</div></div></article>""")
    intro=f"""<header class="sayfa-bas"><p class="dosya">Memory of the city</p><h1>Lost <em>Denizli</em></h1>
<p class="giris">Mosques, schools, inns and homes that no longer stand, remembered through {len(items)} entries and the photographs that remain.</p></header>
<section class="bolum ust-yok kb-liste">{''.join(items)}</section>"""
    en_archive.render(H,"/en/lost-denizli/","/kaybolan-denizli/","Lost Denizli",intro,"Buildings and places that no longer survive, in archival photographs.",cls="sehir-s")
    groups=[]
    for i,x in enumerate(data["carsi"]):
        title,desc,link=MARKETS.get(x["ad"],(x["ad"],x["not"],None))
        heading=("sinemalar" if i==0 else f"collection-{i+1}")
        lang='' if x["ad"] in MARKETS else ' lang="tr"'
        p=f'<p{lang}>{E(desc)}</p>' if desc else ""
        cards="".join(en_city.photo_card(H,f) for f,a in bul(x["foto"]))
        groups.append(f'<section class="bolum" id="{heading}"><h2{lang}>{E(title)}</h2>{p}{more(link)}<div class="album-sayfa">{cards}</div></section>')
    intro=f"""<header class="sayfa-bas"><p class="dosya">Memory of the city</p><h1>Markets <em>and trades</em></h1>
<p class="giris">The places where Denizli shopped, worked, ate and watched films, through the archive’s photographs.</p></header>{''.join(groups)}"""
    en_archive.render(H,"/en/markets-and-trades/","/carsi-ve-esnaf/","Markets and trades",intro,"Denizli’s cinemas, bazaars, hotels, craftspeople, inns and factories.",cls="sehir-s")
