"""English home, photo albums and credits for Eski Denizli."""
import json
import en_archive
import en_city
import en_films
import en_library
import en_timeline
import en_citystories
import en_front
import en_public

from functools import lru_cache
from pathlib import Path

@lru_cache(maxsize=1)
def translated_album_slugs():
    p = Path(__file__).resolve().parent / "data" / "albums-en.json"
    return set(json.loads(p.read_text(encoding="utf-8"))["titles"]) if p.exists() else set()

def english_counterpart(path):
    if path in en_public.PATHS:
        return en_public.PATHS[path]
    if path in en_city.ROUTES:
        return en_city.ROUTES[path]
    geo = en_city.extra_route(path)
    if geo:
        return geo
    if path == "/gecmis-sayilar/":
        return "/en/issues/"
    if path == "/fotograflar/":
        return "/en/albums/"
    if path == "/kunye/":
        return "/en/about/"
    if path == "/kaybolan-denizli/":
        return "/en/lost-denizli/"
    if path == "/carsi-ve-esnaf/":
        return "/en/markets-and-trades/"
    if path == "/zaman-cizelgesi/":
        return "/en/timeline/"
    if path == "/kitaplik/":
        return "/en/library/"
    if path == "/videolar/":
        return "/en/films/"
    if path == "/gonder/":
        return "/en/contribute/"
    if path == "/ara/":
        return "/en/search/"
    if path.startswith("/foto/"):
        no = path[len("/foto/"):].strip("/")
        if no.isascii() and no.isdigit():
            return f"/en/photo/{no}/"
    if path.startswith("/fotograflar/"):
        slug = path[len("/fotograflar/"):].strip("/")
        if slug in translated_album_slugs():
            return f"/en/albums/{slug}/"
    return None


def build(H):
    en_front.build(H, album_data(H))
    en_front.past_issues(H)
    en_public.memorial(H)
    en_public.identify(H, album_data(H)["titles"])
    en_public.recent(H)
    album_pages(H)
    about_page(H)
    en_archive.photos(H, album_data(H)["titles"])
    en_archive.search(H)
    en_archive.contribute(H)
    en_city.build(H)
    en_city.geo(H, album_data(H)["titles"])
    en_films.build(H)
    en_library.build(H)
    en_timeline.build(H)
    en_citystories.build(H)



ALBUM_GROUPS = (
    ("sehir", "City life"),
    ("ilceler", "Districts and villages"),
    ("tarih", "History and documents"),
    ("koleksiyon", "Named collections"),
)

def album_data(H):
    p = H["DATA"] / "albums-en.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"titles": {}, "albums": {}}


