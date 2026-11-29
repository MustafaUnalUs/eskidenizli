// Yönetici girişi. Cloudflare Access kuruluysa (ACCESS_TAKIM + ACCESS_AUD) e-posta koduyla giriş yapılmış olmalı:
// Access'in imzaladığı belge (JWT) burada da doğrulanır; eskidenizli.pages.dev gibi Access'ten geçmeyen adresler reddedilir.
// Access kurulmamışsa geçici olarak şifreyle (kullanıcı adı "eskidenizli" + YONETICI_SIFRE) girilir.
const b64u = (s) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/").padEnd(Math.ceil(s.length / 4) * 4, "=")), (c) => c.charCodeAt(0));
let SERTIFIKA = null, SERTIFIKA_ZAMAN = 0;

async function accessKim(request, env) {
  if (new URL(request.url).hostname !== "eskidenizli.com") return null;
  const t = request.headers.get("cf-access-jwt-assertion");
  if (!t) return null;
  const [h, p, s] = t.split(".");
  let bas, yuk;
  try { bas = JSON.parse(new TextDecoder().decode(b64u(h))); yuk = JSON.parse(new TextDecoder().decode(b64u(p))); } catch { return null; }
  const takim = `https://${env.ACCESS_TAKIM}.cloudflareaccess.com`;
  if (yuk.iss !== takim || !(yuk.exp * 1000 > Date.now())) return null;
  if (!(Array.isArray(yuk.aud) ? yuk.aud : [yuk.aud]).includes(env.ACCESS_AUD)) return null;
  if (!SERTIFIKA || Date.now() - SERTIFIKA_ZAMAN > 3600e3) { SERTIFIKA = await (await fetch(`${takim}/cdn-cgi/access/certs`)).json(); SERTIFIKA_ZAMAN = Date.now(); }
  const jwk = (SERTIFIKA.keys || []).find((k) => k.kid === bas.kid);
  if (!jwk) return null;
  const anahtar = await crypto.subtle.importKey("jwk", { kty: jwk.kty, n: jwk.n, e: jwk.e, alg: "RS256", ext: true }, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["verify"]);
  const dogru = await crypto.subtle.verify("RSASSA-PKCS1-v1_5", anahtar, b64u(s), new TextEncoder().encode(`${h}.${p}`));
  return dogru ? (yuk.email || "yonetici") : null;
}

function sifreKim(request, env) {
  if (!env.YONETICI_SIFRE) return null;
  const h = request.headers.get("authorization") || "";
  if (!h.startsWith("Basic ")) return null;
  let c = ""; try { c = new TextDecoder().decode(Uint8Array.from(atob(h.slice(6)), (x) => x.charCodeAt(0))); } catch { return null; }
  const i = c.indexOf(":");
  const a = new TextEncoder().encode(c.slice(i + 1)), b = new TextEncoder().encode(env.YONETICI_SIFRE);
  if (c.slice(0, i) !== "eskidenizli" || a.length !== b.length) return null;
  let fark = 0; for (let j = 0; j < a.length; j++) fark |= a[j] ^ b[j];
  return fark === 0 ? "eskidenizli" : null;
}

// Middleware: girişi denetler; POST'larda ayrıca X-Gelen başlığı ister (başka sitelerden tetiklenemesin).
export async function yoneticiKapisi({ request, env, next, data }) {
  const access = env.ACCESS_TAKIM && env.ACCESS_AUD;
  const kim = access ? await accessKim(request, env) : sifreKim(request, env);
  if (!kim) {
    if (access) return new Response("Bu sayfaya yalnız yönetici girebilir. Lütfen eskidenizli.com/yonetim/ adresinden e-posta koduyla girin.", { status: 403, headers: { "content-type": "text/plain; charset=utf-8" } });
    return new Response("Giriş gerekli", { status: 401, headers: { "www-authenticate": 'Basic realm="Eski Denizli yonetim", charset="UTF-8"', "cache-control": "no-store" } });
  }
  if (request.method !== "GET" && request.method !== "HEAD" && request.headers.get("x-gelen") !== "1") return new Response("Yasak", { status: 403 });
  data.kim = kim;
  const r = await next();
  const y = new Response(r.body, r);
  y.headers.set("cache-control", "private, no-store"); y.headers.set("x-robots-tag", "noindex"); y.headers.set("x-frame-options", "DENY");
  return y;
}
