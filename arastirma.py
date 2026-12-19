"""eskidenizli.com/arastirma/...: arşivdeki belge ve fotoğraflara dayanan dosya yazıları.

Her dosya data/arastirma/<ad>.md içinde, yönetim panelinden de düzenlenebilen sade bir metin olarak durur.
Biçim (yonetim/panel.js içindeki önizleme aynı kuralları uygular; birini değiştirirseniz ötekini de değiştirin):

    baslik: Çaybaşı: güneşe hasret bir cadde      sayfa başlığı
    vurgu: güneşe hasret                          başlıkta eğik yazılacak kısım
    ust: kaybolan | dizin                         başlığın üstündeki küçük yazı ve bağlantısı
    kart: 0025                                    dizindeki ve ana sayfadaki küçük resmin fotoğraf numarası
    paylasim: 0025                                paylaşımda görünecek fotoğrafın numarası
    ozet: …                                       dizin kartındaki kısa yazı
    aciklama: …                                   arama motorları için açıklama
    kisa: Çaybaşı                                 dizin sayfasının açıklamasındaki kısa ad
    sira: 2                                       kalıcı dosya numarası; yeni dosyaya sıradaki numarayı ver
    taslak: evet                                  (isteğe bağlı) yayımlanmaz
    ---
    İlk "##"dan önceki paragraflar giriştir; "!" ile başlayan paragraf not kutusudur.
    ## Bölüm başlığı          ### Ara başlık          ! Not
    - madde (alt alta)        > alıntı satırları; son satır "> — Kim" olursa kaynak olur
    [foto 0023: Alt yazı]     tek fotoğraf;  [foto geniş 3376: …] tam genişlik;  [foto küçük 3369: …] küçük, damgasız arşiv kopyası (medya/k);  alt alta iki [foto …] satırı yan yana durur
    <…>                       "<" ile başlayan paragraf HTML olarak olduğu gibi konur
    ## Kaynaklar  →  altında "- Başlık | adres" satırları; ardından gelen paragraf küçük not olur
    Satır içinde: **kalın**, *eğik*, [bağlantı yazısı](/adres/)
"""
import html
import re
from pathlib import Path

KLASOR = Path(__file__).resolve().parent / "data" / "arastirma"
UST = {"kaybolan": '<a href="/kaybolan-denizli/">Şehrin hafızası</a> · Araştırma dosyası',
       "dizin": '<a href="/arastirma/">Araştırma dosyaları</a> · Şehrin hafızası'}
FOTO = re.compile(r"\[foto( geniş| küçük)? (\d{3,5}):\s*(.*)\]")


def oku_dosya(p):
    """Bir .md dosyasını {meta…, "ad", "yol", "govde"} sözlüğüne çevirir. Hatalı dosyada bile çökmez."""
    metin = p.read_text(encoding="utf-8").replace("\r\n", "\n")
    bas, _, govde = metin.partition("\n---\n") if "\n---\n" in metin else ("", "", metin)
    d = {"ad": p.stem, "yol": f"/arastirma/{p.stem}/", "govde": govde}
    for s in bas.split("\n"):
        k, ayr, v = s.partition(":")
        if ayr and k.strip():
            d[k.strip()] = v.strip()
    d.setdefault("baslik", p.stem.replace("-", " ").capitalize())
    try:
        d["sira"] = int(d["sira"])
    except (KeyError, ValueError):
        d["sira"] = float("inf")
    d.setdefault("kisa", d["baslik"].split(":")[0])
    return d


def OKU():
    """Yayımlanacak dosyalar, sıraya göre."""
    L = [oku_dosya(p) for p in sorted(KLASOR.glob("*.md"))] if KLASOR.exists() else []
    return sorted([d for d in L if d.get("taslak", "").lower() not in ("evet", "1", "true")], key=lambda d: (d["sira"], d["ad"]))


def dosya_no(d):
    """Eksik/sayısal olmayan eski sıra alanını numara olarak gösterme."""
    return f"{d['sira']:02d}" if isinstance(d["sira"], int) and d["sira"] > 0 else ""


def dosya_etiketi(no, lang="tr"):
    etiket = "Research file" if lang == "en" else "Araştırma dosyası"
    return f"{etiket} · {no}" if no else etiket


