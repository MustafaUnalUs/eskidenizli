"""English reading editions of the public photographic archive."""
from foto_kunye import photo_credit
from sayfalar import foto_album_uyeligi
import json
from hashlib import sha256
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

@lru_cache(maxsize=1)
def captions():
    """Number -> [translation, source checksum]. Stale translations are never displayed."""
    result = {}
    for path in sorted(DATA.glob("photo-en-*.json")):
        result.update(json.loads(path.read_text(encoding="utf-8")))
    return result

def caption_entry(f):
    row = captions().get(f["no"])
    return row if row and row[1] == sha256(f["a"].encode()).hexdigest()[:16] else None

def translated(f):
    row = caption_entry(f)
    return row[0] if row else ""

def caption_mode(f):
    row = caption_entry(f)
    return row[2] if row and len(row) > 2 else "edited" if row else ""

def render(H, path, original, title, body, desc, extra_head="", **kw):
    tags = "\n".join(f'<link rel="alternate" hreflang="{lang}" href="{H["ORIGIN"]}{p}">'
                     for lang, p in (("en", path), ("tr", original)))
    H["write"](path, H["layout"](path, title, body, lang="en", alternate_path=original,
                                 ek_bas=tags + extra_head, desc=desc, **kw))

def photos(H, titles):
    E, M = H["E"], H["MEDYA"]
    wrote = set()
    rows = []
    for a in H["ALB"]:
        album_name = titles.get(a["slug"], a["ad"])
        album_url = f'/en/albums/{a["slug"]}/'
        for i, f in enumerate(a["foto"]):
            no = f["no"]
            if f.get("_ana_album", a["slug"]) != a["slug"] or no in wrote:
                continue
            wrote.add(no)
            original = f"/foto/{no}/"
            path = f"/en/photo/{no}/"
            english = translated(f)
            mode = caption_mode(f)
            # A stale or still-pending record is accessible, but not passed off as English.
            heading = english.split("\n", 1)[0] if english else (
                "Archive photograph" if f["a"] else "Do you recognise this photograph?")
            continuation = "".join(f'<p>{E(s)}</p>' for s in english.split("\n")[1:] if s.strip())
            if f["a"]:
                opened = ' open' if mode in ('machine', 'partial') or not english else ''
                source = (f'<details class="aciklama-devam"{opened}><summary>Original caption (Turkish)</summary>'
                          + "".join(f'<p lang="tr">{E(s)}</p>' for s in f["a"].splitlines() if s.strip()) + "</details>")
            else:
                source = "<p>The archive has no original caption for this photograph.</p>"
            lang_note = {
                "edited": "English reading translation. Please use the Turkish record when citing.",
                "machine": "Automatic translation. Names and historical details should be checked against the Turkish caption below.",
                "partial": "Partial automatic translation. The complete Turkish caption is below.",
            }.get(mode, "The caption for this photograph is available in Turkish for now." if f["a"] else "Date and location may be unknown.")
            neighbours = []
            for j, rel, label in ((i-1, "prev", "← Previous"), (i+1, "next", "Next →")):
                neighbours.append(f'<a href="/en/photo/{a["foto"][j]["no"]}/" rel="{rel}">{label}</a>'
                                  if 0 <= j < len(a["foto"]) else "<span></span>")
            share = H["ORIGIN"] + path
            media = f'{M}/b/{f["id"]}.jpg'
            zoom = f'{M}/t/{f["id"]}.webp' if f["id"] in H["TAM"] else media
            notes = "".join(
                f'<li><p lang="tr">“{E(x["metin"])}”</p><p class="kucuk">{E(x.get("gonderen") or "Archive reader")} · {E(x["tarih"])}</p></li>'
                for x in f.get("ek", []))
            notes = f'<section class="ek-bilgi"><h2>Readers’ notes (in Turkish)</h2><ul>{notes}</ul></section>' if notes else ""
            body = f"""<article class="foto-sayfa">
<p class="dosya"><a href="/en/albums/">Photo albums</a> · <a href="{album_url}">{E(album_name)}</a></p>
<figure class="foto-buyuk"><button type="button" class="zum-ac" data-zum="{zoom}" aria-label="Open full-screen photograph">
<img src="{media}" alt="{E(heading[:160])}" width="{f['w']}" height="{f['h']}"><span class="zum-ipucu" aria-hidden="true">⤢ Zoom</span></button></figure>
<div class="foto-bilgi"><p class="no">Photograph No. {no}</p><h1>{E(heading)}</h1>
<div class="aciklama-devam">{continuation}</div><p class="kucuk">{lang_note}</p>
{foto_album_uyeligi(H, f, a, 'en', titles)}
{photo_credit(f, 'en')}
{source}<p class="kucuk"><a href="{original}" lang="tr" hreflang="tr">Türkçe arşiv kaydı</a> · <a href="/en/about/">Credits and rights</a></p>
{notes}
<div class="katki"><p><b>What do you know about this photograph?</b> Tell us about the people, place or date.</p>
<form class="bilgi-form" data-no="{no}" novalidate>
<label>Your note<textarea name="metin" rows="3" maxlength="2000" required placeholder="For example: The second person from the left is…"></textarea></label>
<label>Your name <small>(shown with the note)</small><input name="ad" maxlength="120" autocomplete="name"></label>
<label class="gf-tuzak" aria-hidden="true">Your website<input name="web_sitesi" tabindex="-1" autocomplete="off"></label>
<p class="dugmeler"><button class="dugme" type="submit">Send</button></p><p class="bilgi-durum" role="status" aria-live="polite"></p></form></div>
<p class="paylas-sat"><button type="button" data-kopyala="{share}">Copy link</button></p></div>
<nav class="foto-gez" aria-label="Photographs in this album">{neighbours[0]}<a href="{album_url}#f{no}">Back to album <small>({i+1} / {len(a["foto"])})</small></a>{neighbours[1]}</nav></article>"""
            render(H, path, original, f"{heading[:110]} · No. {no}", body,
                   (english or f"Photograph No. {no} from {album_name}.")[:150],
                   og=H["ORIGIN"] + media, cls="foto-s")
            rows.append([no, f["id"], english, f["a"], album_name, a["slug"], mode])
    (H["OUT"] / "veri" / "photos-en.json").write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

