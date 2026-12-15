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
    [foto 0023: Alt yazı]     tek fotoğraf;  [foto geniş 3376: …] tam genişlik;  alt alta iki [foto …] satırı yan yana durur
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
FOTO = re.compile(r"\[foto( geniş)? (\d{3,5}):\s*(.*)\]")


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
    return f"No. {d['sira']:02d}" if isinstance(d["sira"], int) and d["sira"] > 0 else ""


def numarali_baslik(d):
    no = dosya_no(d)
    return f"{no} · {d['baslik']}" if no else d["baslik"]


def satir_ici(t):
    """Paragraf içi yazım: önce HTML kaçışı, sonra [bağlantı](adres), **kalın**, *eğik*."""
    t = html.escape(t, quote=False)

    def bag(m):
        u = m.group(2).replace('"', "%22")
        return f'<a href="{u}"{" rel=\"noopener\"" if u.startswith("http") else ""}>{m.group(1)}</a>'
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", bag, t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)


def govde_html(d, foto, E):
    """Dosya metnini makalenin HTML'ine çevirir (başlık bölümü dahil, şerit hariç)."""
    bloklar = [b.strip("\n") for b in re.split(r"\n\s*\n", d["govde"].strip("\n")) if b.strip()]
    bas, bolumler, acik, kaynak = [], [], None, False
    for b in bloklar:
        satirlar = b.split("\n")
        if b.startswith("## "):
            if acik is not None:
                bolumler.append(acik)
            ad = b[3:].strip()
            kaynak = ad.lower() == "kaynaklar"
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
                    acik.append(foto(cift[0].group(2), cift[0].group(3), bool(cift[0].group(1))))
        else:
            acik.append(f'<p class="kucuk">{satir_ici(b)}</p>' if kaynak else f"<p>{satir_ici(b)}</p>")
    if acik is not None:
        bolumler.append(acik)
    h1 = E(d["baslik"])
    if d.get("vurgu") and E(d["vurgu"]) in h1:
        h1 = h1.replace(E(d["vurgu"]), f"<em>{E(d['vurgu'])}</em>", 1)
    return (f'<article class="arastirma">\n<header class="sayfa-bas">\n  <p class="dosya">{UST.get(d.get("ust"), UST["dizin"])}{(" · " + dosya_no(d)) if dosya_no(d) else ""}</p>\n  <h1>{h1}</h1>\n  <p class="kucuk ar-kunye">Araştırma ve derleme: Eski Denizli | Yayına hazırlayan: Mustafa Ünal</p>\n'
            + "".join(x + "\n" for x in bas) + "</header>\n\n" + "\n\n".join("\n".join(s) + "\n</section>" for s in bolumler) + "\n")


def _foto(H):
    E, MEDYA = H["E"], H["MEDYA"]
    no_f = {f["no"]: f for f, a in H["TEKIL"]}

    def foto(no, alt, genis=False):
        f = no_f.get(no)
        if not f:
            return ""
        return (f'<figure class="ar-foto{" ar-genis" if genis else ""}"><a href="/foto/{no}/"><img src="{MEDYA}/b/{f["id"]}.jpg" alt="{E(alt)}" '
                f'width="{f["w"]}" height="{f["h"]}" loading="lazy"></a><figcaption>{E(alt)} <a href="/foto/{no}/">No. {no}</a></figcaption></figure>')
    return no_f, foto


def build_dosya(H, d):
    E, MEDYA = H["E"], H["MEDYA"]
    no_f, foto = _foto(H)
    body = (govde_html(d, foto, E)
            + '<p class="ar-serit"><a href="/arastirma/">Tüm araştırma dosyaları →</a></p>\n</article>')
    og_no = d.get("paylasim") or d.get("kart")
    og = f"{H['ORIGIN']}{MEDYA}/b/{no_f[og_no]['id']}.jpg" if og_no in no_f else None
    H["write"](d["yol"], H["layout"](d["yol"], numarali_baslik(d), body, desc=d.get("aciklama", d.get("ozet", "")), og=og, cls="sehir-s"))


# sehir.py bunu okur: (yol, başlık, kart fotoğrafı, özet)
DOSYALAR = [(d["yol"], numarali_baslik(d), d.get("kart", ""), d.get("ozet", "")) for d in OKU()]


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
    kart = "".join(f'<a class="sh-kart ar-kart" href="{u}"><img src="{MEDYA}/k/{no_f[n]["id"]}.webp" alt="" loading="lazy"><b>{E(t)}</b><span>{E(a)}</span></a>'
                   for u, t, n, a in reversed(DOSYALAR) if n in no_f)
    okuma = "".join(f'<h3>{E(b)}</h3><ul>' + "".join(f'<li><a href="{E(u)}" rel="noopener" target="_blank">{E(t)}</a></li>' for t, u in L) + "</ul>" for b, L in OKUMALAR() if L)
    body = f"""<header class="sayfa-bas"><p class="dosya">Şehrin hafızası</p><h1>Araştırma <em>dosyaları</em></h1>
<p class="giris">Kaybolan yapıların ve değişen sokakların hikâyesi; arşivdeki fotoğraflar, devlet belgeleri ve yayımlanmış kaynaklarla.</p></header>
<section class="bolum ust-yok"><div class="ar-dizin">{kart}</div></section>
<section class="bolum arastirma"><h2>Denizli Haber arşivinden okumalar</h2>
<p>Bu dosyaları hazırlarken Denizli Haber’in arşivinden çok yararlandık. Araştırmacı yazar Hüsamettin Ataman’ın “Kent Belleği” yazıları ve gazeteci Seval Uysal’ın şehrin kaybolan yapıları için yazdıkları, eski Denizli’yi merak edenler için değerli bir kaynak.</p>
{okuma}</section>"""
    H["write"]("/arastirma/", H["layout"]("/arastirma/", "Araştırma dosyaları", body, desc="Eski Denizli araştırma dosyaları: " + ", ".join(d["kisa"] for d in OKU()) + ".", cls="sehir-s"))



def build(H):
    for d in OKU():
        build_dosya(H, d)
    build_dizin(H)
