"""eskidenizli.com/en/: short English introduction for visitors."""


def build(H):
    E, MEDYA, L, nokta = H["E"], H["MEDYA"], H["L"], H["nokta"]
    ALB = {a["slug"]: a for a in H["ALB"]}
    toplam = sum(len(a["foto"]) for a in H["ALB"])

    def kart(slug, baslik, alt):
        a = ALB.get(slug)
        if not a:
            return ""
        kapak = next((f for f in a["foto"] if f["w"] >= f["h"]), a["foto"][0])
        return (f'<a class="alb-kart" href="/fotograflar/{slug}/"><span class="alb-yigin"><img src="{MEDYA}/k/{kapak["id"]}.jpg" alt="" loading="lazy"></span>'
                f'<b>{E(baslik)}</b><small>{E(alt)} · {len(a["foto"])} photos</small></a>')

    kartlar = "".join([
        kart("pamukkale-ve-antik-kentler", "Pamukkale and the ancient cities", "Travertines, pools, Hierapolis, Laodicea"),
        kart("kartpostallar", "Old postcards", "Pamukkale and Denizli"),
        kart("cengiz-bektas-pamukkale-1989", "Pamukkale in 1989", "Photographs by architect Cengiz Bektaş"),
        kart("josephine-powell", "Josephine Powell in Denizli", "The American photographer’s Denizli archive"),
        kart("abdulhamid-albumleri", "Sultan Abdülhamid II albums", "Late Ottoman Denizli"),
        kart("manzara-ve-mimari", "The old town", "Squares, streets and buildings"),
    ])
    body = f"""<header class="sayfa-bas">
  <p class="dosya">English</p>
  <h1>Old Denizli, <em>in photographs</em></h1>
  <p class="giris">Eski Denizli (“Old Denizli”) is a community archive of {nokta(toplam).replace(".", ",")} historical photographs of Denizli, the city in south-western Türkiye that is home to Pamukkale and the ancient cities of Hierapolis and Laodicea. The photos come from family albums shared by the 50,000 followers of our Facebook page since 2014, and from collections such as those of Josephine Powell, Albert Eckstein and the Yıldız albums of Sultan Abdülhamid II.</p>
  <p>The site is in Turkish, but photographs need no translation. Start here:</p>
</header>
<section class="bolum ust-yok"><div class="alb-kartlar">{kartlar}</div></section>
<section class="bolum">
  <div class="kunye-izgara">
    <div>
      <h2>Ways to explore</h2>
      <ul class="en-liste">
        <li><a href="/fotograflar/">Albüm</a>: all 44 albums, with a search box (try “Pamukkale” or “1960”).</li>
        <li><a href="/mekanlar/">Mekânlar</a>: places on a map, from Pamukkale and Hierapolis to the town squares.</li>
        <li><a href="/yillar/">Yıllar</a>: photographs by decade, from the 1890s to the 1980s.</li>
        <li><a href="/eski-ve-yeni/">Eski ve yeni</a>: then-and-now comparisons with a slider.</li>
        <li><a href="/kitaplik/">Kitaplık</a>: old books and newspapers, page by page.</li>
        <li><a href="/sehit-bilgi-kapisi/">Şehit Bilgi Kapısı</a>: a searchable memorial of 3,290 soldiers from Denizli who died between 1853 and 1928.</li>
      </ul>
    </div>
    <div>
      <h2>Do you recognise a photo?</h2>
      <p>Every photograph has a number. If you know a place, a person or a year, or if you have old photographs of Denizli or Pamukkale yourself, write to us in English or Turkish and mention the photo number.</p>
      <p class="dugmeler"><a class="dugme dugme-wa" href="{L['whatsapp']}" rel="noopener" target="_blank">{H['WA_IC']}<span>Write on WhatsApp</span></a>
        <a class="dugme dugme-cizgi" href="{L['facebook']}" rel="noopener">Facebook page</a></p>
      <p class="kucuk">Photographs belong to their owners and are shared here for non-commercial, educational use. To request removal or to reuse a photo, please contact us first. See <a href="/kunye/">Künye</a> (credits).</p>
    </div>
  </div>
</section>"""
    H["write"]("/en/", H["layout"]("/en/", "Old Denizli in photographs", body, lang="en",
                                    desc=f"A community archive of {nokta(toplam).replace('.', ',')} historical photographs of Denizli, Pamukkale, Hierapolis and Laodicea, Türkiye.",
                                    cls="en-s"))
