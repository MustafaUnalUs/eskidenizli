// GET  /yonetim/api/bilgiler → bekleyen okur bilgileri
// POST /yonetim/api/bilgiler {islem:"onay", id, metin, gonderen, aciklamaYap, fid} → data/bilgiler-onay.json'a (ve istenirse açıklamaya) işler
// POST /yonetim/api/bilgiler {islem:"sil", id}
import { jsonOku, kaydet } from "../../../lib/github.js";
const json = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8" } });
const kirp = (s, n) => String(s || "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, n);
const bugun = () => new Date(Date.now() + 3 * 3600e3).toISOString().slice(0, 10);

export async function onRequestGet({ env }) {
  if (!env.GELEN) return json([]);
  const l = await env.GELEN.list({ prefix: "b:", limit: 500 });
  const hepsi = (await Promise.all(l.keys.map((k) => env.GELEN.get(k.name, "json")))).filter(Boolean).sort((a, b) => b.id.localeCompare(a.id));
  return json(hepsi);
}

export async function onRequestPost({ request, env, data }) {
  const g = await request.json();
  const k = await env.GELEN.get(`b:${g.id}`, "json");
  if (!k) return json({ ok: false, hata: "Bulunamadı" }, 404);
  if (g.islem === "sil") { await env.GELEN.delete(`b:${g.id}`); return json({ ok: true }); }
  if (g.islem !== "onay") return json({ ok: false }, 400);
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil; onay kapalı." }, 503);
  const metin = kirp(g.metin, 2000), gonderen = kirp(g.gonderen, 120);
  if (!metin) return json({ ok: false, hata: "Metin boş olamaz." }, 400);
  try {
    await kaydet(env, async () => {
      const B = await jsonOku(env, "data/bilgiler-onay.json", []);
      B.push({ no: k.no, id: kirp(g.fid, 80), metin, gonderen, tarih: bugun() });
      const dosyalar = [{ yol: "data/bilgiler-onay.json", icerik: JSON.stringify(B, null, 1) + "\n" }];
      if (g.aciklamaYap) {  // açıklaması olmayan fotoğrafta bilgi açıklama olarak da yazılsın
        const Y = await jsonOku(env, "data/yonetim.json", {});
        const G = await jsonOku(env, "data/yonetim-gecmis.json", []);
        Y.foto ||= {}; const once = (Y.foto[k.no] || {}).a ?? "";
        (Y.foto[k.no] ||= {}).a = metin;
        G.unshift({ zaman: new Date().toISOString(), kim: data.kim, aciklama: "okur bilgisi açıklama yapıldı", islemler: [{ tur: "foto", no: k.no, alan: "a", deger: metin, once }] });
        dosyalar.push({ yol: "data/yonetim.json", icerik: JSON.stringify(Y, null, 1) + "\n" }, { yol: "data/yonetim-gecmis.json", icerik: JSON.stringify(G.slice(0, 300), null, 1) + "\n" });
      }
      return { mesaj: `Okur bilgisi eklendi: No. ${k.no}${gonderen ? " (" + gonderen + ")" : ""}`, dosyalar, sonuc: true };
    });
    await env.GELEN.delete(`b:${g.id}`);
    return json({ ok: true });
  } catch (e) { return json({ ok: false, hata: "Kaydedilemedi: " + e.message }, 500); }
}
