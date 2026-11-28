/* Eski Denizli: çevrimdışı açılma. Ziyaret edilen sayfalar ve fotoğraflar cihazda saklanır;
   her yeni yayında (SURUM değişince) eski saklananlar silinir. */
const SURUM = "__V__";
const ON = ["/", "/assets/site.css?v=__A__", "/assets/site.js?v=__A__", "/img/favicon.png", "/img/simge-192.png", "/cevrimdisi.html"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(SURUM).then((c) => c.addAll(ON)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== SURUM).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin || r.headers.has("range")) return;
  // sayfalar ve veri dosyaları: önce ağ, olmazsa saklanan
  if (r.mode === "navigate" || u.pathname.startsWith("/veri/")) {
    e.respondWith(fetch(r).then((res) => { if (res.ok) { const k = res.clone(); caches.open(SURUM).then((c) => c.put(r, k)); } return res; })
      .catch(() => caches.match(r).then((x) => x || (r.mode === "navigate" ? caches.match("/cevrimdisi.html") : Response.error()))));
    return;
  }
  // görseller ve site dosyaları: önce saklanan
  e.respondWith(caches.match(r).then((x) => x || fetch(r).then((res) => {
    if (res.ok && /\.(css|js|webp|png|jpg|svg)$/i.test(u.pathname)) { const k = res.clone(); caches.open(SURUM).then((c) => c.put(r, k)); }
    return res;
  })));
});
