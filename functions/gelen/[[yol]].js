// Gelen kutusu ve onay paneli (yalnız yönetici).
//   GET  /gelen/              → bekleyen ve yayına alınmış gönderiler
//   GET  /gelen/foto/<anahtar> → gönderilen fotoğrafın aslı
//   POST /gelen/onay          → seçilen fotoğrafları açıklamasıyla GitHub'a işler; Cloudflare siteyi yeniden kurar, 1-2 dk'da yayında
//   POST /gelen/sil           → gönderiyi ve fotoğraflarını siler
// Gerekenler (Pages ayarları): GELEN (KV bağlaması), YONETICI_SIFRE (gizli), GITHUB_TOKEN (gizli; yalnız bu depoya "Contents: yazma" izni).
// Giriş: kullanıcı adı "eskidenizli" + YONETICI_SIFRE. POST'lar ayrıca X-Gelen başlığı ister (başka sitelerden tetiklenemesin).
const DEPO = "MustafaUnalUs/eskidenizli", DAL = "main";
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const json = (v, durum = 200) => new Response(JSON.stringify(v), { status: durum, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

function yetkili(request, env) {
  if (!env.YONETICI_SIFRE) return false;
  const h = request.headers.get("authorization") || "";
  if (!h.startsWith("Basic ")) return false;
  let c = ""; try { c = new TextDecoder().decode(Uint8Array.from(atob(h.slice(6)), (x) => x.charCodeAt(0))); } catch { return false; }
  const i = c.indexOf(":");
  const a = new TextEncoder().encode(c.slice(i + 1)), b = new TextEncoder().encode(env.YONETICI_SIFRE);
  if (c.slice(0, i) !== "eskidenizli" || a.length !== b.length) return false;
  let fark = 0; for (let j = 0; j < a.length; j++) fark |= a[j] ^ b[j];
  return fark === 0;
}
const giris = () => new Response("Giriş gerekli", { status: 401, headers: { "www-authenticate": 'Basic realm="Eski Denizli gelen kutusu", charset="UTF-8"', "cache-control": "no-store" } });

function b64(buf) {
  const u = new Uint8Array(buf); let s = "";
  for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
  return btoa(s);
}
async function gh(env, yol, init = {}) {
  const r = await fetch(`${env.GITHUB_API || "https://api.github.com"}/repos/${DEPO}${yol}`, { ...init, headers: {
    authorization: `Bearer ${env.GITHUB_TOKEN}`, accept: "application/vnd.github+json", "user-agent": "eskidenizli-panel",
    "x-github-api-version": "2022-11-28", "content-type": "application/json", ...(init.headers || {}) } });
  if (r.status === 404 && init.bos404) return null;
  if (!r.ok) throw new Error(`GitHub ${r.status}: ${(await r.text()).slice(0, 200)}`);
  return r.json();
}
const bugun = () => new Date(Date.now() + 3 * 3600e3).toISOString().slice(0, 10); // Türkiye saati

async function onayla(request, env) {
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil; yayına alma kapalı." }, 503);
  const g = await request.json();
  const kayit = await env.GELEN.get(`g:${g.id}`, "json");
  if (!kayit) return json({ ok: false, hata: "Gönderi bulunamadı." }, 404);
  const secim = (g.secim || []).filter((s) => kayit.foto[s.n] && String(s.a || "").trim());
  if (!secim.length) return json({ ok: false, hata: "En az bir fotoğraf seçin ve açıklamasını yazın." }, 400);
  const album = String(g.album || "okurlardan").replace(/[^a-z0-9-]/g, "").slice(0, 60) || "okurlardan";
  const gonderen = String(g.gonderen || "").trim().slice(0, 120);
  for (let deneme = 0; deneme < 2; deneme++) {
    const ref = await gh(env, `/git/ref/heads/${DAL}`);
    const ana = await gh(env, `/git/commits/${ref.object.sha}`);
    const dosya = await gh(env, `/contents/data/gelen-onay.json?ref=${DAL}`, { bos404: true });
    const liste = dosya ? JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(dosya.content.replace(/\n/g, "")), (c) => c.charCodeAt(0)))) : [];
    let son = 0;
    try { son = (await (await env.ASSETS.fetch(new URL("/veri/son.json", request.url))).json()).no; } catch { /* yoksa listeden */ }
    let no = Math.max(son, ...liste.map((r) => +r.no), 0);
    const agac = [], yeni = [];
    for (const s of secim) {
      const f = kayit.foto[s.n];
      const veri = await env.GELEN.get(f.k, "arrayBuffer");
      if (!veri) continue;
      const uz = /png/.test(f.tur) ? "png" : /webp/.test(f.tur) ? "webp" : "jpg";
      const id = `okur-${kayit.id}-${s.n}`;
      const blob = await gh(env, "/git/blobs", { method: "POST", body: JSON.stringify({ content: b64(veri), encoding: "base64" }) });
      agac.push({ path: `gelen/${id}.${uz}`, mode: "100644", type: "blob", sha: blob.sha });
      const a = String(s.a).trim().slice(0, 1500) + (gonderen && !String(s.a).includes(gonderen) ? ` Gönderen: ${gonderen}` : "");
      yeni.push({ id, kaynak: `gelen/${id}.${uz}`, album, a, t: Math.floor(Date.parse(kayit.tarih) / 1000), no: String(++no).padStart(4, "0"), tarih: bugun(), gonderen });
    }
    if (!yeni.length) return json({ ok: false, hata: "Fotoğraflar kutuda bulunamadı." }, 404);
    agac.push({ path: "data/gelen-onay.json", mode: "100644", type: "blob", content: JSON.stringify(liste.concat(yeni), null, 1) + "\n" });
    const tree = await gh(env, "/git/trees", { method: "POST", body: JSON.stringify({ base_tree: ana.tree.sha, tree: agac }) });
    const commit = await gh(env, "/git/commits", { method: "POST", body: JSON.stringify({
      message: `Okurdan ${yeni.length} fotoğraf yayına alındı (No. ${yeni.map((r) => r.no).join(", ")})`, tree: tree.sha, parents: [ref.object.sha],
      author: { name: "Eski Denizli paneli", email: "MustafaUnalUs@users.noreply.github.com" } }) });
    try {
      await gh(env, `/git/refs/heads/${DAL}`, { method: "PATCH", body: JSON.stringify({ sha: commit.sha }) });
    } catch (e) { if (deneme === 0 && /422/.test(e.message)) continue; throw e; } // arada başka bir değişiklik geldiyse bir kez daha dene
    for (const f of kayit.foto) await env.GELEN.delete(f.k); // seçilenlerin aslı artık depoda; seçilmeyenler atılır
    kayit.durum = "yayinda"; kayit.yayin = yeni.map((r) => ({ no: r.no, a: r.a })); kayit.foto = [];
    await env.GELEN.put(`g:${kayit.id}`, JSON.stringify(kayit), { metadata: { ad: kayit.ad, durum: "yayinda" } });
    return json({ ok: true, nolar: yeni.map((r) => r.no) });
  }
  return json({ ok: false, hata: "Aynı anda başka bir değişiklik vardı; birazdan yeniden deneyin." }, 409);
}

