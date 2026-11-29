// POST /yonetim/api/yukle (multipart): foto (birden çok), a_<sıra> (açıklama), album, gonderen.
// Fotoğraflar gelen/ klasörüne, kayıtları data/gelen-onay.json'a tek değişiklikte yazılır; derlemede filigranlanıp albüme girer.
import { gh, b64, jsonOku, kaydet } from "../../../lib/github.js";
const json = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8" } });
const kirp = (s, n) => String(s || "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, n);
const bugun = () => new Date(Date.now() + 3 * 3600e3).toISOString().slice(0, 10);

export async function onRequestPost({ request, env }) {
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil; yükleme kapalı." }, 503);
  const form = await request.formData();
  const fotolar = form.getAll("foto").filter((f) => f && typeof f === "object" && f.size > 0 && /^image\/(jpeg|png|webp)$/.test(f.type));
  if (!fotolar.length || fotolar.length > 20) return json({ ok: false, hata: "1 ile 20 arasında fotoğraf seçin." }, 400);
  const album = (kirp(form.get("album"), 60).match(/^[a-z0-9-]+$/) || ["okurlardan"])[0];
  const gonderen = kirp(form.get("gonderen"), 120);
  const kimlik = new Date().toISOString().replace(/[-:T]/g, "").slice(0, 14);
  const hazir = [];
  for (let i = 0; i < fotolar.length; i++) {
    const f = fotolar[i], uz = f.type === "image/png" ? "png" : f.type === "image/webp" ? "webp" : "jpg";
    const blob = await gh(env, "/git/blobs", { method: "POST", body: JSON.stringify({ content: b64(await f.arrayBuffer()), encoding: "base64" }) });
    const a = kirp(form.get(`a_${i}`), 2000);
    hazir.push({ id: `yukle-${kimlik}-${i}`, uz, sha: blob.sha, a: a + (gonderen && a && !a.includes(gonderen) ? ` Gönderen: ${gonderen}` : "") });
  }
  try {
    const yeni = await kaydet(env, async () => {
      const liste = await jsonOku(env, "data/gelen-onay.json", []);
      let son = 0; try { son = (await (await env.ASSETS.fetch(new URL("/veri/son.json", request.url))).json()).no; } catch { /* yok */ }
      let no = Math.max(son || 0, ...liste.map((r) => +r.no).filter(Number.isFinite), 0);
      const kayitlar = hazir.map((h) => ({ id: h.id, kaynak: `gelen/${h.id}.${h.uz}`, album, a: h.a, t: Math.floor(Date.now() / 1000),
        no: String(++no).padStart(4, "0"), tarih: bugun(), gonderen }));
      return { mesaj: `Panelden ${kayitlar.length} fotoğraf yüklendi (No. ${kayitlar.map((r) => r.no).join(", ")})`, sonuc: kayitlar,
        dosyalar: hazir.map((h) => ({ yol: `gelen/${h.id}.${h.uz}`, sha: h.sha })).concat([{ yol: "data/gelen-onay.json", icerik: JSON.stringify(liste.concat(kayitlar), null, 1) + "\n" }]) };
    });
    return json({ ok: true, nolar: yeni.map((r) => r.no) });
  } catch (e) { return json({ ok: false, hata: "Yüklenemedi: " + e.message }, 500); }
}
