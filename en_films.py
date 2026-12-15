"""English catalogue for the original archival films."""
import en_archive
import videolar
TITLES = {
"743794719038471": "The Masıt Kırığı dance: Hayri Dev plays in Masıt, 1998",
"894677547283520": "An Eski Denizli montage",
"897684033649538": "A visit to Pamukkale in 1967",
"945229438894997": "Coşkun Önen’s photographs with Talip Özkan’s saz and voice",
"949319218486019": "An anecdote from the life of Governor Recep Yazıcıoğlu",
"1585042618247006": "The fire at the Hüdai Oral House",
"1597848923633042": "Denizli in 1956, with narration",
"1598863133531621": "Denizli in 1956: government offices, the town hall and stone buildings",
"2240262879572520": "Early books about Denizli, part 1",
"1847526308715299": "Remembering past national celebrations in Denizli",
"292654241909861": "A poem of longing by two educators from Acıpayam",
"904278703407870": "An eight-minute tour of old Denizli",
"257251905377236": "Denizli’s children a century ago",
"709711969848960": "Longing for the past",
"613842106003406": "“This is Denizli, my friend”: Tahir Kutsi Makal reads his own poem",
"2681811848725093": "Babadağ in historic photographs",
"298009481612433": "Old photographs of Acıpayam",
"295206361907307": "Denizli’s deputies in the first Turkish Grand National Assembly, 1920–1923",
"3302267136525987": "A closer look at four photographs of old Denizli",
"715504742332048": "Cabar village, Çivril: an account of violence during the Greek occupation",
"1010209049497165": "The Denizli earthquake of 19 August 1976: photographs by Cengiz Bektaş",
"844294666104966": "The past is a wound in my heart",
"615416312466477": "Nineteenth-century engravings of Denizli and its surroundings",
"420654256002677": "Denizli in the recent past",
"793821278062857": "The National Schools literacy programme in Denizli",
"2855095571416026": "Denizli, 1956",
"2741768209302432": "A celebration outside the old Denizli town hall in the 1970s",
"691860885656305": "Seyyan Hanım: “Mâzi Kalbimde Bir Yaradır”",
"968577330776476": "Denizli in 1950: a promotional film",
"2564303187056466": "Denizli landmarks in the 1950s and 1960s: a short film",
"555942036568911": "May 1969: scenes of Denizli on the TCDD trip to Pamukkale and Selçuk",
"1565829377254890": "A question about how Denizli preserves its past",
"958858668809027": "Denizli in 1964: a film about the eighth Pamukkale Festival",
"985889922820517": "Denizli in 1965: a film about the ninth Pamukkale Festival",
"607607360793577": "A short silent film of Pamukkale in 1968",
"461012493213291": "Bedri Rahmi Eyüpoğlu, 1954",
"2483091131878293": "A poem about Denizli by Ramazan Kuzgun",
"1447369593049608": "Denizli in the Turkish War of Independence",
"2029287121189036": "Remembering weekends in Pamukkale",
"854608487278608": "A short account of Denizli’s Ulu Cami",
"1554373095795524": "Old Denizli houses: Ziya Yazıcı’s photographs animated",
"yt-XRUL8fFVbgc": "What happened to old Pamukkale?",
"yt-9jPrwtARXyw": "Mayors of Denizli, 1882–2011",
"1544339918983943": "Denizlispor 5–1 Orduspor, 1985–86 season",
"1544341748983760": "Denizlispor 4–0 Altay, 1985–86 season",
"1544356635648938": "Denizlispor 3–1 Eskişehirspor, 1985–86 season",
"1544357758982159": "Denizlispor 1–0 Rizespor, 1985–86 season",
"194034662033110": "Pamukkale in a 1967 travel film",
"347555355953605": "Az Gittik Uz Gittik (TRT, 1980s): the Denizli and Burdur episode",
"614678144254979": "Pamukkale in Turkish Panorama, an American documentary from the 1950s",
"620936923928195": "Pamukkale in 1969, on 8 mm film",
"2410121099252682": "Özay Gönlüm on “Bir Öykümüz Var,” 1970s",
"2208501419451283": "Sezen Aksu, born in Sarayköy: “Kaç Yıl Geçti Aradan”",
"3296541630395310": "A tribute to Barış Manço, Denizli Art TV, 1999",
"904527449631863": "The first Murat 124 advertisement, 1971",
"1400756447330866": "TCDD’s 1969 Pamukkale–Selçuk trip: Denizli, Pamukkale, Selçuk and Ephesus",
"1544316755652926": "Denizlispor 2–2 Fenerbahçe, 1986–87 season",
}
NOTES = {
"743794719038471": "Masıt, also known as Gökçeyaka, in Çameli. From the Jérôme Cler archive.",
"1598863133531621": "Narration by Mustafa Ünal.",
"257251905377236": "Denizli, 1932. Photograph submitted by Nilay Doralp.",
"715504742332048": "This is the account presented by the film, not an independent finding by the English catalogue.",
"968577330776476": "From the Ministry of Culture archive. Includes activities on Pamukkale Day, 16 May.",
"2564303187056466": "From the Ministry of Culture and Tourism archive.",
"555942036568911": "Filmed during the Turkish State Railways excursion of 24–28 May 1969.",
"958858668809027": "Produced by the Ministry of Tourism and Promotion.",
"985889922820517": "Produced by the Ministry of Tourism and Promotion.",
"1447369593049608": "Draws on the account of Haluk Müftüler, son of Müftü Ahmet Hulusi Efendi. The Turkish description identifies the commentary and narration as generated using NotebookLM.",
"1554373095795524": "Words: Mustafa Ünal. Photographs: Ziya Yazıcı. Animation: Grok. Music: Suno.",
"194034662033110": "The Turkish catalogue credits the Penn Museum as rights holder.",
"1400756447330866": "Filmed during the Turkish State Railways excursion of 24–28 May 1969.",
}
GROUPS={"film":"Historic footage and travel films","spor":"Denizlispor and sport","tv":"Television, advertisements and music","siir":"Poetry and readings","derleme":"Photo montages and memories"}

