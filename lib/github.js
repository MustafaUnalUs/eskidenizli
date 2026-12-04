// GitHub'daki site deposuna yazma: dosya okuma ve birden çok dosyayı tek değişiklikte (commit) kaydetme.
// GITHUB_TOKEN: yalnız bu depoya "Contents: Read and write" izni olan anahtar (Cloudflare'de gizli değişken).
export const DEPO = "MustafaUnalUs/eskidenizli", DAL = "main";

export async function gh(env, yol, init = {}) {
  const r = await fetch(`${env.GITHUB_API || "https://api.github.com"}/repos/${DEPO}${yol}`, { ...init, headers: {
    authorization: `Bearer ${env.GITHUB_TOKEN}`, accept: "application/vnd.github+json", "user-agent": "eskidenizli-panel",
    "x-github-api-version": "2022-11-28", "content-type": "application/json", ...(init.headers || {}) } });
  if (r.status === 404 && init.bos404) return null;
  if (!r.ok) throw new Error(`GitHub ${r.status}: ${(await r.text()).slice(0, 200)}`);
  return init.ham ? r : r.json();
}

export function b64(buf) {
  const u = new Uint8Array(buf); let s = "";
  for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
  return btoa(s);
}

export async function jsonOku(env, yol, varsayilan) {
  const d = await gh(env, `/contents/${yol}?ref=${DAL}`, { bos404: true });
  if (!d) return varsayilan;
  return JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(d.content.replace(/\n/g, "")), (c) => c.charCodeAt(0))));
}

// hazirla(): o anki depodan okuyup { dosyalar: [{yol, icerik | sha}], mesaj } döndürür. Arada başka değişiklik gelirse bir kez yeniden dener.
export async function kaydet(env, hazirla) {
  for (let deneme = 0; deneme < 3; deneme++) {
    const ref = await gh(env, `/git/ref/heads/${DAL}`);
    const ana = await gh(env, `/git/commits/${ref.object.sha}`);
    const { dosyalar, mesaj, sonuc, bos } = await hazirla();
    if (bos) return sonuc;  // yazılacak bir şey yok
    const tree = await gh(env, "/git/trees", { method: "POST", body: JSON.stringify({ base_tree: ana.tree.sha,
      tree: dosyalar.map((d) => d.sha ? { path: d.yol, mode: "100644", type: "blob", sha: d.sha } : { path: d.yol, mode: "100644", type: "blob", content: d.icerik }) }) });
    const commit = await gh(env, "/git/commits", { method: "POST", body: JSON.stringify({ message: mesaj, tree: tree.sha, parents: [ref.object.sha],
      author: { name: "Eski Denizli paneli", email: "MustafaUnalUs@users.noreply.github.com" } }) });
    try { await gh(env, `/git/refs/heads/${DAL}`, { method: "PATCH", body: JSON.stringify({ sha: commit.sha }) }); return sonuc; }
    catch (e) { if (!/422/.test(e.message) || deneme === 2) throw e; }
  }
}
