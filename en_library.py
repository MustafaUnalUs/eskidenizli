"""English library catalogue and founder biography; original books stay as published."""
import en_archive
import kitaplik

BOOKS={
"bana-koyunu-anlat": ("Oral history","Sabit Kızılhan · Edited by Mustafa Ünal","People who live or once lived in the villages of Acıpayam tell, in their own words, how poverty, work, traditions and the villages themselves have changed."),
"kelekcide-yasamak": ("Memories","Dr Oktar Öner · Prepared for publication by Mustafa Ünal","A book about Kelekçi assembled from newspaper columns, handwritten letters and photographs, in accordance with Oktar Öner’s wishes."),
"icimde-kalan-cocuk": ("Memoir","Mustafa Ünal · US’lu Anlatılar I","The first fourteen years of a life, tracing a child’s curiosity and emerging sense of right and wrong."),
"karanlik-odada-yedi-ay": ("Memoir","Mustafa Ünal · US’lu Anlatılar II","Seven months in Akyurt, Ankara, in 1990, and a period of the author’s life reopened thirty-five years later."),
"uslu-dusler": ("Short writings","Mustafa Ünal · US’lu Anlatılar III","Short texts that leave the reader with questions about how we think."),
"adi-konmamis-islere-don-bicen-adam": ("In preparation","Mustafa Ünal · US’lu Anlatılar IV","A firsthand account of founding GAMEKS and of ventures in the internet, online commerce and agriculture, including experiments that never reached completion."),
"gonul-dostu": ("In preparation","Mustafa Ünal · US’lu Anlatılar V","A portrait of Sabit Kızılhan’s voluntary work for local cultural heritage, from someone who worked alongside him for years."),
"uslu-dimag": ("In preparation","Mustafa Ünal · US’lu Anlatılar VI","Ninety short reflections, on subjects including conduct, time, trust and parting, drawn from experience."),
}
ARCHIVE={
"kucuk-denizli-tarihi": ("A short history of Denizli", "1945. F. Akçakoca Akça begins with Denizli’s name and location, then traces its history through Laodikeia and the Byzantine, Seljuk and Ottoman periods, up to 1434 CE / 832 AH. Mustafa Ünal scanned the book for Eski Denizli."),
"denizli-heyeti-milliyesi": ("Denizli’s National Committee in the War of Independence", "1947. A 32-page booklet in which Dr Lütfü Müftüler recounts organising in Denizli after the occupation of İzmir. It covers the rally he dates to 16 May 1919, the formation of the National Committee chaired by Müftü Ahmet Hulusi Efendi, and the delegates to the Sivas Congress. Pages 18–26 are available as images, without a transcription."),
}

