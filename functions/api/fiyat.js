// GET /api/fiyat → günün dolar, euro (TCMB döviz satış) ve gram altın fiyatı. 6 saat önbellekte (KV: GELEN, "fiyat:<gün>").
const yanit = (v) => new Response(JSON.stringify(v), { headers: { "content-type": "application/json; charset=utf-8", "cache-control": "public, max-age=1800" } });
const sayi = (s) => { s = String(s ?? "").replace(/[^\d.,]/g, ""); if (/,\d{1,4}$/.test(s)) s = s.replace(/\./g, "").replace(",", "."); else s = s.replace(/,/g, ""); const n = parseFloat(s); return isFinite(n) ? n : null; };

export async function onRequestGet({ env }) {
  const gun = new Date(Date.now() + 3 * 3600e3).toISOString().slice(0, 10), ak = "fiyat:" + gun;
  if (env.GELEN) { const v = await env.GELEN.get(ak); if (v) return yanit(JSON.parse(v)); }
  const v = { gun, dolar: null, euro: null, altin: null, kaynak: [] };
  try {
    const x = await (await fetch("https://www.tcmb.gov.tr/kurlar/today.xml")).text();
    const k = (c) => sayi(((x.match(new RegExp(`CurrencyCode="${c}"[\\s\\S]*?<ForexSelling>([^<]*)<`)) || [])[1]));
    v.dolar = k("USD"); v.euro = k("EUR"); if (v.dolar) v.kaynak.push("TCMB");
  } catch (e) { /* TCMB'ye ulaşılamadı */ }
  try {
    const j = await (await fetch("https://finans.truncgil.com/v4/today.json")).json();
    const g = j.GRA || j["gram-altin"] || {};
    v.altin = sayi(g.Selling ?? g["Satış"] ?? g.satis); if (v.altin) v.kaynak.push("Kapalıçarşı");
    if (!v.dolar && j.USD) { v.dolar = sayi(j.USD.Selling ?? j.USD["Satış"]); v.euro = sayi((j.EUR || {}).Selling ?? (j.EUR || {})["Satış"]); }
  } catch (e) { /* altın kaynağına ulaşılamadı */ }
  if (env.GELEN && v.dolar && v.altin) await env.GELEN.put(ak, JSON.stringify(v), { expirationTtl: 6 * 3600 });
  return yanit(v);
}