def album_pages(H):
    E, MEDYA = H["E"], H["MEDYA"]
    data = album_data(H)
    titles, editions = data["titles"], data["albums"]
    base = "/en/albums/"
    def title(a):
        return titles.get(a["slug"], a["ad"])

    def card(a):
        slug = a["slug"]
        href = f"{base}{slug}/"
        lang = "en"
        cover = next((f for f in a["foto"] if f["no"] == a.get("kapak")), None) or next((f for f in a["foto"] if f["w"] >= f["h"]), a["foto"][0])
        count = sum(bool(en_archive.translated(f) or editions.get(slug, {}).get("captions", {}).get(f["no"])) for f in a["foto"])
        label = f"{count} captions with English text" if count else "Captions in Turkish"
        return (f'<a class="alb-kart" href="{E(href)}" hreflang="{lang}"><span class="alb-yigin"><img src="{MEDYA}/k/{cover["id"]}.webp" alt="" loading="lazy"></span>'
                f'<b>{E(title(a))}</b><small>{len(a["foto"])} photographs · {label}</small></a>')

    albums = H["ALB"]
    group_blocks = []
    for key, heading in ALBUM_GROUPS + (("other", "Other collections"),):
        group = [a for a in albums if (a["grup"] if a["grup"] in dict(ALBUM_GROUPS) else "other") == key]
        if group:
            group_blocks.append(f'<section class="bolum alb-grup" id="{key}"><div class="bolum-bas"><h2>{heading}</h2></div><div class="alb-kartlar">{"".join(map(card, group))}</div></section>')
    nav = "".join(f'<a href="#{key}">{heading}</a>' for key, heading in ALBUM_GROUPS if any(a["grup"] == key for a in albums))
    index = (f'<header class="sayfa-bas"><p class="dosya">Photographic archive</p><h1>Photo <em>albums</em></h1><p class="giris">Browse {len(albums)} albums from Denizli and its districts. '
             f'Each card shows how many captions have English text. Automatic translations are marked. The original Turkish text remains on the photograph pages.</p><nav class="grup-nav" aria-label="Album groups">{nav}</nav></header>'
             + "".join(group_blocks))
    def render(path, original, title, body, desc, **extra):
        links = (f'<link rel="alternate" hreflang="en" href="{H["ORIGIN"]}{path}">\n'
                 f'<link rel="alternate" hreflang="tr" href="{H["ORIGIN"]}{original}">')
        H["write"](path, H["layout"](path, title, body, lang="en", alternate_path=original,
                                     ek_bas=links, desc=desc, **extra))

    render(base, "/fotograflar/", "Photo albums", index, "Browse the Old Denizli photographic archive by theme, place and collection.", cls="album")
    for a in albums:
        slug = a["slug"]
        ed = editions.get(slug, {"intro": "Historical photographs from the Eski Denizli archive.", "captions": {}})
        translated = ed["captions"]
        p = f"{base}{slug}/"
        tr = f"/fotograflar/{slug}/"
        name = title(a)
        figures = []
        for f in a["foto"]:
            no = f["no"]
            cap = translated.get(no) or en_archive.translated(f).split("\n", 1)[0]
            if cap:
                mode = en_archive.caption_mode(f) if no not in translated else "edited"
                hint = "partial automatic translation" if mode == "partial" else "automatic translation" if mode == "machine" else ""
                label = E(cap) + (f" <small>({hint})</small>" if hint else "")
            elif f["a"]:
                label = f'<span lang="tr">{E(H["kisalt"](f["a"]))}</span> <small>(in Turkish)</small>'
            else:
                label = "No caption is recorded in the archive."
            figures.append(f'<figure class="kare" id="f{no}"><a href="/en/photo/{no}/" hreflang="en" aria-label="Open photograph No. {no}">'
                           f'<img src="{MEDYA}/k/{f["id"]}.webp" alt="{E(cap or ("Archive photograph "+no))}" loading="lazy" decoding="async"></a>'
                           f'<figcaption><span class="no">No. {no}</span>{label}</figcaption></figure>')
        body = (f'<header class="sayfa-bas"><p class="dosya"><a href="{base}">Photo albums</a></p><h1>{E(name)}</h1>'
                f'<p class="giris">{E(ed["intro"])}</p><p class="kucuk">Open a photograph for its full caption, Turkish original and any reader contributions.</p></header>'
                f'<section class="bolum album-sayfa">{"".join(figures)}</section><p class="ar-serit"><a href="{base}">All albums →</a></p>')
        render(p, tr, name, body, ed["intro"], cls="album")


