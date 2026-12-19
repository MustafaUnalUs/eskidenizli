// POST /yonetim/api/kaydet  {islemler: [...]} → data/yonetim.json ve data/yonetim-gecmis.json'u tek değişiklikte GitHub'a yazar.
// Site 1-2 dakika içinde yeniden kurulur. İşlem türleri:
//   ("sil" değeri "kalici" ise fotoğraf çöp kutusunda da görünmez)
//   {tur:"foto", no, alan:"a"|"album"|"ek_albumler"|"sil"|"yil"|"mekan"|"dondur"|"kirp", deger, once}
//   {tur:"album", slug, alan:"ad"|"grup"|"aciklama"|"kapak"|"sira", deger, once}
//   {tur:"yeni_album", slug, ad, grup}   {tur:"album_sil", slug}   {tur:"album_geri", slug}
import { jsonOku, kaydet } from "../../../lib/github.js";
const json = (v, durum = 200) => new Response(JSON.stringify(v), { status: durum, headers: { "content-type": "application/json; charset=utf-8" } });
const metin = (s, n) => String(s ?? "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, n);
const slugmu = (s) => /^[a-z0-9-]{1,60}$/.test(s || "");

function uygula(Y, i) {
  Y.foto ||= {}; Y.album ||= {}; Y.yeni_album ||= {}; Y.album_sil ||= [];
  if (i.tur === "foto" && /^\d{4,5}$/.test(i.no)) {
    const d = (Y.foto[i.no] ||= {});
    if (i.alan === "a") d.a = metin(i.deger, 2000);
    else if (i.alan === "album" && slugmu(i.deger)) d.album = i.deger;
    else if (i.alan === "ek_albumler" && Array.isArray(i.deger) && i.deger.every((s) => typeof s === "string" && slugmu(s))) {
      d.ek_albumler = [...new Set(i.deger)];
    }
    else if (i.alan === "sil") { if (i.deger === "kalici") d.sil = "kalici"; else if (i.deger) d.sil = true; else delete d.sil; }
    else if (i.alan === "yil") { const y = parseInt(i.deger, 10); if (y >= 1800 && y <= 2100) d.yil = y; else delete d.yil; }
    else if (i.alan === "mekan") { if (Array.isArray(i.deger)) d.mekan = i.deger.filter(slugmu).slice(0, 20); else delete d.mekan; }
    else if (i.alan === "kirp") {
      const k = Array.isArray(i.deger) && i.deger.length === 4 ? i.deger.map(Number) : null;
      if (k && k.every((v) => v >= 0 && v <= 1) && k[2] > 0.02 && k[3] > 0.02 && k[0] + k[2] <= 1.001 && k[1] + k[3] <= 1.001) d.kirp = k.map((v) => Math.round(v * 10000) / 10000);
      else delete d.kirp;
    }
    else if (i.alan === "dondur") { const r = ((parseInt(i.deger, 10) || 0) % 360 + 360) % 360; if (r) d.dondur = r; else delete d.dondur; }
    else return false;
    if (!Object.keys(d).length) delete Y.foto[i.no];
    return true;
  }
  if (i.tur === "album" && slugmu(i.slug) && ["ad", "grup", "aciklama", "kapak", "sira"].includes(i.alan)) {
    const d = (Y.album[i.slug] ||= {});
    d[i.alan] = i.alan === "sira" ? Number(i.deger) || 0 : metin(i.deger, i.alan === "aciklama" ? 600 : 120);
    return true;
  }
  if (i.tur === "yeni_album" && slugmu(i.slug) && metin(i.ad, 120)) {
    Y.yeni_album[i.slug] = { ad: metin(i.ad, 120), grup: metin(i.grup, 30) || "sehir", aciklama: "" };
    Y.album_sil = Y.album_sil.filter((s) => s !== i.slug);
    return true;
  }
  if (i.tur === "album_sil" && slugmu(i.slug)) { if (!Y.album_sil.includes(i.slug)) Y.album_sil.push(i.slug); return true; }
  if (i.tur === "album_geri" && slugmu(i.slug)) { Y.album_sil = Y.album_sil.filter((s) => s !== i.slug); return true; }
  return false;
}

export async function onRequestPost({ request, env, data }) {
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil; kaydetme kapalı." }, 503);
  let g; try { g = await request.json(); } catch { return json({ ok: false, hata: "Biçim hatası" }, 400); }
  const islemler = (g.islemler || []).slice(0, 2000);
  if (!islemler.length) return json({ ok: false, hata: "Kaydedilecek değişiklik yok." }, 400);
  try {
    const sonuc = await kaydet(env, async () => {
      const Y = await jsonOku(env, "data/yonetim.json", {});
      const G = await jsonOku(env, "data/yonetim-gecmis.json", []);
      const uygulanan = islemler.filter((i) => uygula(Y, i));
      const kayit = { zaman: new Date().toISOString(), kim: data.kim, aciklama: metin(g.aciklama, 200), islemler: uygulanan };
      return { sonuc: uygulanan.length, mesaj: `Yönetim paneli: ${uygulanan.length} değişiklik${kayit.aciklama ? " (" + kayit.aciklama + ")" : ""}`,
        dosyalar: [{ yol: "data/yonetim.json", icerik: JSON.stringify(Y, null, 1) + "\n" },
                   { yol: "data/yonetim-gecmis.json", icerik: JSON.stringify([kayit, ...G].slice(0, 300), null, 1) + "\n" }] };
    });
    return json({ ok: true, sayi: sonuc });
  } catch (e) { return json({ ok: false, hata: "Kaydedilemedi: " + e.message }, 500); }
}
