"""Verified catalogue credits for photographs already in Eski Denizli."""
from functools import lru_cache
from html import escape
import json
from pathlib import Path

@lru_cache(maxsize=1)
def records():
    path = Path(__file__).resolve().parent / "data" / "foto-kunye.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

def photo_credit(f, lang="tr"):
    row = records().get(str(f.get("no"))) or {}
    # Bind the credit to both the public number and the actual photograph.
    if row.get("image_id") != str(f.get("id")) or not str(row.get("record", "")).isdigit():
        return ""
    en = lang == "en"
    record = row["record"]
    location = row.get("place", "")
    if not en:
        location = location.replace(", Turkey)", ", Türkiye)").replace("(Turkey)", "(Türkiye)")
    parts = [(("Photographer" if en else "Fotoğrafçı"), row.get("author", "")),
             (("Catalogue date" if en else "Katalogdaki tarih"), row.get("date", "")),
             (("Catalogue location" if en else "Katalogdaki yer"), location),
             (("Slide no." if en else "Slayt no."), row.get("slide", ""))]
    bits = " · ".join(f"<strong>{escape(label)}:</strong> {escape(str(value))}"
                      for label, value in parts if value)
    source = "Koç University Suna Kıraç Library" if en else "Koç Üniversitesi Suna Kıraç Kütüphanesi"
    label = "View catalogue record" if en else "Katalog kaydını aç"
    heading = "Catalogue credit" if en else "Arşiv künyesi"
    title = row.get("title", "")
    detail = f'<p><q lang="en">{escape(title)}</q></p>' if title else ""
    url = f"https://libdigitalcollections.ku.edu.tr/digital/collection/JPC/id/{record}/"
    note = ""
    if row.get("caption_conflict") == "kaklik":
        message = ("The Eski Denizli caption says Kaklık, 1975. Koç University lists this same slide as Keklik Köyü, 1976." if en
                   else "Eski Denizli açıklaması Kaklık, 1975; Koç Üniversitesi aynı slaytı Keklik Köyü, 1976 olarak kaydetmiş.")
        note = f'<p class="kucuk">{escape(message)}</p>'
    return (f'<section class="aciklama-devam foto-arsiv-kunyesi" aria-label="{heading}">'
            f'<p><strong>{heading}</strong> · {source}</p>{detail}'
            f'<p>{bits}</p>{note}<p><a href="{url}" rel="noopener">{label} · {record}</a></p></section>')