def satir_ici(t):
    """Paragraf içi yazım: önce HTML kaçışı, sonra [bağlantı](adres), **kalın**, *eğik*."""
    t = html.escape(t, quote=False)

    def bag(m):
        u = m.group(2).replace('"', "%22")
        return f'<a href="{u}"{" rel=\"noopener\"" if u.startswith("http") else ""}>{m.group(1)}</a>'
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", bag, t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)


def govde_html(d, foto, E, lang="tr"):
    """Dosya metnini makalenin HTML'ine çevirir (başlık bölümü dahil, şerit hariç)."""
    bloklar = [b.strip("\n") for b in re.split(r"\n\s*\n", d["govde"].strip("\n")) if b.strip()]
    bas, bolumler, acik, kaynak = [], [], None, False
    for b in bloklar:
        satirlar = b.split("\n")
        if b.startswith("## "):
            if acik is not None:
                bolumler.append(acik)
            ad = b[3:].strip()
            kaynak = ad.lower() in ("kaynaklar", "sources")
            acik = [f'<section class="bolum ar-bolum{" ar-kaynak" if kaynak else ""}">', f"<h2>{satir_ici(ad)}</h2>"]
            continue
        if acik is None:  # giriş
            bas.append(f'  <p class="ar-not">{satir_ici(b[1:].strip())}</p>' if b.startswith("!") else f'  <p class="giris">{satir_ici(b)}</p>')
            continue
        if b.startswith("<"):
            acik.append(b)
        elif b.startswith("### "):
            acik.append(f"<h3>{satir_ici(b[4:].strip())}</h3>")
        elif b.startswith("!"):
            acik.append(f'<p class="ar-not">{satir_ici(b[1:].strip())}</p>')
        elif all(s.startswith("- ") for s in satirlar):
            if kaynak:
                li = []
                for s in satirlar:
                    line = s[2:].strip()
                    md = re.fullmatch(r"\[(.+)\]\(([^\s]+)\)", line)
                    if md:
                        t, u = md.groups()
                        t = re.sub(r"^\d+\.\s+", "", t)
                    else:
                        t, ayr, u = line.rpartition(" | ")
                        t, u = (t, u.strip()) if ayr else (line, "")
                    if not u.startswith(("https://", "http://", "/")):
                        u = ""
                    li.append(f'<li><a href="{E(u)}"{" rel=\"noopener\"" if u.startswith("http") else ""}>{E(t.strip())}</a></li>' if u else f"<li>{E(t.strip())}</li>")
                if acik[-1].endswith("</ol>"):
                    acik[-1] = acik[-1][:-5] + "".join(li) + "</ol>"
                else:
                    acik.append("<ol>" + "".join(li) + "</ol>")
            else:
                acik.append('<ul class="ar-liste">\n' + "\n".join(f"  <li>{satir_ici(s[2:])}</li>" for s in satirlar) + "\n</ul>")
        elif all(s.startswith(">") for s in satirlar):
            q = [s[1:].strip() for s in satirlar]
            kim = q.pop()[1:].strip() if q and q[-1].startswith("—") else ""
            acik.append('<blockquote class="ar-alinti">' + "<br>\n".join(satir_ici(x) for x in q) + (f"<cite>{satir_ici(kim)}</cite>" if kim else "") + "</blockquote>")
        elif all(FOTO.fullmatch(s.strip()) for s in satirlar):
            F = [FOTO.fullmatch(s.strip()) for s in satirlar]
            for i in range(0, len(F), 2):
                cift = F[i:i + 2]
                if len(cift) == 2:
                    acik.append('<div class="ar-ikili">' + "".join(foto(m.group(2), m.group(3), False) for m in cift) + "</div>")
                else:
                    acik.append(foto(cift[0].group(2), cift[0].group(3), cift[0].group(1) == " geniş", cift[0].group(1) == " küçük"))
        else:
            acik.append(f'<p class="kucuk">{satir_ici(b)}</p>' if kaynak else f"<p>{satir_ici(b)}</p>")
    if acik is not None:
        bolumler.append(acik)
    h1 = E(d["baslik"])
    if d.get("vurgu") and E(d["vurgu"]) in h1:
        h1 = h1.replace(E(d["vurgu"]), f"<em>{E(d['vurgu'])}</em>", 1)
    ust_url = "/en/research/" if lang == "en" else "/kaybolan-denizli/" if d.get("ust") == "kaybolan" else "/arastirma/"
    kunye = ("Research and compilation: Eski Denizli | Prepared for publication by Mustafa Ünal"
             if lang == "en" else "Araştırma ve derleme: Eski Denizli | Yayına hazırlayan: Mustafa Ünal")
    return (f'<article class="arastirma">\n<header class="sayfa-bas">\n  <p class="dosya"><a href="{ust_url}">{E(dosya_etiketi(dosya_no(d), lang))}</a></p>\n  <h1>{h1}</h1>\n  <p class="kucuk ar-kunye">{kunye}</p>\n'
            + "".join(x + "\n" for x in bas) + "</header>\n\n" + "\n\n".join("\n".join(s) + "\n</section>" for s in bolumler) + "\n")


