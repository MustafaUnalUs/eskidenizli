"""Curated English pages for the public city archive."""
import json
from urllib.parse import quote
import en_archive
import sayfalar
import sehir

ROUTES = {
    "/eski-ve-yeni/": "/en/then-and-now/",
    "/eski-adlar/": "/en/historic-names/",
    "/katkilar/": "/en/contributors/",
}

COMPARE = {
    "1589825371102064": "Bayramyeri Square in 1984 and later",
    "1588968724521062": "İstasyon Caddesi in 1960 and later",
    "1589000407851227": "Delikliçınar, the entrance to Lise Caddesi",
    "3635513773199870": "Kadınlar Pazarı, Kaleiçi Bazaar",
    "1589924161092185": "Around Hacılar Mosque in 1935 and later",
    "1589126747838593": "The provincial government building in the early Republic, now the site of Cumhuriyet Park",
    "1589137124504222": "İstasyon Caddesi at the Ulu Cami junction",
    "1588986021185999": "The entrance to Doktorlar Caddesi",
    "1593835580701043": "From the steps of Memleket Hospital, now the site of Health Centre No. 1",
    "1589825847768683": "From Bayramyeri towards Enver Paşa Caddesi",
    "901002406651034": "From Bayramyeri towards the hospital, in 1935 and 2004",
    "1588992417852026": "Just before Çatalçeşme",
    "1971560746261856": "Çamlık Park",
    "1820898814661384": "A building that once housed a library",
    "1589133004504634": "A historic mosque, then and now",
    "1816848691733063": "A street that changed little in forty years",
    "1942958745788723": "Bağbaşı Plateau, 2014 and 2015",
}
NOTES = {
    "Orkul Parkı": "The park took its name from the pastry shop below the building now known as SSK İşhanı. It was later named after Mehmet Candoğan, mayor from 1963 to 1968.",
    "Şeytan Pazarı": "A cobbled street leading down from Delikliçınar. It became part of Atatürk Caddesi when the avenue opened in the 1970s.",
    "Hastane Caddesi": "Both names were used. The street led up to Memleket Hospital.",
    "Alay Bahçesi": "On Lise Caddesi.",
    "Rüştiye Mektebi": "This Ottoman secondary school opened in 1874 on the site of today’s Çatalçeşme Park.",
    "Muhtelit Orta Mektep": "The coeducational middle school occupied the Goca Mektep building, built by Governor Mithat Kalabalık in 1926–27.",
    "Köy Muallim Okulu (1931)": "The village teacher training school became Hürriyet Middle School in 1950.",
    "Esot": "The municipal water service. The photograph is from 1968.",
    "Cumhuriyet Halk Fırkası binası (1925)": "The building was also used as a dispensary. It had been the home of a Greek flour-mill owner who left for Greece in the population exchange.",
    "Eski Vilayet binası": "Built in 1944–45 as the CHP Denizli Student Dormitory, the building later housed the provincial government.",
    "Kozlupınar": "Across from Cerrahi Hospital. The site was enclosed by a wall.",
    "İncilipınar tütün tarlaları": "In 1975, tobacco grew where the park’s pool is today.",
    "Tavas yolu": "The road climbs from Delikliçınar to Goca Mektep (Denizli High School). Long-time Denizli residents still call it the old Tavas road.",
}

