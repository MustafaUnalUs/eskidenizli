// GET  /api/defter → yayındaki son ziyaretçi defteri mesajları (ana sayfanın tepesinde görünür)
// POST /api/defter {ad, yer, metin} → mesaj hemen yayına girer; yönetim panelinde "Ziyaretçi defteri" sekmesinden silinebilir.
// Koruma: tuzak alan, kişi başına günde 3 mesaj, bağlantı ve kaba söz süzgeci, uzunluk sınırları.
import { oku, yaz } from "../../lib/defter.js";
const yanit = (v, d = 200, ek = {}) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8", ...ek } });
const kirp = (s, n) => String(s || "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f​-‏‪-‮]/g, "").replace(/[ \t]+/g, " ").trim().slice(0, n);
const kucuk = (s) => s.toLocaleLowerCase("tr").replace(/[^a-zçğıöşü0-9]/g, "");
const BAGLANTI = /(https?:|www\.|\.(com|net|org|tr|ru|xyz|info|biz|io|me|ly)\b|t\.me|bit\.ly|@[a-z0-9_]{3,})/i;
const KABA = ["amk", "aq", "orospu", "piç", "pic", "siktir", "sikerim", "sikik", "yarrak", "göt", "gavat", "pezevenk", "kahpe", "ibne", "şerefsiz", "serefsiz", "amına", "amina", "ananı", "anani", "kaltak", "puşt", "pust"];
const kabaMi = (s) => { const k = " " + s.toLocaleLowerCase("tr").replace(/[^a-zçğıöşü0-9]+/g, " ") + " "; return KABA.some((w) => k.includes(" " + w + " ") || (w.length > 4 && kucuk(s).includes(w))); };
const disa = (m) => ({ id: m.id, ad: m.ad, yer: m.yer, metin: m.metin, tarih: m.tarih });

export async function onRequestGet({ env }) {
  if (!env.GELEN) return yanit({ mesajlar: [] });
  const L = await oku(env);
  return yanit({ mesajlar: L.slice(0, 30).map(disa), toplam: L.length }, 200, { "cache-control": "public, max-age=20" });
}

export async function onRequestPost({ request, env, waitUntil }) {
  if (!env.GELEN) return yanit({ ok: false, neden: "kurulmadi" }, 503);
  let g; try { g = await request.json(); } catch { return yanit({ ok: false, neden: "bicim" }, 400); }
  if (kirp(g.web_sitesi, 10)) return yanit({ ok: true }); // tuzak alan: robot
  const metin = kirp(g.metin, 600), ad = kirp(g.ad, 40), yer = kirp(g.yer, 40);
  if (metin.length < 3) return yanit({ ok: false, neden: "kisa" }, 400);
  if (BAGLANTI.test((metin + " " + ad + " " + yer).replace(/\b(eskidenizli|acipayam)\.com\b/gi, ""))) return yanit({ ok: false, neden: "baglanti" }, 400);
  if (kabaMi(metin + " " + ad + " " + yer)) return yanit({ ok: false, neden: "kaba" }, 400);
  const ip = request.headers.get("cf-connecting-ip") || "?", gun = new Date().toISOString().slice(0, 10), sk = `s:d:${gun}:${ip}`;
  const say = parseInt((await env.GELEN.get(sk)) || "0", 10);
  if (say >= 3) return yanit({ ok: false, neden: "sinir" }, 429);
  const id = new Date().toISOString().replace(/[-:T]/g, "").slice(0, 14) + "-" + crypto.randomUUID().slice(0, 6);
  const m = { id, ad, yer, metin, tarih: new Date().toISOString(), ip };
  const L = await oku(env);
  if (L.slice(0, 20).some((x) => x.metin === metin)) return yanit({ ok: true, mesaj: disa(L.find((x) => x.metin === metin)) }); // çift gönderim
  L.unshift(m); await yaz(env, L);
  await env.GELEN.put(sk, String(say + 1), { expirationTtl: 60 * 60 * 26 });
  if (env.NTFY_KONU) waitUntil(fetch("https://ntfy.sh/", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({
    topic: env.NTFY_KONU, title: "Eski Denizli: ziyaretçi defterine yeni mesaj", tags: ["notebook"], click: "https://eskidenizli.com/yonetim/#defter",
    message: `${ad || "Adsız"}${yer ? " (" + yer + ")" : ""}: ${metin.slice(0, 200)}` }) }).catch(() => {}));
  return yanit({ ok: true, mesaj: disa(m) });
}
