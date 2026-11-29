// POST /api/bilgi: fotoğraf sayfasındaki "Bildiğiniz bir şey var mı?" formu. Bilgi KV'ye (GELEN, "b:" ile) düşer,
// yönetim panelinde onaylanınca fotoğrafın altında "Topluluktan bilgiler" bölümünde gönderenin adıyla görünür.
const yanit = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8" } });
const kirp = (s, n) => String(s || "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, n);

export async function onRequestPost({ request, env, waitUntil }) {
  if (!env.GELEN) return yanit({ ok: false, neden: "kurulmadi" }, 503);
  let g; try { g = await request.json(); } catch { return yanit({ ok: false, neden: "bicim" }, 400); }
  if (kirp(g.web_sitesi, 10)) return yanit({ ok: true }); // tuzak alan
  const no = kirp(g.no, 6), metin = kirp(g.metin, 2000);
  if (!/^\d{4,5}$/.test(no) || metin.length < 3) return yanit({ ok: false, neden: "eksik" }, 400);
  const ip = request.headers.get("cf-connecting-ip") || "?", gun = new Date().toISOString().slice(0, 10), sk = `s:b:${gun}:${ip}`;
  const say = parseInt((await env.GELEN.get(sk)) || "0", 10);
  if (say >= 30) return yanit({ ok: false, neden: "sinir" }, 429);
  const id = new Date().toISOString().replace(/[-:T]/g, "").slice(0, 14) + "-" + crypto.randomUUID().slice(0, 6);
  const kayit = { id, no, metin, ad: kirp(g.ad, 120), iletisim: kirp(g.iletisim, 120), tarih: new Date().toISOString() };
  await env.GELEN.put(`b:${id}`, JSON.stringify(kayit));
  await env.GELEN.put(sk, String(say + 1), { expirationTtl: 60 * 60 * 26 });
  if (env.NTFY_KONU) waitUntil(fetch("https://ntfy.sh/", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({
    topic: env.NTFY_KONU, title: `Eski Denizli: No. ${no} için yeni bilgi`, tags: ["memo"], click: "https://eskidenizli.com/yonetim/#bilgi",
    message: `${kayit.ad || "Adsız biri"}: ${metin.slice(0, 180)}` }) }).catch(() => {}));
  return yanit({ ok: true });
}
