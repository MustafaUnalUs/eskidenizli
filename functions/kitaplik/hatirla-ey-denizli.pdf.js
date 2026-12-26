// Public, immutable digital book asset. Stream it inline without putting 88 MB in Pages' static bundle.
const BOOK = 'https://github.com/MustafaUnalUs/eskidenizli/releases/download/hatirla-ey-denizli-2026-12-26-son/hatirla-ey-denizli-web.pdf';
export async function onRequest(context) {
  const req = context.request;
  if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('Method not allowed', {status:405, headers:{Allow:'GET, HEAD'}});
  const headers = new Headers();
  for (const h of ['Range','If-Range']) if(req.headers.has(h)) headers.set(h, req.headers.get(h));
  let upstream;
  try { upstream = await fetch(BOOK, {method:req.method, headers, redirect:'follow'}); }
  catch (_) { return new Response('PDF şu anda açılamıyor. Kitaplık sayfasından PDF indirme bağlantısını kullanabilirsiniz.', {status:502}); }
  if (![200,206,416].includes(upstream.status)) return new Response('PDF geçici olarak açılamıyor.', {status:502});
  const out = new Headers();
  for (const h of ['Content-Length','Content-Range','Accept-Ranges','ETag','Last-Modified']) if(upstream.headers.has(h)) out.set(h,upstream.headers.get(h));
  out.set('Content-Type','application/pdf');
  out.set('Content-Disposition','inline; filename="hatirla-ey-denizli.pdf"');
  out.set('Cache-Control','public, max-age=300');
  out.set('Accept-Ranges','bytes');
  out.set('X-Content-Type-Options','nosniff');
  return new Response(req.method === 'HEAD' ? null : upstream.body,{status:upstream.status,headers:out});
}
