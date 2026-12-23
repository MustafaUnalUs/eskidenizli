// GET /api/gundem → bugünün gündeminden başlıklar: 2 Denizli, 2 Türkiye (yalnız başlık ve kaynak adı; haber metni alınmaz).
// Kaynak: Google Haberler RSS (Denizli araması ve Türkiye manşetleri). Kaza, suç, ölüm, siyasi tartışma, magazin vb. elenir;
// kültür, şehir, hizmet, ekonomi (faiz, asgari ücret), hava, spor başarısı gibi kalıcı değeri olan haberler öne alınır.
// Sonuç 3 saat önbellekte tutulur (KV: GELEN, anahtar "gundem2:<gün>").
const yanit = (v) => new Response(JSON.stringify(v), { headers: { "content-type": "application/json; charset=utf-8", "cache-control": (v.denizli || []).length ? "public, max-age=900" : "no-store" } });
const ORTAK_KOTU = "öl(dü|üm|ü\\b|üsü)|hayatını kaybet|cinayet|ceset|cesed|bıçak|silah|kurşun|gözaltı|tutukla|yaralı|yaralan|intihar|uyuşturucu|hırsız|dolandır|kavga|darp|taciz|istismar|tecavüz|kaza|devrildi|çarpış|yangın|operasyon|firari|şüpheli|zehirlen|terör|chp|akp|ak parti|mhp|dem parti|iyi parti|seçim|istifa|tepki|skandal|soruşturma|mahkeme|dava|hapis|ceza|vefat|cenaze|şehit|deprem|milletvekili|parti\\b|partisi|genel başkan|başbakan|bakan\\b|çağrı|iddia|görevden|kazan kaynıyor|tartışma|yalanla|eleştiri";
const KOTU_DNZ = new RegExp("(" + ORTAK_KOTU + "|kesinti|uyarı|kayıp|hayvan(lar)?ı? bulundu)", "i");
const KOTU_TR = new RegExp("(" + ORTAK_KOTU + "|erdoğan|cumhurbaşkan|trump|netanyahu|israil|iran|rusya|ukrayna|gazze|savaş|meclis|bakanlığı?|mesaj|açıklama|canlı|son dakika|masterchef|survivor|evlili|aşk|boşan|maaş|apple|samsung|galaxy|iphone|playstation|huawei|nvidia|güncelleme|inceleme|vaka|virüs|kovid|covid|nedeni|tehdit)", "i");
const IYI_DNZ = /(festival|konser|sergi|müze|kültür|sanat|tarih|antik|laodikya|hierapolis|pamukkale|tripolis|kale|cami|kitap|tiyatro|açıldı|açılış|hizmet|park|yol|tarım|hasat|üretici|ihracat|tekstil|üniversite|paü|öğrenci|kar\b|yağış|yağmur|doğa|kampanya|ödül|şampiyon|bayram|yatırım|restorasyon)/i;
const IYI_TR = /(merkez bankası|faiz kararı|asgari ücret|enflasyon|kandil|bayram|meteoroloji|kar yağışı|kar uyarısı|vizesiz|şampiyon|milli takım|final|kültür|sergi|festival|ödül|keşif|rekor|tarihi)/i;
const coz = (s) => { let t = String(s || "").replace(/<!\[CDATA\[|\]\]>/g, "");
  for (let i = 0; i < 2; i++)  // Bing/MSN başlıkları bazen iki kez kodlanmış geliyor (&amp;#231;)
    t = t.replace(/&amp;/g, "&").replace(/&#(\d+);/g, (m, n) => String.fromCodePoint(+n)).replace(/&#x([0-9a-f]+);/gi, (m, n) => String.fromCodePoint(parseInt(n, 16)))
      .replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&nbsp;/g, " ");
  return t.trim(); };
const al = (x, t) => coz((x.match(new RegExp(`<${t}[^>]*>([\\s\\S]*?)</${t}>`)) || [])[1]);
// RSS bazen haber yerine menü veya bildirim alanının başlığını döndürür.
const CERVEVE = /yeni bildiriminiz yok|anasayfa|ana sayfa|bildirimlerim|çerez tercihleri|giriş yap|üye ol|abonelik işlemleri|tüm haberler/i;
function haberAdresi(s) {
  try {
    let u = new URL(s);
    // Bing RSS bağlantısı çoğunlukla HTTP aracı sayfadır; gerçek yayıncı adresini kullan.
    if (u.hostname === "www.bing.com" && u.pathname === "/news/apiclick.aspx") u = new URL(u.searchParams.get("url") || "");
    if (u.protocol !== "https:" || u.username || u.password || !u.hostname.includes(".")) return "";
    const p = u.pathname.replace(/\/$/, "");
    if (!p || /^(\/anasayfa|\/haberler|\/haber|\/gundem|\/news)$/i.test(p)) return "";
    if (p.split("/").filter(Boolean).length < 2 && !/[0-9]{3,}|\.html?$|[a-z0-9]+-[a-z0-9]+-[a-z0-9]+/i.test(p)) return "";
    return u.href;
  } catch { return ""; }
}
const ILCE = /denizli|pamukkale|merkezefendi|acıpayam|çivril|tavas|buldan|sarayköy|honaz|çal\b|bozkurt|çameli|serinhisar|babadağ|baklan|beyağaç|bekilli|çardak/i;
const OZEL = ["Denizli", "Pamukkale", "Merkezefendi", "Acıpayam", "Çivril", "Tavas", "Buldan", "Sarayköy", "Honaz", "Laodikya", "Hierapolis", "Tripolis", "Lykos", "Türkiye", "Avrupa", "Büyükşehir", "Belediyesi", "Ankara", "İzmir", "İstanbul", "Merkez Bankası", "Meteoroloji", "Basket", "Şeb-i Arus"];
const cumle = (t) => { let s = t.toLocaleLowerCase("tr"); s = s.charAt(0).toLocaleUpperCase("tr") + s.slice(1);
  for (const o of OZEL) s = s.replace(new RegExp("(^|[^a-zçğıöşü])" + o.toLocaleLowerCase("tr"), "g"), (m, a) => a + o);
  return s.replace(/\bpaü\b/g, "PAÜ").replace(/\bdeski\b/g, "DESKİ"); };

