#!/usr/bin/env python3
"""'Zaman cetveli' ana sayfa örneği: docs/_ornek/zaman.html (+ docs/_ornek/onyillar.json)."""
import hashlib, html, importlib.util, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.argv = ["build.py"]
_s = importlib.util.spec_from_file_location("b", ROOT / "build.py"); b = importlib.util.module_from_spec(_s); _s.loader.exec_module(b)
import mekan

E = lambda x: html.escape(str(x or ""))  # noqa: E731
say, aday = {}, {}
for f, a in b.TEKIL:
    y = mekan.yil(f["a"])
    if not y or y < 1880 or y > 1999:
        continue
    d = y // 10 * 10
    say[d] = say.get(d, 0) + 1
    if 12 <= len(f["a"]) <= 150 and f["w"] >= 800 and 1.15 <= f["w"] / f["h"] <= 1.9:
        aday.setdefault(d, []).append([f["no"], f["id"], f["a"].split("\n")[0].strip(), y, a["ad"]])
for d in aday:
    aday[d].sort(key=lambda x: hashlib.md5(x[1].encode()).hexdigest())
onyil = sorted(say)
enbuyuk = max(say.values())
out = ROOT / "docs" / "_ornek"; out.mkdir(parents=True, exist_ok=True)
(out / "onyillar.json").write_text(json.dumps(aday, ensure_ascii=False), encoding="utf-8")

ilk = next(x for x in aday[1950] if "Delikliçınar" in x[2])
cetvel = "".join(
    f'<li><button type="button" data-d="{d}" aria-pressed="{str(d == 1950).lower()}" {"disabled" if d not in aday else ""}>'
    f'<span class="cubuk" style="--h:{max(6, round(100 * say[d] / enbuyuk))}%"></span><span class="yil">{d}</span><span class="adet">{say[d]}</span></button></li>'
    for d in onyil)
albumler = [a for a in b.ALB if a["slug"] in ("manzara-ve-mimari", "gundelik-hayat", "okul-hatiralari", "pamukkale-ve-antik-kentler",
                                              "kartpostallar", "acipayam-ve-cameli", "ataturk-ugurlama-1938", "abdulhamid-albumleri")]
kap = lambda a: next((f for f in a["foto"] if f["w"] >= f["h"]), a["foto"][0])["id"]  # noqa: E731
dizin = "".join(f'<li><a href="#"><img src="/medya/k/{kap(a)}.webp" alt=""><span class="ad">{E(a["ad"])}</span><span class="n">{len(a["foto"])}</span></a></li>' for a in albumler)

