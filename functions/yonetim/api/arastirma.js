// Araştırma dosyaları (data/arastirma/<ad>.md): panelden okuma, düzenleme, yeni dosya.
// GET  /yonetim/api/arastirma            → [{ad, sha}] dosya listesi
// GET  /yonetim/api/arastirma?ad=caybasi → {ad, sha, metin}
// POST /yonetim/api/arastirma {ad, metin, sha}        → kaydet; sha, okunan sürüm: arada başkası değiştirdiyse reddedilir
// POST /yonetim/api/arastirma {ad, metin, yeni: true} → yeni dosya; aynı adda dosya varsa reddedilir
// Silme yok: yayından kaldırmak için dosyaya "taslak: evet" satırı eklenir.
import { gh, jsonOku, kaydet, DAL } from "../../../lib/github.js";
const json = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8" } });
const KLASOR = "data/arastirma";
const adGecerli = (ad) => /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(ad) && ad.length >= 2 && ad.length <= 60;
const coz = (b64) => new TextDecoder().decode(Uint8Array.from(atob(b64.replace(/\n/g, "")), (c) => c.charCodeAt(0)));

// git'in dosya kimliği (blob sha1): kaydettikten sonra GitHub'a yeniden sormadan yeni sürümü bilmek için
async function gitSha(metin) {
  const b = new TextEncoder().encode(metin), bas = new TextEncoder().encode(`blob ${b.length}\0`);
  const t = new Uint8Array(bas.length + b.length); t.set(bas); t.set(b, bas.length);
  return [...new Uint8Array(await crypto.subtle.digest("SHA-1", t))].map((x) => x.toString(16).padStart(2, "0")).join("");
}

async function dosyaOku(env, ad) {
  const d = await gh(env, `/contents/${KLASOR}/${ad}.md?ref=${DAL}`, { bos404: true });
  return d ? { sha: d.sha, metin: coz(d.content) } : null;
}

export async function onRequestGet({ env, request }) {
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil." }, 503);
  const ad = new URL(request.url).searchParams.get("ad");
  try {
    if (ad) {
      if (!adGecerli(ad)) return json({ ok: false, hata: "Geçersiz ad." }, 400);
      const d = await dosyaOku(env, ad);
      return d ? json({ ok: true, ad, ...d }) : json({ ok: false, hata: "Dosya bulunamadı." }, 404);
    }
    const L = (await gh(env, `/contents/${KLASOR}?ref=${DAL}`, { bos404: true })) || [];
    return json({ ok: true, liste: L.filter((x) => x.type === "file" && x.name.endsWith(".md")).map((x) => ({ ad: x.name.slice(0, -3), sha: x.sha })) });
  } catch (e) { return json({ ok: false, hata: "Okunamadı: " + e.message }, 500); }
}

export async function onRequestPost({ env, request, data }) {
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil." }, 503);
  const g = await request.json();
  const ad = String(g.ad || ""), yeni = !!g.yeni;
  let metin = String(g.metin || "").replace(/\r\n/g, "\n").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "");
  if (!adGecerli(ad)) return json({ ok: false, hata: "Dosya adı yalnız küçük harf, rakam ve tire olabilir (örn. eski-hamamlar)." }, 400);
  if (!/^baslik:\s*\S/m.test(metin.split("\n---\n")[0]) || !metin.includes("\n---\n")) return json({ ok: false, hata: "Dosyanın başında “baslik:” satırı ve altında “---” satırı olmalı." }, 400);
  if (metin.length > 300000) return json({ ok: false, hata: "Dosya çok uzun." }, 400);
  // HTML bloklarına izin var, ama betik ve olay kodlarına değil
  if (/<\s*(script|iframe|object|embed|style)\b|\son[a-z]+\s*=|javascript:/i.test(metin)) return json({ ok: false, hata: "Metinde izin verilmeyen HTML var (script, iframe, on…= ya da javascript:)." }, 400);
  if (!metin.endsWith("\n")) metin += "\n";
  try {
    const sonuc = await kaydet(env, async () => {
      const simdi = await dosyaOku(env, ad);
      if (yeni && simdi) return { bos: true, sonuc: { ok: false, hata: "Bu adla bir dosya zaten var; başka bir ad seçin." } };
      if (!yeni && !simdi) return { bos: true, sonuc: { ok: false, hata: "Dosya bulunamadı." } };
      if (!yeni && simdi.sha !== g.sha) return { bos: true, sonuc: { ok: false, hata: "Bu dosya siz açtıktan sonra başka yerde değişmiş. Metninizi kopyalayın, dosyayı yeniden açın." } };
      if (!yeni && simdi.metin === metin) return { bos: true, sonuc: { ok: true, degismedi: true, sha: simdi.sha } };
      const baslik = (metin.match(/^baslik:\s*(.+)$/m) || [])[1] || ad;
      const G = await jsonOku(env, "data/yonetim-gecmis.json", []);
      G.unshift({ zaman: new Date().toISOString(), kim: data.kim, aciklama: `Araştırma dosyası ${yeni ? "eklendi" : "düzenlendi"}`,
        islemler: [{ tur: "arastirma", alan: yeni ? "ekle" : "duzenle", no: ad, deger: baslik.slice(0, 120), once: "" }] });
      return { mesaj: `Araştırma dosyası ${yeni ? "eklendi" : "düzenlendi"}: ${baslik.slice(0, 80)}`, sonuc: { ok: true },
        dosyalar: [{ yol: `${KLASOR}/${ad}.md`, icerik: metin }, { yol: "data/yonetim-gecmis.json", icerik: JSON.stringify(G.slice(0, 300), null, 1) + "\n" }] };
    });
    if (!sonuc.ok) return json(sonuc, 409);
    if (sonuc.degismedi) return json(sonuc);
    return json({ ok: true, sha: await gitSha(metin) });
  } catch (e) { return json({ ok: false, hata: "Kaydedilemedi: " + e.message }, 500); }
}
