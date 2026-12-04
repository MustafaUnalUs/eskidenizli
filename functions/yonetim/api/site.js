// Panelin "Site" sekmesi.
// GET  /yonetim/api/site?yayin=1   → main dalındaki son değişiklikler ve Cloudflare'de yayına alınma sonuçları (GitHub check-runs)
// GET  /yonetim/api/site?duyuru=1  → "Yeni eklenenler" duyuruları (data/degisiklikler.json)
// POST /yonetim/api/site {islem:"duyuru_ekle", baslik, yol, metin} | {islem:"duyuru_sil", tarih, baslik}
// GET  /yonetim/api/site?sehit=1   → Şehit Bilgi Kapısı kayıtları (data/sehitler.json)
// POST /yonetim/api/site {islem:"sehit_duzenle", eski:[…], yeni:[…]} | {islem:"sehit_ekle", yeni:[…]}
import { gh, jsonOku, kaydet, DAL } from "../../../lib/github.js";
const json = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8" } });
const kirp = (s, n) => String(s ?? "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, n);
const bugun = () => new Date(Date.now() + 3 * 3600e3).toISOString().slice(0, 10);
const gecmis = async (env, kim, aciklama, islemler) => {
  const G = await jsonOku(env, "data/yonetim-gecmis.json", []);
  G.unshift({ zaman: new Date().toISOString(), kim, aciklama, islemler });
  return { yol: "data/yonetim-gecmis.json", icerik: JSON.stringify(G.slice(0, 300), null, 1) + "\n" };
};

export async function onRequestGet({ env, request }) {
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil." }, 503);
  const q = new URL(request.url).searchParams;
  try {
    if (q.get("yayin")) {
      const C = await gh(env, `/commits?sha=${DAL}&per_page=12`);
      const liste = await Promise.all(C.map(async (c) => {
        let durum = "bilinmiyor", adres = null;
        try {
          const r = await gh(env, `/commits/${c.sha}/check-runs?per_page=20`);
          const k = (r.check_runs || []).find((x) => /cloudflare/i.test(x.app?.slug || x.name || ""));
          if (k) { durum = k.status === "completed" ? (k.conclusion === "success" ? "basarili" : "hata") : "suruyor"; adres = k.details_url || k.html_url; }
          else durum = "yok";
        } catch (e) { durum = /403/.test(e.message) ? "izin_yok" : "bilinmiyor"; }
        return { sha: c.sha.slice(0, 7), mesaj: c.commit.message.split("\n")[0].slice(0, 140), kim: c.commit.author?.name || "", zaman: c.commit.author?.date, durum, adres };
      }));
      return json({ ok: true, liste });
    }
    if (q.get("duyuru")) return json({ ok: true, liste: (await jsonOku(env, "data/degisiklikler.json", [])).filter((d) => d.tur === "duyuru") });
    if (q.get("sehit")) return json({ ok: true, ...(await jsonOku(env, "data/sehitler.json", { h: [], r: [] })) });
  } catch (e) { return json({ ok: false, hata: "Okunamadı: " + e.message }, 500); }
  return json({ ok: false, hata: "Ne istendiği belli değil." }, 400);
}

export async function onRequestPost({ env, request, data }) {
  const g = await request.json();
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil." }, 503);
  try {
    if (g.islem === "duyuru_ekle") {
      const baslik = kirp(g.baslik, 160), metin = kirp(g.metin, 1500); let yol = kirp(g.yol, 200);
      if (!baslik) return json({ ok: false, hata: "Başlık gerekli." }, 400);
      if (yol && !/^\/(?!\/)[^\s<>"\\]*$/.test(yol)) return json({ ok: false, hata: "Bağlantı sitenin içinden olmalı, / ile başlamalı (örn. /videolar/)." }, 400);
      const kayit = { tarih: bugun(), tur: "duyuru", baslik, yol: yol || "/", metin };
      await kaydet(env, async () => {
        const D = await jsonOku(env, "data/degisiklikler.json", []);
        D.unshift(kayit);
        return { mesaj: `Duyuru eklendi: ${baslik}`, sonuc: true, dosyalar: [{ yol: "data/degisiklikler.json", icerik: JSON.stringify(D, null, 1) + "\n" },
          await gecmis(env, data.kim, "Duyuru eklendi", [{ tur: "duyuru", alan: "ekle", deger: baslik, once: "" }])] };
      });
      return json({ ok: true, kayit });
    }
    if (g.islem === "duyuru_sil") {
      const tarih = String(g.tarih || ""), baslik = String(g.baslik || "");
      const oldu = await kaydet(env, async () => {
        const D = await jsonOku(env, "data/degisiklikler.json", []);
        const i = D.findIndex((d) => d.tur === "duyuru" && d.tarih === tarih && d.baslik === baslik);
        if (i < 0) return { bos: true, sonuc: false };
        D.splice(i, 1);
        return { mesaj: `Duyuru kaldırıldı: ${baslik}`, sonuc: true, dosyalar: [{ yol: "data/degisiklikler.json", icerik: JSON.stringify(D, null, 1) + "\n" },
          await gecmis(env, data.kim, "Duyuru kaldırıldı", [{ tur: "duyuru", alan: "sil", deger: "", once: baslik }])] };
      });
      return oldu ? json({ ok: true }) : json({ ok: false, hata: "Duyuru bulunamadı (başka bir pencerede değişmiş olabilir)." }, 404);
    }
    if (g.islem === "sehit_duzenle" || g.islem === "sehit_ekle") {
      const ekle = g.islem === "sehit_ekle";
      const yeni = Array.isArray(g.yeni) ? g.yeni.map((x) => kirp(x, 300) || "-") : null;
      if (!yeni || !yeni[1] || yeni[1] === "-") return json({ ok: false, hata: "Ad soyad gerekli." }, 400);
      const eski = ekle ? null : JSON.stringify(g.eski || []);
      const sonuc = await kaydet(env, async () => {
        const S = await jsonOku(env, "data/sehitler.json", { h: [], r: [] });
        if (yeni.length !== S.h.length) return { bos: true, sonuc: { hata: "Alan sayısı tutmuyor; sayfayı yenileyin." } };
        let i;
        if (ekle) {
          yeni[0] = String(Math.max(0, ...S.r.map((r) => +r[0]).filter(Number.isFinite)) + 1);
          S.r.push(yeni); i = S.r.length - 1;
        } else {
          i = S.r.findIndex((r) => JSON.stringify(r) === eski);
          if (i < 0) return { bos: true, sonuc: { hata: "Kayıt bulunamadı (başka bir pencerede değişmiş olabilir; listeyi yenileyin)." } };
          yeni[0] = S.r[i][0];  // kimlik değişmez
          S.r[i] = yeni;
        }
        const ne = ekle ? "eklendi" : "düzeltildi";
        return { mesaj: `Şehit kaydı ${ne}: ${yeni[1]} (${yeni[0]})`, sonuc: { ok: true, satir: yeni }, dosyalar: [{ yol: "data/sehitler.json", icerik: JSON.stringify(S) },
          await gecmis(env, data.kim, `Şehit kaydı ${ne}`, [{ tur: "sehit", alan: ekle ? "ekle" : "duzenle", no: yeni[0], deger: yeni[1], once: ekle ? "" : JSON.parse(eski)[1] }])] };
      });
      return sonuc && sonuc.ok ? json(sonuc) : json({ ok: false, hata: (sonuc && sonuc.hata) || "Olmadı." }, 409);
    }
  } catch (e) { return json({ ok: false, hata: "Kaydedilemedi: " + e.message }, 500); }
  return json({ ok: false, hata: "Bilinmeyen işlem." }, 400);
}
