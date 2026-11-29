// Gelen kutusu (yalnız yönetici): /gelen/ → gönderilen fotoğrafların listesi, /gelen/foto/<anahtar> → fotoğraf, POST /gelen/sil → kaydı sil.
// Giriş: kullanıcı adı "eskidenizli", şifre Pages ortam değişkeni YONETICI_SIFRE (gizli). Şifre tanımlı değilse kutu kapalıdır.
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
function yetkili(request, env) {
  if (!env.YONETICI_SIFRE) return false;
  const h = request.headers.get("authorization") || "";
  if (!h.startsWith("Basic ")) return false;
  let c = ""; try { c = atob(h.slice(6)); } catch { return false; }
  const i = c.indexOf(":");
  const a = new TextEncoder().encode(c.slice(i + 1)), b = new TextEncoder().encode(env.YONETICI_SIFRE);
  if (c.slice(0, i) !== "eskidenizli" || a.length !== b.length) return false;
  let fark = 0; for (let j = 0; j < a.length; j++) fark |= a[j] ^ b[j];
  return fark === 0;
}
const giris = () => new Response("Giriş gerekli", { status: 401, headers: { "www-authenticate": 'Basic realm="Eski Denizli gelen kutusu", charset="UTF-8"', "cache-control": "no-store" } });

export async function onRequest({ request, env, params }) {
  if (!env.GELEN) return new Response("Gelen kutusu henüz kurulmadı (GELEN bağlaması yok).", { status: 503 });
  if (!yetkili(request, env)) return giris();
  const yol = (params.yol || []).join("/");
  const ozel = { "cache-control": "private, no-store", "x-robots-tag": "noindex" };
  if (yol.startsWith("foto/")) {
    const k = decodeURIComponent(yol.slice(5));
    if (!k.startsWith("f:")) return new Response("yok", { status: 404 });
    const { value, metadata } = await env.GELEN.getWithMetadata(k, "arrayBuffer");
    if (!value) return new Response("yok", { status: 404 });
    return new Response(value, { headers: { ...ozel, "content-type": metadata?.tur || "image/jpeg" } });
  }
  if (yol === "sil" && request.method === "POST") {
    const id = (await request.formData()).get("id") || "";
    const k = await env.GELEN.get(`g:${id}`, "json");
    if (k) { for (const f of k.foto) await env.GELEN.delete(f.k); await env.GELEN.delete(`g:${id}`); }
    return Response.redirect(new URL("/gelen/", request.url).toString(), 303);
  }
  const liste = await env.GELEN.list({ prefix: "g:", limit: 200 });
  const kayitlar = (await Promise.all(liste.keys.map((k) => env.GELEN.get(k.name, "json")))).filter(Boolean).sort((a, b) => b.id.localeCompare(a.id));
  const kart = (g) => `<article><header><b>${esc(g.ad || "Adsız")}</b> <small>${esc(new Date(g.tarih).toLocaleString("tr-TR", { timeZone: "Europe/Istanbul" }))}</small>
    ${g.iletisim ? `<br><small>İletişim: ${esc(g.iletisim)}</small>` : ""}</header>
    <div class="f">${g.foto.map((f) => `<a href="/gelen/foto/${encodeURIComponent(f.k)}" target="_blank" download><img src="/gelen/foto/${encodeURIComponent(f.k)}" alt="" loading="lazy"></a>`).join("")}</div>
    <dl>${[["Yer", g.yer], ["Yıl", g.yil], ["Kimler", g.kisiler], ["Not", g.not]].filter((x) => x[1]).map(([a, b]) => `<dt>${a}</dt><dd>${esc(b)}</dd>`).join("")}
    <dt>Yayın izni</dt><dd>${g.izin ? "Evet, adıyla yayımlanabilir" : "Belirtilmedi"}</dd></dl>
    <form method="post" action="/gelen/sil" onsubmit="return confirm('Bu gönderi ve fotoğrafları silinsin mi?')"><input type="hidden" name="id" value="${esc(g.id)}"><button>Sil</button></form></article>`;
  const html = `<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Gelen fotoğraflar · Eski Denizli</title><style>
body{font:16px/1.5 system-ui,sans-serif;margin:0;background:#F3F5F4;color:#16243A}main{max-width:1000px;margin:0 auto;padding:16px}
h1{font-size:1.6rem}article{background:#fff;border:1px solid #D5DDDC;border-radius:10px;padding:14px;margin:0 0 16px}
.f{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}.f img{height:160px;border-radius:6px;display:block}
dl{display:grid;grid-template-columns:110px 1fr;gap:4px 10px;margin:0}dt{color:#2F8F8B;font-weight:700}dd{margin:0;white-space:pre-wrap}
button{margin-top:10px;background:#fff;border:1px solid #b33;color:#b33;border-radius:999px;padding:6px 14px;cursor:pointer}small{color:#5C6B78}
</style><main><h1>Gelen fotoğraflar <small>(${kayitlar.length})</small></h1>
<p>Fotoğrafa dokununca büyüğü açılır ve indirilir. Arşive eklediklerinizi buradan silebilirsiniz.</p>
${kayitlar.map(kart).join("") || "<p>Henüz gönderi yok.</p>"}</main></html>`;
  return new Response(html, { headers: { ...ozel, "content-type": "text/html; charset=utf-8" } });
}