def about_page(H):
    E = H["E"]
    album_rows = (
        ("abdulhamid-albumleri", "Denizli in the albums of Sultan Abdülhamid II", "Yıldız Albums, Istanbul University Rare Books Library."),
        ("l-illustration-1950", "L’Illustration de l’Orient", "Special Denizli issue, 1950."),
        ("albert-eckstein", "Albert Eckstein", "Denizli photographs by Prof. Dr Albert Eckstein (1891–1950)."),
        ("josephine-powell", "Josephine Powell", "Denizli photographs from the Josephine Powell Collection."),
        ("cengiz-bektas-pamukkale-1989", "Cengiz Bektaş: Pamukkale, 1989", "Photographs by architect Cengiz Bektaş."),
        ("cengiz-bektas-babadag", "Cengiz Bektaş: A visit to Babadağ", "Photographs by architect Cengiz Bektaş."),
        ("cengiz-bektas-1976-deprem", "Cengiz Bektaş: The 1976 Denizli earthquake", "Photographs by architect Cengiz Bektaş."),
        ("zehra-yetimalar", "Zehra Yetimalar", "The family archive of teacher Zehra Yetimalar."),
        ("besim-yazici", "Besim Yazıcı", "The archive of art teacher Besim Yazıcı, submitted by Ziya Yazıcı."),
        ("hasan-gonullu-belediye", "Hasan Gönüllü’s municipal album", "Photographs from the mayor’s term, 1974–1980."),
        ("kasikci-ailesi", "The Kaşıkçı family album", "The Kaşıkçı family collection, submitted by Nilgün Kaşıkçı."),
        ("kasap-ismail-albas", "Bizim Kasap", "İsmail Albaş’s private album."),
        ("gertrude-bell", "Gertrude Bell", "Photographs from the Gertrude Bell Archive, Newcastle University (CC BY-SA 4.0)."),
        ("marcel-jusserand", "Marcel Jusserand", "Photographs from Jusserand’s “Souvenirs d’Orient” album, 1900–1910 (gallica.bnf.fr / Bibliothèque nationale de France)."),
    )
    data = album_data(H)
    def collection_link(slug):
        return f'/en/albums/{slug}/' if slug in data["titles"] else f'/fotograflar/{slug}/'
    rows = "".join(f'<li><a href="{collection_link(s)}">{E(t)}</a> — {E(d)}</li>' for s,t,d in album_rows)
    total = f'{len(H["TEKIL"]):,}'
    body = f"""<header class="sayfa-bas"><p class="dosya">About the archive</p>
<h1>Credits and <em>photograph rights</em></h1>
<p class="giris">Eski Denizli grew out of a community sharing memories since 2014. The site gives {total} photographs, along with their albums and captions, a lasting and searchable home.</p></header>
<section class="bolum arastirma">
<h2>Publication and founder</h2>
<p>Eski Denizli is published by the archive of the same name. <a href="https://mustafaunal.tr">Mustafa Ünal</a> founded it in 2014 and runs the site and archive. He collects, numbers and captions photographs and compiled <em>Eski Denizli: Denizli’nin Ortak Hafızası</em> (Old Denizli: The City’s Shared Memory).</p>
<p><a href="https://www.facebook.com/eskidenizli">Eski Denizli on Facebook</a> · Sister sites: <a href="https://acipayam.com">acipayam.com</a> and <a href="https://mustafaunal.tr">mustafaunal.tr</a>.</p>
<h2>Photograph rights, corrections and removal</h2>
<p>Many photographs were shared by followers from their family albums. Rights remain with the respective rights holders. The photographs are published here for non-commercial purposes to preserve the city’s shared memory. Publication on this site does not grant permission to reuse them.</p>
<p>For a removal, a missing credit or a correction, please contact Eski Denizli and include the photograph number. If you would like to reuse a photograph, ask first. Credit Eski Denizli and, where known, the person who submitted it. Attribution does not replace permission.</p>
<p><a href="/kunye/" lang="tr" hreflang="tr">Contact details and original credits (in Turkish)</a></p>
<h2>Moderators and contributors</h2>
<p>Türkay Arkadaş, Selahattin Yılmazlı and Adil Yılmaz help review submissions, care for the community and share memories. The archive has grown through their work and the contributions of people who recognised a street, a face or a detail in a photograph.</p>
<p>Many photographs shared with the Facebook group are not yet on the website. We hope to add more with the contributors’ permission. See the <a href="/en/contributors/">contributors’ page</a> and let us know if your name is missing.</p>
<h2>Collection credits</h2><ul class="en-liste">{rows}</ul>
<h2>Memorial records</h2>
<p>The records were compiled from the Turkish Ministry of National Defence’s <a href="https://www.msb.gov.tr/SehitBilgiKapisi/SehitListesi">Martyrs Information Portal</a>. The original spellings have been retained.</p>
<h2 id="analytics">Analytics and cookies</h2>
<p>Google Analytics measures visits and page use only if you opt in. Advertising and personalisation are disabled. The site does not send names or email addresses to analytics. If you decline, no analytics cookies are loaded.</p>
<p><span data-istatistik-durum></span> <button type="button" class="dugme dugme-cizgi" data-istatistik-tercih>Change my analytics preference</button></p>
</section>"""
    origin = H["ORIGIN"]
    meta = f'<link rel="alternate" hreflang="en" href="{origin}/en/about/">\n<link rel="alternate" hreflang="tr" href="{origin}/kunye/">'
    H["write"]("/en/about/", H["layout"]("/en/about/", "Credits and photograph rights", body, lang="en",
                                      alternate_path="/kunye/", ek_bas=meta, cls="kunye-s",
                                      desc="About the Eski Denizli archive, its founder and contributors, collection credits and photograph rights."))