sayfa = f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Eski Denizli</title><link rel="stylesheet" href="/assets/fonts/fonts.css">
<style>
:root{{--zemin:#F3F5F4;--yazi:#16243A;--soluk:#5C6B78;--vurgu:#2F8F8B;--cizgi:#D5DDDC;--kart:#FFFFFF;--perde:rgba(22,36,58,.42)}}
@media (prefers-color-scheme:dark){{:root{{--zemin:#0F1B2B;--yazi:#E9EFEE;--soluk:#93A4B3;--vurgu:#6FD0C9;--cizgi:#24364D;--kart:#16263A;--perde:rgba(255,255,255,.04)}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--zemin);color:var(--yazi);font:400 1.0625rem/1.6 Archivo,system-ui,sans-serif;font-stretch:100%;-webkit-font-smoothing:antialiased}}
a{{color:inherit}}img{{display:block;max-width:100%}}
:focus-visible{{outline:2px solid var(--vurgu);outline-offset:3px}}
.ust{{display:flex;align-items:center;gap:1rem;padding:1rem 1.25rem;max-width:1240px;margin:auto}}
.logo{{font-weight:800;font-stretch:75%;font-size:1.35rem;letter-spacing:-.01em;text-decoration:none;margin-right:auto}}
.ust nav{{display:flex;gap:1.1rem;font-size:.95rem;color:var(--soluk)}}.ust nav a{{text-decoration:none}}
.ara{{width:40px;height:40px;border-radius:50%;border:1px solid var(--cizgi);display:grid;place-items:center}}
.ara svg{{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2}}
@media(max-width:760px){{.ust nav{{display:none}}}}
/* zaman makinesi */
.zaman{{max-width:1240px;margin:auto;padding:0 1.25rem}}
.yil-buyuk{{margin:0;font-weight:900;font-stretch:62%;font-size:clamp(9rem,48vw,40rem);line-height:.78;letter-spacing:-.035em;
  color:transparent;background-image:linear-gradient(var(--perde),var(--perde)),var(--foto);background-size:cover;background-position:center 62%;-webkit-background-clip:text;background-clip:text;
  -webkit-text-stroke:0 transparent;transition:background-image .3s}}
@supports not (background-clip:text){{.yil-buyuk{{color:var(--yazi)}}}}
.kare{{display:grid;gap:1.25rem;margin-top:1rem}}
.kare img{{width:100%;aspect-ratio:3/2;object-fit:cover;background:var(--cizgi)}}
.kare h1{{font-weight:700;font-stretch:80%;font-size:clamp(1.6rem,4.6vw,2.6rem);line-height:1.08;letter-spacing:-.01em;margin:0 0 .5rem;max-width:22ch}}
.kare p{{margin:0 0 1rem;color:var(--soluk);max-width:42ch}}
.eylem{{display:flex;flex-wrap:wrap;gap:.6rem}}
.dugme{{display:inline-flex;align-items:center;min-height:44px;padding:.6rem 1.1rem;border-radius:999px;background:var(--yazi);color:var(--zemin);font-weight:600;text-decoration:none;border:0;font-family:inherit;font-size:.95rem;cursor:pointer}}
.dugme.ikinci{{background:transparent;color:var(--yazi);box-shadow:inset 0 0 0 1.5px var(--yazi)}}
@media(min-width:900px){{.kare{{grid-template-columns:1.55fr 1fr;align-items:end;gap:2.5rem}}.kare img{{aspect-ratio:16/10}}}}
/* cetvel: onyıllara göre fotoğraf sayısı */
.cetvel{{margin:2.2rem auto 0;max-width:1240px;padding:0 1.25rem}}
.cetvel p{{margin:0 0 .6rem;color:var(--soluk);font-size:.92rem}}
.cetvel ol{{list-style:none;margin:0;padding:0 0 .4rem;display:flex;gap:4px;overflow-x:auto;scrollbar-width:none;border-bottom:1.5px solid var(--yazi)}}
.cetvel li{{flex:1 0 54px}}
.cetvel button{{all:unset;cursor:pointer;display:grid;grid-template-rows:96px auto auto;width:100%;text-align:center;border-radius:6px}}
.cetvel button[disabled]{{cursor:default;opacity:.45}}
.cubuk{{align-self:end;height:var(--h);background:var(--cizgi);border-radius:3px 3px 0 0;transition:background .2s}}
.cetvel button:not([disabled]):hover .cubuk{{background:var(--soluk)}}
.cetvel button[aria-pressed=true] .cubuk{{background:var(--vurgu)}}
.yil{{font-weight:700;font-stretch:75%;font-size:1.02rem;margin-top:.35rem}}
.adet{{font-size:.75rem;color:var(--soluk)}}
.cetvel button[aria-pressed=true] .yil{{color:var(--vurgu)}}
/* dizin */
.dizin{{max-width:1240px;margin:3.5rem auto 0;padding:0 1.25rem}}
.dizin h2{{font-weight:800;font-stretch:70%;font-size:2.2rem;line-height:1;margin:0 0 1rem;letter-spacing:-.01em}}
.dizin ul{{list-style:none;margin:0;padding:0;border-top:1px solid var(--cizgi)}}
.dizin a{{display:grid;grid-template-columns:56px 1fr auto;gap:1rem;align-items:center;padding:.7rem 0;border-bottom:1px solid var(--cizgi);text-decoration:none}}
.dizin img{{width:56px;height:56px;object-fit:cover;border-radius:4px}}
.dizin .ad{{font-weight:600;font-stretch:90%;font-size:1.12rem}}
.dizin .n{{color:var(--soluk);font-variant-numeric:tabular-nums}}
.dizin a:hover .ad{{color:var(--vurgu)}}
@media(min-width:900px){{.dizin ul{{columns:2;column-gap:3rem}}.dizin li{{break-inside:avoid}}}}
.alt{{max-width:1240px;margin:4rem auto 0;padding:1.5rem 1.25rem 2.5rem;border-top:1px solid var(--cizgi);color:var(--soluk);font-size:.9rem;display:flex;flex-wrap:wrap;gap:.5rem 2rem;justify-content:space-between}}
@media (prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
</style></head><body>
<header class="ust"><a class="logo" href="#">Eski Denizli</a><nav><a href="#">Albüm</a><a href="#">Mekânlar</a><a href="#">Yıllar</a><a href="#">Eski ve yeni</a><a href="#">Kitaplık</a><a href="#">Şehitler</a></nav>
<a class="ara" href="#" aria-label="Arşivde ara"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg></a></header>
<main>
<section class="zaman" aria-label="Arşivden bir fotoğraf">
<p class="yil-buyuk" id="yil" style="--foto:url(/medya/b/{ilk[1]}.jpg)" aria-hidden="true">{ilk[3]}</p>
<div class="kare"><img id="foto" src="/medya/b/{ilk[1]}.jpg" alt="{E(ilk[2])}">
<div><h1 id="baslik">{E(ilk[2])}</h1><p id="bilgi">Fotoğraf {ilk[0]}, {E(ilk[4])}. Denizli’nin {len(b.TEKIL):,} eski fotoğrafından biri; yerini ya da içindekileri tanıyorsanız bize yazın.</p>
<div class="eylem"><a class="dugme" href="#">Fotoğrafa git</a><button class="dugme ikinci" type="button" id="baska">Aynı yıllardan başka</button></div></div></div>
</section>
<section class="cetvel" aria-label="Onyıllar"><p>Bir onyıl seçin. Çubuklar o yıllardan kaç fotoğraf olduğunu gösteriyor.</p><ol>{cetvel}</ol></section>
<section class="dizin"><h2>Albümler</h2><ul>{dizin}</ul></section>
</main>
<footer class="alt"><span>Eski Denizli, Denizli’nin topluluk fotoğraf arşivi</span><span>eskidenizli.com</span></footer>
<script>
(async()=>{{const D=await (await fetch("onyillar.json")).json();let d="1950",i=0;
const yil=document.getElementById("yil"),foto=document.getElementById("foto"),bas=document.getElementById("baslik"),bil=document.getElementById("bilgi");
const goster=()=>{{const x=D[d][i%D[d].length];yil.textContent=x[3];yil.style.setProperty("--foto",`url(/medya/b/${{x[1]}}.jpg)`);foto.src=`/medya/b/${{x[1]}}.jpg`;foto.alt=x[2];bas.textContent=x[2];bil.textContent=`Fotoğraf ${{x[0]}}, ${{x[4]}}.`;}};
document.querySelectorAll(".cetvel button").forEach(b=>b.addEventListener("click",()=>{{if(b.disabled)return;d=b.dataset.d;i=Math.floor(Math.random()*D[d].length);
document.querySelectorAll(".cetvel button").forEach(x=>x.setAttribute("aria-pressed",x===b));goster();}}));
const sec=document.querySelector('.cetvel button[aria-pressed=true]');if(sec)sec.scrollIntoView({{inline:"center",block:"nearest"}});
document.getElementById("baska").addEventListener("click",()=>{{i++;goster();}});}})();
</script></body></html>"""
(out / "zaman.html").write_text(sayfa.replace(f"{len(b.TEKIL):,}", b.nokta(len(b.TEKIL))), encoding="utf-8")
print("ok", {d: (say[d], len(aday.get(d, []))) for d in onyil})
