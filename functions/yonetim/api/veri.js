// Panelin küçük veri dosyaları: mekânlar, eski ve yeni, katkıda bulunanlar, araştırma okumaları (bütün dosya, sürüm denetimiyle);
// vekiller (tek kayıt düzeltme), kopyalar (birleştirme, "farklı" işareti).
// GET  /yonetim/api/veri?dosya=mekanlar          → {ok, veri, sha}
// POST /yonetim/api/veri {dosya, veri, sha}       → dosyanın tamamı (yalnız DOSYA'dakiler); arada değiştiyse reddedilir
// POST /yonetim/api/veri {islem:"vekil", sira, eski, yeni}   → bir vekil kaydının alanlarını düzeltir
// POST /yonetim/api/veri {islem:"birlestir", kaldir, tut}    → iki kopyadan birini ötekine bağlar (data/tekrarlar.json)
// POST /yonetim/api/veri {islem:"farkli", x, y}              → "bunlar kopya değil" (data/benzer-farkli.json)
import { gh, jsonOku, kaydet, DAL } from "../../../lib/github.js";
const json = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8" } });
const metin = (s, n) => typeof s === "string" && s.length <= n && !/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/.test(s);
const no4 = (s) => typeof s === "string" && /^\d{4,5}$/.test(s);
const coz = (b64) => new TextDecoder().decode(Uint8Array.from(atob(b64.replace(/\n/g, "")), (c) => c.charCodeAt(0)));
// Python json.dumps(ensure_ascii=False) tek satır biçimi: {"a": 1, "b": [2, 3]}
const tekSatir = (v) => Array.isArray(v) ? "[" + v.map(tekSatir).join(", ") + "]"
  : v && typeof v === "object" ? "{" + Object.entries(v).map(([k, x]) => JSON.stringify(k) + ": " + tekSatir(x)).join(", ") + "}" : JSON.stringify(v);
const girinti = (v, satirSonu) => JSON.stringify(v, null, 1) + (satirSonu ? "\n" : "");