def _foto(H):
    E, MEDYA = H["E"], H["MEDYA"]
    no_f = {f["no"]: f for f, a in H["TEKIL"]}

    def foto(no, alt, genis=False, kucuk=False):
        f = no_f.get(no)
        if not f:
            return ""
        k = H["ROOT"] / "medya" / "k" / f"{f['id']}.webp"
        if kucuk and k.exists():
            from PIL import Image
            with Image.open(k) as im:
                kw, kh = im.size
            return (f'<figure class="ar-foto ar-kucuk" style="max-width:{kw}px"><a href="/foto/{no}/"><img src="{MEDYA}/k/{f["id"]}.webp" alt="{E(alt)}" '
                    f'width="{kw}" height="{kh}" loading="lazy"></a><figcaption>{E(alt)} <a href="/foto/{no}/">No. {no}</a></figcaption></figure>')
        return (f'<figure class="ar-foto{" ar-genis" if genis else ""}"><a href="/foto/{no}/"><img src="{MEDYA}/b/{f["id"]}.jpg" alt="{E(alt)}" '
                f'width="{f["w"]}" height="{f["h"]}" loading="lazy"></a><figcaption>{E(alt)} <a href="/foto/{no}/">No. {no}</a></figcaption></figure>')
    return no_f, foto


def kart_gorseli(kart, arsiv_yolu):
    """Araştırma kartı için yerel arşiv varlığı veya fotoğraf numarası."""
    if re.fullmatch(r"/assets/arastirma/[a-z0-9/_-]+\.(?:jpg|jpeg|webp|png)", kart or ""):
        return kart
    return arsiv_yolu(kart)


def build_dosya(H, d):
    E, MEDYA = H["E"], H["MEDYA"]
    no_f, foto = _foto(H)
    body = (govde_html(d, foto, E)
            + '<p class="ar-serit"><a href="/arastirma/">Tüm araştırma dosyaları →</a></p>\n</article>')
    og_no = d.get("paylasim") or d.get("kart")
    og_img = kart_gorseli(og_no, lambda n: f"{MEDYA}/b/{no_f[n]['id']}.jpg" if n in no_f else None)
    og = H["ORIGIN"] + og_img if og_img else None
    alt, en = "", None
    if en_source(d):
        en = en_path(d)
        alt = en_meta(H, d["yol"], en)
        body = body.replace("</article>", f'<p class="ar-serit"><a href="{en}" lang="en" hreflang="en">Read in English →</a></p></article>')
    H["write"](d["yol"], H["layout"](d["yol"], d["baslik"], body, desc=d.get("aciklama", d.get("ozet", "")), og=og, cls="sehir-s", ek_bas=alt, alternate_path=en))


# sehir.py bunu okur: (yol, başlık, kart fotoğrafı, özet)
_DOSYA_KAYITLARI = OKU()
DOSYALAR = [(d["yol"], d["baslik"], d.get("kart", ""), d.get("ozet", "")) for d in _DOSYA_KAYITLARI]
DOSYA_NUMARALARI = {d["yol"]: dosya_no(d) for d in _DOSYA_KAYITLARI}


