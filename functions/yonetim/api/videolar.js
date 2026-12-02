// POST /yonetim/api/videolar → data/videolar.json
//   {islem:"ekle", youtube, baslik, aciklama}   {islem:"duzenle", youtube, baslik, aciklama}   {islem:"sil", youtube}
import { jsonOku, kaydet } from "../../../lib/github.js";
const json = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8" } });
const k = (s, n) => String(s ?? "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, n);
const bugun = () => new Date(Date.now() + 3 * 3600e3).toISOString().slice(0, 10);
export async function onRequestPost({ request, env }) {
  let g; try { g = await request.json(); } catch { return json({ ok: false, hata: "Biçim hatası" }, 400); }
  const yt = String(g.youtube || "");
  if (!/^[A-Za-z0-9_-]{11}$/.test(yt) || !["ekle", "duzenle", "sil"].includes(g.islem)) return json({ ok: false, hata: "Geçersiz video." }, 400);
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil." }, 503);
  try {
    let mesaj = "";
    await kaydet(env, async () => {
      const L = await jsonOku(env, "data/videolar.json", []);
      const i = L.findIndex((v) => v.youtube === yt && !v.tekrar_of);
      if (g.islem === "ekle") {
        if (i >= 0) throw new Error("Bu video zaten listede.");
        L.unshift({ id: "yt-" + yt, baslik: k(g.baslik, 200) || "Başlıksız video", aciklama: k(g.aciklama, 3000), tarih: bugun(), youtube: yt });
        mesaj = `Video eklendi: ${k(g.baslik, 80)}`;
      } else {
        if (i < 0) throw new Error("Video bulunamadı.");
        if (g.islem === "sil") { const ad = L[i].baslik; L.splice(i, 1); for (let j = L.length - 1; j >= 0; j--) if (L[j].youtube === yt) L.splice(j, 1); mesaj = `Video kaldırıldı: ${ad}`; }
        else { L[i].baslik = k(g.baslik, 200) || L[i].baslik; L[i].aciklama = k(g.aciklama, 3000); mesaj = `Video düzenlendi: ${L[i].baslik}`; }
      }
      return { mesaj, dosyalar: [{ yol: "data/videolar.json", icerik: JSON.stringify(L, null, 1) + "\n" }], sonuc: true };
    });
    return json({ ok: true });
  } catch (e) { return json({ ok: false, hata: e.message }, 400); }
}
