"""English counterparts for public archive tools; records and quotes remain unchanged."""
from datetime import date
import json
import re
import en_archive
import en_front
import sayfalar

PATHS={"/sehit-bilgi-kapisi/":"/en/memorial/","/taniyor-musunuz/":"/en/identify/","/yeni/":"/en/recent/"}

def memorial(H):
    E=H["E"]; sh=H["S"]["sehit"]
    d=json.loads((H["DATA"]/"sehitler.json").read_text(encoding="utf-8"))
    from collections import Counter
    n=d["h"].index("İLÇE")
    districts=Counter(r[n] for r in d["r"] if r[n] not in ("","-","KARAMAN"))
    def names(k):
        s=k.replace("I","ı").replace("İ","i").lower()
        return ("İ" if s[0]=="i" else s[0].upper())+s[1:]
    buttons="".join(f'<button type="button" data-ilce="{E(k)}">{E(names(k))}<small>{v}</small></button>' for k,v in districts.most_common())
    verse="<br>".join(E(s) for s in sh["soz"])
    body=f"""<header class="sayfa-bas anma-bas">
<blockquote lang="tr">{verse}<cite>Mehmet Âkif Ersoy</cite></blockquote><p class="dosya">Memorial archive</p>
<h1>Denizli memorial records</h1><p class="giris">Search historical records of soldiers from Denizli who died in military service. The field labels are in English; the source’s names, spellings and entries are unchanged.</p></header>
<section class="bolum arama">
<form class="arac" role="search" onsubmit="return false">
<label class="ara-kutu"><span>Name, father’s name, village or place of death</span><input type="search" id="q" autocomplete="off" placeholder="Start typing…"></label>
<label><span>Conflict</span><select id="savas"><option value="">All conflicts</option></select></label>
<label><span>District</span><select id="ilce"><option value="">All districts</option></select></label></form>
<div class="ilce-dugme" aria-label="Filter by district">{buttons}</div>
<p class="sayac" id="sayac" aria-live="polite">Loading records…</p><ol class="kayitlar" id="liste"></ol>
<p class="ortala"><button type="button" class="dugme dugme-cizgi" id="daha" hidden>Show more</button></p>
<p class="kaynak">Source: <a href="{E(sh['kaynak'][1])}" rel="noopener">Turkish Ministry of National Defence memorial database (Turkish)</a>. Village names may appear under their historical spellings. See also <a href="https://acipayam.com/sehit-bilgi-kapisi/" rel="noopener" hreflang="tr">Acıpayam’s memorial (Turkish)</a>.</p></section>"""
    en_archive.render(H,PATHS["/sehit-bilgi-kapisi/"],"/sehit-bilgi-kapisi/","Denizli memorial records",body,
                      "Search historical memorial records by name, village and district; original source spellings retained.",cls="anma-sayfa",og="paylas-sehit-bilgi-kapisi.jpg")

