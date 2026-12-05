// GET /api/populer → Google Analytics'ten (yalnız izin veren ziyaretçilerin) toplam sayılar:
//   { ok, guncel, ziyaretci30, foto: [{no, id, a, goruntu}] }   (son 7 günde en çok bakılan fotoğraflar)
// Anahtar: Pages gizli değişkeni GA_ANAHTAR (Google hizmet hesabının JSON anahtarı, yalnız okuma).
// Sonuç 3 saat önbellekte tutulur; Google'a günde en fazla birkaç istek gider. Kişiye ait hiçbir bilgi dönmez.
const MULK = "375082367";
const SURE = 3 * 3600;
const json = (v, d = 200, onbellek = 0) => new Response(JSON.stringify(v), { status: d, headers: {
  "content-type": "application/json; charset=utf-8", "cache-control": onbellek ? `public, max-age=${onbellek}` : "no-store" } });
const b64url = (b) => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const b64urlYazi = (s) => b64url(new TextEncoder().encode(s));

async function erisimAnahtari(anahtar) {
  const pem = anahtar.private_key.replace(/-----[^-]+-----/g, "").replace(/\s+/g, "");
  const der = Uint8Array.from(atob(pem), (c) => c.charCodeAt(0));
  const k = await crypto.subtle.importKey("pkcs8", der, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["sign"]);
  const simdi = Math.floor(Date.now() / 1000);
  const govde = b64urlYazi(JSON.stringify({ alg: "RS256", typ: "JWT" })) + "." + b64urlYazi(JSON.stringify({
    iss: anahtar.client_email, scope: "https://www.googleapis.com/auth/analytics.readonly",
    aud: "https://oauth2.googleapis.com/token", iat: simdi, exp: simdi + 3600 }));
  const imza = b64url(await crypto.subtle.sign("RSASSA-PKCS1-v1_5", k, new TextEncoder().encode(govde)));
  const r = await fetch("https://oauth2.googleapis.com/token", { method: "POST", headers: { "content-type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer", assertion: govde + "." + imza }) });
  const j = await r.json();
  if (!j.access_token) throw new Error("Google anahtarı kabul etmedi: " + (j.error_description || j.error || r.status));
  return j.access_token;
}

async function rapor(token, istek) {
  const r = await fetch(`https://analyticsdata.googleapis.com/v1beta/properties/${MULK}:runReport`, {
    method: "POST", headers: { authorization: `Bearer ${token}`, "content-type": "application/json" }, body: JSON.stringify(istek) });
  const j = await r.json();
  if (!r.ok) throw new Error("Google Analytics: " + ((j.error && j.error.message) || r.status));
  return j;
}

async function hesapla(env, request) {
  const anahtar = JSON.parse(env.GA_ANAHTAR);
  const token = await erisimAnahtari(anahtar);
  const [sayfa, toplam] = await Promise.all([
    rapor(token, { dateRanges: [{ startDate: "7daysAgo", endDate: "today" }], dimensions: [{ name: "pagePath" }], metrics: [{ name: "screenPageViews" }],
      dimensionFilter: { filter: { fieldName: "pagePath", stringFilter: { matchType: "BEGINS_WITH", value: "/foto/" } } },
      orderBys: [{ metric: { metricName: "screenPageViews" }, desc: true }], limit: 40 }),
    rapor(token, { dateRanges: [{ startDate: "30daysAgo", endDate: "today" }], metrics: [{ name: "activeUsers" }] }),
  ]);
  // fotoğraf numarası → küçük resim ve açıklama (sitenin kendi veri dosyasından; silinmiş fotoğraf listelenmez)
  const F = await (await env.ASSETS.fetch(new URL("/veri/fotolar.json", request.url))).json();
  const bul = new Map(F.f.map((f) => [f[0], f]));
  const foto = [], gorulen = new Set();
  for (const s of sayfa.rows || []) {
    const no = ((s.dimensionValues[0].value || "").match(/^\/foto\/(\d{4,5})\/?$/) || [])[1];
    const f = no && bul.get(no);
    if (!f || gorulen.has(no)) continue;
    gorulen.add(no);
    foto.push({ no, id: f[2], a: (f[3] || "").split("\n")[0].slice(0, 120), goruntu: +s.metricValues[0].value });
    if (foto.length >= 12) break;
  }
  const ziyaretci30 = +(((toplam.rows || [])[0] || {}).metricValues || [{ value: 0 }])[0].value;
  return { ok: true, guncel: new Date().toISOString(), ziyaretci30, foto };
}

export async function onRequestGet(ctx) {
  const { env, request } = ctx;
  if (!env.GA_ANAHTAR) return json({ ok: false, hata: "kurulmadi" }, 503);
  const anahtar = new Request(new URL("/api/populer", request.url).toString());
  const onbellek = caches.default;
  const eski = await onbellek.match(anahtar);
  if (eski) return eski;
  try {
    const yanit = json(await hesapla(env, request), 200, SURE);
    ctx.waitUntil(onbellek.put(anahtar, yanit.clone()));
    return yanit;
  } catch (e) {
    return json({ ok: false, hata: String(e.message || e).slice(0, 300) }, 502);
  }
}
