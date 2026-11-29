// Siteden fotoğraf gönderme: POST /api/gonder (multipart). Fotoğraflar ve bilgiler Cloudflare KV'ye (GELEN) yazılır.
// Kurulum: Pages projesine "GELEN" adlı bir KV bağlaması eklenmeli. Yoksa 503 döner, sayfa WhatsApp'ı önerir.
const EN_FAZLA_FOTO = 6, EN_FAZLA_BOYUT = 15 * 1024 * 1024, GUNLUK_SINIR = 15;
const yanit = (veri, durum = 200) => new Response(JSON.stringify(veri), { status: durum, headers: { "content-type": "application/json; charset=utf-8" } });
const kirp = (s, n) => String(s || "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, n);

export async function onRequestPost({ request, env, waitUntil }) {
  if (!env.GELEN) return yanit({ ok: false, neden: "kurulmadi" }, 503);
  let form;
  try { form = await request.formData(); } catch { return yanit({ ok: false, neden: "bicim" }, 400); }
  if (kirp(form.get("web_sitesi"), 10)) return yanit({ ok: true }); // tuzak alan: insan doldurmaz, robotu sessizce geçiştir
  const fotolar = form.getAll("foto").filter((f) => f && typeof f === "object" && f.size > 0);
  if (!fotolar.length) return yanit({ ok: false, neden: "foto-yok" }, 400);
  if (fotolar.length > EN_FAZLA_FOTO) return yanit({ ok: false, neden: "cok-foto" }, 400);
  for (const f of fotolar) {
    if (!/^image\/(jpeg|png|webp|heic|heif)$/.test(f.type || "")) return yanit({ ok: false, neden: "tur" }, 400);
    if (f.size > EN_FAZLA_BOYUT) return yanit({ ok: false, neden: "buyuk" }, 400);
  }
  const ip = request.headers.get("cf-connecting-ip") || "?";
  const gun = new Date().toISOString().slice(0, 10);
  const sayKey = `s:${gun}:${ip}`;
  const say = parseInt((await env.GELEN.get(sayKey)) || "0", 10);
  if (say >= GUNLUK_SINIR) return yanit({ ok: false, neden: "sinir" }, 429);
  const zaman = new Date();
  const id = zaman.toISOString().replace(/[-:T]/g, "").slice(0, 14) + "-" + crypto.randomUUID().slice(0, 8);
  const kayit = {
    id, tarih: zaman.toISOString(),
    ad: kirp(form.get("ad"), 120), iletisim: kirp(form.get("iletisim"), 120),
    yer: kirp(form.get("yer"), 300), yil: kirp(form.get("yil"), 80), kisiler: kirp(form.get("kisiler"), 1500), not: kirp(form.get("not"), 3000),
    izin: form.get("izin") === "evet", foto: [],
  };
  let n = 0;
  for (const f of fotolar) {
    const k = `f:${id}:${n++}`;
    await env.GELEN.put(k, await f.arrayBuffer(), { metadata: { tur: f.type, ad: kirp(f.name, 120) } });
    kayit.foto.push({ k, tur: f.type, boyut: f.size });
  }
  await env.GELEN.put(`g:${id}`, JSON.stringify(kayit), { metadata: { ad: kayit.ad, yer: kayit.yer, n: kayit.foto.length } });
  await env.GELEN.put(sayKey, String(say + 1), { expirationTtl: 60 * 60 * 26 });
  if (env.NTFY_KONU) { // telefona anlık bildirim (ntfy uygulaması); içerikte yalnız ad, yer ve fotoğraf sayısı
    waitUntil(fetch("https://ntfy.sh/", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({
      topic: env.NTFY_KONU, title: "Eski Denizli: yeni fotoğraf geldi", tags: ["camera"], click: "https://eskidenizli.com/gelen/",
      message: `${kayit.ad || "Adsız biri"} ${kayit.foto.length} fotoğraf gönderdi${kayit.yer ? " · " + kayit.yer : ""}${kayit.yil ? " · " + kayit.yil : ""}` }) }).catch(() => {}));
  }
  return yanit({ ok: true, id });
}

export const onRequestGet = () => yanit({ ok: false, neden: "yontem" }, 405);