def identify(H,titles):
    E,M=H["E"],H["MEDYA"]
    empty=[(f,a) for f,a in H["TEKIL"] if not f["a"]]
    rows=[[f["no"],f["id"],titles.get(a["slug"],a["ad"]),int(sayfalar.yil_belli(f,a))] for f,a in empty]
    (H["OUT"]/"veri"/"identify-en.json").write_text(json.dumps(rows,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    groups={}
    for (f,a),(_,_,title,_) in zip(empty,rows):
        groups.setdefault(a["slug"],(title,[]))[1].append(f)
    groups_html=[]
    for title,items in sorted(groups.values(),key=lambda x:-len(x[1])):
        cards="".join(f'<figure class="kare"><a href="/en/photo/{f["no"]}/"><img src="{M}/k/{f["id"]}.webp" alt="Photograph No. {f["no"]}" loading="lazy"></a><figcaption>No. {f["no"]}</figcaption></figure>' for f in items)
        groups_html.append(f'<details class="tn-album"><summary><b>{E(title)}</b><span>{len(items)} photographs</span></summary><div class="album-sayfa">{cards}</div></details>')
    decades="".join(f'<button type="button" data-y="{y}">{("1920s and earlier" if y==1920 else "1990s and later" if y==1990 else str(y)+"s")}</button>' for y,_ in sayfalar.ONYIL)
    body=f"""<header class="sayfa-bas"><p class="dosya">Contribute</p><h1>Do you <em>recognise it?</em></h1>
<p class="giris">{len(rows)} photographs in the archive still lack a caption. If you recognise a place, a date or a face, leave a note. Approved notes appear on the photograph page with your name if you provide it.</p></header>
<section class="bolum ust-yok tanima" id="tanima" data-medya="{M}" aria-label="Identify a photograph">
<div class="tn-foto"><a class="tn-link" href="/en/albums/" target="_blank" title="Open full photograph"><img alt="Photograph without a caption" id="tn-resim"></a><p class="tn-no" id="tn-no"></p></div>
<form class="hizli-bilgi tn-form" data-sonraki novalidate>
<label for="tn-metin">What do you know about this photograph?</label><textarea id="tn-metin" name="metin" rows="4" maxlength="2000" placeholder="For example: Delikliçınar, 1960s. The shop on the left was my grandfather’s barber shop."></textarea>
<input name="ad" maxlength="120" autocomplete="name" placeholder="Your name (optional)" aria-label="Your name">
<p class="dugmeler"><button class="dugme" type="submit">Send and continue</button><button class="dugme dugme-cizgi" type="button" id="tn-gec">Skip this photograph</button></p><p class="hb-durum" role="status" aria-live="polite"></p>
<div class="yil-oy tn-yil" id="tn-yil" data-no="0000"><p><b>Which decade is it?</b> If you are not sure, leave it blank.</p><div class="yo-dugmeler">{decades}</div><p class="yo-durum" role="status" aria-live="polite"></p></div>
<p class="kucuk" id="tn-sayac"></p></form></section><section class="bolum"><h2 class="onyil-bas">Today’s photographs to identify</h2>
<div class="album-sayfa" id="tn-gun" data-medya="{M}"></div><p class="ortala"><button type="button" class="dugme dugme-cizgi" id="tn-baska">Show more photographs</button></p>
<h2 class="onyil-bas">By album</h2>{"".join(groups_html)}</section>"""
    en_archive.render(H,PATHS["/taniyor-musunuz/"],"/taniyor-musunuz/","Do you recognise it?",body,
                      "Help identify the people, places and dates in Eski Denizli’s uncaptioned photographs.",cls="taniyor-s")

def recent(H):
    E,M=H["E"],H["MEDYA"]
    def read(name):
        p=H["DATA"]/name
        return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else []
    changes=read("degisiklikler.json")
    for src,kind in (("bilgiler-onay.json","bilgi"),("gelen-onay.json","foto")):
        changes+= [dict(r,tur=kind,metin=r.get("metin",r.get("a",""))) for r in read(src)]
    photos={f["no"]:f for f,a in H["TEKIL"]}
    aliases=read("tekrarlar.json")
    fragments=[]; prior=None
    for row in sorted(changes,key=lambda g:g["tarih"],reverse=True):
        kind=row["tur"]
        no=aliases.get(row.get("no"),row.get("no")) if aliases else row.get("no")
        if kind in ("bilgi","foto") and no not in photos:continue
        newday=row["tarih"]
        if prior!=newday:
            fragments.append(f'<h2 class="onyil-bas">{en_front.english_date(date.fromisoformat(newday))}</h2>')
            prior=newday
        text=E(row.get("metin",""))
        if kind not in ("bilgi","foto"):
            target=H["english_counterpart"](row["yol"]) or row["yol"]
            fragments.append(f'<article class="yn yn-duyuru"><div><p class="dosya">Archive announcement</p><h3 lang="tr"><a href="{E(target)}">{E(row["baslik"])}</a></h3><p lang="tr">{text}</p></div></article>')
            continue
        f=photos[no]
        link=f"/en/photo/{no}/"
        label="New photograph" if kind=="foto" else "Reader’s note (original)"
        if kind=="foto":
            en=en_archive.translated(f).split("\n",1)[0]
            if en:
                text=E(en)
                lang=' lang="en"'
                if en_archive.caption_mode(f)!="edited":label += " · automatic translation"
            else:lang=' lang="tr"'
        else:lang=' lang="tr"'
        credit=f'<p class="kucuk">Submitted by {E(row["gonderen"])}</p>' if row.get("gonderen") else ""
        fragments.append(f'<article class="yn"><a href="{link}"><img src="{M}/k/{f["id"]}.webp" alt="Photograph No. {no}" loading="lazy"></a><div><p class="dosya">{label}</p><h3><a href="{link}">Photograph No. {no}</a></h3><p{lang}>{text}</p>{credit}</div></article>')
    body=f"""<header class="sayfa-bas"><p class="dosya">Recent additions</p><h1>What’s <em>new in the archive?</em></h1>
<p class="giris">New photographs, archive announcements and notes from readers. Contributions are shown in their original language unless an English caption is available.</p>
<p class="dugmeler"><a class="dugme" href="/en/identify/">Help identify photographs</a> <a class="dugme dugme-cizgi" href="/rss.xml">Turkish RSS feed</a></p></header>
<section class="bolum ust-yok yeni-liste">{"".join(fragments)}</section>"""
    en_archive.render(H,PATHS["/yeni/"],"/yeni/","Recent additions",body,
                      "New photographs, reader notes and announcements in the Eski Denizli archive.",cls="yeni-s")
