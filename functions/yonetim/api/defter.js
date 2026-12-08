// GET  /yonetim/api/defter → ziyaretçi defterindeki bütün mesajlar (en yenisi başta)
// POST /yonetim/api/defter {islem:"sil", id} → mesajı yayından kaldırır (anında)
import { oku, yaz } from "../../../lib/defter.js";
const json = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8" } });

export async function onRequestGet({ env }) {
  if (!env.GELEN) return json([]);
  return json(await oku(env));
}

export async function onRequestPost({ request, env }) {
  if (!env.GELEN) return json({ ok: false, hata: "KV ayarlı değil." }, 503);
  const g = await request.json().catch(() => ({}));
  if (g.islem !== "sil" || !g.id) return json({ ok: false, hata: "Eksik bilgi." }, 400);
  const L = await oku(env), K = L.filter((x) => x.id !== g.id);
  if (K.length === L.length) return json({ ok: true, yok: true });
  await yaz(env, K);
  return json({ ok: true });
}
