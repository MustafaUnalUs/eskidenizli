// GET  /yonetim/api/bilgiler → bekleyen okur bilgileri
// POST /yonetim/api/bilgiler {islem:"onay", id, metin, gonderen, aciklamaYap, fid} → data/bilgiler-onay.json'a (ve istenirse açıklamaya) işler
// POST /yonetim/api/bilgiler {islem:"sil", id}
// GET  /yonetim/api/bilgiler?yayin=1 → yayındaki (onaylanmış) okur bilgileri: data/bilgiler-onay.json
// POST /yonetim/api/bilgiler {islem:"yayin_duzenle", no, eski, metin, gonderen} | {islem:"yayin_sil", no, eski} → yayındaki bilgiyi düzeltir/kaldırır
import { jsonOku, kaydet } from "../../../lib/github.js";
const json = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8" } });
const kirp = (s, n) => String(s || "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, n);
const FB = "data/fb-bekleyen.json", fbMi = (id) => String(id || "").startsWith("fb-");
const bugun = () => new Date(Date.now() + 3 * 3600e3).toISOString().slice(0, 10);

export async function onRequestGet({ env, request }) {
  const yayin = new URL(request.url).searchParams.get("yayin");
  if (yayin) {
    if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil." }, 503);
    try { return json(await jsonOku(env, yayin === "video" ? "data/video-bilgiler.json" : "data/bilgiler-onay.json", [])); }
    catch (e) { return json({ ok: false, hata: "Okunamadı: " + e.message }, 500); }
  }
  let hepsi = [];
  if (env.GELEN) {
    const l = await env.GELEN.list({ prefix: "b:", limit: 500 });
    hepsi = (await Promise.all(l.keys.map((k) => env.GELEN.get(k.name, "json")))).filter(Boolean).sort((a, b) => b.id.localeCompare(a.id));
  }
  // tools/fb_yorum_cek.py'nin süzüp bıraktığı Facebook yorumları (onay bekler)
  if (env.GITHUB_TOKEN) { try { hepsi = hepsi.concat(await jsonOku(env, FB, [])); } catch { /* okunamazsa yalnız formdan gelenler */ } }
  return json(hepsi);
}

export async function onRequestPost({ request, env, data }) {
  const g = await request.json();
  if (g.islem === "sil" && fbMi(g.id)) {
    if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil." }, 503);
    try {
      await kaydet(env, async () => {
        const K = await jsonOku(env, FB, []), k = K.filter((x) => x.id !== g.id);
        if (k.length === K.length) return { bos: true, sonuc: true };
        return { mesaj: `Facebook yorumu reddedildi (No. ${(K.find((x) => x.id === g.id) || {}).no || "?"})`, sonuc: true, dosyalar: [{ yol: FB, icerik: JSON.stringify(k, null, 1) + "\n" }] };
      });
      return json({ ok: true });
    } catch (e) { return json({ ok: false, hata: "Kaydedilemedi: " + e.message }, 500); }
  }
  if (g.islem === "sil") { await env.GELEN.delete(`b:${g.id}`); return json({ ok: true }); }
  // yayındaki bilgiyi düzelt / kaldır: kayıt fotoğraf numarası + eski metinle bulunur (sıra değişse de doğru kayda yazılır)
  if (g.islem === "yayin_duzenle" || g.islem === "yayin_sil") {
    const sil = g.islem === "yayin_sil", no = String(g.no || ""), eski = String(g.eski || "");
    const metin = kirp(g.metin, 2000), gonderen = kirp(g.gonderen, 120);
    // kaynak "video": data/video-bilgiler.json, kayıt video kimliğiyle (no alanında gelir) bulunur
    const video = g.kaynak === "video", dosya = video ? "data/video-bilgiler.json" : "data/bilgiler-onay.json", anahtar = video ? "video" : "no";
    if (!(video ? /^\d{6,20}$/ : /^\d{4,5}$/).test(no) || !eski || (!sil && !metin)) return json({ ok: false, hata: "Eksik bilgi." }, 400);
    if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil." }, 503);
    try {
      const bulundu = await kaydet(env, async () => {
        const B = await jsonOku(env, dosya, []);
        const i = B.findIndex((b) => b[anahtar] === no && b.metin === eski);
        if (i < 0) return { dosyalar: [], mesaj: "", sonuc: false, bos: true };
        const once = B[i];
        if (sil) B.splice(i, 1); else B[i] = { ...once, metin, gonderen };
        const G = await jsonOku(env, "data/yonetim-gecmis.json", []);
        const ad = video ? `Video ${no}` : `No. ${no}`;
        G.unshift({ zaman: new Date().toISOString(), kim: data.kim, aciklama: `${ad} okur bilgisi ${sil ? "kaldırıldı" : "düzeltildi"}`,
          islemler: [{ tur: video ? "video_bilgi" : "bilgi", no, alan: sil ? "sil" : "metin", deger: sil ? "" : metin, once: once.metin }] });
        return { mesaj: `Okur bilgisi ${sil ? "kaldırıldı" : "düzeltildi"} (${ad})`, sonuc: true, dosyalar: [
          { yol: dosya, icerik: JSON.stringify(B, null, 1) + "\n" },
          { yol: "data/yonetim-gecmis.json", icerik: JSON.stringify(G.slice(0, 300), null, 1) + "\n" }] };
      });
      return bulundu ? json({ ok: true }) : json({ ok: false, hata: "Bilgi bulunamadı (başka bir pencerede değişmiş olabilir; listeyi yenileyin)." }, 404);
    } catch (e) { return json({ ok: false, hata: "Kaydedilemedi: " + e.message }, 500); }
  }
  // elle ekleme: Facebook yorumu, telefonla anlatılan bilgi vb. doğrudan onaylı olarak yazılır
  if (g.islem === "elle") {
    const no = String(g.no || ""), metin = kirp(g.metin, 2000), gonderen = kirp(g.gonderen, 120), fid = kirp(g.fid, 80);
    if (!/^\d{4,5}$/.test(no) || !metin || !fid) return json({ ok: false, hata: "Fotoğraf ve bilgi gerekli." }, 400);
    if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil." }, 503);
    try {
      await kaydet(env, async () => {
        const B = await jsonOku(env, "data/bilgiler-onay.json", []);
        B.push({ no, id: fid, metin, gonderen, tarih: bugun() });
        return { mesaj: `Elle okur bilgisi eklendi (No. ${no})`, dosyalar: [{ yol: "data/bilgiler-onay.json", icerik: JSON.stringify(B, null, 1) + "\n" }], sonuc: true };
      });
      return json({ ok: true });
    } catch (e) { return json({ ok: false, hata: "Kaydedilemedi: " + e.message }, 500); }
  }
  // tek onay ya da toplu onay: hepsi tek değişiklikte GitHub'a yazılır
  const liste = g.islem === "onay_toplu" ? (g.liste || []) : g.islem === "onay" ? [g] : [];
  if (!liste.length) return json({ ok: false, hata: "Onaylanacak bilgi yok." }, 400);
  if (!env.GITHUB_TOKEN) return json({ ok: false, hata: "GITHUB_TOKEN ayarlı değil; onay kapalı." }, 503);
  const hazir = [];
  const fbKuyruk = liste.some((x) => fbMi(x.id)) ? await jsonOku(env, FB, []) : [];
  for (const x of liste.slice(0, 200)) {
    const k = fbMi(x.id) ? fbKuyruk.find((y) => y.id === x.id) : env.GELEN ? await env.GELEN.get(`b:${x.id}`, "json") : null;
    const metin = kirp(x.metin, 2000);
    if (k && metin) hazir.push({ k, id: x.id, fid: kirp(x.fid, 80), metin, gonderen: kirp(x.gonderen, 120), aciklamaYap: !!x.aciklamaYap });
  }
  if (!hazir.length) return json({ ok: false, hata: "Bilgiler bulunamadı (başka bir pencerede onaylanmış olabilir)." }, 404);
  try {
    await kaydet(env, async () => {
      const B = await jsonOku(env, "data/bilgiler-onay.json", []);
      for (const h of hazir) B.push({ no: h.k.no, id: h.fid, metin: h.metin, gonderen: h.gonderen, tarih: bugun() });
      const dosyalar = [{ yol: "data/bilgiler-onay.json", icerik: JSON.stringify(B, null, 1) + "\n" }];
      const fbOnay = new Set(hazir.filter((h) => fbMi(h.id)).map((h) => h.id));
      if (fbOnay.size) {  // onaylanan Facebook yorumları kuyruktan aynı değişiklikte çıkar
        const K = await jsonOku(env, FB, []);
        dosyalar.push({ yol: FB, icerik: JSON.stringify(K.filter((x) => !fbOnay.has(x.id)), null, 1) + "\n" });
      }
      const acik = hazir.filter((h) => h.aciklamaYap);
      if (acik.length) {  // açıklaması olmayan fotoğrafta bilgi açıklama olarak da yazılır
        const Y = await jsonOku(env, "data/yonetim.json", {});
        const G = await jsonOku(env, "data/yonetim-gecmis.json", []);
        Y.foto ||= {};
        const islemler = acik.map((h) => { const once = (Y.foto[h.k.no] || {}).a ?? ""; (Y.foto[h.k.no] ||= {}).a = h.metin; return { tur: "foto", no: h.k.no, alan: "a", deger: h.metin, once }; });
        G.unshift({ zaman: new Date().toISOString(), kim: data.kim, aciklama: `${acik.length} okur bilgisi açıklama yapıldı`, islemler });
        dosyalar.push({ yol: "data/yonetim.json", icerik: JSON.stringify(Y, null, 1) + "\n" }, { yol: "data/yonetim-gecmis.json", icerik: JSON.stringify(G.slice(0, 300), null, 1) + "\n" });
      }
      return { mesaj: `Okur bilgisi onaylandı: ${hazir.length} bilgi (No. ${[...new Set(hazir.map((h) => h.k.no))].slice(0, 8).join(", ")})`, dosyalar, sonuc: true };
    });
    for (const h of hazir) if (!fbMi(h.id)) await env.GELEN.delete(`b:${h.id}`);
    return json({ ok: true, sayi: hazir.length });
  } catch (e) { return json({ ok: false, hata: "Kaydedilemedi: " + e.message }, 500); }
}
