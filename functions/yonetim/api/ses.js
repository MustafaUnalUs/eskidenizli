// POST /yonetim/api/ses (multipart): no, ses (dosya), kisi, not → medya/ses/<no>-<zaman>.<uz> ve data/sesler.json'a tek değişiklikte yazar.
// POST /yonetim/api/ses (json) {islem:"sil", dosya} → kaydı listeden çıkarır (dosya git geçmişinde kalır).
// Fotoğrafın sayfasında "Sesli hatıra" olarak çalınır. Cloudflare dosya sınırı yüzünden en fazla 20 MB.
import { gh, b64, jsonOku, kaydet } from "../../../lib/github.js";
const json = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8" } });
const kirp = (s, n) => String(s || "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, n);
const bugun = () => new Date(Date.now() + 3 * 3600e3).toISOString().slice(0, 10);
const UZ = { "audio/mpeg": "mp3", "audio/mp3": "mp3", "audio/mp4": "m4a", "audio/x-m4a": "m4a", "audio/aac": "m4a", "audio/ogg": "ogg", "audio/opus": "ogg", "audio/webm": "webm", "audio/wav": "wav", "audio/x-wav": "wav" };

export async function onRequestPost({ request, env }) {
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil." }, 503);
  if ((request.headers.get("content-type") || "").includes("application/json")) {
    const g = await request.json();
    if (g.islem !== "sil") return json({ ok: false }, 400);
    await kaydet(env, async () => {
      const S = (await jsonOku(env, "data/sesler.json", [])).filter((x) => x.dosya !== g.dosya);
      return { mesaj: "Sesli hatıra kaldırıldı", sonuc: true, dosyalar: [{ yol: "data/sesler.json", icerik: JSON.stringify(S, null, 1) + "\n" }] };
    });
    return json({ ok: true });
  }
  const form = await request.formData();
  const no = kirp(form.get("no"), 6), f = form.get("ses");
  if (!/^\d{4,5}$/.test(no) || !f || typeof f !== "object") return json({ ok: false, hata: "Fotoğraf numarası ya da ses dosyası eksik." }, 400);
  const uz = UZ[f.type] || (/\.(mp3|m4a|ogg|opus|wav|webm|aac)$/i.exec(f.name || "") || [])[1]?.toLowerCase().replace("opus", "ogg").replace("aac", "m4a");
  if (!uz) return json({ ok: false, hata: "Bu dosya türü desteklenmiyor (mp3, m4a, ogg/opus, wav)." }, 400);
  if (f.size > 20 * 1024 * 1024) return json({ ok: false, hata: "Ses dosyası 20 MB'tan büyük; kısaltıp yeniden deneyin." }, 400);
  const dosya = `medya/ses/${no}-${new Date().toISOString().replace(/[-:T]/g, "").slice(0, 14)}.${uz}`;
  const blob = await gh(env, "/git/blobs", { method: "POST", body: JSON.stringify({ content: b64(await f.arrayBuffer()), encoding: "base64" }) });
  try {
    await kaydet(env, async () => {
      const S = await jsonOku(env, "data/sesler.json", []);
      S.push({ no, dosya, kisi: kirp(form.get("kisi"), 120), not: kirp(form.get("not"), 600), tarih: bugun() });
      return { mesaj: `Sesli hatıra eklendi: No. ${no}`, sonuc: true,
        dosyalar: [{ yol: dosya, sha: blob.sha }, { yol: "data/sesler.json", icerik: JSON.stringify(S, null, 1) + "\n" }] };
    });
    return json({ ok: true, dosya });
  } catch (e) { return json({ ok: false, hata: "Kaydedilemedi: " + e.message }, 500); }
}