function taslak(g) {
  const ilk = [g.yer, g.yil].filter(Boolean).join(", ");
  return [ilk && ilk + ".", g.kisiler, g.not].filter(Boolean).join(" ").replace(/\s+/g, " ").trim();
}

function sayfa(bekleyen, yayinda, githubVar) {
  const kart = (g) => `<article data-id="${esc(g.id)}"><header><b>${esc(g.ad || "Adsız")}</b> <small>${esc(new Date(g.tarih).toLocaleString("tr-TR", { timeZone: "Europe/Istanbul" }))}</small>
    ${g.iletisim ? `<br><small>İletişim: ${esc(g.iletisim)}</small>` : ""}<br><small>Yayın izni: ${g.izin ? "verdi" : "belirtmedi"}</small></header>
    <dl>${[["Yer", g.yer], ["Yıl", g.yil], ["Kimler", g.kisiler], ["Not", g.not]].filter((x) => x[1]).map(([a, b]) => `<dt>${a}</dt><dd>${esc(b)}</dd>`).join("")}</dl>
    ${g.foto.map((f, n) => `<div class="foto"><label class="sec"><input type="checkbox" data-n="${n}" checked> Yayınla</label>
      <a href="/gelen/foto/${encodeURIComponent(f.k)}" target="_blank"><img src="/gelen/foto/${encodeURIComponent(f.k)}" alt="" loading="lazy"></a>
      <label>Açıklama (sitede fotoğrafın altında görünür)<textarea data-a="${n}" rows="3">${esc(taslak(g))}</textarea></label></div>`).join("")}
    <div class="alt"><label>Albüm<select class="album"><option value="okurlardan">Okurlardan gelenler</option></select></label>
    <label>Gönderen olarak yazılacak ad<input class="gonderen" value="${esc(g.izin ? g.ad : "")}" placeholder="Boş bırakılırsa ad yazılmaz"></label></div>
    <p class="dugmeler"><button class="onay" ${githubVar ? "" : "disabled title=\"Önce GITHUB_TOKEN ayarlanmalı\""}>Onayla ve yayınla</button> <button class="sil">Sil</button></p>
    <p class="durum" role="status"></p></article>`;
  const biten = (g) => `<li><b>${esc(g.ad || "Adsız")}</b>: ${g.yayin.map((y) => `<a href="/foto/${y.no}/" target="_blank">No. ${y.no}</a>`).join(", ")} <button class="sil kucuk" data-id="${esc(g.id)}">Kayıttan sil</button></li>`;
  return `<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Gelen fotoğraflar · Eski Denizli</title><style>
body{font:16px/1.5 system-ui,sans-serif;margin:0;background:#F3F5F4;color:#16243A}main{max-width:900px;margin:0 auto;padding:16px}
h1{font-size:1.6rem;margin:.4rem 0}h2{font-size:1.2rem;margin:2rem 0 .6rem;color:#237875}
article{background:#fff;border:1px solid #D5DDDC;border-radius:12px;padding:14px;margin:0 0 18px}
.foto{border-top:1px solid #E2E8E7;padding:12px 0;display:grid;gap:8px}.foto img{max-width:100%;max-height:360px;border-radius:8px;display:block}
label{display:grid;gap:4px;font-weight:600;font-size:.92rem}.sec{display:flex;gap:8px;align-items:center}.sec input{width:auto}
textarea,input,select{box-sizing:border-box;width:100%;font:inherit;padding:8px 10px;border:1px solid #C9D3D2;border-radius:8px;background:#fff;font-weight:400}
.alt{display:grid;gap:10px;grid-template-columns:1fr 1fr}@media(max-width:600px){.alt{grid-template-columns:1fr}}
dl{display:grid;grid-template-columns:80px 1fr;gap:2px 10px;margin:8px 0}dt{color:#237875;font-weight:700}dd{margin:0;white-space:pre-wrap}
button{font:600 1rem system-ui;border-radius:999px;padding:9px 18px;cursor:pointer;border:1px solid #237875}
.onay{background:#237875;color:#fff}.onay:disabled{opacity:.5}.sil{background:#fff;color:#b33;border-color:#b33}.kucuk{font-size:.8rem;padding:3px 10px}
.durum{font-weight:600;color:#237875}small{color:#5C6B78}.uyari{background:#FFF4E5;border:1px solid #F0C48A;padding:10px 14px;border-radius:10px}
ul{padding-left:1.2rem}li{margin:.3rem 0}
</style><main><h1>Gelen fotoğraflar</h1>
${githubVar ? "" : `<p class="uyari">Yayına alma henüz kapalı: Cloudflare'de <b>GITHUB_TOKEN</b> ayarlanmalı. O zamana kadar fotoğrafları buradan görebilir, silebilirsiniz.</p>`}
<p>Fotoğrafı seçin, açıklamasını düzeltin, albümünü seçip <b>Onayla ve yayınla</b>'ya basın. Fotoğraf filigranlanır, numara alır ve 1–2 dakika içinde sitede yayına girer.</p>
<h2>Bekleyenler (${bekleyen.length})</h2>${bekleyen.map(kart).join("") || "<p>Bekleyen gönderi yok.</p>"}
<h2>Yayına alınanlar (${yayinda.length})</h2><ul>${yayinda.map(biten).join("") || "<li>Henüz yok.</li>"}</ul></main>
<script>
const post=(yol,v)=>fetch(yol,{method:"POST",headers:{"content-type":"application/json","x-gelen":"1"},body:JSON.stringify(v)}).then(async r=>({r,j:await r.json().catch(()=>({}))}));
fetch("/veri/fotolar.json").then(r=>r.json()).then(d=>{const o=d.a.filter(a=>a[0]!=="okurlardan").map(a=>'<option value="'+a[0]+'">'+a[1].replace(/</g,"&lt;")+'</option>').join("");document.querySelectorAll("select.album").forEach(s=>s.insertAdjacentHTML("beforeend",o))});
document.querySelectorAll("article").forEach(k=>{const id=k.dataset.id,d=k.querySelector(".durum");
 k.querySelector(".onay")?.addEventListener("click",async e=>{const secim=[...k.querySelectorAll("input[data-n]")].filter(c=>c.checked).map(c=>({n:+c.dataset.n,a:k.querySelector('[data-a="'+c.dataset.n+'"]').value}));
  if(!secim.length){d.textContent="En az bir fotoğraf seçin.";return}
  e.target.disabled=true;d.textContent="Yayına alınıyor…";
  const {r,j}=await post("/gelen/onay",{id,secim,album:k.querySelector("select.album").value,gonderen:k.querySelector(".gonderen").value});
  if(r.ok&&j.ok){d.innerHTML="Tamam! Numaralar: "+j.nolar.map(n=>'<a href="/foto/'+n+'/" target="_blank">No. '+n+'</a>').join(", ")+". Sitede 1–2 dakika içinde görünür.";k.querySelectorAll("input,textarea,select,button").forEach(x=>x.disabled=true)}
  else{d.textContent=j.hata||"Yayına alınamadı.";e.target.disabled=false}});
 k.querySelector(".sil")?.addEventListener("click",async()=>{if(!confirm("Bu gönderi ve fotoğrafları silinsin mi?"))return;const {r}=await post("/gelen/sil",{id});if(r.ok)k.remove();else d.textContent="Silinemedi."})});
document.querySelectorAll("li .sil").forEach(b=>b.addEventListener("click",async()=>{if(!confirm("Bu kayıt listeden silinsin mi? (Sitedeki fotoğraf yerinde kalır.)"))return;const {r}=await post("/gelen/sil",{id:b.dataset.id});if(r.ok)b.closest("li").remove()}));
</script></html>`;
}

export async function onRequest({ request, env, params }) {
  if (!env.GELEN) return new Response("Gelen kutusu henüz kurulmadı (GELEN bağlaması yok).", { status: 503 });
  if (!yetkili(request, env)) return giris();
  const yol = (params.yol || []).join("/");
  const ozel = { "cache-control": "private, no-store", "x-robots-tag": "noindex" };
  if (request.method === "POST") {
    if (request.headers.get("x-gelen") !== "1") return json({ ok: false }, 403);
    try {
      if (yol === "onay") return await onayla(request, env);
      if (yol === "sil") {
        const { id } = await request.json();
        const k = await env.GELEN.get(`g:${id}`, "json");
        if (k) { for (const f of k.foto || []) await env.GELEN.delete(f.k); await env.GELEN.delete(`g:${id}`); }
        return json({ ok: true });
      }
    } catch (e) { return json({ ok: false, hata: "Bir sorun çıktı: " + e.message }, 500); }
    return json({ ok: false }, 404);
  }
  if (yol.startsWith("foto/")) {
    const k = decodeURIComponent(yol.slice(5));
    if (!k.startsWith("f:")) return new Response("yok", { status: 404 });
    const { value, metadata } = await env.GELEN.getWithMetadata(k, "arrayBuffer");
    if (!value) return new Response("yok", { status: 404 });
    return new Response(value, { headers: { ...ozel, "content-type": metadata?.tur || "image/jpeg" } });
  }
  const liste = await env.GELEN.list({ prefix: "g:", limit: 300 });
  const hepsi = (await Promise.all(liste.keys.map((k) => env.GELEN.get(k.name, "json")))).filter(Boolean).sort((a, b) => b.id.localeCompare(a.id));
  return new Response(sayfa(hepsi.filter((g) => g.durum !== "yayinda"), hepsi.filter((g) => g.durum === "yayinda"), !!env.GITHUB_TOKEN),
    { headers: { ...ozel, "content-type": "text/html; charset=utf-8" } });
}
