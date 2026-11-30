// GET  /yonetim/api/yillar → okurların yıl tahminleri [{no, s:{1960:3,…}, t}]
// POST /yonetim/api/yillar {islem:"sil", no} → tahmini listeden kaldırır (yıl panelden "Kaydet ve yayınla" ile yazılır)
const json = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8" } });

export async function onRequestGet({ env }) {
  if (!env.GELEN) return json([]);
  const hepsi = []; let cursor;
  do {
    const l = await env.GELEN.list({ prefix: "y:", cursor, limit: 1000 });
    for (const k of l.keys) if (k.metadata) hepsi.push(k.metadata);
    cursor = l.list_complete ? null : l.cursor;
  } while (cursor && hepsi.length < 5000);
  hepsi.sort((a, b) => Object.values(b.s).reduce((x, y) => x + y, 0) - Object.values(a.s).reduce((x, y) => x + y, 0));
  return json(hepsi);
}

export async function onRequestPost({ request, env }) {
  const g = await request.json();
  if (g.islem !== "sil" || !/^\d{4,5}$/.test(String(g.no || ""))) return json({ ok: false }, 400);
  await env.GELEN.delete(`y:${g.no}`);
  return json({ ok: true });
}