// her dosya: yolu, biçimi (sitedeki dosyayla aynı) ve denetimi (hata metni ya da null)
const DOSYA = {
  mekanlar: {
    yol: "data/mekanlar.json", ad: "Mekânlar",
    bicim: (v) => "[\n" + v.map((m) => "  " + tekSatir(m)).join(",\n") + "\n]\n",
    denetle: (v) => {
      if (!Array.isArray(v) || !v.length) return "Liste boş olamaz.";
      const slug = new Set();
      for (const m of v) {
        if (!m || typeof m !== "object") return "Bozuk kayıt.";
        for (const k of Object.keys(m)) if (!["slug", "ad", "tur", "ara", "not", "konum", "album"].includes(k)) return `Bilinmeyen alan: ${k}`;
        if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(m.slug || "") || slug.has(m.slug)) return `Adres (slug) geçersiz ya da iki kez var: ${m.slug}`;
        slug.add(m.slug);
        if (!metin(m.ad, 80) || !m.ad.trim()) return `Adı boş: ${m.slug}`;
        if (!["sehir", "ilce", "antik"].includes(m.tur)) return `Türü geçersiz: ${m.ad}`;
        if (!Array.isArray(m.ara) || !m.ara.length || !m.ara.every((x) => metin(x, 60) && x.trim().length >= 3)) return `Arama kelimeleri (en az bir, her biri en az 3 harf): ${m.ad}`;
        if (m.not !== undefined && !metin(m.not, 400)) return `Not çok uzun: ${m.ad}`;
        if (m.konum !== undefined && !(Array.isArray(m.konum) && m.konum.length === 2 && m.konum[0] > 35 && m.konum[0] < 40 && m.konum[1] > 27 && m.konum[1] < 31)) return `Konum Denizli çevresinde değil: ${m.ad}`;
        if (m.album !== undefined && !/^[a-z0-9-]+$/.test(m.album)) return `Albüm geçersiz: ${m.ad}`;
      }
      return null;
    },
  },
  "eski-yeni": {
    yol: "data/eski-yeni.json", ad: "Eski ve yeni",
    bicim: (v) => girinti(v, false),
    denetle: (v) => {
      if (!Array.isArray(v)) return "Liste olmalı.";
      const id = new Set();
      for (const c of v) {
        if (!c || !/^[\w-]{3,40}$/.test(c.id || "") || id.has(c.id)) return `Fotoğraf kimliği geçersiz ya da iki kez var: ${c && c.id}`;
        id.add(c.id);
        for (const k of Object.keys(c)) if (!["id", "baslik", "w", "h", "bolme", "eski"].includes(k)) return `Bilinmeyen alan: ${k}`;
        if (!metin(c.baslik, 160) || !c.baslik.trim()) return "Başlık boş olamaz.";
        if (c.bolme !== undefined && !["yan", "ust"].includes(c.bolme)) return "Bölme yönü geçersiz.";
        if (c.eski !== undefined && !["sol", "sag", "ust", "alt"].includes(c.eski)) return "Eski tarafı geçersiz.";
        if ((c.w !== undefined || c.h !== undefined) && !(Number.isInteger(c.w) && Number.isInteger(c.h))) return "Boyut geçersiz.";
      }
      return null;
    },
  },
  "katki-ek": {
    yol: "data/katki-ek.json", ad: "Katkıda bulunanlar",
    bicim: (v) => girinti(v, true),
    denetle: (v) => {
      if (!v || typeof v !== "object" || Array.isArray(v)) return "Bozuk veri.";
      for (const k of ["adlar", "moderatorler"]) if (!Array.isArray(v[k]) || !v[k].every((x) => metin(x, 80) && x.trim())) return `Liste bozuk: ${k}`;
      for (const k of Object.keys(v)) if (!["_not", "adlar", "moderatorler"].includes(k)) return `Bilinmeyen alan: ${k}`;
      return null;
    },
  },
  "arastirma-okumalar": {
    yol: "data/arastirma-okumalar.json", ad: "Araştırma okumaları",
    bicim: (v) => girinti(v, true),
    denetle: (v) => {
      if (!Array.isArray(v)) return "Liste olmalı.";
      for (const g of v) {
        if (!g || !metin(g.baslik, 120) || !Array.isArray(g.baglantilar)) return "Grup bozuk.";
        for (const b of g.baglantilar) if (!metin(b.ad, 200) || !b.ad.trim() || !/^(https?:\/\/|\/)[^\s"<>]+$/.test(b.adres || "")) return `Bağlantı geçersiz: ${b && b.ad}`;
      }
      return null;
    },
  },
};
const VEKIL_ALAN = ["ad", "parti", "donem", "dogum_yeri", "dogum_yili", "olum", "ozgecmis"];

async function gitSha(metin) {  // kaydedilen dosyanın yeni sürüm kimliği (git blob sha1)
  const b = new TextEncoder().encode(metin), bas = new TextEncoder().encode(`blob ${b.length}\0`);
  const t = new Uint8Array(bas.length + b.length); t.set(bas); t.set(b, bas.length);
  return [...new Uint8Array(await crypto.subtle.digest("SHA-1", t))].map((x) => x.toString(16).padStart(2, "0")).join("");
}
async function oku(env, yol) {
  const d = await gh(env, `/contents/${yol}?ref=${DAL}`, { bos404: true });
  return d ? { sha: d.sha, veri: JSON.parse(coz(d.content)) } : null;
}
async function gecmisEk(env, kim, aciklama, islemler) {
  const G = await jsonOku(env, "data/yonetim-gecmis.json", []);
  G.unshift({ zaman: new Date().toISOString(), kim, aciklama, islemler });
  return { yol: "data/yonetim-gecmis.json", icerik: JSON.stringify(G.slice(0, 300), null, 1) + "\n" };
}

export async function onRequestGet({ env, request }) {
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil." }, 503);
  const ad = new URL(request.url).searchParams.get("dosya");
  const yol = DOSYA[ad] ? DOSYA[ad].yol : { vekiller: "data/vekiller.json", tekrarlar: "data/tekrarlar.json", "benzer-farkli": "data/benzer-farkli.json" }[ad];
  if (!yol) return json({ ok: false, hata: "Bilinmeyen dosya." }, 400);
  try { const d = await oku(env, yol); return json(d ? { ok: true, ...d } : { ok: true, veri: null, sha: null }); }
  catch (e) { return json({ ok: false, hata: "Okunamadı: " + e.message }, 500); }
}

export async function onRequestPost({ env, request, data }) {
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil." }, 503);
  const g = await request.json().catch(() => ({}));
  try {
    // bütün dosya (küçük dosyalar)
    if (g.dosya) {
      const D = DOSYA[g.dosya]; if (!D) return json({ ok: false, hata: "Bu dosya panelden değiştirilemez." }, 400);
      const hata = D.denetle(g.veri); if (hata) return json({ ok: false, hata }, 400);
      const icerik = D.bicim(g.veri);
      if (icerik.length > 400000) return json({ ok: false, hata: "Dosya çok büyük." }, 400);
      const sonuc = await kaydet(env, async () => {
        const simdi = await oku(env, D.yol);
        if (simdi && simdi.sha !== g.sha) return { bos: true, sonuc: { ok: false, hata: "Bu liste siz açtıktan sonra başka yerde değişmiş. Sayfayı yenileyip yeniden deneyin." } };
        if (simdi && JSON.stringify(simdi.veri) === JSON.stringify(g.veri)) return { bos: true, sonuc: { ok: true, degismedi: true, sha: simdi.sha } };
        return { mesaj: `Yönetim paneli: ${D.ad} güncellendi`, sonuc: { ok: true, sha: await gitSha(icerik) },
          dosyalar: [{ yol: D.yol, icerik }, await gecmisEk(env, data.kim, `${D.ad} güncellendi`, [{ tur: "veri", alan: g.dosya, deger: D.ad, once: "" }])] };
      });
      return json(sonuc, sonuc.ok ? 200 : 409);
    }
    if (g.islem === "vekil") {
      const sira = Number(g.sira);
      if (!Number.isInteger(sira) || !g.yeni || typeof g.yeni !== "object") return json({ ok: false, hata: "Eksik bilgi." }, 400);
      for (const k of VEKIL_ALAN) if (g.yeni[k] !== undefined && !metin(g.yeni[k], k === "ozgecmis" ? 4000 : 200)) return json({ ok: false, hata: `Alan geçersiz: ${k}` }, 400);
      if (!String(g.yeni.ad || "").trim()) return json({ ok: false, hata: "Ad boş olamaz." }, 400);
      const sonuc = await kaydet(env, async () => {
        const V = (await oku(env, "data/vekiller.json")).veri;
        const i = V.findIndex((v) => v.sira === sira);
        if (i < 0) return { bos: true, sonuc: { ok: false, hata: "Kayıt bulunamadı." } };
        if (VEKIL_ALAN.some((k) => (V[i][k] ?? "") !== (g.eski || {})[k] && (g.eski || {})[k] !== undefined)) return { bos: true, sonuc: { ok: false, hata: "Bu kayıt siz açtıktan sonra değişmiş; sayfayı yenileyin." } };
        const once = V[i].ad;
        for (const k of VEKIL_ALAN) if (g.yeni[k] !== undefined) V[i][k] = g.yeni[k].trim();
        return { mesaj: `Yönetim paneli: vekil kaydı düzeltildi (${V[i].ad})`, sonuc: { ok: true, kayit: V[i] },
          dosyalar: [{ yol: "data/vekiller.json", icerik: girinti(V, false) }, await gecmisEk(env, data.kim, "Vekil kaydı düzeltildi", [{ tur: "vekil", alan: "duzenle", no: String(sira), deger: V[i].ad, once }])] };
      });
      return json(sonuc, sonuc.ok ? 200 : 409);
    }
    if (g.islem === "birlestir") {
      const { kaldir, tut } = g;
      if (!no4(kaldir) || !no4(tut) || kaldir === tut) return json({ ok: false, hata: "Numaralar geçersiz." }, 400);
      const sonuc = await kaydet(env, async () => {
        const T = (await oku(env, "data/tekrarlar.json") || { veri: {} }).veri;
        let hedef = tut; const gorulen = new Set([kaldir]);
        while (T[hedef]) { if (gorulen.has(hedef)) return { bos: true, sonuc: { ok: false, hata: "Bu birleştirme döngü oluşturur." } }; gorulen.add(hedef); hedef = T[hedef]; }
        if (hedef === kaldir) return { bos: true, sonuc: { ok: false, hata: "Bu birleştirme döngü oluşturur." } };
        if (T[kaldir] === hedef) return { bos: true, sonuc: { ok: true, degismedi: true } };
        T[kaldir] = hedef;
        for (const k of Object.keys(T)) if (T[k] === kaldir) T[k] = hedef;  // kaldırılana bağlı olanlar da tutulana gider
        const S = Object.fromEntries(Object.entries(T).sort(([a], [b]) => a.localeCompare(b)));
        const icerik = "{\n" + Object.entries(S).map(([k, v]) => `${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(",\n") + "\n}";
        return { mesaj: `Yönetim paneli: No. ${kaldir}, No. ${hedef} ile birleştirildi`, sonuc: { ok: true, tut: hedef },
          dosyalar: [{ yol: "data/tekrarlar.json", icerik }, await gecmisEk(env, data.kim, `No. ${kaldir} → No. ${hedef} birleştirildi`, [{ tur: "kopya", alan: "birlestir", no: kaldir, deger: hedef, once: "" }])] };
      });
      return json(sonuc, sonuc.ok ? 200 : 409);
    }
    if (g.islem === "farkli") {
      if (!no4(g.x) || !no4(g.y)) return json({ ok: false, hata: "Numaralar geçersiz." }, 400);
      const sonuc = await kaydet(env, async () => {
        const F = (await oku(env, "data/benzer-farkli.json") || { veri: [] }).veri;
        if (F.some(([a, b]) => (a === g.x && b === g.y) || (a === g.y && b === g.x))) return { bos: true, sonuc: { ok: true, degismedi: true } };
        F.push([g.x, g.y]);
        return { mesaj: `Yönetim paneli: No. ${g.x} ve No. ${g.y} kopya değil`, sonuc: { ok: true },
          dosyalar: [{ yol: "data/benzer-farkli.json", icerik: "[" + F.map(([a, b]) => `[${JSON.stringify(a)}, ${JSON.stringify(b)}]`).join(", ") + "]" }] };
      });
      return json(sonuc);
    }
  } catch (e) { return json({ ok: false, hata: "Kaydedilemedi: " + e.message }, 500); }
  return json({ ok: false, hata: "Bilinmeyen işlem." }, 400);
}