def build(H):
    E=H["E"]
    Y=kitaplik.YAYIN
    def pub(book):
        slug, title, tr_credit, tr_genre, tr_description, big, *ver=book
        kind, credit, summary=BOOKS.get(slug,("Turkish title",tr_credit,tr_description))
        link=f"{Y}/kitaplar/{slug}/"
        cover=f"{Y}/img/kapak/{slug}.webp?v={ver[0]}" if ver else f"/img/yayin/{slug}.webp?v=1"
        return f"""<article class="yy-kart{' yy-buyuk' if big else ''}">
<a class="yy-kapak" href="{link}" rel="noopener" tabindex="-1" aria-hidden="true"><img src="{cover}" alt="" loading="lazy" width="400" height="620"></a>
<div class="yy-yazi"><p class="yy-tur">{E(kind)}</p><h3 lang="tr"><a href="{link}" rel="noopener" hreflang="tr">{E(title)}</a></h3>
<p class="yy-kim">{E(credit)}</p><p>{E(summary)}</p><p class="yy-git"><a href="{link}" rel="noopener" hreflang="tr">Book page (Turkish) →</a></p></div></article>"""
    sources=[]
    for book in kitaplik.KITAPLAR:
        slug=book["slug"]
        title, description=ARCHIVE[slug]
        pdf=f'<p><a href="{book["pdf"]}">Download the Turkish facsimile (PDF)</a></p>' if book.get("pdf") else ""
        sources.append(f'<article><h3>{E(title)}</h3><p lang="tr"><em>{E(book["ad"])}</em> · {E(book["yazar"])}</p><p>{E(description)}</p><p><a href="/kitaplik/{slug}/" hreflang="tr">Open the original Turkish book →</a></p>{pdf}</article>')
    local="".join(pub(x) for x in kitaplik.YAYINLAR if x[5])
    series="".join(pub(x) for x in kitaplik.YAYINLAR if not x[5])
    body=f"""<header class="sayfa-bas"><p class="dosya">Read the archive</p><h1>The Eski Denizli <em>library</em></h1>
<p class="giris">Historic books and documents, and books written or prepared by the archive’s founder. This catalogue is in English; the books themselves remain in their original language.</p></header>
{kitaplik.hatirla_tanitim(english=True)}
{kitaplik.sahsiyet_tanitim(english=True)}
<section class="bolum arastirma" aria-label="Historic books"><h2>Historic books and documents</h2>{''.join(sources)}
<h2 id="kitabimiz">Eski Denizli: the city’s shared memory</h2>
<p>The archive is preparing a photo book from its collections. For current details, see <a href="/kitaplik/#kitabimiz" hreflang="tr">the original Turkish notice</a>.</p>
{kitaplik.ortak_hafiza_kapaklari(english=True)}</section>
<section class="bolum yayinlar" id="yayinlarimiz" aria-labelledby="yy-b"><div class="yy-bas"><p class="dosya">Our publications</p><h2 id="yy-b">Mustafa Ünal’s books</h2>
<h3 class="yy-ara" id="kurucumuz">Who is Mustafa Ünal, the founder of Eski Denizli?</h3>
<p class="yy-bio">Mustafa Ünal was born in 1969 in Balkıca, a village in Tavas. He grew up in Hisar, Alcı and Kelekçi, and lived at the Vakıflar Student Dormitory while attending school in Denizli. In the early 1990s he developed software for a hatchery in Akyurt, Ankara, then founded GAMEKS. He started Acıpayam.com in 2004 and Eski Denizli in 2014. Both projects collect photographs, records and memories from people who know the area firsthand.</p>
<p class="yy-bio"><b>What does “us” mean to him?</b> Ünal uses the Turkish word for reason to mean staying curious, questioning familiar answers and being willing to say when he is wrong or does not know. Conscience matters as much as reasoning. He writes about his own experiences and mistakes so his children can draw their own conclusions, rather than learn his answers by heart. <a href="{Y}/kitaplar/icimde-kalan-cocuk/bolum/03/" hreflang="tr">Read “US Nedir?” (Turkish)</a>.</p>
<p class="yy-bio"><b>Why did he write these books?</b> In <em>İçimde Kalan Çocuk</em>, he returns to a forestry service house, the road to school and life in a dormitory to ask where his curiosity and sense of justice began. <em>Karanlık Odada Yedi Ay</em> started when he recovered a program he had written as a young man from old floppy disks. It brought back not only the program but also the room in which he wrote it and the people and work of those years. <em>US’lu Düşler</em> grew out of conversations with AI and places real memories beside fiction to ask how human memory, machine memory and reality differ. <a href="{Y}/kitaplar/karanlik-odada-yedi-ay/bolum/01/" hreflang="tr">Read the preface</a> or <a href="{Y}/kitaplar/uslu-dusler/bolum/23/" hreflang="tr">the author’s note</a> in Turkish.</p>
<p class="yy-bio">Three books in preparation look at work attempted or left unfinished, years of friendship and voluntary work with Sabit Kızılhan, and ideas shaped by experience. Ünal also edited Kızılhan’s <em>Bana Köyünü Anlat</em> and prepared Dr Oktar Öner’s <em>Kelekçi’de Yaşamak</em> for publication.</p>
<p class="yy-bio"><b>Photography, the environment and local culture.</b> Ünal photographed the landscape of Gireniz and everyday life in Acıpayam’s villages. He took part in local work addressing pollution in the Dalaman River and protecting the water of Zeytin Plateau. His <em>Memleket Kokusu</em> channel shares village documentaries, records of local traditions and his poems. <a href="{Y}/#fotograflar" hreflang="tr">Selected photographs</a> · <a href="{Y}/#doga" hreflang="tr">Nature and environmental work</a>.</p></div>
<h3 class="yy-ara">Acıpayam’s local history</h3><div class="yy-liste yy-iki">{local}</div>
<h3 class="yy-ara">US’lu Anlatılar · a six-book series</h3><div class="yy-liste">{series}</div>
<p class="dugmeler"><a class="dugme" href="{Y}/#kitaplar" hreflang="tr">All books on mustafaunal.tr (Turkish)</a></p></section>"""
    en_archive.render(H,"/en/library/","/kitaplik/","Library and publications",body,
                      "English guide to Denizli’s historic books and the publications of Mustafa Ünal.",cls="kitaplik-s")
