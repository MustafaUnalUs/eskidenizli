// POST /api/yil {no, y}: "Sizce hangi yıllar?" tahmini. y bir onyıl başı (1920 = "1920'ler ve öncesi", 1990 = "1990'lar ve sonrası").
// Sayım KV'de "y:<no>" anahtarında (metadata'da da, panel tek listeyle okusun). Aynı kişi aynı fotoğrafa bir kez oy verir.
// Yönetim panelinde (Bilgiler sekmesi) görünür; onaylanırsa fotoğrafın yılı olarak yazılır.
const yanit = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8" } });
const ONYIL = new Set([1920, 1930, 1940, 1950, 1960, 1970, 1980, 1990]);

export async function onRequestPost({ request, env }) {
  if (!env.GELEN) return yanit({ ok: false, neden: "kurulmadi" }, 503);
  let g; try { g = await request.json(); } catch { return yanit({ ok: false, neden: "bicim" }, 400); }
  const no = String(g.no || ""), y = Number(g.y);
  if (!/^\d{4,5}$/.test(no) || !ONYIL.has(y)) return yanit({ ok: false, neden: "eksik" }, 400);
  const ip = request.headers.get("cf-connecting-ip") || "?", gun = new Date().toISOString().slice(0, 10);
  const sk = `s:y:${gun}:${ip}`, say = parseInt((await env.GELEN.get(sk)) || "0", 10);
  if (say >= 300) return yanit({ ok: false, neden: "sinir" }, 429);
  const anahtar = `y:${no}`, oyk = `yo:${no}:${ip}`;
  const k = (await env.GELEN.get(anahtar, "json")) || { no, s: {} };
  if (await env.GELEN.get(oyk)) return yanit({ ok: true, tekrar: true, s: k.s });
  k.s[y] = (k.s[y] || 0) + 1; k.t = new Date().toISOString();
  await env.GELEN.put(anahtar, JSON.stringify(k), { metadata: k });
  await env.GELEN.put(oyk, String(y), { expirationTtl: 60 * 60 * 24 * 180 });
  await env.GELEN.put(sk, String(say + 1), { expirationTtl: 60 * 60 * 26 });
  return yanit({ ok: true, s: k.s });
}
