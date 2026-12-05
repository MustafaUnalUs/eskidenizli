// GET /yonetim/api/bildirim → onay bekleyen okur fotoğrafı sayısı (gelen kutusu, KV "g:" kayıtlarından yayına alınmamış olanlar).
// Okur bilgileri ve yayın durumu panelde kendi uçlarından sayılır.
const json = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

export async function onRequestGet({ env }) {
  if (!env.GELEN) return json({ ok: true, gelen: 0 });
  const L = await env.GELEN.list({ prefix: "g:", limit: 300 });
  const K = await Promise.all(L.keys.map((k) => env.GELEN.get(k.name, "json")));
  return json({ ok: true, gelen: K.filter((g) => g && g.durum !== "yayinda").length });
}