def search(H):
    body = """<header class="sayfa-bas"><p class="dosya">Photographic archive</p><h1>Search <em>photographs</em></h1>
<p class="giris">Search the archive by photograph number, year, place, or a word from the English or Turkish captions.</p>
<form id="en-search" class="foto-ara genis" role="search"><label for="en-query">Search</label>
<div><input id="en-query" name="q" type="search" placeholder="e.g. railway, Çınar, 1938, #0195" autocomplete="off"></div></form>
<p id="en-search-status" class="sayac" role="status" aria-live="polite"></p></header>
<section class="bolum ust-yok album-sayfa" id="en-search-results"></section>
<p class="kucuk">To search books, memorial records and biographies too, <a href="/ara/" hreflang="tr">use the full Turkish archive search</a>.</p>
<script src="/assets/photo-search-en.js?v=2" defer></script>"""
    render(H, "/en/search/", "/ara/", "Search photographs", body,
           "Search photograph numbers and captions in English or Turkish.", cls="ara-s")

def contribute(H):
    body = """<header class="sayfa-bas"><p class="dosya">Contribute</p>
<h1>Share a <em>photograph</em></h1>
<p class="giris">Photograph an old print with your phone or upload a scan. Tell us what you know about the image. If we add it to the archive, we will credit you.</p></header>
<section class="bolum ust-yok">
<form class="gonder-form" id="gform" novalidate>
<div class="gf-foto"><label class="gf-sec" for="gf-dosya"><b>Choose photographs</b><span>Up to 6 images. On a phone, choose an image from your library or take a photo.</span></label>
<input id="gf-dosya" name="foto" type="file" accept="image/*" multiple required><div class="gf-onizleme" id="gf-onizleme" aria-live="polite"></div></div>
<label>Your full name<input name="ad" autocomplete="name" maxlength="120" placeholder="The name that appears beneath the photograph"></label>
<label>Phone or email <small>(optional; for follow-up questions only, never published)</small><input name="iletisim" maxlength="120" inputmode="email"></label>
<label>Where was it taken?<input name="yer" maxlength="300" placeholder="e.g. Delikliçınar or a wedding in Acıpayam"></label>
<label>What year or decade?<input name="yil" maxlength="80" placeholder="e.g. 1965 or the 1960s"></label>
<label>Who is in the photograph?<textarea name="kisiler" rows="3" maxlength="1500" placeholder="Name the people you recognise from left to right"></textarea></label>
<label>Any other details?<textarea name="not" rows="3" maxlength="3000"></textarea></label>
<label class="gf-tuzak" aria-hidden="true">Your website<input name="web_sitesi" tabindex="-1" autocomplete="off"></label>
<label class="gf-izin"><input type="checkbox" name="izin" value="evet"> I give permission for this photograph to appear with my name in the Eski Denizli archive and on its pages.</label>
<p class="dugmeler"><button class="dugme" type="submit" id="gf-gonder">Send</button></p><p class="gf-durum" id="gf-durum" role="status" aria-live="polite"></p>
</form><div class="gf-tamam" id="gf-tamam" hidden><h2>Thank you!</h2><p>We received your photograph. We will review it with the details you provided.</p>
<p class="dugmeler"><a class="dugme dugme-cizgi" href="/en/contribute/">Send another photograph</a></p></div>
<p class="kucuk">For help or questions about permissions, see <a href="/en/about/">Credits and rights</a>.</p></section>"""
    render(H, "/en/contribute/", "/gonder/", "Share a photograph", body,
           "Send historical photographs to the Eski Denizli community archive.", cls="gonder-s")
