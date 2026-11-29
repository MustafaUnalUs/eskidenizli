/* Eski Denizli yönetim paneli.
   Değişiklikler önce bu sayfada birikir ("Kaydet ve yayınla" çubuğu); kaydedilince tek seferde GitHub'a yazılır,
   site 1-2 dakika içinde kendini yeniler. Asıl veriye dokunulmaz: her şey data/yonetim.json'da tutulur, geri alınabilir. */
(() => {
  "use strict";
  const $ = (s, k = document) => k.querySelector(s);
  const $$ = (s, k = document) => [...k.querySelectorAll(s)];
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const kucuk = (s) => (s || "").toLocaleLowerCase("tr-TR");
  const TR = { "ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u", "â": "a", "î": "i", "û": "u" };
  const slugla = (s) => kucuk(s).replace(/[çğıöşüâîû]/g, (c) => TR[c]).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 50);

  let V, M, FOTO = new Map(), ALB = [], COP = [], Q = [], SECILI = new Set(), GOSTER = 120, SIRA_DEGISTI = false, ILK_GECMIS = "";
  const albumAd = (slug) => (ALB.find((a) => a.slug === slug) || {}).ad || slug;

  const bildir = (metin, hata) => {
    const b = $("#bildiri"); b.textContent = metin; b.className = "bildiri" + (hata ? " hata" : ""); b.hidden = false;
    clearTimeout(bildir.z); bildir.z = setTimeout(() => (b.hidden = true), hata ? 8000 : 4000);
  };

  /* ---------- değişiklik kuyruğu ---------- */
  function ekle(islem, metin) {
    Q.push(Object.assign({ _metin: metin }, islem));
    cubuk();
  }
  function cubuk() {
    const n = Q.length + (SIRA_DEGISTI ? 1 : 0);
    $("#kayit").hidden = !n;
    $("#kayit-say").textContent = `${n} değişiklik kaydedilmeyi bekliyor`;
    window.onbeforeunload = n ? () => "Kaydedilmemiş değişiklikler var." : null;
  }
  function siraIslemleri() {
    return SIRA_DEGISTI ? ALB.map((a, i) => ({ tur: "album", slug: a.slug, alan: "sira", deger: (i + 1) * 10, once: null, _metin: "" })) : [];
  }
  async function kaydet() {
    const islemler = Q.concat(siraIslemleri());
    if (!islemler.length) return;
    $("#kayit-yap").disabled = true; $("#kayit-yap").textContent = "Kaydediliyor…";
    try {
      const r = await fetch("/yonetim/api/kaydet", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" },
        body: JSON.stringify({ islemler: islemler.map(({ _metin, ...i }) => i), aciklama: Q.slice(0, 3).map((i) => i._metin).filter(Boolean).join("; ").slice(0, 190) }) });
      const j = await r.json().catch(() => ({}));
      if (!r.ok || !j.ok) throw new Error(j.hata || `Sunucu ${r.status}`);
      Q = []; SIRA_DEGISTI = false; cubuk();
      bildir("Kaydedildi. Site 1–2 dakika içinde güncellenir; bu sayfa da kendiliğinden yenilenecek.");
      bekleYayin();
    } catch (e) { bildir("Kaydedilemedi: " + e.message, true); }
    $("#kayit-yap").disabled = false; $("#kayit-yap").textContent = "Kaydet ve yayınla";
  }
  function bekleYayin() {
    let deneme = 0;
    const t = setInterval(async () => {
      deneme++;
      try {
        const d = await (await fetch("veri.json?t=" + Date.now(), { cache: "no-store" })).json();
        const ilk = d.gecmis[0] ? d.gecmis[0].zaman : "";
        if (ilk !== ILK_GECMIS) { clearInterval(t); bildir("Değişiklikler sitede yayında."); yukle(d); }
      } catch { /* bir sonraki denemede */ }
      if (deneme > 30) clearInterval(t);
    }, 15000);
  }

  /* ---------- fotoğraflar ---------- */
  function gorunen() {
    const alb = $("#f-album").value, bos = $("#f-bos").checked, ts = kucuk($("#f-ara").value.trim()).split(/\s+/).filter(Boolean);
    return [...FOTO.values()].filter((f) => !f.sil && (!alb || f.album === alb) && (!bos || !f.a.trim()) &&
      ts.every((t) => kucuk(f.a).includes(t) || f.no.includes(t)));
  }
  function kart(f) {
    const src = f.yeni ? `/yonetim/api/kucuk/${f.id}` : `${M}/k/${f.id}.webp`;
    return `<div class="kart${SECILI.has(f.no) ? " secili" : ""}${f.degisti ? " degisti" : ""}" data-no="${f.no}">
      <span class="tik" aria-hidden="true">${SECILI.has(f.no) ? "✓" : ""}</span>
      <button class="kalem ince" data-duzenle="${f.no}" type="button">Düzenle</button>
      <img src="${src}" alt="" loading="lazy">
      <div class="bilgi"><b>No. ${f.no}</b> <span>${esc(f.a) || "<i>Açıklama yok</i>"}</span><small>${esc(albumAd(f.album))}</small></div></div>`;
  }
  function fotoCiz() {
    const L = gorunen();
    $("#f-say").textContent = `${L.length.toLocaleString("tr-TR")} fotoğraf` + (SECILI.size ? ` · ${SECILI.size} seçili` : "");
    $("#f-izgara").innerHTML = L.slice(0, GOSTER).map(kart).join("");
    $("#f-daha").hidden = L.length <= GOSTER;
    secimCiz();
  }
  function secimCiz() {
    $("#secim").hidden = !SECILI.size;
    $("#secim-say").textContent = `${SECILI.size} fotoğraf seçili`;
  }
  function tasi(nolar, slug) {
    for (const no of nolar) {
      const f = FOTO.get(no);
      if (!f || f.album === slug) continue;
      ekle({ tur: "foto", no, alan: "album", deger: slug, once: f.album }, `No. ${no} → ${albumAd(slug)}`);
      f.album = slug; f.degisti = true;
    }
    sayilariGuncelle();
  }
  function sil(nolar) {
    for (const no of nolar) {
      const f = FOTO.get(no);
      if (!f || f.sil) continue;
      ekle({ tur: "foto", no, alan: "sil", deger: true, once: false }, `No. ${no} silindi`);
      f.sil = true; COP.unshift({ no, id: f.id, a: f.a, album: f.album, yeni: true });
    }
    SECILI.clear(); sayilariGuncelle(); copCiz();
  }
  function sayilariGuncelle() {
    for (const a of ALB) a.n = 0;
    for (const f of FOTO.values()) if (!f.sil) { const a = ALB.find((x) => x.slug === f.album); if (a) a.n++; }
    fotoCiz(); albumCiz();
  }

  /* ---------- düzenleme penceresi ---------- */
  let DZ = null;
  function duzenle(no) {
    const f = FOTO.get(no); DZ = f;
    $("#d-resim").src = `${M}/b/${f.id}.jpg`;
    $("#d-no").textContent = `Fotoğraf No. ${f.no}`;
    $("#d-aciklama").value = f.a;
    $("#d-album").innerHTML = albumSecenek(f.album);
    $("#d-sayfa").href = `/foto/${f.no}/`;
    $("#duzenle").showModal();
  }
  $("#duzenle").addEventListener("close", () => {
    const f = DZ, n = $("#duzenle").returnValue;
    if (!f) return;
    if (n === "tamam" || n === "kapak") {
      const a = $("#d-aciklama").value.trim();
      if (a !== f.a) { ekle({ tur: "foto", no: f.no, alan: "a", deger: a, once: f.a }, `No. ${f.no} açıklaması`); f.a = a; f.degisti = true; }
      const yeni = $("#d-album").value;
      if (yeni !== f.album) tasi([f.no], yeni);
      if (n === "kapak") {
        const al = ALB.find((x) => x.slug === f.album);
        ekle({ tur: "album", slug: al.slug, alan: "kapak", deger: f.no, once: al.kapak || "" }, `${al.ad}: kapak No. ${f.no}`);
        al.kapak = f.no; al.degisti = true;
      }
      sayilariGuncelle();
    } else if (n === "sil") sil([f.no]);
    DZ = null;
  });

  /* ---------- albümler ---------- */
  const albumSecenek = (secili) => ALB.map((a) => `<option value="${a.slug}"${a.slug === secili ? " selected" : ""}>${esc(a.ad)} (${a.n})</option>`).join("");
  const grupSecenek = (secili) => V.gruplar.map(([g, b]) => `<option value="${g}"${g === secili ? " selected" : ""}>${esc(b)}</option>`).join("");
  function albumCiz() {
    $("#f-album").innerHTML = `<option value="">Bütün albümler</option>` + ALB.map((a) => `<option value="${a.slug}">${esc(a.ad)} (${a.n})</option>`).join("");
    $("#f-album").value = albumCiz.secili || "";
    $("#secim-album").innerHTML = albumSecenek("");
    const kapak = (a) => { const f = (a.kapak && FOTO.get(a.kapak)) || [...FOTO.values()].find((x) => x.album === a.slug && !x.sil); return f ? `${M}/k/${f.id}.webp` : ""; };
    $("#a-liste").innerHTML = ALB.map((a, i) => `<li data-slug="${a.slug}" class="${a.degisti ? "degisti" : ""}">
      <img src="${kapak(a)}" alt="">
      <div class="alanlar">
        <label>Albüm adı<input data-alan="ad" value="${esc(a.ad)}"></label>
        <label>Grup<select data-alan="grup">${grupSecenek(a.grup)}</select></label>
        <label class="tam">Açıklama<textarea data-alan="aciklama" rows="2">${esc(a.aciklama)}</textarea></label>
        <div class="islem tam"><small>${a.n} fotoğraf</small>
          <button class="ince" data-yukari ${i ? "" : "disabled"} aria-label="Yukarı taşı">↑</button>
          <button class="ince" data-asagi ${i < ALB.length - 1 ? "" : "disabled"} aria-label="Aşağı taşı">↓</button>
          <button class="ince" data-gor>Fotoğraflarını gör</button>
          ${a.n ? `<select data-birlestir aria-label="Birleştirilecek albüm"><option value="">Başka albümle birleştir…</option>${ALB.filter((x) => x.slug !== a.slug).map((x) => `<option value="${x.slug}">${esc(x.ad)}</option>`).join("")}</select>`
                : `<button class="tehlike" data-albumsil>Albümü sil</button>`}
        </div></div></li>`).join("");
    $("#ya-grup").innerHTML = grupSecenek("sehir");
  }
  $("#a-liste").addEventListener("change", (e) => {
    const li = e.target.closest("li"), a = ALB.find((x) => x.slug === li.dataset.slug), alan = e.target.dataset.alan;
    if (alan) {
      const deger = e.target.value.trim();
      if (deger !== (a[alan] || "")) { ekle({ tur: "album", slug: a.slug, alan, deger, once: a[alan] || "" }, `${a.ad}: ${alan === "ad" ? "ad" : alan === "grup" ? "grup" : "açıklama"} değişti`); a[alan] = deger; a.degisti = true; li.classList.add("degisti"); }
    }
    if (e.target.dataset.birlestir !== undefined && e.target.value) {
      const hedef = e.target.value;
      if (!confirm(`“${a.ad}” albümündeki ${a.n} fotoğraf “${albumAd(hedef)}” albümüne taşınsın ve bu albüm silinsin mi?`)) { e.target.value = ""; return; }
      tasi([...FOTO.values()].filter((f) => f.album === a.slug && !f.sil).map((f) => f.no), hedef);
      ekle({ tur: "album_sil", slug: a.slug }, `${a.ad} albümü silindi (birleştirildi)`);
      ALB = ALB.filter((x) => x !== a); sayilariGuncelle();
    }
  });
  $("#a-liste").addEventListener("click", (e) => {
    const li = e.target.closest("li"); if (!li) return;
    const i = ALB.findIndex((x) => x.slug === li.dataset.slug), a = ALB[i];
    if (e.target.dataset.yukari !== undefined && i > 0) { [ALB[i - 1], ALB[i]] = [ALB[i], ALB[i - 1]]; SIRA_DEGISTI = true; cubuk(); albumCiz(); }
    if (e.target.dataset.asagi !== undefined && i < ALB.length - 1) { [ALB[i + 1], ALB[i]] = [ALB[i], ALB[i + 1]]; SIRA_DEGISTI = true; cubuk(); albumCiz(); }
    if (e.target.dataset.gor !== undefined) { albumCiz.secili = a.slug; $("#f-album").value = a.slug; sekme("foto"); GOSTER = 120; fotoCiz(); }
    if (e.target.dataset.albumsil !== undefined && confirm(`“${a.ad}” albümü silinsin mi?`)) {
      ekle({ tur: "album_sil", slug: a.slug }, `${a.ad} albümü silindi`); ALB.splice(i, 1); albumCiz();
    }
  });
  $("#ya-ekle").addEventListener("click", () => {
    const ad = $("#ya-ad").value.trim(); if (!ad) { $("#ya-ad").focus(); return; }
    let slug = slugla(ad) || "album", k = 2;
    while (ALB.some((a) => a.slug === slug)) slug = `${slugla(ad)}-${k++}`;
    const grup = $("#ya-grup").value;
    ekle({ tur: "yeni_album", slug, ad, grup }, `Yeni albüm: ${ad}`);
    ALB.unshift({ slug, ad, grup, aciklama: "", n: 0, kapak: "", degisti: true });
    SIRA_DEGISTI = true; $("#ya-ad").value = ""; albumCiz(); cubuk();
    bildir(`“${ad}” eklendi. Fotoğrafları seçip bu albüme taşıyabilirsiniz; kaydettiğinizde sitede görünür.`);
  });

  /* ---------- çöp kutusu ve geçmiş ---------- */
  function copCiz() {
    $("#cop-sayi").textContent = COP.length ? `(${COP.length})` : "";
    $("#c-izgara").innerHTML = COP.map((c) => `<div class="kart" data-cop="${c.no}"><img src="${c.yeni ? `${M}/k/${c.id}.webp` : `/yonetim/api/kucuk/${c.id}`}" alt="" loading="lazy">
      <div class="bilgi"><b>No. ${c.no}</b> <span>${esc(c.a) || "<i>Açıklama yok</i>"}</span><small>${esc(albumAd(c.album))}</small>
      <button class="ince" data-geri="${c.no}" type="button">Geri al</button></div></div>`).join("") || "<p>Çöp kutusu boş.</p>";
  }
  $("#c-izgara").addEventListener("click", (e) => {
    const no = e.target.dataset.geri; if (!no) return;
    const c = COP.find((x) => x.no === no);
    ekle({ tur: "foto", no, alan: "sil", deger: false, once: true }, `No. ${no} geri alındı`);
    COP = COP.filter((x) => x !== c);
    const f = FOTO.get(no);
    if (f) { f.sil = false; f.degisti = true; } else FOTO.set(no, { no, id: c.id, album: c.album, a: c.a, w: 4, h: 3, degisti: true, yeni: true });
    sayilariGuncelle(); copCiz();
  });
  function islemMetni(i) {
    if (i.tur === "foto" && i.alan === "album") return `No. ${i.no}: “${albumAd(i.once)}” → “${albumAd(i.deger)}”`;
    if (i.tur === "foto" && i.alan === "sil") return i.deger ? `No. ${i.no} silindi` : `No. ${i.no} geri alındı`;
    if (i.tur === "foto" && i.alan === "a") return `No. ${i.no} açıklaması: “${(i.deger || "").slice(0, 80)}”`;
    if (i.tur === "album" && i.alan === "sira") return null;
    if (i.tur === "album") return `${albumAd(i.slug)}: ${{ ad: "ad", grup: "grup", aciklama: "açıklama", kapak: "kapak" }[i.alan]} → “${String(i.deger).slice(0, 60)}”`;
    if (i.tur === "yeni_album") return `Yeni albüm: ${i.ad}`;
    if (i.tur === "album_sil") return `Albüm silindi: ${albumAd(i.slug)}`;
    if (i.tur === "album_geri") return `Albüm geri alındı: ${albumAd(i.slug)}`;
    return "";
  }
  function tersi(i) {
    if (i.tur === "foto") return { tur: "foto", no: i.no, alan: i.alan, deger: i.once, once: i.deger };
    if (i.tur === "album" && i.alan !== "sira" && i.once !== null && i.once !== undefined) return { tur: "album", slug: i.slug, alan: i.alan, deger: i.once, once: i.deger };
    if (i.tur === "yeni_album") return { tur: "album_sil", slug: i.slug };
    if (i.tur === "album_sil") return { tur: "album_geri", slug: i.slug };
    if (i.tur === "album_geri") return { tur: "album_sil", slug: i.slug };
    return null;
  }
  function gecmisCiz() {
    $("#g-liste").innerHTML = V.gecmis.map((g, k) => {
      const satir = g.islemler.map(islemMetni).filter(Boolean);
      const sira = g.islemler.some((i) => i.alan === "sira");
      return `<li><b>${new Date(g.zaman).toLocaleString("tr-TR")}</b> <small>${esc(g.kim)}</small>
        <ul>${satir.slice(0, 12).map((s) => `<li>${esc(s)}</li>`).join("")}${satir.length > 12 ? `<li>… ve ${satir.length - 12} değişiklik daha</li>` : ""}${sira ? "<li>Albüm sırası değişti</li>" : ""}</ul>
        <button class="ince" data-gerial="${k}">Bu kaydı geri al</button></li>`;
    }).join("") || "<li>Henüz değişiklik yok.</li>";
  }
  $("#g-liste").addEventListener("click", (e) => {
    const k = e.target.dataset.gerial; if (k === undefined) return;
    const g = V.gecmis[+k];
    if (!confirm("Bu kayıttaki değişiklikler tersine çevrilsin mi? (Kaydettiğinizde uygulanır.)")) return;
    let n = 0;
    for (const i of [...g.islemler].reverse()) { const t = tersi(i); if (t) { ekle(t, "Geri alma: " + (islemMetni(i) || "")); n++; } }
    e.target.disabled = true;
    bildir(`${n} değişikliğin tersi eklendi. “Kaydet ve yayınla” ile uygulayın.`);
  });

  /* ---------- sekmeler, seçim, olaylar ---------- */
  function sekme(ad) {
    $$(".sekmeler button").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.sekme === ad)));
    $$(".sekme").forEach((s) => (s.hidden = s.id !== "s-" + ad));
    $("#secim").hidden = ad !== "foto" || !SECILI.size;
    try { sessionStorage.setItem("yonetim-sekme", ad); } catch { /* yok */ }
  }
  $(".sekmeler").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) sekme(b.dataset.sekme); });
  $("#f-izgara").addEventListener("click", (e) => {
    const d = e.target.closest("[data-duzenle]"); if (d) { duzenle(d.dataset.duzenle); return; }
    const k = e.target.closest(".kart"); if (!k) return;
    const no = k.dataset.no;
    SECILI.has(no) ? SECILI.delete(no) : SECILI.add(no);
    k.classList.toggle("secili"); k.querySelector(".tik").textContent = SECILI.has(no) ? "✓" : "";
    $("#f-say").textContent = `${gorunen().length.toLocaleString("tr-TR")} fotoğraf` + (SECILI.size ? ` · ${SECILI.size} seçili` : "");
    secimCiz();
  });
  let zaman;
  $("#f-ara").addEventListener("input", () => { clearTimeout(zaman); zaman = setTimeout(() => { GOSTER = 120; fotoCiz(); }, 200); });
  $("#f-album").addEventListener("change", () => { albumCiz.secili = $("#f-album").value; GOSTER = 120; fotoCiz(); });
  $("#f-bos").addEventListener("change", () => { GOSTER = 120; fotoCiz(); });
  $("#f-daha").addEventListener("click", () => { GOSTER += 240; fotoCiz(); });
  $("#f-hepsi").addEventListener("click", () => { gorunen().slice(0, GOSTER).forEach((f) => SECILI.add(f.no)); fotoCiz(); });
  $("#secim-birak").addEventListener("click", () => { SECILI.clear(); fotoCiz(); });
  $("#secim-tasi").addEventListener("click", () => { const s = $("#secim-album").value; tasi([...SECILI], s); bildir(`${SECILI.size} fotoğraf “${albumAd(s)}” albümüne taşındı (kaydedince yayına girer).`); SECILI.clear(); fotoCiz(); });
  $("#secim-sil").addEventListener("click", () => { if (confirm(`${SECILI.size} fotoğraf silinsin mi? Çöp kutusundan geri alınabilir.`)) sil([...SECILI]); });
  $("#kayit-yap").addEventListener("click", kaydet);
  $("#kayit-vazgec").addEventListener("click", () => { if (confirm("Kaydedilmemiş bütün değişiklikler bırakılsın mı?")) { window.onbeforeunload = null; location.reload(); } });
  $("#kayit-goster").addEventListener("click", () => {
    $("#bekleyen-liste").innerHTML = Q.map((i) => `<li>${esc(i._metin)}</li>`).join("") + (SIRA_DEGISTI ? "<li>Albüm sırası</li>" : "");
    $("#bekleyen").showModal();
  });

  function yukle(d) {
    V = d; M = d.m; FOTO = new Map(); SECILI.clear();
    for (const [no, id, album, a, w, h] of d.foto) FOTO.set(no, { no, id, album, a: a || "", w, h });
    ALB = d.albumler.map(([slug, ad, grup, aciklama, n, kapak]) => ({ slug, ad, grup, aciklama, n, kapak }));
    COP = d.cop.map(([no, id, a, album]) => ({ no, id, a, album }));
    ILK_GECMIS = d.gecmis[0] ? d.gecmis[0].zaman : "";
    albumCiz(); fotoCiz(); copCiz(); gecmisCiz();
  }
  fetch("veri.json?t=" + Date.now(), { cache: "no-store" }).then((r) => r.json()).then((d) => {
    yukle(d);
    let s = "foto"; try { s = sessionStorage.getItem("yonetim-sekme") || "foto"; } catch { /* yok */ }
    sekme(s);
  }).catch(() => bildir("Veri yüklenemedi. Sayfayı yenileyin.", true));
})();
