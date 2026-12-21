// GET /yonetim/api/bildirim → onay bekleyen okur fotoğrafı sayısı.
// Yönetim panelinin diğer sayaçları ve gerçek gelen kutusu değişmez.
const json = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });
const SAYAC = "meta:gelen-sayac:v1"; // g: öneki dışındadır; gelen kutusunda görünmez.
const TAZE_MS = 10 * 60 * 1000;
const SAKLA_S = 24 * 60 * 60;

export async function onRequestGet({ env }) {
  if (!env.GELEN) return json({ ok: true, gelen: 0 });
  const kv = env.GELEN;
  const simdi = Date.now();
  let onceki = null;
  try {
    const v = await kv.get(SAYAC, "json");
    if (v && Number.isInteger(v.gelen) && v.gelen >= 0 &&
        Number.isFinite(v.tarih) && v.tarih <= simdi) onceki = v;
  } catch { /* önbellek okunamıyorsa asıl liste bir kez denenir */ }
  if (onceki && simdi - onceki.tarih < TAZE_MS) return json({ ok: true, gelen: onceki.gelen });

  try {
    const L = await kv.list({ prefix: "g:", limit: 300 });
    const K = await Promise.all(L.keys.map((k) => kv.get(k.name, "json")));
    const gelen = K.filter((g) => g && g.durum !== "yayinda").length;
    try {
      await kv.put(SAYAC, JSON.stringify({ gelen, tarih: simdi }), { expirationTtl: SAKLA_S });
    } catch { /* sayım başarılıysa önbellek yazma hatası bildirimi engellemez */ }
    return json({ ok: true, gelen });
  } catch {
    if (onceki && simdi - onceki.tarih < SAKLA_S * 1000) {
      return json({ ok: true, gelen: onceki.gelen, eski: true });
    }
    return json({ ok: false, neden: "gelen_sayisi_alinamadi" }, 503);
  }
}
