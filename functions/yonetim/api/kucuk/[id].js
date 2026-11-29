// GET /yonetim/api/kucuk/<id> → silinmiş (sitede artık yayımlanmayan) bir fotoğrafın küçüğünü GitHub'dan getirir; çöp kutusu için.
import { gh, DAL } from "../../../../lib/github.js";
export async function onRequestGet({ params, env }) {
  const id = String(params.id || "");
  if (!/^[A-Za-z0-9_-]{1,80}$/.test(id) || !env.GITHUB_TOKEN) return new Response("yok", { status: 404 });
  const r = await gh(env, `/contents/medya/k/${id}.webp?ref=${DAL}`, { bos404: true, ham: true, headers: { accept: "application/vnd.github.raw" } });
  if (!r) return new Response("yok", { status: 404 });
  return new Response(r.body, { headers: { "content-type": "image/webp", "cache-control": "private, max-age=3600" } });
}
