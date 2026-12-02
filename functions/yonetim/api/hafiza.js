// POST /yonetim/api/hafiza {bolum:"zaman"|"adlar"|"kaybolan"|"carsi", liste:[...]} → data/sehir.json'da o bölümü değiştirir.
import { jsonOku, kaydet } from "../../../lib/github.js";
const json = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8" } });
const k = (s, n) => String(s ?? "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, n);
const fotolar = (x) => (Array.isArray(x) ? x : String(x || "").split(/[\s,;]+/)).map(String).filter((n) => /^\d{4,5}$/.test(n)).slice(0, 20);
const ALANLAR = {
  zaman: (x) => ({ yil: k(x.yil, 20), baslik: k(x.baslik, 160), not: k(x.not, 1500), foto: fotolar(x.foto) }),
  adlar: (x) => ({ eski: k(x.eski, 120), yeni: k(x.yeni, 120), not: k(x.not, 1000), foto: fotolar(x.foto) }),
  kaybolan: (x) => ({ ad: k(x.ad, 160), yer: k(x.yer, 120), yil: k(x.yil, 20), not: k(x.not, 2000), foto: fotolar(x.foto) }),
  carsi: (x) => ({ ad: k(x.ad, 160), not: k(x.not, 1500), foto: fotolar(x.foto) }),
};
export async function onRequestPost({ request, env }) {
  let g; try { g = await request.json(); } catch { return json({ ok: false, hata: "Biçim hatası" }, 400); }
  const f = ALANLAR[g.bolum];
  if (!f || !Array.isArray(g.liste)) return json({ ok: false, hata: "Bölüm bulunamadı." }, 400);
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil." }, 503);
  const liste = g.liste.slice(0, 500).map(f).filter((x) => x.yil || x.baslik || x.eski || x.ad);
  try {
    await kaydet(env, async () => {
      const D = await jsonOku(env, "data/sehir.json", {});
      const eski = D[g.bolum] || [];
      // carsi gibi ek alanları olan maddelerde bilinmeyen alanlar korunur
      D[g.bolum] = liste.map((x, i) => Object.assign({}, eski.find((e) => (e.yil || e.eski || e.ad) === (x.yil || x.eski || x.ad) && (e.baslik || e.yeni || "") === (x.baslik || x.yeni || "")) || {}, x));
      return { mesaj: `Şehrin hafızası: ${g.bolum} güncellendi (${liste.length} madde)`, dosyalar: [{ yol: "data/sehir.json", icerik: JSON.stringify(D, null, 1) + "\n" }], sonuc: true };
    });
    return json({ ok: true, sayi: liste.length });
  } catch (e) { return json({ ok: false, hata: "Kaydedilemedi: " + e.message }, 500); }
}
