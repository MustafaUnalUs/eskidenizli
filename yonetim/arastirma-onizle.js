/* Araştırma dosyası önizlemesi: arastirma.py'deki oku_dosya + govde_html'in JavaScript karşılığı.
   Kurallar aynı olmalı; birini değiştirirseniz ötekini de değiştirin. Panelde ve sınamada (node) kullanılır. */
(function (kok) {
  "use strict";
  const UST = { kaybolan: '<a href="/kaybolan-denizli/">Şehrin hafızası</a> · Araştırma dosyası',
    dizin: '<a href="/arastirma/">Araştırma dosyaları</a> · Şehrin hafızası' };
  const FOTO = /^\[foto( geniş)? (\d{3,5}):\s*(.*)\]$/;
  // Python html.escape(quote=True) ile aynı
  const E = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  const kacis = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

  function oku(metin, ad) {
    metin = String(metin || "").replace(/\r\n/g, "\n");
    const i = metin.indexOf("\n---\n");
    const bas = i >= 0 ? metin.slice(0, i) : "", govde = i >= 0 ? metin.slice(i + 5) : metin;
    const d = { ad, yol: `/arastirma/${ad}/`, govde };
    for (const s of bas.split("\n")) { const j = s.indexOf(":"); if (j > 0 && s.slice(0, j).trim()) d[s.slice(0, j).trim()] = s.slice(j + 1).trim(); }
    if (!d.baslik) d.baslik = ad.replace(/-/g, " ").replace(/^./, (c) => c.toUpperCase());
    const sr = String(d.sira ?? "").trim(); d.sira = /^[+-]?\d+$/.test(sr) ? parseInt(sr, 10) : 99;
    if (!d.kisa) d.kisa = d.baslik.split(":")[0];
    return d;
  }

  function satirIci(t) {
    t = kacis(t);
    t = t.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, y, u) => { u = u.replace(/"/g, "%22"); return `<a href="${u}"${u.startsWith("http") ? ' rel="noopener"' : ""}>${y}</a>`; });
    t = t.replace(/\*\*(.+?)\*\*/g, "<b>$1</b>");
    return t.replace(/\*(.+?)\*/g, "<em>$1</em>");
  }

  // foto(no, alt, genis) → figure HTML ya da "" (numara arşivde yoksa)
  function govdeHtml(d, foto) {
    const g = d.govde.replace(/^\n+|\n+$/g, "");
    const bloklar = g ? g.split(/\n\s*\n/).map((b) => b.replace(/^\n+|\n+$/g, "")).filter((b) => b.trim()) : [];
    const bas = [], bolumler = []; let acik = null, kaynak = false;
    for (const b of bloklar) {
      const satirlar = b.split("\n");
      if (b.startsWith("## ")) {
        if (acik) bolumler.push(acik);
        const ad = b.slice(3).trim(); kaynak = ad.toLocaleLowerCase("tr-TR") === "kaynaklar" || ad.toLowerCase() === "kaynaklar";
        acik = [`<section class="bolum ar-bolum${kaynak ? " ar-kaynak" : ""}">`, `<h2>${satirIci(ad)}</h2>`]; continue;
      }
      if (!acik) { bas.push(b.startsWith("!") ? `  <p class="ar-not">${satirIci(b.slice(1).trim())}</p>` : `  <p class="giris">${satirIci(b)}</p>`); continue; }
      if (b.startsWith("<")) acik.push(b);
      else if (b.startsWith("### ")) acik.push(`<h3>${satirIci(b.slice(4).trim())}</h3>`);
      else if (b.startsWith("!")) acik.push(`<p class="ar-not">${satirIci(b.slice(1).trim())}</p>`);
      else if (satirlar.every((s) => s.startsWith("- "))) {
        if (kaynak) acik.push("<ol>" + satirlar.map((s) => { const x = s.slice(2), k = x.lastIndexOf(" | ");
          const t = (k >= 0 ? x.slice(0, k) : x).trim(), u = k >= 0 ? x.slice(k + 3).trim() : "";
          return u ? `<li><a href="${E(u)}"${u.startsWith("http") ? ' rel="noopener"' : ""}>${E(t)}</a></li>` : `<li>${E(t)}</li>`; }).join("") + "</ol>");
        else acik.push('<ul class="ar-liste">\n' + satirlar.map((s) => `  <li>${satirIci(s.slice(2))}</li>`).join("\n") + "\n</ul>");
      } else if (satirlar.every((s) => s.startsWith(">"))) {
        const q = satirlar.map((s) => s.slice(1).trim()); const kim = q.length && q[q.length - 1].startsWith("—") ? q.pop().slice(1).trim() : "";
        acik.push('<blockquote class="ar-alinti">' + q.map(satirIci).join("<br>\n") + (kim ? `<cite>${satirIci(kim)}</cite>` : "") + "</blockquote>");
      } else if (satirlar.every((s) => FOTO.test(s.trim()))) {
        const F = satirlar.map((s) => s.trim().match(FOTO));
        for (let i = 0; i < F.length; i += 2) {
          const c = F.slice(i, i + 2);
          acik.push(c.length === 2 ? '<div class="ar-ikili">' + c.map((m) => foto(m[2], m[3], false)).join("") + "</div>" : foto(c[0][2], c[0][3], !!c[0][1]));
        }
      } else acik.push(kaynak ? `<p class="kucuk">${satirIci(b)}</p>` : `<p>${satirIci(b)}</p>`);
    }
    if (acik) bolumler.push(acik);
    let h1 = E(d.baslik);
    if (d.vurgu && h1.includes(E(d.vurgu))) h1 = h1.replace(E(d.vurgu), `<em>${E(d.vurgu)}</em>`);
    return `<article class="arastirma">\n<header class="sayfa-bas">\n  <p class="dosya">${UST[d.ust] || UST.dizin}</p>\n  <h1>${h1}</h1>\n  <p class="kucuk ar-kunye">Araştırma ve derleme: Eski Denizli | Yayına hazırlayan: Mustafa Ünal</p>\n`
      + bas.map((x) => x + "\n").join("") + "</header>\n\n" + bolumler.map((s) => s.join("\n") + "\n</section>").join("\n\n") + "\n";
  }

  // Sorun listesi: yazarın görmesi gereken uyarılar (kaydetmeyi engellemez)
  function denetle(d, fotoVar) {
    const U = [];
    if (!/\n---\n/.test("\n" + (d._ham || "")) && d._ham !== undefined) U.push("Üstteki bilgi satırlarını gövdeden ayıran “---” satırı yok.");
    if (!d.baslik) U.push("“baslik:” satırı yok.");
    if (d.vurgu && !d.baslik.includes(d.vurgu)) U.push(`“vurgu: ${d.vurgu}” başlıkta geçmiyor; eğik yazılmayacak.`);
    for (const k of ["kart", "paylasim"]) if (d[k] && !fotoVar(d[k])) U.push(`“${k}: ${d[k]}” numaralı fotoğraf arşivde yok.`);
    for (const m of d.govde.matchAll(/\[foto(?: geniş)? (\d{3,5}):/g)) if (!fotoVar(m[1])) U.push(`Fotoğraf No. ${m[1]} arşivde yok; sayfada görünmeyecek.`);
    for (const m of d.govde.matchAll(/^\[foto[^\]]*$/gm)) U.push(`Kapanmamış fotoğraf satırı: “${m[0].slice(0, 40)}…”`);
    if (!/^## /m.test(d.govde)) U.push("Hiç “## ” bölüm başlığı yok; bütün yazı giriş sayılacak.");
    return [...new Set(U)];
  }

  const api = { oku, govdeHtml, denetle, E };
  if (typeof module === "object" && module.exports) module.exports = api; else kok.ArastirmaOnizle = api;
})(typeof window !== "undefined" ? window : globalThis);