const UA = { "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "accept-language": "tr-TR,tr;q=0.9" };
async function getir(urller) {  // sırayla dene; içinde haber olan ilk cevabı kullan (Google, olmazsa Bing)
  for (const u of urller) {
    try { const t = await (await fetch(u, { headers: UA })).text(); if (t.includes("<item>")) return t; } catch (e) { /* sıradaki */ }
  }
  return "";
}
async function sec(urller, { yerel, kotu, iyi, adet }) {
  const xml = await getir(urller); if (!xml) return [];
  const simdi = Date.now(), gorulen = new Set(), L = [];
  for (const x of xml.split("<item>").slice(1)) {
    let baslik = al(x, "title"), kaynak = (al(x, "source") || al(x, "News:Source")).replace(/\s+on MSN$/i, ""); const zaman = Date.parse(al(x, "pubDate")) || 0; const url = haberAdresi(al(x, "link"));
    if (kaynak && baslik.endsWith(" - " + kaynak)) baslik = baslik.slice(0, -(kaynak.length + 3));
    baslik = baslik.replace(/\s+-\s+[A-ZÇĞİÖŞÜ ]{3,}$/, "").replace(/\s+/g, " ").trim();
    if (!baslik || !kaynak || CERVEVE.test(baslik) || !haberAdresi(url) || (yerel && !ILCE.test(baslik)) || kotu.test(baslik) || simdi - zaman > 40 * 3600e3 || baslik.includes("?")) continue;
    const k = baslik.toLocaleLowerCase("tr").slice(0, 40); if (gorulen.has(k)) continue; gorulen.add(k);
    const harfler = baslik.replace(/[^A-Za-zÇĞİÖŞÜçğıöşü]/g, ""), buyuk = harfler.length && harfler.replace(/[^A-ZÇĞİÖŞÜ]/g, "").length / harfler.length > .7;
    L.push({ baslik: buyuk ? cumle(baslik) : baslik, kaynak, url, zaman: new Date(zaman).toISOString(),
      puan: (iyi.test(baslik) ? 2 : 0) + (simdi - zaman < 24 * 3600e3 ? 1 : 0) - (buyuk ? 1 : 0) - (/\bbaşkan/i.test(baslik) ? 1 : 0) });
  }
  L.sort((a, b) => b.puan - a.puan || b.zaman.localeCompare(a.zaman));
  const s = [], kaynaklar = new Set();  // aynı kaynaktan en çok bir haber
  for (const h of L) { if (s.length >= adet) break; if (kaynaklar.has(h.kaynak)) continue; kaynaklar.add(h.kaynak); s.push({ baslik: h.baslik, kaynak: h.kaynak, url: h.url, zaman: h.zaman }); }
  return s;
}

export async function onRequestGet({ env }) {
  const gun = new Date(Date.now() + 3 * 3600e3).toISOString().slice(0, 10), ak = "gundem5:" + gun;
  if (env.GELEN) { const v = await env.GELEN.get(ak); if (v) { const p = JSON.parse(v); for (const k of ["denizli","turkiye"]) p[k] = (p[k] || []).filter(h => h.kaynak && !CERVEVE.test(h.baslik) && haberAdresi(h.url)); return yanit(p); } }
  const [denizli, turkiye] = await Promise.all([
    sec(["https://news.google.com/rss/search?q=Denizli+when:2d&hl=tr&gl=TR&ceid=TR:tr", "https://www.bing.com/news/search?q=Denizli&format=rss&setlang=tr&cc=TR"], { yerel: true, kotu: KOTU_DNZ, iyi: IYI_DNZ, adet: 2 }),
    sec(["https://news.google.com/rss?hl=tr&gl=TR&ceid=TR:tr", "https://www.bing.com/news/search?q=T%C3%BCrkiye&format=rss&setlang=tr&cc=TR"], { yerel: false, kotu: KOTU_TR, iyi: IYI_TR, adet: 2 }),
  ]);
  const v = { gun, denizli, turkiye };
  if (env.GELEN && denizli.length && turkiye.length) await env.GELEN.put(ak, JSON.stringify(v), { expirationTtl: 3 * 3600 });
  return yanit(v);
}
