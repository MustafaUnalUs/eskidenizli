// Ziyaretçi defteri: bütün mesajlar KV'de (GELEN) tek anahtarda, en yenisi başta. Az trafik için tek okuma, tek yazma yeter.
export const ANAHTAR = "defter:liste";
export const oku = async (env) => (await env.GELEN.get(ANAHTAR, "json")) || [];
export const yaz = (env, L) => env.GELEN.put(ANAHTAR, JSON.stringify(L.slice(0, 2000)));
