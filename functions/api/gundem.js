// GET /api/gundem → bugünün Denizli gündeminden 3 haber başlığı (yalnız başlık, kaynak ve bağlantı).
// Kaynak: Google Haberler RSS araması. Kaza, suç, siyasi kavga vb. başlıklar elenir; kültür, şehir, hizmet haberleri öne alınır.
// Sonuç 3 saat önbellekte tutulur (KV: GELEN, anahtar "gundem:<gün>").
const yanit = (v, d = 200) => new Response(JSON.stringify(v), { status: d, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "public, max-age=900" } });
const KOTU = /(öl(dü|üm|ü\b|üsü)|hayatını kaybet|cinayet|cesed|ceset|bıçak|silah|kurşun|gözaltı|tutukla|yaralı|yaralan|intihar|uyuşturucu|hırsız|dolandır|kavga|darp|taciz|istismar|tecavüz|kaza|devrildi|çarpış|yangın|operasyon|firari|şüpheli|zehirlen|kayıp|terör|chp|akp|ak parti|mhp|dem parti|iyi parti|seçim|istifa|tepki|skandal|ihale|soruşturma|mahkeme|dava|hapis|ceza|vefat|cenaze|şehit|depremi?)/i;
const IYI = /(festival|konser|sergi|müze|kültür|sanat|tarih|antik|laodikya|hierapolis|pamukkale|tripolis|kale|cami|kitap|tiyatro|açıldı|açılış|hizmet|park|yol|tarım|hasat|üretici|ihracat|tekstil|üniversite|paü|öğrenci|kar\b|yağış|yağmur|doğa|kampanya|ödül|şampiyon|denizlispor|bayram|yatırım|restorasyon)/i;
const coz = (s) => String(s || "").replace(/<!\[CDATA\[|\]\]>/g, "").replace(/&amp;/g, "&").replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'").replace(/&lt;/g, "<").replace(/&gt;/g, ">").trim();
const al = (x, t) => coz((x.match(new RegExp(`<${t}[^>]*>([\\s\\S]*?)</${t}>`)) || [])[1]);

export async function onRequestGet({ env }) {
  const gun = new Date(Date.now() + 3 * 3600e3).toISOString().slice(0, 10), ak = "gundem:" + gun;
  if (env.GELEN) { const v = await env.GELEN.get(ak); if (v) return yanit(JSON.parse(v)); }
  let xml = "";
  try {
    const r = await fetch("https://news.google.com/rss/search?q=Denizli+when:2d&hl=tr&gl=TR&ceid=TR:tr", { headers: { "user-agent": "Mozilla/5.0 (eskidenizli.com gundem)" } });
    xml = await r.text();
  } catch (e) { return yanit({ haberler: [], hata: "ulasilamadi" }); }
  const simdi = Date.now(), gorulen = new Set(), L = [];
  for (const x of xml.split("<item>").slice(1)) {
    let baslik = al(x, "title"), kaynak = al(x, "source"); const zaman = Date.parse(al(x, "pubDate")) || 0;
    if (kaynak && baslik.endsWith(" - " + kaynak)) baslik = baslik.slice(0, -(kaynak.length + 3));
    baslik = baslik.replace(/\s+/g, " ").trim();
    if (!baslik || !/denizli|pamukkale|merkezefendi|acıpayam|çivril|tavas|buldan|sarayköy|honaz|çal\b|bozkurt|çameli|kale\b|serinhisar|güney|babadağ|baklan|beyağaç|bekilli|çardak/i.test(baslik)) continue;
    if (KOTU.test(baslik) || simdi - zaman > 40 * 3600e3) continue;
    const k = baslik.toLocaleLowerCase("tr").slice(0, 40); if (gorulen.has(k)) continue; gorulen.add(k);
    L.push({ baslik, kaynak, zaman: new Date(zaman).toISOString(), puan: (IYI.test(baslik) ? 2 : 0) + (simdi - zaman < 24 * 3600e3 ? 1 : 0) });
  }
  L.sort((a, b) => b.puan - a.puan || b.zaman.localeCompare(a.zaman));
  const v = { gun, haberler: L.slice(0, 3).map(({ baslik, kaynak, zaman }) => ({ baslik, kaynak, zaman })) };
  if (env.GELEN && v.haberler.length) await env.GELEN.put(ak, JSON.stringify(v), { expirationTtl: 3 * 3600 });
  return yanit(v);
}