def comparison(H):
    E, M = H["E"], H["MEDYA"]
    rows = json.loads((H["DATA"] / "eski-yeni.json").read_text(encoding="utf-8"))
    by_id = {f["id"]: f for f,a in H["TEKIL"]}
    cards = []
    for c in rows:
        fid = c["id"]
        f = by_id.get(fid)
        if not f or not (H["OUT"] / "medya" / "ey" / (fid + "-e.jpg")).is_file():
            continue
        title = E(COMPARE.get(fid, c["baslik"]))
        caption_lang = '' if fid in COMPARE else ' lang="tr"'
        cards.append(f"""<figure class="ey" style="--oran:{c['w']}/{c['h']}"><div class="ey-alan">
<img src="{M}/ey/{fid}-y.jpg" alt="Later view: {title}" loading="lazy" width="{c['w']}" height="{c['h']}">
<img class="ey-eski" src="{M}/ey/{fid}-e.jpg" alt="Earlier view: {title}" loading="lazy" width="{c['w']}" height="{c['h']}">
<span class="ey-cizgi" aria-hidden="true"></span>
<span class="ey-etiket ey-e" aria-hidden="true">Then</span><span class="ey-etiket ey-y" aria-hidden="true">Later</span>
<input type="range" min="0" max="100" value="50" aria-label="Compare earlier and later views: {title}"></div>
<figcaption><b{caption_lang}>{title}</b><a href="/en/photo/{f['no']}/">Photograph No. {f['no']}</a></figcaption></figure>""")
    body = f"""<header class="sayfa-bas"><p class="dosya">Photography</p><h1>Then <em>and now</em></h1>
<p class="giris">Move the dividing line to compare earlier and later views. The archive’s readers contributed these {len(cards)} pairings.</p></header>
<section class="bolum ust-yok"><div class="ey-liste">{''.join(cards)}</div></section>
<p class="bolum"><a href="/en/contribute/">Share an old photograph →</a></p>"""
    en_archive.render(H, ROUTES["/eski-ve-yeni/"], "/eski-ve-yeni/", "Then and now", body,
                      "Compare earlier and later photographs of Denizli’s streets, squares and buildings.", cls="eski-yeni")

def names(H):
    E,M=H["E"],H["MEDYA"]
    bul=sehir._bul(H)
    items=[]
    for x in sehir.veri(H["DATA"])["adlar"]:
        old, now, note = x["eski"], x["yeni"], x["not"]
        caption = f'<p>{E(NOTES[old])}</p>' if old in NOTES else f'<p lang="tr">{E(note)}</p>' if note else ""
        thumbs="".join(f'<a href="/en/photo/{f["no"]}/"><img src="{M}/k/{f["id"]}.webp" '
                       f'alt="Photograph No. {f["no"]}" loading="lazy"></a>' for f,a in bul(x["foto"]))
        items.append(f'<li><div class="ea-ad"><b lang="tr">{E(old)}</b><span>later name or site</span>'
                     f'<b lang="tr">{E(now)}</b></div>{caption}<div class="sh-kucuk">{thumbs}</div></li>')
    body=f"""<header class="sayfa-bas"><p class="dosya">Memory of the city</p><h1>Historic <em>place names</em></h1>
<p class="giris">If someone said “meet at Orkul” or “head down to Şeytan Pazarı,” where did they mean? This guide keeps the names in Turkish so they can be recognised and searched.</p></header>
<section class="bolum ust-yok"><ul class="ea">{''.join(items)}</ul></section>"""
    en_archive.render(H, ROUTES["/eski-adlar/"], "/eski-adlar/", "Historic place names", body,
                      "Earlier and later names of places in Denizli, with archival photographs.", cls="sehir-s")

def contributors(H):
    E=H["E"]
    people=sayfalar.katki_tablosu(H)
    alphabet = "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ"
    people=sorted(people,key=lambda t:[alphabet.index(x) if x in alphabet else 99 for x in t["ad"].replace("i","İ").upper() if x != " "])
    rows="".join(f'<li><a href="/en/search/?q={quote(t["ad"])}"><b>{E(t["ad"])}</b></a></li>' for t in people)
    moderators=", ".join(E(n) for n in sayfalar.moderatorler())
    body=f"""<header class="sayfa-bas"><p class="dosya">Contribute</p><h1>The people <em>behind the archive</em></h1>
<p class="giris">Readers and photographers sent images, recognised faces, places and dates, and kept the Eski Denizli community going.</p></header>
<section class="bolum ust-yok katki-s"><h2>Founder</h2><p>Mustafa Ünal founded Eski Denizli in 2014.</p>
<h2>Moderators</h2><p>{moderators}</p>
<h2>Contributors <small>(alphabetical)</small></h2><ul class="katki-liste">{rows}</ul>
<p class="kucuk">Names come from captions, approved reader notes and the Eski Denizli group. For omissions or corrections, see <a href="/en/about/">Credits and rights</a>.</p>
<p class="kucuk"><a href="/en/contribute/">Share a photograph →</a></p></section>"""
    en_archive.render(H, ROUTES["/katkilar/"], "/katkilar/", "Contributors", body,
                      "The photographers, readers and moderators who built Eski Denizli.", cls="katkilar-s")

def build(H):
    comparison(H)
    names(H)
    contributors(H)