def build(H):
    E=H["E"]
    films=sorted(videolar.gosterilecek(H["DATA"]),key=lambda v:v["tarih"])
    replies=videolar.bilgiler(H["DATA"])
    def card(v):
        k=v["id"]
        vid=E(v["youtube"])
        title=E(TITLES.get(k,v["baslik"]))
        hint='' if k in TITLES else ' lang="tr"'
        source=E(v["aciklama"].strip())
        note=f'<p>{E(NOTES[k])}</p>' if k in NOTES else ""
        original=f'<details><summary>Original description (Turkish)</summary><p lang="tr">{source}</p></details>' if source else ""
        comments="".join(f'<p lang="tr">{E(b["metin"])} <small>{E(b.get("gonderen",""))}</small></p>' for b in replies.get(k,[]))
        notes=f'<details class="vd-bilgi"><summary>Readers’ notes (Turkish)</summary>{comments}</details>' if comments else ""
        return f"""<figure class="vd">
<button type="button" class="vd-oynat" data-yt="{vid}" aria-label="Play: {title}"><img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360"><span class="vd-ok" aria-hidden="true">▶</span></button>
<figcaption><b{hint}>{title}</b>{note}{original}{notes}<a class="kucuk" href="https://www.youtube.com/watch?v={vid}" rel="noopener">Open on YouTube</a></figcaption></figure>"""
    sections=[]
    groups=[]
    for key,name in GROUPS.items():
        selected=[v for v in films if videolar.konu(v)==key]
        if selected:
            groups.append(f'<a href="#{key}">{name} <small>{len(selected)}</small></a>')
            sections.append(f'<section class="bolum" id="{key}"><div class="bolum-bas"><h2>{name}</h2></div><div class="vd-liste">{"".join(map(card,selected))}</div></section>')
    body=f"""<header class="sayfa-bas"><p class="dosya">Films</p><h1>Denizli <em>on film</em></h1>
<p class="giris">Browse {len(films)} films, from early travel footage and 8 mm films of Pamukkale to Denizlispor matches and photo montages. This is an English catalogue; sound and any subtitles depend on the original video.</p>
<nav class="grup-nav" aria-label="Film categories">{''.join(groups)}</nav></header>{''.join(sections)}"""
    en_archive.render(H,"/en/films/","/videolar/","Denizli on film",body,"Historic films and footage of Denizli, Pamukkale and Denizlispor.",cls="video-s")
