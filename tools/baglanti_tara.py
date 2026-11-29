#!/usr/bin/env python3
"""docs/ altındaki bütün HTML sayfalarında iç bağlantıları ve görselleri tarar; olmayanları listeler.
Kullanım: python3 tools/baglanti_tara.py"""
import re, sys
from pathlib import Path
from html import unescape
from urllib.parse import urlsplit, unquote

DOCS = Path(__file__).resolve().parent.parent / "docs"
yon = {}
rp = DOCS / "_redirects"
if rp.exists():
    for s in rp.read_text().splitlines():
        p = s.split()
        if len(p) >= 2 and not s.startswith("#"): yon[p[0]] = p[1]

def var(yol):
    yol = unquote(yol)
    if yol in yon or yol.rstrip("/") in yon or (yol.rstrip("/") + "/") in yon: return True
    f = DOCS / yol.lstrip("/")
    if yol.endswith("/"): return (f / "index.html").exists()
    return f.exists() or (f / "index.html").exists() or f.with_suffix(".html").exists()

kirik, kimlik = {}, {}
sayfalar = list(DOCS.rglob("*.html"))
for sf in sayfalar:
    t = sf.read_text(encoding="utf-8", errors="replace")
    kimlik[sf] = set(re.findall(r'\bid="([^"]+)"', t))
for sf in sayfalar:
    t = sf.read_text(encoding="utf-8", errors="replace")
    sayfa_yol = "/" + str(sf.relative_to(DOCS)).replace("index.html", "")
    for attr, u in re.findall(r'\b(href|src|data-buyut|data-zum|srcset)="([^"]+)"', t):
        for u in ([x.strip().split(" ")[0] for x in u.split(",")] if attr == "srcset" else [u]):
            u = unescape(u)
            if u.startswith(("http:", "https:", "mailto:", "tel:", "data:", "javascript:", "{", "//")): continue
            p = urlsplit(u)
            if not p.path:
                if p.fragment and p.fragment not in kimlik[sf] and p.fragment not in ("icerik",): kirik.setdefault(f"#{p.fragment}", set()).add(sayfa_yol)
                continue
            yol = p.path if p.path.startswith("/") else str(Path(sayfa_yol).parent / p.path) if not sayfa_yol.endswith("/") else sayfa_yol + p.path
            if not var(yol): kirik.setdefault(yol, set()).add(sayfa_yol)
            elif p.fragment and yol.endswith("/"):
                hedef = DOCS / yol.lstrip("/") / "index.html"
                if hedef in kimlik and p.fragment not in kimlik[hedef]: kirik.setdefault(f"{yol}#{p.fragment}", set()).add(sayfa_yol)
print(len(sayfalar), "sayfa tarandı;", len(kirik), "kırık hedef")
for k, v in sorted(kirik.items(), key=lambda x: -len(x[1]))[:80]:
    print(f"{len(v):5d}  {k}   ör. {sorted(v)[0]}")
