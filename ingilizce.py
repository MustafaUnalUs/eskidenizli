"""eskidenizli.com/en/: English home of the Eski Denizli archive."""


def build(H):
    E, MEDYA, L, nokta = H["E"], H["MEDYA"], H["L"], H["nokta"]
    ALB = {a["slug"]: a for a in H["ALB"]}
    toplam = len(H["TEKIL"])

    def kart(slug, baslik, alt):
        a = ALB.get(slug)
        if not a:
            return ""
        kapak = next((f for f in a["foto"] if f["w"] >= f["h"]), a["foto"][0])
        return (f'<a class="alb-kart" href="/fotograflar/{slug}/"><span class="alb-yigin"><img src="{MEDYA}/k/{kapak["id"]}.webp" alt="" loading="lazy"></span>'
                f'<b>{E(baslik)}</b><small>{E(alt)} · {len(a["foto"])} photos</small></a>')

    kartlar = "".join([
        kart("pamukkale-ve-antik-kentler", "Pamukkale and the ancient cities", "Travertines, pools, Hierapolis and Laodikeia"),
        kart("kartpostallar", "Old postcards", "Pamukkale and Denizli"),
        kart("cengiz-bektas-pamukkale-1989", "Pamukkale in 1989", "Photographs by architect Cengiz Bektaş"),
        kart("josephine-powell", "Josephine Powell in Denizli", "The American photographer’s Denizli archive"),
        kart("abdulhamid-albumleri", "Sultan Abdülhamid II albums", "Late Ottoman Denizli"),
        kart("manzara-ve-mimari", "The old town", "Squares, streets and buildings"),
    ])
    body = f"""<header class="sayfa-bas">
  <p class="dosya">English</p>
  <h1>Old Denizli, <em>in photographs</em></h1>
  <p class="giris">Eski Denizli (“Old Denizli”) is a community archive of {nokta(toplam).replace(".", ",")} historical photographs from Denizli in south-western Türkiye. It brings together family albums and collections including photographs by Josephine Powell and Albert Eckstein, as well as the Yıldız albums of Sultan Abdülhamid II.</p>
  <p class="dugmeler"><a class="dugme" href="/en/research/">Read the research files</a> <a class="dugme dugme-cizgi" href="#explore-albums">Explore the photographs</a></p>
</header>
<section id="explore-albums" class="bolum"><h2>Explore the photographs</h2><p>These albums open in the Turkish archive. Their captions are not yet available in English.</p><div class="alb-kartlar">{kartlar}</div></section>
<section class="bolum">
  <div class="kunye-izgara">
    <div>
      <h2>More of the Turkish archive</h2>
      <ul class="en-liste">
        <li><a href="/fotograflar/">Albüm</a>: all {len(H["ALB"])} albums, with a search box (try “Pamukkale”, “1960” or “postcard” – “kartpostal”).</li>
        <li><a href="/ara/">Ara</a>: one search across photos, places, books, deputies and the memorial.</li>
        <li><a href="/mekanlar/">Mekânlar</a>: places on a map, from Pamukkale and Hierapolis to the town squares.</li>
        <li><a href="/yillar/">Yıllar</a>: a timeline of photographs by decade, from the 1890s to the 1990s.</li>
        <li><a href="/eski-ve-yeni/">Eski ve yeni</a>: then-and-now comparisons with a slider.</li>
        <li><a href="/kitaplik/">Kitaplık</a>: old books and newspapers, page by page; the Eski Denizli photo book.</li>
        <li><a href="/videolar/">Videolar</a>: old films and footage of Denizli and Pamukkale from the 1950s onwards.</li>
        <li><a href="/vekiller/">Vekiller</a>: every member of parliament for Denizli since 1920, with biographies.</li>
        <li><a href="/katkilar/">Katkılar</a>: the people who built this archive together.</li>
        <li><a href="/sehit-bilgi-kapisi/">Şehit Bilgi Kapısı</a>: a searchable memorial of 3,290 soldiers from Denizli who died between 1853 and 1928.</li>
      </ul>
    </div>
    <div>
      <h2>Do you recognise a photo?</h2>
      <p>Tap any photograph to enlarge it: under it there is a small box where you can write what you know, in English or Turkish. On <a href="/taniyor-musunuz/">Tanıyor musunuz?</a> (“Do you recognise it?”) the unidentified photos come one by one. If you have old photographs of Denizli or Pamukkale yourself, send them on <a href="/gonder/">Gönder</a> (send).</p>
      <p class="dugmeler"><a class="dugme" href="/taniyor-musunuz/">Identify photos</a><a class="dugme dugme-cizgi" href="/gonder/">Send a photo</a></p>
      <p class="kucuk">Photographs belong to their owners and are shared here for non-commercial, educational use. To request removal or to reuse a photo, please contact us first. See <a href="/kunye/">Künye</a> (credits).</p>
    </div>
  </div>
</section>"""
    H["write"]("/en/", H["layout"]("/en/", "Old Denizli in photographs", body, lang="en",
                                    desc=f"A community archive of {nokta(toplam).replace('.', ',')} historical photographs of Denizli, Pamukkale, Hierapolis and Laodicea, Türkiye.",
                                    cls="en-s"))