def OKUMALAR():
    """Dizin sayfasının altındaki okuma listesi: data/arastirma-okumalar.json (panelden düzenlenir). [(grup, [(başlık, adres)])]"""
    p = KLASOR.parent / "arastirma-okumalar.json"
    if not p.exists():
        return []
    import json
    try:
        return [(g.get("baslik", ""), [(x.get("ad", ""), x.get("adres", "")) for x in g.get("baglantilar", []) if x.get("adres")])
                for g in json.loads(p.read_text(encoding="utf-8"))]
    except (ValueError, AttributeError):
        return []


def build_dizin(H):
    E, MEDYA = H["E"], H["MEDYA"]
    no_f = {f["no"]: f for f, a in H["TEKIL"]}
    kart = "".join(f'<a class="sh-kart ar-kart" href="{u}"><img src="{E(src)}" alt="" loading="lazy"><small class="dosya" style="margin:0">{E(dosya_etiketi(DOSYA_NUMARALARI.get(u)))}</small><b>{E(t)}</b><span>{E(a)}</span></a>'
                   for u, t, n, a in reversed(DOSYALAR)
                   if (src := kart_gorseli(n, lambda k: f"{MEDYA}/k/{no_f[k]['id']}.webp" if k in no_f else None)))
    okuma = "".join(f'<h3>{E(b)}</h3><ul>' + "".join(f'<li><a href="{E(u)}" rel="noopener" target="_blank">{E(t)}</a></li>' for t, u in L) + "</ul>" for b, L in OKUMALAR() if L)
    body = f"""<header class="sayfa-bas"><p class="dosya">Şehrin hafızası</p><h1>Araştırma <em>dosyaları</em></h1>
<p class="giris">Kaybolan yapıların ve değişen sokakların hikâyesi; arşivdeki fotoğraflar, devlet belgeleri ve yayımlanmış kaynaklarla.</p></header>
<section class="bolum ust-yok"><div class="ar-dizin">{kart}</div></section>
<section class="bolum arastirma"><h2>Denizli Haber arşivinden okumalar</h2>
<p>Bu dosyaları hazırlarken Denizli Haber’in arşivinden çok yararlandık. Araştırmacı yazar Hüsamettin Ataman’ın “Kent Belleği” yazıları ve gazeteci Seval Uysal’ın şehrin kaybolan yapıları için yazdıkları, eski Denizli’yi merak edenler için değerli bir kaynak.</p>
{okuma}</section>"""
    H["write"]("/arastirma/", H["layout"]("/arastirma/", "Araştırma dosyaları", body, desc="Eski Denizli araştırma dosyaları: " + ", ".join(d["kisa"] for d in OKU()) + ".", cls="sehir-s", ek_bas=en_meta(H, "/arastirma/", "/en/research/")))



EN_NAMES = dict([["hoyratca-yasanan-sehir","A City Treated Carelessly"],["caybasi","Çaybaşı: A Street Longing for Sunlight"],["ulu-cami","Ulu Cami: Seven Centuries Erased Overnight"],["tabakhane-camii","Tabakhane Mosque: A Painted Interior"],["denizlinin-renkleri","The Colours Beneath the Black and White"],["tas-atolyeler","The Stone Workshops: From Demolition Threat to Museum"],["memleket-hastanesi","Denizli’s Memleket Hospital: At the End of Doktorlar Street"],["yazlik-sinemalar","Denizli’s Open-Air Cinemas: Before the Curtain Rose"],["denizlispor","Denizlispor: Sixty Years of Horozigo"],["denizli-lisesi","Goca Mektep: The Story of Denizli High School"],["denizlinin-deprem-tarihi","Denizli’s Earthquake History: From Sarayköy to Acıpayam"],["kaleici-ve-bayramyeri","Kaleiçi and Bayramyeri: The Market Gate and the City Square"],["milli-mucadelede-denizli","Denizli in the National Struggle and the Denizli Incident"],["curuksu-vadisi-antik-kentleri","Ancient Cities of the Çürüksu Valley: Hierapolis, Laodikeia and Colossae"],["pamukkale-turizm-cagi","Pamukkale’s Hotels: The Story of How They Were Built and Demolished."]])
EN_NAMES["0769-bir-fotografin-izinde"] = "The Atatürk photograph we thought was Denizli was taken in Balıkesir"
EN_NAMES["ataturk-denizlide"] = "The Last Farewell to Atatürk: 21 November 1938"
EN_NAMES["denizli-horoz-heykelleri"] = "Denizli’s Rooster Statues: The History of a City Symbol"

EN_DIR = KLASOR.parent / "research-en"


def en_path(d):
    return f'/en/research/{d["ad"]}/'


def en_source(d):
    p = EN_DIR / (d["ad"] + ".md")
    return oku_dosya(p) if p.exists() else None


def en_meta(H, tr, en):
    o = H["E"](H["ORIGIN"])
    return f'<link rel="alternate" hreflang="tr" href="{o}{tr}">\n<link rel="alternate" hreflang="en" href="{o}{en}">'


def build_en_dizin(H, docs, en_docs):
    E, MEDYA = H["E"], H["MEDYA"]
    available, turkish = [], []
    no_f, _ = _foto(H)
    for d in reversed(docs):
        ad = d["ad"]
        translated = en_docs.get(ad)
        title = EN_NAMES.get(ad, d["baslik"])
        src = kart_gorseli(d.get("kart"), lambda n: f"{MEDYA}/k/{no_f[n]['id']}.webp" if n in no_f else None)
        thumb = f'<img src="{E(src)}" alt="" loading="lazy">' if src else ""
        no = dosya_no(d)
        name_lang = "" if ad in EN_NAMES else ' lang="tr"'
        label = "Read in English" if translated else "Read the Turkish original"
        url = en_path(d) if translated else d["yol"]
        card = f'<a class="sh-kart ar-kart" href="{url}">{thumb}<small class="dosya" style="margin:0">{E(dosya_etiketi(no, "en"))}</small><b{name_lang}>{E(title)}</b><span>{label} →</span></a>'
        (available if translated else turkish).append(card)
    intro = '<header class="sayfa-bas"><p class="dosya">The city’s memory</p><h1>Research <em>files</em></h1><p class="giris">Explore Denizli’s history through photographs, official records and published research. English editions will appear here as they are ready.</p></header>'
    files = ('<section class="bolum ust-yok"><h2>Available in English</h2><div class="ar-dizin">' + "".join(available) + "</div></section>") if available else ""
    originals = ('<section class="bolum"><h2>Turkish originals</h2><div class="ar-dizin">' + "".join(turkish) + "</div></section>") if turkish else ""
    path = "/en/research/"
    H["write"](path, H["layout"](path, "Research files", intro + files + originals, lang="en", cls="sehir-s",
                desc="Explore Eski Denizli’s research files and available English editions.",
                ek_bas=en_meta(H, "/arastirma/", path)))


def build_en_dosya(H, d, translation):
    E, MEDYA = H["E"], H["MEDYA"]
    no_f, foto = _foto(H)
    path = en_path(d)
    item = {**translation, "sira": d["sira"], "yol": path}
    body = (govde_html(item, foto, E, lang="en")
            + f'<p class="ar-serit"><a href="/en/research/">All research files →</a> · <a href="{d["yol"]}" lang="tr" hreflang="tr">Türkçe aslı</a></p>\n</article>')
    img = kart_gorseli(d.get("paylasim") or d.get("kart"), lambda n: f"{MEDYA}/b/{no_f[n]['id']}.jpg" if n in no_f else None)
    og = H["ORIGIN"] + img if img else "paylas-eski-denizli.jpg"
    H["write"](path, H["layout"](path, item["baslik"], body, lang="en", cls="sehir-s",
                                    desc=item.get("aciklama", ""), og=og, ek_bas=en_meta(H, d["yol"], path), alternate_path=d["yol"]))


def build(H):
    docs = OKU()
    en_docs = {d["ad"]: t for d in docs if (t := en_source(d))}
    for d in docs:
        build_dosya(H, d)
        if d["ad"] in en_docs:
            build_en_dosya(H, d, en_docs[d["ad"]])
    build_dizin(H)
    build_en_dizin(H, docs, en_docs)
