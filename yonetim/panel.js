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

  let MEKAN = [], BENZER = [];
  const farkli = () => { try { return JSON.parse(localStorage.getItem("yonetim-farkli") || "[]"); } catch { return []; } };
  let V, M, FOTO = new Map(), ALB = [], COP = [], Q = [], SECILI = new Set(), GOSTER = 120, SIRA_DEGISTI = false, ILK_GECMIS = "";
  const albumAd = (slug) => (ALB.find((a) => a.slug === slug) || {}).ad || slug;

  const bildir = (metin, hata) => {
    const b = $("#bildiri"); b.textContent = metin; b.className = "bildiri" + (hata ? " hata" : ""); b.hidden = false;
    clearTimeout(bildir.z); bildir.z = setTimeout(() => (b.hidden = true), hata ? 8000 : 4000);
  };

  /* ---------- oturum: e-posta kodu girişinin süresi dolarsa değişiklikler kaybolmadan yeniden giriş ---------- */
  function yenidenGiris() {
    return new Promise((tamam) => {
      const d = $("#oturum"); d.showModal();
      const bitir = () => { window.removeEventListener("message", mesaj); clearInterval(z); d.close(); tamam(); };
      const mesaj = (e) => { if (e.origin === location.origin && e.data === "giris-tamam") bitir(); };
      let z, pen;
      window.addEventListener("message", mesaj); d.oncancel = (e) => { e.preventDefault(); bitir(); };
      $("#oturum-ac").onclick = () => {
        pen = window.open("/yonetim/tamam.html", "giris", "width=520,height=720");
        if (!pen) { location.href = "/yonetim/tamam.html"; return; }
        clearInterval(z); z = setInterval(() => { if (pen.closed) bitir(); }, 800);
      };
    });
  }
  async function yfetch(url, o = {}) {
    for (let deneme = 0; ; deneme++) {
      let r, oturum = false;
      try {
        r = await fetch(url, Object.assign({}, o, { redirect: "manual" }));
        oturum = r.type === "opaqueredirect" || r.status === 0;
      } catch (e) { if (!navigator.onLine || deneme) throw new Error("İnternet bağlantısı yok gibi; bağlantıyı kontrol edip yeniden deneyin."); oturum = true; }
      if (!oturum) return r;
      if (deneme) throw new Error("Giriş yapılamadı; sayfayı yenileyip yeniden deneyin.");
      await yenidenGiris();
    }
  }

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
      const r = await yfetch("/yonetim/api/kaydet", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" },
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
  const fotoAlbumleri = (f) => [...new Set([f.album, ...(f.ekAlbumler || [])])];
  const ekAlbumleriYaz = (f, slugs, zorla = false) => {
    const eski = f.ekAlbumler || [];
    const yeni = [...new Set(slugs)].filter((slug) => slug !== f.album);
    if (!zorla && yeni.length === eski.length && yeni.every((slug) => eski.includes(slug))) return;
    ekle({ tur: "foto", no: f.no, alan: "ek_albumler", deger: yeni, once: eski }, `No. ${f.no}: ek albümler değişti`);
    f.ekAlbumler = yeni; f.degisti = true;
  };
  function gorunen() {
    const alb = $("#f-album").value, bos = $("#f-bos").checked, ts = kucuk($("#f-ara").value.trim()).split(/\s+/).filter(Boolean);
    return [...FOTO.values()].filter((f) => !f.sil && (!alb || fotoAlbumleri(f).includes(alb)) && (!bos || !f.a.trim()) &&
      ts.every((t) => kucuk(f.a).includes(t) || f.no.includes(t)));
  }
  function kart(f) {
    const src = f.yeni ? `/yonetim/api/kucuk/${f.id}` : `${M}/k/${f.id}.webp`;
    return `<div class="kart${SECILI.has(f.no) ? " secili" : ""}${f.degisti ? " degisti" : ""}" data-no="${f.no}">
      <span class="tik" aria-hidden="true">${SECILI.has(f.no) ? "✓" : ""}</span>
      <button class="kalem ince" data-duzenle="${f.no}" type="button">Düzenle</button>
      <img src="${src}" alt="" loading="lazy"${f.dondur ? ` style="transform:rotate(${f.dondur}deg)"` : ""}>
      <div class="bilgi"><b>No. ${f.no}</b> <span>${esc(f.a) || "<i>Açıklama yok</i>"}</span><small>${esc(albumAd(f.album))} · ${f.yayindaAlbum || 0} albümde yayında${fotoAlbumleri(f).length !== (f.yayindaAlbum || 0) ? ` · Kaydedilince ${fotoAlbumleri(f).length}` : ""}</small></div></div>`;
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
      ekAlbumleriYaz(f, f.ekAlbumler || [], !!f.ekAlbumler?.length);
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
    const alb = new Map(ALB.map((a) => [a.slug, a]));
    for (const f of FOTO.values()) if (!f.sil) {
      for (const slug of fotoAlbumleri(f)) { const a = alb.get(slug); if (a) a.n++; }
    }
    fotoCiz(); albumCiz();
  }

  /* ---------- düzenleme penceresi ---------- */
  let DZ = null, DZ_DONDUR = 0, DZ_MEKAN_OTO = false, DZ_KIRP = null;
  const mekanOzet = () => { const s = $$("#d-mekan input:checked").map((c) => c.parentNode.textContent.trim()); $("#d-mekan-ozet").textContent = DZ_MEKAN_OTO ? "otomatik" : (s.join(", ") || "yok"); };
  $("#d-mekan").addEventListener("change", () => { DZ_MEKAN_OTO = false; mekanOzet(); });
  $("#d-mekan-oto").addEventListener("click", () => { DZ_MEKAN_OTO = true; mekanOzet(); });
  const cevir = (d) => { if (DZ_KIRP) { DZ_KIRP = null; $("#d-kirp").textContent = "Kırp"; bildir("Döndürünce kırpma sıfırlandı; gerekirse yeniden kırpın."); } DZ_DONDUR = ((DZ_DONDUR + d) % 360 + 360) % 360; $("#d-resim").style.transform = DZ_DONDUR ? `rotate(${DZ_DONDUR}deg)` : ""; };
  $("#d-sol").addEventListener("click", () => cevir(-90));
  $("#d-sag").addEventListener("click", () => cevir(90));
  $("#d-paylas").addEventListener("click", () => paylas(DZ));
  const ekAlbumSecili = () => $$("#d-ek-albumlar input:checked:not(:disabled)").map((el) => el.value);
  function ekAlbumOzet() {
    const ana = $("#d-album").value, ara = kucuk($("#d-ek-album-ara").value.trim());
    for (const el of $$("#d-ek-albumlar input")) {
      el.disabled = el.value === ana;
      el.parentNode.hidden = el.disabled || (!el.checked && !kucuk(albumAd(el.value)).includes(ara));
    }
    const n = ekAlbumSecili().length;
    $("#d-ek-album-say").textContent = n ? `(${n} seçili)` : "";
  }
  $("#d-album").addEventListener("change", ekAlbumOzet);
  $("#d-ek-album-ara").addEventListener("input", ekAlbumOzet);
  $("#d-ek-albumlar").addEventListener("change", ekAlbumOzet);
  function duzenle(no) {
    const f = FOTO.get(no); DZ = f;
    $("#d-resim").src = `${M}/b/${f.id}.jpg`;
    $("#d-no").textContent = `Fotoğraf No. ${f.no}`;
    $("#d-aciklama").value = f.a;
    $("#d-album").innerHTML = albumSecenek(f.album);
    $("#d-ek-album-ara").value = "";
    $("#d-ek-albumlar").innerHTML = ALB.map((a) =>
      `<label><input type="checkbox" value="${esc(a.slug)}"${(f.ekAlbumler || []).includes(a.slug) ? " checked" : ""}> ${esc(a.ad)}</label>`).join("");
    $("#d-ek-album-kutu").open = !!(f.ekAlbumler || []).length;
    ekAlbumOzet();
    $("#d-sayfa").href = `/foto/${f.no}/`;
    sesCiz(f);
    $("#d-yil").value = f.yil || "";
    DZ_DONDUR = f.dondur || 0; DZ_KIRP = f.kirp || null; $("#d-kirp").textContent = DZ_KIRP ? "Kırpıldı ✓" : "Kırp"; $("#d-resim").style.transform = DZ_DONDUR ? `rotate(${DZ_DONDUR}deg)` : "";
    $("#d-mekan").innerHTML = MEKAN.map(([slug, ad]) => `<label><input type="checkbox" value="${slug}"${f.mekan.includes(slug) ? " checked" : ""}> ${esc(ad)}</label>`).join("");
    DZ_MEKAN_OTO = false; mekanOzet();
    $("#duzenle").showModal();
  }
  $("#duzenle").addEventListener("close", () => {
    const f = DZ, n = $("#duzenle").returnValue;
    if (!f) return;
    if (n === "tamam" || n === "kapak") {
      const a = $("#d-aciklama").value.trim();
      if (a !== f.a) { ekle({ tur: "foto", no: f.no, alan: "a", deger: a, once: f.a }, `No. ${f.no} açıklaması`); f.a = a; f.degisti = true; }
      const yeni = $("#d-album").value;
      const ekler = ekAlbumSecili();
      if (yeni !== f.album) tasi([f.no], yeni);
      ekAlbumleriYaz(f, ekler);
      const yil = $("#d-yil").value.trim();
      if (yil !== String(f.yil || "")) { ekle({ tur: "foto", no: f.no, alan: "yil", deger: yil, once: f.yil || "" }, `No. ${f.no} yılı: ${yil || "silindi"}`); f.yil = yil; f.degisti = true; }
      const mk = DZ_MEKAN_OTO ? null : $$("#d-mekan input:checked").map((c) => c.value);
      if (DZ_MEKAN_OTO ? f.elleMekan : JSON.stringify(mk) !== JSON.stringify(f.mekan)) {
        ekle({ tur: "foto", no: f.no, alan: "mekan", deger: mk, once: f.elleMekan ? f.mekan : null }, `No. ${f.no} mekânları: ${mk ? mk.join(", ") || "yok" : "otomatik"}`);
        if (mk) f.mekan = mk; f.elleMekan = !!mk; f.degisti = true;
      }
      if (JSON.stringify(DZ_KIRP) !== JSON.stringify(f.kirp || null)) { ekle({ tur: "foto", no: f.no, alan: "kirp", deger: DZ_KIRP, once: f.kirp || null }, `No. ${f.no} ${DZ_KIRP ? "kırpıldı" : "kırpması kaldırıldı"}`); f.kirp = DZ_KIRP; f.degisti = true; }
      if (DZ_DONDUR !== (f.dondur || 0)) { ekle({ tur: "foto", no: f.no, alan: "dondur", deger: DZ_DONDUR, once: f.dondur || 0 }, `No. ${f.no} ${DZ_DONDUR}° döndürüldü`); f.dondur = DZ_DONDUR; f.degisti = true; }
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
    const kapak = (a) => { const f = (a.kapak && FOTO.get(a.kapak)) || [...FOTO.values()].find((x) => fotoAlbumleri(x).includes(a.slug) && !x.sil); return f ? `${M}/k/${f.id}.webp` : ""; };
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
      const bagli = [...FOTO.values()].filter((f) => !f.sil && fotoAlbumleri(f).includes(a.slug));
      tasi(bagli.filter((f) => f.album === a.slug).map((f) => f.no), hedef);
      for (const f of bagli) if ((f.ekAlbumler || []).includes(a.slug)) {
        ekAlbumleriYaz(f, f.ekAlbumler.map((slug) => slug === a.slug ? hedef : slug));
      }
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
    $("#cop-sayi").textContent = COP.length || "";
    $("#c-izgara").innerHTML = COP.map((c) => `<div class="kart" data-cop="${c.no}"><img src="${c.yeni ? `${M}/k/${c.id}.webp` : `/yonetim/api/kucuk/${c.id}`}" alt="" loading="lazy">
      <div class="bilgi"><b>No. ${c.no}</b> <span>${esc(c.a) || "<i>Açıklama yok</i>"}</span><small>${esc(albumAd(c.album))}</small>
      <button class="ince" data-geri="${c.no}" type="button">Geri al</button></div></div>`).join("") || "<p>Çöp kutusu boş.</p>";
  }
  $("#c-bosalt").addEventListener("click", () => {
    if (!COP.length) { bildir("Çöp kutusu zaten boş."); return; }
    if (!confirm(`Çöp kutusundaki ${COP.length} fotoğraf kalıcı olarak silinsin mi? Bunlar artık çöp kutusunda da görünmez. (Yanlışlıkla olursa Geçmiş sekmesinden geri alınabilir.)`)) return;
    COP.forEach((c) => ekle({ tur: "foto", no: c.no, alan: "sil", deger: "kalici", once: true }, `No. ${c.no} kalıcı silindi`));
    COP = []; sayilariGuncelle(); copCiz();
    bildir("Çöp kutusu boşaltıldı. Aşağıdaki “Kaydet ve yayınla” ile kesinleşir.");
  });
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
    if (i.tur === "foto" && i.alan === "sil") return i.deger === "kalici" ? `No. ${i.no} kalıcı silindi` : i.deger ? `No. ${i.no} silindi` : `No. ${i.no} geri alındı`;
    if (i.tur === "foto" && i.alan === "a") return `No. ${i.no} açıklaması: “${(i.deger || "").slice(0, 80)}”`;
    if (i.tur === "foto" && i.alan === "yil") return `No. ${i.no} yılı: ${i.deger || "silindi"}`;
    if (i.tur === "foto" && i.alan === "mekan") return `No. ${i.no} mekânları: ${Array.isArray(i.deger) ? i.deger.join(", ") || "yok" : "otomatik"}`;
    if (i.tur === "foto" && i.alan === "dondur") return `No. ${i.no} ${i.deger}° döndürüldü`;
    if (i.tur === "foto" && i.alan === "kirp") return `No. ${i.no} ${i.deger ? "kırpıldı" : "kırpması kaldırıldı"}`;
    if (i.tur === "video_bilgi") return i.alan === "sil" ? `Video okur bilgisi kaldırıldı: “${(i.once || "").slice(0, 80)}”` : `Video okur bilgisi düzeltildi: “${(i.deger || "").slice(0, 80)}”`;
    if (i.tur === "veri") return `${i.deger} güncellendi`;
    if (i.tur === "vekil") return `Vekil kaydı düzeltildi: ${i.deger}`;
    if (i.tur === "kopya") return `No. ${i.no}, No. ${i.deger} ile birleştirildi`;
    if (i.tur === "arastirma") return `Araştırma dosyası ${i.alan === "ekle" ? "eklendi" : "düzenlendi"}: ${i.deger} (${i.no})`;
    if (i.tur === "duyuru") return i.alan === "sil" ? `Duyuru kaldırıldı: ${i.once}` : `Duyuru eklendi: ${i.deger}`;
    if (i.tur === "sehit") return i.alan === "ekle" ? `Şehit kaydı eklendi: ${i.deger} (${i.no})` : `Şehit kaydı düzeltildi: ${i.deger} (${i.no})`;
    if (i.tur === "bilgi") return i.alan === "sil" ? `No. ${i.no} okur bilgisi kaldırıldı: “${(i.once || "").slice(0, 80)}”` : `No. ${i.no} okur bilgisi düzeltildi: “${(i.deger || "").slice(0, 80)}”`;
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
        ${g.islemler.some((i) => tersi(i)) ? `<button class="ince" data-gerial="${k}">Bu kaydı geri al</button>` : ""}</li>`;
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
  const ESKI_AD = { site: "yayin" };  // eski sekme adları (kayıtlı oturumlar, bağlantılar)
  function sekme(ad) {
    ad = ESKI_AD[ad] || ad;
    if (!document.getElementById("s-" + ad)) ad = "basla";
    const dugme = $(`.sekmeler button[data-sekme="${ad}"]`);
    if (dugme) $("#bolum-ad").textContent = dugme.firstChild.textContent.trim();
    menuKapat();
    $$(".sekmeler button").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.sekme === ad)));
    $$(".sekme").forEach((s) => (s.hidden = s.id !== "s-" + ad));
    $("#secim").hidden = ad !== "foto" || !SECILI.size;
    try { sessionStorage.setItem("yonetim-sekme", ad); } catch { /* yok */ }
    if (ad === "bilgi") { bilgiYukle(); yillarYukle(); }
    if (ad === "yayindaki" && !YB) ybYukle();
    if (ad === "defter") dfYukle();
    if (ad === "basla") { baslaCiz(); populerYukle(); }
    window.scrollTo(0, 0);
    if (ad === "arastirma" && !AR && !AR_L) arYukle();
    if (ad === "yayin") stYukle();
    if (ad === "duyuru") duYukle();
    if (ad === "mekan" && !MK) mkYukle();
    if (ad === "kopya") kopyaCiz();
    if (ad === "eskiyeni" && !EY) eyYukle();
    if (ad === "vekil" && !VK) vkYukle();
    if (ad === "katki" && !KT) ktYukle();
    if (ad === "sehit" && !SH) shYukle();
    if (ad === "yukle") $("#y-album").innerHTML = albumSecenek("okurlardan");
    if (ad === "hafiza" && typeof hfCiz === "function") hfCiz();
    if (ad === "video" && typeof vdCiz === "function") vdCiz();
  }
  /* telefonda klavye açılınca pencereler görünen alana sığsın; yazılan kutu ekranın ortasına gelsin */
  if (window.visualViewport) {
    const vv = window.visualViewport, ayarla = () => document.documentElement.style.setProperty("--gorunen", vv.height + "px");
    vv.addEventListener("resize", ayarla); ayarla();
  }
  document.addEventListener("focusin", (e) => {
    const k = e.target.closest("dialog textarea, dialog input:not([type=checkbox]):not([type=file])");
    if (k && matchMedia("(max-width: 700px)").matches) setTimeout(() => k.scrollIntoView({ block: "center", behavior: "smooth" }), 300);
  });

  /* menü açıklama balonu (yalnız fareyle; telefonda açıklama menüde yazılı) */
  const ipucu = document.createElement("div"); ipucu.className = "ipucu"; ipucu.setAttribute("aria-hidden", "true"); document.body.append(ipucu);
  let ipZ;
  const ipGizle = () => { clearTimeout(ipZ); ipucu.classList.remove("gor"); };
  $("#yan").addEventListener("mouseover", (e) => {
    const b = e.target.closest("[data-ipucu]"); if (!b || !matchMedia("(hover: hover) and (min-width: 1000px)").matches) return;
    clearTimeout(ipZ); ipZ = setTimeout(() => {
      ipucu.textContent = b.dataset.ipucu; const r = b.getBoundingClientRect();
      ipucu.style.left = (r.right + 12) + "px"; ipucu.style.top = Math.max(8, r.top + r.height / 2 - ipucu.offsetHeight / 2) + "px"; ipucu.classList.add("gor");
    }, 250);
  });
  $("#yan").addEventListener("mouseout", (e) => { if (!e.relatedTarget || !e.relatedTarget.closest || e.relatedTarget.closest("[data-ipucu]") !== e.target.closest("[data-ipucu]")) ipGizle(); });
  $("#yan").addEventListener("click", ipGizle); window.addEventListener("scroll", ipGizle, { passive: true });
  function menuKapat() { $("#yan").classList.remove("acik"); document.body.classList.remove("menu-acik"); $("#menu-ac").setAttribute("aria-expanded", "false"); }
  $("#menu-ac").addEventListener("click", (e) => {
    e.stopPropagation(); const a = $("#yan").classList.toggle("acik"); document.body.classList.toggle("menu-acik", a); $("#menu-ac").setAttribute("aria-expanded", String(a));
    window.scrollTo(0, 0);
  });
  $("#yan-kapat").addEventListener("click", (e) => { e.stopPropagation(); menuKapat(); });
  document.addEventListener("click", (e) => { if ($("#yan").classList.contains("acik") && !e.target.closest("#yan")) menuKapat(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") menuKapat(); });
  let ST_SON = null;
  function baslaCiz() {
    const nb = BILGI.length; $("#pb-bilgi").textContent = nb; $("#pb-bilgi").classList.toggle("uyari", nb > 0);
    const y = ST_SON; $("#pb-yayin").textContent = y ? ({ basarili: "Yayında", hata: "Hata", suruyor: "Sürüyor" }[y.durum] || "?") : "…";
    $("#pb-yayin").classList.toggle("uyari", !!y && y.durum === "hata");
    const g = (V && V.gecmis || [])[0]; $("#pb-gecmis").textContent = g ? new Date(g.zaman).toLocaleDateString("tr-TR", { day: "numeric", month: "short" }) : "—";
  }
  /* ---------- bildirimler: zil, menü sayıları, sekme başlığı, isteğe bağlı masaüstü bildirimi ---------- */
  let GELEN_N = null, ONCEKI_TOPLAM = null;
  const BASLIK = document.title;
  async function gelenSay() {
    try { const j = await (await yfetch("/yonetim/api/bildirim", { cache: "no-store" })).json(); if (j.ok) GELEN_N = j.gelen; } catch { /* sayılamadı */ }
  }
  function bildirimCiz() {
    const nb = BILGI.length, ng = GELEN_N || 0, hata = !!ST_SON && ST_SON.durum === "hata", nt = (typeof TAHMIN !== "undefined" ? TAHMIN.length : 0), nq = Q.length;
    const O = [];
    if (nb) O.push(["bilgi", `${nb} okur bilgisi onay bekliyor`, nb]);
    if (ng) O.push(["gelen", `${ng} okur fotoğrafı onay bekliyor`, ng]);
    if (hata) O.push(["yayin", "Son değişiklik yayına alınamadı", "!"]);
    if (nq) O.push(["foto", `${nq} değişiklik kaydedilmeyi bekliyor`, nq]);
    if (nt) O.push(["bilgi", `${nt} fotoğrafa okurlar yıl tahmini verdi`, nt]);
    const toplam = nb + ng + (hata ? 1 : 0);
    $("#zil-sayi").textContent = toplam || "";
    $("#gelen-sayi").textContent = ng || "";
    $("#zil-ogeler").innerHTML = O.map(([k, m, n]) => `<li><button type="button" data-git="${k}">${esc(m)} <span class="rozet${k === "bilgi" && m.includes("yıl") ? " soluk" : ""}">${n}</span></button></li>`).join("") || '<li class="bos">Bekleyen bir şey yok.</li>';
    $("#zil-zaman").textContent = "Son bakış " + new Date().toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" });
    document.title = (toplam ? `(${toplam}) ` : "") + BASLIK;
    if (GELEN_N !== null) { $("#pb-gelen").textContent = ng; $("#pb-gelen").classList.toggle("uyari", ng > 0); }
    if (ONCEKI_TOPLAM !== null && toplam > ONCEKI_TOPLAM) {
      const yeni = toplam - ONCEKI_TOPLAM, m = `${yeni} yeni bildirim: ${O.filter((o) => o[0] !== "foto").map((o) => o[1]).join(", ")}`;
      bildir(m);
      if ("Notification" in window && Notification.permission === "granted" && document.hidden) {
        try { const n = new Notification("Eski Denizli yönetim", { body: m, icon: "/img/logo-objektif-128.webp", tag: "ed-yonetim" }); n.onclick = () => { window.focus(); sekme(O[0][0]); n.close(); }; } catch { /* yok */ }
      }
    }
    ONCEKI_TOPLAM = toplam;
    $("#zil-masa").hidden = !("Notification" in window) || Notification.permission !== "default";
  }
  async function bildirimYenile() {
    await Promise.all([bilgiYukle(true), gelenSay(), stYukle(), typeof yillarYukle === "function" ? yillarYukle(true) : null]);
    bildirimCiz(); if (!$("#s-basla").hidden) baslaCiz();
  }
  setInterval(() => { if (!document.hidden) bildirimYenile(); }, 3 * 60 * 1000);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) bildirimYenile(); });
  $("#zil").addEventListener("click", (e) => {
    e.stopPropagation(); const l = $("#zil-liste"); l.hidden = !l.hidden; $("#zil").setAttribute("aria-expanded", String(!l.hidden));
    if (!l.hidden) bildirimCiz();
  });
  $("#zil-liste").addEventListener("click", (e) => { const b = e.target.closest("[data-git]"); if (b) { $("#zil-liste").hidden = true; sekme(b.dataset.git); } });
  document.addEventListener("click", (e) => { if (!$("#zil-liste").hidden && !e.target.closest(".zil-kutu")) $("#zil-liste").hidden = true; });
  $("#zil-masa").addEventListener("click", async () => {
    const r = await Notification.requestPermission(); $("#zil-masa").hidden = r !== "default";
    bildir(r === "granted" ? "Masaüstü bildirimleri açık: panel açık durdukça yeni bir şey gelince haber verilir." : "Masaüstü bildirimlerine izin verilmedi.", r !== "granted");
  });
  window.addEventListener("hashchange", () => { if (location.hash.length > 1) sekme(location.hash.slice(1)); });
  let POP = null;
  async function populerYukle() {
    if (POP) return;
    try {
      const d = await (await fetch("/api/populer", { cache: "no-store" })).json(); if (!d.ok) throw new Error(d.hata || "veri yok");
      POP = d;
      $("#pb-ziyaret").textContent = d.ziyaretci30.toLocaleString("tr-TR");
      $("#pb-populer").innerHTML = d.foto.slice(0, 10).map((f) => `<li><img src="${M}/k/${esc(f.id)}.webp" alt="" loading="lazy"><span><small>No. ${esc(f.no)}</small><br>${esc((f.a || "Açıklama yok").slice(0, 70))}</span><b>${f.goruntu.toLocaleString("tr-TR")}</b></li>`).join("")
        || "<li class=\"bos\">Henüz yeterli veri yok; birkaç gün içinde dolar.</li>";
      $("#pb-pop-not").textContent = `Son güncelleme: ${new Date(d.guncel).toLocaleString("tr-TR", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" })}. Yalnız sitedeki istatistik iznini kabul eden ziyaretçiler sayılır; sağdaki sayı son 7 gündeki görüntülenme.`;
    } catch (e) { $("#pb-ziyaret").textContent = "—"; $("#pb-populer").innerHTML = `<li class="bos">Google Analytics verisi şu an alınamadı.</li>`; }
  }
  $("#s-basla").addEventListener("click", (e) => { const b = e.target.closest("[data-git]"); if (b) sekme(b.dataset.git); });
  $("#pb-ara").addEventListener("keydown", (e) => {
    if (e.key !== "Enter") return;
    const q = $("#pb-ara").value.trim(); sekme("foto"); $("#f-ara").value = q; $("#f-ara").dispatchEvent(new Event("input", { bubbles: true })); $("#f-ara").focus();
  });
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

  /* ---------- kırpma: döndürülmüş görüntü üzerinde dikdörtgen çizilir, oranlar (0–1) saklanır ---------- */
  let KR = null, K0 = null;
  function kirpAc() {
    const f = DZ, tv = $("#k-tuval"), im = new Image();
    im.onload = () => {
      const d = DZ_DONDUR, yan = d === 90 || d === 270, W = yan ? im.naturalHeight : im.naturalWidth, H = yan ? im.naturalWidth : im.naturalHeight;
      tv.width = W; tv.height = H;
      const c = tv.getContext("2d"); c.save(); c.translate(W / 2, H / 2); c.rotate(d * Math.PI / 180); c.drawImage(im, -im.naturalWidth / 2, -im.naturalHeight / 2); c.restore();
      KR = DZ_KIRP ? [...DZ_KIRP] : null; kutuCiz(); $("#kirpici").showModal();
    };
    im.src = `${M}/b/${f.id}.jpg`;
  }
  function kutuCiz() {
    const k = $("#k-kutu"), tv = $("#k-tuval");
    if (!KR) { k.hidden = true; return; }
    k.hidden = false;
    Object.assign(k.style, { left: KR[0] * tv.clientWidth + "px", top: KR[1] * tv.clientHeight + "px", width: KR[2] * tv.clientWidth + "px", height: KR[3] * tv.clientHeight + "px" });
  }
  const oran = (e) => { const r = $("#k-tuval").getBoundingClientRect(); return [Math.min(1, Math.max(0, (e.clientX - r.left) / r.width)), Math.min(1, Math.max(0, (e.clientY - r.top) / r.height))]; };
  $("#k-tuval").addEventListener("pointerdown", (e) => { K0 = oran(e); KR = null; e.target.setPointerCapture(e.pointerId); });
  $("#k-tuval").addEventListener("pointermove", (e) => { if (!K0) return; const [x, y] = oran(e); KR = [Math.min(K0[0], x), Math.min(K0[1], y), Math.abs(x - K0[0]), Math.abs(y - K0[1])]; kutuCiz(); });
  $("#k-tuval").addEventListener("pointerup", () => { K0 = null; if (KR && (KR[2] < 0.03 || KR[3] < 0.03)) { KR = null; kutuCiz(); } });
  $("#d-kirp").addEventListener("click", kirpAc);
  $("#k-uygula").addEventListener("click", () => { DZ_KIRP = KR; $("#d-kirp").textContent = DZ_KIRP ? "Kırpıldı ✓" : "Kırp"; $("#kirpici").close(); });
  $("#k-kaldir").addEventListener("click", () => { DZ_KIRP = null; KR = null; $("#d-kirp").textContent = "Kırp"; $("#kirpici").close(); });

  /* ---------- sesli hatıra ---------- */
  function sesCiz(f) {
    const L = (V.sesler || []).filter((x) => x.no === f.no);
    $("#d-ses-ozet").textContent = L.length ? `${L.length} kayıt` : "yok";
    $("#d-sesler").innerHTML = L.map((x) => `<p><audio controls preload="none" src="/${esc(x.dosya)}"></audio><br><small>${esc(x.kisi || "")} ${esc(x.not || "")}</small> <button type="button" class="tehlike" data-ses-sil="${esc(x.dosya)}">Kaldır</button></p>`).join("");
    $("#d-ses").value = ""; $("#d-ses-durum").textContent = "";
  }
  $("#d-ses-yukle").addEventListener("click", async () => {
    const dosya = $("#d-ses").files[0], d = $("#d-ses-durum");
    if (!dosya) { d.textContent = "Önce bir ses dosyası seçin."; return; }
    const v = new FormData(); v.append("no", DZ.no); v.append("ses", dosya); v.append("kisi", $("#d-ses-kisi").value); v.append("not", $("#d-ses-not").value);
    $("#d-ses-yukle").disabled = true; d.textContent = "Yükleniyor…";
    try {
      const r = await yfetch("/yonetim/api/ses", { method: "POST", headers: { "x-gelen": "1" }, body: v });
      const j = await r.json().catch(() => ({}));
      if (!r.ok || !j.ok) throw new Error(j.hata || `Sunucu ${r.status}`);
      (V.sesler ||= []).push({ no: DZ.no, dosya: j.dosya, kisi: $("#d-ses-kisi").value, not: $("#d-ses-not").value });
      d.textContent = "Yüklendi; 1–2 dakika içinde fotoğrafın sayfasında çalınabilir olacak.";
    } catch (e) { d.textContent = "Yüklenemedi: " + e.message; }
    $("#d-ses-yukle").disabled = false;
  });
  $("#d-sesler").addEventListener("click", async (e) => {
    const dosya = e.target.dataset.sesSil; if (!dosya || !confirm("Bu sesli hatıra kaldırılsın mı?")) return;
    const r = await yfetch("/yonetim/api/ses", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" }, body: JSON.stringify({ islem: "sil", dosya }) });
    if (r.ok) { V.sesler = V.sesler.filter((x) => x.dosya !== dosya); sesCiz(DZ); bildir("Kaldırıldı; site 1–2 dakika içinde güncellenir."); }
  });

  /* ---------- paylaşım hazırlama ---------- */
  async function paylas(f) {
    const metin = `${f.a ? f.a + "\n\n" : ""}Eski Denizli arşivi, Fotoğraf No. ${f.no}`, url = `https://eskidenizli.com/foto/${f.no}/`;
    try {
      const b = await (await fetch(`${M}/b/${f.id}.jpg`)).blob();
      const dosya = new File([b], `eski-denizli-${f.no}.jpg`, { type: "image/jpeg" });
      if (navigator.canShare && navigator.canShare({ files: [dosya] })) { await navigator.share({ files: [dosya], text: metin + "\n" + url }); return; }
      const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = dosya.name; a.click();
      await navigator.clipboard.writeText(metin + "\n" + url);
      bildir("Fotoğraf indirildi, metni panoya kopyalandı. Facebook'ta yeni gönderiye yapıştırın.");
    } catch (e) { if (e.name !== "AbortError") bildir("Paylaşım hazırlanamadı: " + e.message, true); }
  }

  /* ---------- hızlı açıklama modu: liste sabittir; önceki/sonraki ile gezilir, yazılan geri dönünce görünür ---------- */
  let HZ = [], HI = 0, HM = new Set();
  $("#h-mekan").addEventListener("click", (e) => {
    const b = e.target.closest("[data-m]"); if (!b) return;
    HM.has(b.dataset.m) ? HM.delete(b.dataset.m) : HM.add(b.dataset.m);
    b.setAttribute("aria-pressed", String(HM.has(b.dataset.m))); $("#h-aciklama").focus();
  });
  function hizliGoster() {
    if (HI < 0) HI = 0;
    if (HI >= HZ.length) { $("#hizli").close(); bildir("Listenin sonuna geldiniz. Kaydetmeyi unutmayın."); return; }
    const f = HZ[HI];
    $("#h-resim").src = `${M}/b/${f.id}.jpg`; $("#h-resim").style.transform = f.dondur ? `rotate(${f.dondur}deg)` : "";
    $("#h-resim").style.opacity = f.sil ? ".3" : "";
    $("#h-no").textContent = `Fotoğraf No. ${f.no} · ${albumAd(f.album)}${f.sil ? " · SİLİNDİ" : ""}`;
    const kalan = HZ.slice(HI).filter((x) => !x.a.trim() && !x.sil).length;
    $("#h-say").textContent = `${HI + 1} / ${HZ.length} · ${kalan} fotoğraf açıklama bekliyor`;
    $("#h-aciklama").value = f.a || ""; $("#h-yil").value = f.yil || ""; $("#h-aciklama").focus();
    HM = new Set(f.mekan || []);
    $("#h-mekan").innerHTML = MEKAN.map(([slug, ad]) => `<button type="button" data-m="${slug}" aria-pressed="${HM.has(slug)}">${esc(ad)}</button>`).join("");
    $("#h-onceki").disabled = HI === 0; $("#h-sil").textContent = f.sil ? "Silmeyi geri al" : "Sil";
    const sonraki = HZ[HI + 1]; if (sonraki) new Image().src = `${M}/b/${sonraki.id}.jpg`;
  }
  $("#ac-hizli").addEventListener("click", () => {
    HZ = gorunen().filter((f) => !f.a.trim()); HI = 0;
    if (!HZ.length) { bildir("Görünen fotoğrafların hepsinin açıklaması var. Süzgeci değiştirin."); return; }
    $("#hizli").showModal(); hizliGoster();
  });
  const hizliYaz = () => {  // ekrandaki açıklama/yıl değiştiyse değişikliğe ekler
    const f = HZ[HI]; if (!f) return;
    const a = $("#h-aciklama").value.trim(), y = $("#h-yil").value.trim();
    if (a !== f.a.trim()) { ekle({ tur: "foto", no: f.no, alan: "a", deger: a, once: f.a }, `No. ${f.no} açıklaması`); f.a = a; f.degisti = true; }
    if (y !== String(f.yil || "")) { ekle({ tur: "foto", no: f.no, alan: "yil", deger: y, once: f.yil || "" }, `No. ${f.no} yılı: ${y || "silindi"}`); f.yil = y; f.degisti = true; }
    const mk = [...HM].sort(), eski = [...(f.mekan || [])].sort();
    if (JSON.stringify(mk) !== JSON.stringify(eski)) { ekle({ tur: "foto", no: f.no, alan: "mekan", deger: mk, once: f.elleMekan ? f.mekan : null }, `No. ${f.no} yer: ${mk.join(", ") || "yok"}`); f.mekan = mk; f.elleMekan = true; f.degisti = true; }
  };
  const git = (d) => { hizliYaz(); HI += d; hizliGoster(); };
  $("#h-kaydet").addEventListener("click", () => git(1));
  $("#h-gec").addEventListener("click", () => { HI++; hizliGoster(); });
  $("#h-sonraki").addEventListener("click", () => git(1));
  $("#h-onceki").addEventListener("click", () => git(-1));
  $("#h-sil").addEventListener("click", () => {
    const f = HZ[HI];
    if (f.sil) {  // silmeyi geri al
      ekle({ tur: "foto", no: f.no, alan: "sil", deger: false, once: true }, `No. ${f.no} geri alındı`);
      f.sil = false; COP = COP.filter((c) => c.no !== f.no); sayilariGuncelle(); copCiz(); hizliGoster(); return;
    }
    sil([f.no]); HI++; hizliGoster();
  });
  $("#h-aciklama").addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); git(1); } });
  $("#hizli").addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "ArrowRight") { e.preventDefault(); git(1); }
    if ((e.ctrlKey || e.metaKey) && e.key === "ArrowLeft") { e.preventDefault(); git(-1); }
  });
  $("#hizli").addEventListener("close", () => { hizliYaz(); fotoCiz(); });

  /* ---------- bul ve değiştir ---------- */
  const bulunan = () => { const b = $("#b-bul").value; return b ? [...FOTO.values()].filter((f) => !f.sil && f.a.includes(b)) : []; };
  function bulCiz() {
    const b = $("#b-bul").value, y = $("#b-yerine").value, L = bulunan();
    $("#b-say").textContent = b ? `${L.length} açıklamada geçiyor` : "";
    $("#b-ornek").innerHTML = L.slice(0, 30).map((f) => { const i = f.a.indexOf(b); return `<li>No. ${f.no}: …${esc(f.a.slice(Math.max(0, i - 40), i))}<del>${esc(b)}</del><ins>${esc(y)}</ins>${esc(f.a.slice(i + b.length, i + b.length + 40))}…</li>`; }).join("");
  }
  $("#ac-bul").addEventListener("click", () => { $("#bul").showModal(); $("#b-bul").focus(); });
  $("#b-bul").addEventListener("input", bulCiz); $("#b-yerine").addEventListener("input", bulCiz);
  $("#b-uygula").addEventListener("click", () => {
    const b = $("#b-bul").value, y = $("#b-yerine").value, L = bulunan();
    if (!b || !L.length || !confirm(`${L.length} açıklamada “${b}” → “${y}” değiştirilsin mi?`)) return;
    for (const f of L) { const a = f.a.split(b).join(y); ekle({ tur: "foto", no: f.no, alan: "a", deger: a, once: f.a }, `No. ${f.no}: “${b}” → “${y}”`); f.a = a; f.degisti = true; }
    $("#bul").close(); fotoCiz(); bildir(`${L.length} açıklama düzeltildi (kaydedince yayına girer).`);
  });

  /* ---------- kopyalar: birleştir (data/tekrarlar.json) ya da "farklı" (data/benzer-farkli.json) ---------- */
  const kopyaListe = () => BENZER.filter(([x, y]) => FOTO.get(x) && FOTO.get(y) && !FOTO.get(x).sil && !FOTO.get(y).sil);
  function kopyaSay() { const n = kopyaListe().length; $("#kopya-sayi").textContent = n ? `(${n})` : ""; $("#k-say").textContent = n ? `(${n})` : ""; }
  function kopyaCiz() {
    const L = kopyaListe();
    $("#k-liste").innerHTML = L.map(([x, y]) => { const a = FOTO.get(x), b = FOTO.get(y);
      const fig = (f) => `<figure><img src="${M}/k/${f.id}.webp" alt="" loading="lazy"><figcaption><b>No. ${f.no}</b> · ${esc(albumAd(f.album))}<br>${esc(f.a.slice(0, 120)) || "<i>Açıklama yok</i>"}</figcaption></figure>`;
      return `<div class="cift" data-x="${x}" data-y="${y}">${fig(a)}${fig(b)}<p class="dugmeler"><button type="button" data-tut="${x}" data-kaldir="${y}">No. ${x} kalsın</button><button type="button" data-tut="${y}" data-kaldir="${x}">No. ${y} kalsın</button><button type="button" class="ince" data-farkli>Farklı fotoğraflar</button></p><p class="durum"></p></div>`; }).join("") || "<p>Olası kopya kalmadı.</p>";
    kopyaSay();
  }
  $("#ac-kopya").addEventListener("click", () => sekme("kopya"));
  $("#k-liste").addEventListener("click", async (e) => {
    const c = e.target.closest(".cift"), b = e.target.closest("button"); if (!c || !b) return;
    const birlestir = b.dataset.tut, d = c.querySelector(".durum");
    if (birlestir && !confirm(`No. ${b.dataset.kaldir} sitede ayrıca görünmeyecek; bağlantısı ve okur bilgileri No. ${b.dataset.tut}'e gidecek. Birleştirilsin mi?`)) return;
    if (!birlestir && b.dataset.farkli === undefined) return;
    c.querySelectorAll("button").forEach((x) => (x.disabled = true)); d.textContent = "Kaydediliyor…";
    try {
      await veriYaz(birlestir ? { islem: "birlestir", kaldir: b.dataset.kaldir, tut: b.dataset.tut } : { islem: "farkli", x: c.dataset.x, y: c.dataset.y });
      const k = c.dataset.x + "-" + c.dataset.y;
      if (!birlestir) { try { localStorage.setItem("yonetim-farkli", JSON.stringify(farkli().concat([k]))); } catch { /* yok */ } }
      BENZER = BENZER.filter(([x, y]) => x + "-" + y !== k); c.remove(); kopyaSay();
      if (!$("#k-liste .cift")) $("#k-liste").innerHTML = "<p>Olası kopya kalmadı.</p>";
      bildir(birlestir ? `Birleştirildi; 1–2 dakika içinde sitede.` : "Kaydedildi: bu ikisi bir daha sorulmaz.");
    } catch (err) { d.textContent = err.message; c.querySelectorAll("button").forEach((x) => (x.disabled = false)); }
  });

  /* ---------- okur bilgileri ---------- */
  let BILGI = [];
  async function bilgiYukle(sessiz) {
    try { BILGI = await (await yfetch("/yonetim/api/bilgiler", { cache: "no-store" })).json(); } catch { BILGI = []; }
    $("#bilgi-sayi").textContent = BILGI.length || "";
    if (ONCEKI_TOPLAM !== null) bildirimCiz();
    if (!$("#s-basla").hidden) baslaCiz();
    if (sessiz) return;
    $("#b-liste").innerHTML = BILGI.map((b) => { const f = FOTO.get(b.no) || {};
      return `<div class="bilgi-kart" data-id="${esc(b.id)}"><a href="/foto/${esc(b.no)}/" target="_blank"><img src="${f.id ? `${M}/k/${f.id}.webp` : ""}" alt=""></a>
      <div class="alan"><p class="no">No. ${esc(b.no)} <small>${new Date(b.tarih).toLocaleString("tr-TR")}${b.kaynak === "facebook" ? " · Facebook yorumu" : ""}${b.iletisim ? " · " + esc(b.iletisim) : ""}</small></p>
      ${f.a ? `<small>Şimdiki açıklama: ${esc(f.a.slice(0, 160))}</small>` : "<small>Bu fotoğrafın açıklaması yok.</small>"}
      <label>Bilgi<textarea rows="3" data-metin>${esc(b.metin)}</textarea></label>
      <label>Gönderen adı<input data-gonderen value="${esc(b.ad)}"></label>
      ${f.a ? "" : `<label class="kutu"><input type="checkbox" data-aciklama checked> Açıklama olarak da kullan</label>`}
      <p class="dugmeler"><button type="button" data-onay>Onayla</button><button type="button" class="tehlike" data-bsil>Sil</button></p><p class="durum"></p></div></div>`; }).join("") || "<p>Bekleyen bilgi yok.</p>";
  }
  $("#b-liste").addEventListener("click", async (e) => {
    const k = e.target.closest(".bilgi-kart"); if (!k || !(e.target.dataset.onay !== undefined || e.target.dataset.bsil !== undefined)) return;
    const id = k.dataset.id, b = BILGI.find((x) => x.id === id), f = FOTO.get(b.no) || {}, d = k.querySelector(".durum");
    const onay = e.target.dataset.onay !== undefined;
    if (!onay && !confirm("Bu bilgi silinsin mi?")) return;
    e.target.disabled = true; d.textContent = onay ? "Yayına alınıyor…" : "";
    const r = await yfetch("/yonetim/api/bilgiler", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" }, body: JSON.stringify(onay
      ? { islem: "onay", id, fid: f.id, metin: k.querySelector("[data-metin]").value, gonderen: k.querySelector("[data-gonderen]").value, aciklamaYap: !!(k.querySelector("[data-aciklama]") || {}).checked }
      : { islem: "sil", id }) });
    const j = await r.json().catch(() => ({}));
    if (r.ok && j.ok) { k.remove(); BILGI = BILGI.filter((x) => x.id !== id); $("#bilgi-sayi").textContent = BILGI.length || ""; bildirimCiz(); if (onay) bildir("Bilgi onaylandı; 1–2 dakika içinde fotoğrafın sayfasında görünür."); }
    else { d.textContent = j.hata || "Olmadı."; e.target.disabled = false; }
  });

  $("#b-hepsi").addEventListener("click", async (e) => {
    const kartlar = $$("#b-liste .bilgi-kart"); if (!kartlar.length) return;
    if (!confirm(`${kartlar.length} bilgi olduğu gibi onaylansın mı? (İstediklerinizi önce düzeltebilir ya da silebilirsiniz.)`)) return;
    const liste = kartlar.map((k) => { const b = BILGI.find((x) => x.id === k.dataset.id), f = FOTO.get(b.no) || {};
      return { id: b.id, fid: f.id, metin: k.querySelector("[data-metin]").value, gonderen: k.querySelector("[data-gonderen]").value, aciklamaYap: !!(k.querySelector("[data-aciklama]") || {}).checked }; });
    e.target.disabled = true; e.target.textContent = "Onaylanıyor…";
    const r = await yfetch("/yonetim/api/bilgiler", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" }, body: JSON.stringify({ islem: "onay_toplu", liste }) });
    const j = await r.json().catch(() => ({}));
    e.target.disabled = false; e.target.textContent = "Görünenlerin hepsini onayla";
    if (r.ok && j.ok) { bildir(`${j.sayi} bilgi onaylandı; 1–2 dakika içinde sitede.`); bilgiYukle(); } else bildir(j.hata || "Onaylanamadı.", true);
  });

  /* ---------- ziyaretçi defteri: mesajlar doğrudan yayında, burada silinir ---------- */
  let DF = [];
  async function dfYukle() {
    $("#df-liste").innerHTML = "<p>Yükleniyor…</p>";
    try { DF = await (await yfetch("/yonetim/api/defter", { cache: "no-store" })).json(); } catch (e) { $("#df-liste").innerHTML = `<p>${esc(e.message)}</p>`; return; }
    dfCiz();
  }
  function dfCiz() {
    const q = kucuk($("#df-ara").value.trim());
    const L = DF.filter((m) => !q || kucuk(`${m.ad} ${m.yer} ${m.metin}`).includes(q));
    $("#df-say").textContent = DF.length ? `(${DF.length} mesaj)` : "";
    $("#defter-sayi").textContent = DF.length || "";
    $("#df-liste").innerHTML = L.map((m) => `<div class="df-kart" data-id="${esc(m.id)}"><p class="df-ust"><b>${esc(m.ad || "Adsız")}</b>${m.yer ? " · " + esc(m.yer) : ""} <small>${new Date(m.tarih).toLocaleString("tr-TR")}</small></p>
      <p class="df-metin">${esc(m.metin)}</p><button type="button" class="tehlike" data-dfsil>Sil</button></div>`).join("") || "<p>Defterde mesaj yok.</p>";
  }
  $("#df-ara").addEventListener("input", dfCiz);
  $("#df-yukle").addEventListener("click", dfYukle);
  $("#df-liste").addEventListener("click", async (e) => {
    if (e.target.dataset.dfsil === undefined) return;
    const k = e.target.closest(".df-kart"), id = k.dataset.id;
    if (!confirm("Bu mesaj defterden silinsin mi? Sitede hemen kaybolur.")) return;
    e.target.disabled = true;
    const r = await yfetch("/yonetim/api/defter", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" }, body: JSON.stringify({ islem: "sil", id }) });
    const j = await r.json().catch(() => ({}));
    if (r.ok && j.ok) { DF = DF.filter((x) => x.id !== id); dfCiz(); bildir("Mesaj silindi."); }
    else { e.target.disabled = false; bildir(j.hata || "Silinemedi.", true); }
  });

  /* ---------- yayındaki okur bilgileri: fotoğraf numarasına ya da videoya göre denetim ---------- */
  let YB = null, YB_K = "foto", YB_GOSTER = 20;
  const ybVideo = (id) => (V.videolar || []).find((x) => x[3] === id);  // [youtube, başlık, açıklama, facebook kimliği]
  const ybAnahtar = (b) => (YB_K === "video" ? b.video : b.no);
  const ybGrup = () => {
    const q = kucuk($("#yb-ara").value.trim()), G = new Map();
    YB.forEach((b, i) => { const k = ybAnahtar(b), v = YB_K === "video" ? ybVideo(k) : null;
      if (q && !(k === q.padStart(4, "0") || k.includes(q) || kucuk(b.metin).includes(q) || kucuk(b.gonderen).includes(q) || (v && kucuk(v[1]).includes(q)))) return;
      if (!G.has(k)) G.set(k, []); G.get(k).push(Object.assign({ _i: i }, b)); });
    const L = [...G.entries()], sira = $("#yb-sira").value;
    if (sira === "cok") L.sort((a, b) => b[1].length - a[1].length || a[0].localeCompare(b[0]));
    else if (sira === "no") L.sort((a, b) => a[0].localeCompare(b[0]));
    else L.sort((a, b) => Math.max(...b[1].map((x) => x._i)) - Math.max(...a[1].map((x) => x._i)));
    return L;
  };
  function ybBaslik(k, n) {
    if (YB_K === "video") { const v = ybVideo(k);
      return [v ? `https://www.youtube.com/watch?v=${esc(v[0])}` : "/videolar/", v ? `https://i.ytimg.com/vi/${esc(v[0])}/mqdefault.jpg` : "", `${v ? esc(v[1].slice(0, 90)) : "Video " + esc(k)} <small>${n} bilgi</small>`]; }
    const f = FOTO.get(k) || {};
    return [`/foto/${esc(k)}/`, f.id ? `${M}/k/${f.id}.webp` : "", `No. ${esc(k)} <small>${n} bilgi${f.a ? " · " + esc(f.a.slice(0, 90)) : ""}</small>`];
  }
  function ybCiz() {
    if (!YB) return;
    const L = ybGrup(), n = L.reduce((t, [, k]) => t + k.length, 0);
    $("#yb-say").textContent = `(${YB.length} bilgi${n !== YB.length ? `, ${n} gösteriliyor` : ""})`;
    $("#yb-liste").innerHTML = L.slice(0, YB_GOSTER).map(([k, K]) => { const [adres, resim, bas] = ybBaslik(k, K.length);
      return `<div class="bilgi-kart" data-no="${esc(k)}"><a href="${adres}" target="_blank" rel="noopener"><img src="${resim}" alt="" loading="lazy"></a>
      <div class="alan"><p class="no">${bas}</p>
      ${K.map((b) => `<div class="yb-kayit" data-i="${b._i}"><textarea rows="${Math.min(8, 2 + Math.floor(b.metin.length / 110))}" data-metin>${esc(b.metin)}</textarea>
        <input data-gonderen value="${esc(b.gonderen)}" aria-label="Gönderen"><small>${esc(b.tarih)}</small>
        <p class="dugmeler"><button type="button" class="ince" data-ybkaydet>Düzeltmeyi kaydet</button><button type="button" class="tehlike ince" data-ybsil>Kaldır</button></p><p class="durum"></p></div>`).join("")}
      </div></div>`; }).join("") || "<p>Eşleşen bilgi yok.</p>";
    $("#yb-daha").hidden = L.length <= YB_GOSTER;
  }
  async function ybYukle() {
    $("#yb-yukle").disabled = true; $("#yb-liste").innerHTML = "<p>Yükleniyor…</p>";
    try { const r = await yfetch(`/yonetim/api/bilgiler?yayin=${YB_K}`, { cache: "no-store" }); const j = await r.json(); if (!Array.isArray(j)) throw new Error(j.hata || "hata"); YB = j; YB_GOSTER = 20; ybCiz(); }
    catch (e) { $("#yb-liste").innerHTML = `<p>Yüklenemedi: ${esc(e.message)}</p>`; }
    $("#yb-yukle").disabled = false;
  }
  $("#yb-yukle").addEventListener("click", ybYukle);
  $("#yb-kaynak").addEventListener("change", () => { YB_K = $("#yb-kaynak").value; YB = null; ybYukle(); });
  $("#yb-ara").addEventListener("input", () => { YB_GOSTER = 20; ybCiz(); });
  $("#yb-sira").addEventListener("change", () => { YB_GOSTER = 20; ybCiz(); });
  $("#yb-daha").addEventListener("click", () => { YB_GOSTER += 20; ybCiz(); });
  $("#yb-liste").addEventListener("click", async (e) => {
    const sil = e.target.dataset.ybsil !== undefined; if (!sil && e.target.dataset.ybkaydet === undefined) return;
    const k = e.target.closest(".yb-kayit"), b = YB[+k.dataset.i], d = k.querySelector(".durum"), anahtar = ybAnahtar(b);
    const ad = YB_K === "video" ? `“${((ybVideo(anahtar) || [])[1] || "video").slice(0, 60)}”` : `No. ${anahtar}`;
    const metin = k.querySelector("[data-metin]").value.trim(), gonderen = k.querySelector("[data-gonderen]").value.trim();
    if (sil && !confirm(`${ad} altındaki bu bilgi siteden kaldırılsın mı?\n\n${b.metin.slice(0, 200)}`)) return;
    if (!sil && metin === b.metin && gonderen === b.gonderen) { d.textContent = "Değişiklik yok."; return; }
    if (!sil && !metin) { d.textContent = "Bilgi boş olamaz; kaldırmak için “Kaldır”a basın."; return; }
    k.querySelectorAll("button").forEach((x) => (x.disabled = true)); d.textContent = sil ? "Kaldırılıyor…" : "Kaydediliyor…";
    try {
      const govde = Object.assign({ no: anahtar, eski: b.metin, kaynak: YB_K }, sil ? { islem: "yayin_sil" } : { islem: "yayin_duzenle", metin, gonderen });
      const r = await yfetch("/yonetim/api/bilgiler", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" }, body: JSON.stringify(govde) });
      const j = await r.json().catch(() => ({})); if (!r.ok || !j.ok) throw new Error(j.hata || "Olmadı.");
      if (sil) { YB.splice(+k.dataset.i, 1); ybCiz(); bildir(`${ad}: bilgi kaldırıldı; 1–2 dakika içinde sitede.`); }
      else { Object.assign(b, { metin, gonderen }); d.textContent = "Kaydedildi; 1–2 dakika içinde sitede."; k.querySelectorAll("button").forEach((x) => (x.disabled = false)); }
    } catch (err) { d.textContent = err.message; k.querySelectorAll("button").forEach((x) => (x.disabled = false)); }
  });

  /* ---------- araştırma dosyaları (data/arastirma/*.md; yazım kuralları ve önizleme: arastirma-onizle.js) ---------- */
  const AO = window.ArastirmaOnizle;
  let AR_L = null, AR = null;  // AR: açık dosya {ad, sha, metin (son kaydedilen), yeni}
  const arDegisti = () => AR && $("#ar-metin").value !== AR.metin;
  window.addEventListener("beforeunload", (e) => { if (arDegisti()) { e.preventDefault(); e.returnValue = ""; } });
  const arFoto = (no, alt, genis) => { const f = FOTO.get(no); if (!f) return "";
    return `<figure class="ar-foto${genis ? " ar-genis" : ""}"><a href="/foto/${no}/"><img src="${M}/b/${f.id}.jpg" alt="${AO.E(alt)}" width="${f.w}" height="${f.h}" loading="lazy"></a><figcaption>${AO.E(alt)} <a href="/foto/${no}/">No. ${no}</a></figcaption></figure>`; };
  async function arYukle() {
    $("#ar-liste").innerHTML = "<p>Yükleniyor…</p>";
    try {
      const j = await (await yfetch("/yonetim/api/arastirma", { cache: "no-store" })).json(); if (!j.ok) throw new Error(j.hata);
      const D = await Promise.all(j.liste.map(async (x) => { const k = await (await yfetch(`/yonetim/api/arastirma?ad=${encodeURIComponent(x.ad)}`, { cache: "no-store" })).json();
        return Object.assign(AO.oku(k.metin || "", x.ad), { sha: k.sha, _ham: k.metin }); }));
      AR_L = D.sort((a, b) => a.sira - b.sira || a.ad.localeCompare(b.ad));
      $("#ar-liste").innerHTML = AR_L.map((d) => { const f = FOTO.get(d.kart || "");
        return `<div class="bilgi-kart ar-kart-panel"><img src="${f ? `${M}/k/${f.id}.webp` : ""}" alt="">
        <div class="alan"><p class="no">${esc(d.baslik)}${/^(evet|1|true)$/i.test(d.taslak || "") ? '<span class="ar-rozet">taslak</span>' : ""} <small>${esc(d.ad)} · sıra ${d.sira === 99 ? "—" : d.sira}</small></p>
        <small>${esc(d.ozet || "")}</small><p class="dugmeler"><button type="button" class="ince" data-arac="${esc(d.ad)}">Düzenle</button>
        <a class="ince dugme" href="${esc(d.yol)}" target="_blank" rel="noopener">Sitede aç</a></p></div></div>`; }).join("") || "<p>Dosya yok.</p>";
    } catch (e) { $("#ar-liste").innerHTML = `<p>Okunamadı: ${esc(e.message)}</p>`; }
  }
  function arAc(ad, metin, sha, yeni) {
    AR = { ad, sha, metin, yeni };
    $("#ar-liste-gorunum").hidden = true; $("#ar-duzen").hidden = false;
    $("#ar-ad").textContent = `${yeni ? "Yeni dosya: " : ""}${ad}`; $("#ar-sitede").href = `/arastirma/${ad}/`; $("#ar-sitede").hidden = !!yeni;
    const t = $("#ar-metin"); t.value = metin; $("#ar-durum").textContent = ""; arOnizle(); t.focus(); t.setSelectionRange(0, 0); t.scrollTop = 0; window.scrollTo(0, 0);
  }
  let arZ;
  function arOnizle() {
    clearTimeout(arZ); arZ = setTimeout(() => {
      const ham = $("#ar-metin").value, d = Object.assign(AO.oku(ham, AR.ad), { _ham: ham });
      $("#ar-uyari").innerHTML = AO.denetle(d, (no) => FOTO.has(no)).map((u) => `<li>${esc(u)}</li>`).join("");
      const ic = AO.govdeHtml(d, arFoto) + "</article>";
      $("#ar-onizle").srcdoc = `<!doctype html><html lang="tr"><head><meta charset="utf-8"><base href="${location.origin}/" target="_blank"><link rel="stylesheet" href="/assets/site.css"></head><body class="sehir-s"><main id="icerik">${ic}</main></body></html>`;
    }, 350);
  }
  $("#ar-metin").addEventListener("input", arOnizle);
  $("#ar-liste").addEventListener("click", async (e) => {
    const ad = e.target.dataset.arac; if (!ad) return;
    e.target.disabled = true;
    try { const j = await (await yfetch(`/yonetim/api/arastirma?ad=${encodeURIComponent(ad)}`, { cache: "no-store" })).json(); if (!j.ok) throw new Error(j.hata); arAc(ad, j.metin, j.sha, false); }
    catch (err) { bildir(err.message, true); }
    e.target.disabled = false;
  });
  $("#ar-yeni").addEventListener("click", () => {
    const baslik = (prompt("Dosyanın başlığı? (örn. Eski hamamlar: suyun ve sabunun hikâyesi)") || "").trim(); if (!baslik) return;
    let ad = (prompt("Sayfanın adresi (yalnız küçük harf, rakam ve tire):", slugla(baslik.split(":")[0])) || "").trim(); if (!ad) return;
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(ad)) { bildir("Adres yalnız küçük harf, rakam ve tire olabilir.", true); return; }
    if ((AR_L || []).some((d) => d.ad === ad)) { bildir("Bu adreste bir dosya zaten var.", true); return; }
    const sira = Math.max(0, ...(AR_L || []).map((d) => d.sira).filter((x) => x < 99)) + 1;
    arAc(ad, `baslik: ${baslik}\nvurgu: \nust: dizin\nkart: \npaylasim: \nozet: \naciklama: \nsira: ${sira}\ntaslak: evet\n---\n\nGiriş paragrafı: dosyanın neyi anlattığını iki üç cümleyle yazın.\n\n! Kesin olmayan bilgiler öyle belirtildi. Bildiğiniz bir şey varsa [bize yazın](/gonder/).\n\n## 1. İlk bölüm\n\nMetin…\n\n## Kaynaklar\n\n- Kaynağın adı | https://adres\n`, null, true);
  });
  $("#ar-geri").addEventListener("click", () => {
    if (arDegisti() && !confirm("Kaydedilmemiş değişiklikler kaybolsun mu?")) return;
    AR = null; $("#ar-duzen").hidden = true; $("#ar-liste-gorunum").hidden = false; arYukle();
  });
  const AR_EK = { bolum: "\n\n## Bölüm başlığı\n\n", ara: "\n\n### Ara başlık\n\n", not: "\n\n! Not: \n\n", madde: "\n\n- Birinci madde\n- İkinci madde\n\n",
    alinti: "\n\n> Alıntı metni\n> — Kim, tarih\n\n", bag: "[bağlantı yazısı](/adres/)", kalin: "**kalın yazı**", kaynak: "\n- Kaynağın adı | https://adres" };
  $(".ar-arac").addEventListener("click", (e) => {
    const k = e.target.dataset.ekle; if (!k) return;
    let ek = AR_EK[k];
    if (k === "foto" || k === "ikili") {
      const n = k === "foto" ? 1 : 2, L = [];
      for (let i = 0; i < n; i++) {
        const no = (prompt(`${n > 1 ? `${i + 1}. ` : ""}Fotoğraf numarası?`) || "").trim().padStart(4, "0"); if (!/^\d{4,5}$/.test(no)) return;
        const f = FOTO.get(no); if (!f) { bildir(`No. ${no} arşivde yok.`, true); return; }
        const alt = (prompt(`No. ${no} için alt yazı:`, (f.a || "").split("\n")[0].slice(0, 160)) || "").trim();
        L.push(`[foto${n === 1 && confirm("Tam genişlikte gösterilsin mi?") ? " geniş" : ""} ${no}: ${alt}]`);
      }
      ek = "\n\n" + L.join("\n") + "\n\n";
    }
    const t = $("#ar-metin"), a = t.selectionStart, b = t.selectionEnd;
    if ((k === "kalin" || k === "bag") && b > a) { const sec = t.value.slice(a, b); ek = k === "kalin" ? `**${sec}**` : `[${sec}](/adres/)`; }
    t.setRangeText(ek, a, b, "end"); t.focus(); arOnizle();
  });
  $("#ar-kaydet").addEventListener("click", async (e) => {
    const metin = $("#ar-metin").value, d = $("#ar-durum");
    if (!AR.yeni && !arDegisti()) { d.textContent = "Değişiklik yok."; return; }
    e.target.disabled = true; d.textContent = "Kaydediliyor…";
    try {
      const r = await yfetch("/yonetim/api/arastirma", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" },
        body: JSON.stringify({ ad: AR.ad, metin, sha: AR.sha, yeni: AR.yeni }) });
      const j = await r.json().catch(() => ({})); if (!r.ok || !j.ok) throw new Error(j.hata || "Olmadı.");
      Object.assign(AR, { metin: metin.endsWith("\n") ? metin : metin + "\n", sha: j.sha, yeni: false });
      if (!metin.endsWith("\n")) $("#ar-metin").value = AR.metin;
      $("#ar-ad").textContent = AR.ad; $("#ar-sitede").hidden = false;
      const taslak = /^taslak:\s*(evet|1|true)\s*$/im.test(metin.split("\n---\n")[0]);
      d.textContent = taslak ? "Kaydedildi. Dosya taslak: yayımlamak için “taslak: evet” satırını silip yeniden kaydedin." : "Kaydedildi; 1–2 dakika içinde sitede.";
    } catch (err) { d.textContent = err.message; }
    e.target.disabled = false;
  });

  /* ---------- küçük veri dosyaları (/yonetim/api/veri) ---------- */
  async function veriAl(d) { const j = await (await yfetch(`/yonetim/api/veri?dosya=${d}`, { cache: "no-store" })).json(); if (!j.ok) throw new Error(j.hata || "Okunamadı."); return j; }
  async function veriYaz(govde) {
    const r = await yfetch("/yonetim/api/veri", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" }, body: JSON.stringify(govde) });
    const j = await r.json().catch(() => ({})); if (!r.ok || !j.ok) throw new Error(j.hata || "Olmadı."); return j;
  }
  const degisti = new Set();  // kaydedilmemiş değişikliği olan bölümler
  window.addEventListener("beforeunload", (e) => { if (degisti.size) { e.preventDefault(); e.returnValue = ""; } });

  /* mekânlar */
  let MK = null, MK_SHA = null;
  const MK_TUR = { sehir: "Şehir içi", ilce: "İlçe", antik: "Antik kent" };
  function mkCiz() {
    const q = kucuk($("#mk-ara").value.trim());
    $("#mk-say").textContent = `(${MK.length})`;
    $("#mk-liste").innerHTML = MK.map((m, i) => [m, i]).filter(([m]) => !q || kucuk(m.ad + " " + m.ara.join(" ")).includes(q)).map(([m, i]) => `<div class="bilgi-kart" data-i="${i}" style="grid-template-columns:1fr"><div class="alan">
      <p class="no">${esc(m.ad) || "Yeni mekân"} <small>/mekan/${esc(m.slug) || "…"}/</small></p>
      <div class="mk-alanlar">
        <label>Ad<input data-k="ad" value="${esc(m.ad)}" maxlength="80"></label>
        <label>Tür<select data-k="tur">${Object.entries(MK_TUR).map(([k, a]) => `<option value="${k}"${m.tur === k ? " selected" : ""}>${a}</option>`).join("")}</select></label>
        <label>Arama kelimeleri <small>(virgülle; açıklamada geçen yazılışlar)</small><input data-k="ara" value="${esc(m.ara.join(", "))}"></label>
        <label>Konum <small>(enlem, boylam)</small><input data-k="konum" value="${m.konum ? m.konum.join(", ") : ""}" placeholder="Örn. 37.7765, 29.0864" inputmode="decimal"></label>
        <label>Albüm <small>(isteğe bağlı)</small><select data-k="album"><option value="">—</option>${ALB.map((a) => `<option value="${esc(a.slug)}"${m.album === a.slug ? " selected" : ""}>${esc(a.ad)}</option>`).join("")}</select></label>
      </div>
      <label>Kısa not<input data-k="not" value="${esc(m.not || "")}" maxlength="400"></label>
      <p class="dugmeler"><button type="button" class="tehlike ince" data-mksil>Mekânı kaldır</button></p></div></div>`).join("") || "<p>Eşleşen mekân yok.</p>";
  }
  async function mkYukle() { try { const j = await veriAl("mekanlar"); MK = j.veri; MK_SHA = j.sha; mkCiz(); } catch (e) { $("#mk-liste").innerHTML = `<p>Okunamadı: ${esc(e.message)}</p>`; } }
  const mkDegisti = () => { degisti.add("mekan"); $("#mk-kaydet").disabled = false; $("#mk-durum").textContent = "Kaydedilmemiş değişiklik var."; };
  $("#mk-ara").addEventListener("input", () => MK && mkCiz());
  $("#mk-liste").addEventListener("input", (e) => {
    const k = e.target.dataset.k, kart = e.target.closest("[data-i]"); if (!k || !kart) return;
    const m = MK[+kart.dataset.i], v = e.target.value;
    if (k === "ara") m.ara = v.split(",").map((x) => x.trim()).filter(Boolean);
    else if (k === "konum") { const n = v.split(/[,\s]+/).map(Number).filter((x) => !isNaN(x)); if (n.length === 2) m.konum = n; else if (!v.trim()) delete m.konum; }
    else if (k === "album" || k === "not") { if (v.trim()) m[k] = v.trim(); else delete m[k]; }
    else m[k] = k === "ad" ? v : v;
    if (k === "ad" && m._yeni) m.slug = slugla(v);
    mkDegisti();
  });
  $("#mk-liste").addEventListener("change", (e) => { if (e.target.dataset.k === "tur") { MK[+e.target.closest("[data-i]").dataset.i].tur = e.target.value; mkDegisti(); } });
  $("#mk-liste").addEventListener("click", (e) => {
    if (e.target.dataset.mksil === undefined) return; const i = +e.target.closest("[data-i]").dataset.i;
    if (!confirm(`“${MK[i].ad}” mekânı kaldırılsın mı? Fotoğraflar silinmez, yalnız bu mekâna bağlanmaz.`)) return;
    MK.splice(i, 1); mkDegisti(); mkCiz();
  });
  $("#mk-yeni").addEventListener("click", () => { if (!MK) return; $("#mk-ara").value = ""; MK.unshift({ slug: "", ad: "", tur: "sehir", ara: [], _yeni: true }); mkDegisti(); mkCiz(); $("#mk-liste input")?.focus(); });
  $("#mk-kaydet").addEventListener("click", async (e) => {
    const veri = MK.map(({ _yeni, ...m }) => m), d = $("#mk-durum");
    const bos = veri.find((m) => !m.ad.trim() || !m.slug || !m.ara.length); if (bos) { d.textContent = `“${bos.ad || "Yeni mekân"}”: ad ve en az bir arama kelimesi gerekli.`; return; }
    e.target.disabled = true; d.textContent = "Kaydediliyor…";
    try { const j = await veriYaz({ dosya: "mekanlar", veri, sha: MK_SHA }); MK_SHA = j.sha; MK.forEach((m) => delete m._yeni); degisti.delete("mekan"); d.textContent = "Kaydedildi; 1–2 dakika içinde sitede."; mkCiz(); }
    catch (err) { d.textContent = err.message; e.target.disabled = false; }
  });

  /* eski ve yeni */
  let EY = null, EY_SHA = null;
  const idNo = (id) => { for (const f of FOTO.values()) if (f.id === id) return f.no; return ""; };
  function eyEskiSecenek() {
    const yan = $("#ey-bolme").value === "yan";
    $("#ey-eski").innerHTML = yan ? '<option value="sol">Solda</option><option value="sag">Sağda</option>' : '<option value="ust">Üstte</option><option value="alt">Altta</option>';
  }
  function eyOnizle() {
    const f = FOTO.get($("#ey-no").value.trim().padStart(4, "0")); const o = $("#ey-onizle");
    if (!f) { o.innerHTML = ""; return; }
    const yan = $("#ey-bolme").value === "yan", eskiIlk = ["sol", "ust"].includes($("#ey-eski").value);
    const oran = yan ? `${f.w / 2} / ${f.h}` : `${f.w} / ${f.h / 2}`, boyut = yan ? "200% 100%" : "100% 200%";
    const yer = (ilk) => (ilk ? "0 0" : yan ? "100% 0" : "0 100%");
    o.innerHTML = `<figure><div style="--o:${oran};background-image:url(${M}/b/${f.id}.jpg);background-size:${boyut};background-position:${yer(eskiIlk)}"></div><figcaption>Eskiden</figcaption></figure>`
      + `<figure><div style="--o:${oran};background-image:url(${M}/b/${f.id}.jpg);background-size:${boyut};background-position:${yer(!eskiIlk)}"></div><figcaption>Bugün</figcaption></figure>`;
    if (!$("#ey-baslik").value) $("#ey-baslik").value = (f.a || "").split("\n")[0].slice(0, 160);
  }
  function eyCiz() {
    $("#ey-liste").innerHTML = EY.map((c, i) => { const no = idNo(c.id);
      return `<li data-i="${i}"><img src="${c.bolme && !c._kayitli ? `${M}/k/${c.id}.webp` : `${M}/ey/${c.id}-e.jpg`}" alt="" loading="lazy" onerror="this.src='${M}/k/${c.id}.webp'">
      <div><input data-k="baslik" value="${esc(c.baslik)}" aria-label="Başlık"><small>${no ? `Fotoğraf No. ${no}` : "Fotoğraf arşivde yok: sitede gösterilmez"}${c.bolme && !c._kayitli ? " · yeni (kaydedince bölünür)" : ""}</small></div>
      <p class="dugmeler"><button type="button" class="ince" data-yukari ${i ? "" : "disabled"} aria-label="Yukarı">↑</button><button type="button" class="ince" data-asagi ${i < EY.length - 1 ? "" : "disabled"} aria-label="Aşağı">↓</button><button type="button" class="tehlike ince" data-eysil>Kaldır</button></p></li>`; }).join("") || "<li>Karşılaştırma yok.</li>";
  }
  async function eyYukle() { try { const j = await veriAl("eski-yeni"); EY = j.veri.map((c) => Object.assign(c, { _kayitli: true })); EY_SHA = j.sha; eyCiz(); } catch (e) { $("#ey-liste").innerHTML = `<li>Okunamadı: ${esc(e.message)}</li>`; } }
  const eyDegisti = () => { degisti.add("eskiyeni"); $("#ey-kaydet").disabled = false; $("#ey-durum").textContent = "Kaydedilmemiş değişiklik var."; };
  $("#ey-bolme").addEventListener("change", () => { eyEskiSecenek(); eyOnizle(); }); $("#ey-eski").addEventListener("change", eyOnizle);
  $("#ey-no").addEventListener("input", eyOnizle); eyEskiSecenek();
  $("#ey-ekle").addEventListener("click", () => {
    const no = $("#ey-no").value.trim().padStart(4, "0"), f = FOTO.get(no), baslik = $("#ey-baslik").value.trim();
    if (!f) { bildir(`No. ${no} arşivde yok.`, true); return; } if (!baslik) { $("#ey-baslik").focus(); return; }
    if (EY.some((c) => c.id === f.id)) { bildir("Bu fotoğraf zaten listede.", true); return; }
    EY.unshift({ id: f.id, baslik, bolme: $("#ey-bolme").value, eski: $("#ey-eski").value });
    $("#ey-no").value = ""; $("#ey-baslik").value = ""; eyOnizle(); eyDegisti(); eyCiz();
  });
  $("#ey-liste").addEventListener("input", (e) => { if (e.target.dataset.k === "baslik") { EY[+e.target.closest("[data-i]").dataset.i].baslik = e.target.value; eyDegisti(); } });
  $("#ey-liste").addEventListener("click", (e) => {
    const li = e.target.closest("[data-i]"); if (!li) return; const i = +li.dataset.i;
    if (e.target.dataset.eysil !== undefined) { if (!confirm("Bu karşılaştırma sayfadan kaldırılsın mı?")) return; EY.splice(i, 1); }
    else if (e.target.dataset.yukari !== undefined && i > 0) [EY[i - 1], EY[i]] = [EY[i], EY[i - 1]];
    else if (e.target.dataset.asagi !== undefined && i < EY.length - 1) [EY[i + 1], EY[i]] = [EY[i], EY[i + 1]];
    else return;
    eyDegisti(); eyCiz();
  });
  $("#ey-kaydet").addEventListener("click", async (e) => {
    const d = $("#ey-durum"); if (EY.some((c) => !c.baslik.trim())) { d.textContent = "Başlığı boş karşılaştırma var."; return; }
    e.target.disabled = true; d.textContent = "Kaydediliyor…";
    try { const j = await veriYaz({ dosya: "eski-yeni", veri: EY.map(({ _kayitli, ...c }) => c), sha: EY_SHA }); EY_SHA = j.sha; degisti.delete("eskiyeni"); d.textContent = "Kaydedildi; yeni karşılaştırmalar 1–2 dakika içinde bölünüp sitede."; }
    catch (err) { d.textContent = err.message; e.target.disabled = false; }
  });

  /* vekiller */
  let VK = null;
  const VK_ALAN = [["ad", "Ad soyad"], ["parti", "Parti"], ["donem", "Dönem"], ["dogum_yeri", "Doğum yeri"], ["dogum_yili", "Doğum yılı"], ["olum", "Ölüm"]];
  function vkCiz() {
    const q = kucuk($("#vk-ara").value.trim());
    $("#vk-say").textContent = `(${VK.length} kayıt)`;
    if (q.length < 2) { $("#vk-liste").innerHTML = "<p>Aramak için en az iki harf yazın.</p>"; return; }
    const L = VK.filter((v) => kucuk([v.ad, v.parti, v.donem, v.dogum_yeri].join(" ")).includes(q));
    $("#vk-liste").innerHTML = L.slice(0, 12).map((v) => `<div class="bilgi-kart" data-sira="${v.sira}"><img src="${v.id ? `${M}/k/${v.id}.webp` : ""}" alt="" loading="lazy">
      <div class="alan"><p class="no">${esc(v.ad)}</p><div class="mk-alanlar">${VK_ALAN.map(([k, a]) => `<label>${a}<input data-k="${k}" value="${esc(v[k] || "")}"></label>`).join("")}</div>
      <label>Özgeçmiş<textarea data-k="ozgecmis" rows="4">${esc(v.ozgecmis || "")}</textarea></label>
      <p class="dugmeler"><button type="button" class="ince" data-vkkaydet>Düzeltmeyi kaydet</button></p><p class="durum"></p></div></div>`).join("")
      + (L.length > 12 ? `<p>${L.length} kayıt bulundu; ilk 12’si gösteriliyor.</p>` : L.length ? "" : "<p>Kayıt bulunamadı.</p>");
  }
  async function vkYukle() { $("#vk-liste").innerHTML = "<p>Yükleniyor…</p>"; try { VK = (await veriAl("vekiller")).veri; vkCiz(); } catch (e) { $("#vk-liste").innerHTML = `<p>Okunamadı: ${esc(e.message)}</p>`; } }
  $("#vk-ara").addEventListener("input", () => VK && vkCiz());
  $("#vk-liste").addEventListener("click", async (e) => {
    if (e.target.dataset.vkkaydet === undefined) return;
    const k = e.target.closest("[data-sira]"), v = VK.find((x) => String(x.sira) === k.dataset.sira), d = k.querySelector(".durum");
    const yeni = {}, eski = {}; for (const [a] of VK_ALAN.concat([["ozgecmis"]])) { yeni[a] = k.querySelector(`[data-k="${a}"]`).value.trim(); eski[a] = v[a] ?? ""; }
    if (Object.keys(yeni).every((a) => yeni[a] === (v[a] ?? ""))) { d.textContent = "Değişiklik yok."; return; }
    e.target.disabled = true; d.textContent = "Kaydediliyor…";
    try { const j = await veriYaz({ islem: "vekil", sira: v.sira, eski, yeni }); Object.assign(v, j.kayit); k.querySelector(".no").textContent = v.ad; d.textContent = "Kaydedildi; 1–2 dakika içinde sitede."; }
    catch (err) { d.textContent = err.message; }
    e.target.disabled = false;
  });

  /* katkıda bulunanlar */
  let KT = null, KT_SHA = null;
  async function ktYukle() {
    try { const j = await veriAl("katki-ek"); KT = j.veri; KT_SHA = j.sha; $("#kt-adlar").value = (KT.adlar || []).join("\n"); $("#kt-mod").value = (KT.moderatorler || []).join("\n"); }
    catch (e) { $("#kt-durum").textContent = "Okunamadı: " + e.message; }
  }
  $("#kt-kaydet").addEventListener("click", async (e) => {
    const satir = (t) => [...new Set(t.split("\n").map((x) => x.trim()).filter(Boolean))], d = $("#kt-durum");
    const veri = Object.assign({}, KT, { adlar: satir($("#kt-adlar").value), moderatorler: satir($("#kt-mod").value) });
    e.target.disabled = true; d.textContent = "Kaydediliyor…";
    try { const j = await veriYaz({ dosya: "katki-ek", veri, sha: KT_SHA }); KT = veri; KT_SHA = j.sha; d.textContent = j.degismedi ? "Değişiklik yok." : "Kaydedildi; 1–2 dakika içinde sitede."; }
    catch (err) { d.textContent = err.message; }
    e.target.disabled = false;
  });

  /* araştırma okumaları: "## Grup" ve "- Başlık | adres" satırları */
  let OK_SHA = null;
  $("#ok-kutu").addEventListener("toggle", async () => {
    if (!$("#ok-kutu").open || OK_SHA) return;
    try { const j = await veriAl("arastirma-okumalar"); OK_SHA = j.sha;
      $("#ok-metin").value = (j.veri || []).map((g) => `## ${g.baslik}\n` + g.baglantilar.map((b) => `- ${b.ad} | ${b.adres}`).join("\n")).join("\n\n"); }
    catch (e) { $("#ok-durum").textContent = "Okunamadı: " + e.message; }
  });
  $("#ok-kaydet").addEventListener("click", async (e) => {
    const veri = [], d = $("#ok-durum"); let g = null;
    for (const [i, s0] of $("#ok-metin").value.split("\n").entries()) {
      const s = s0.trim(); if (!s) continue;
      if (s.startsWith("## ")) { g = { baslik: s.slice(3).trim(), baglantilar: [] }; veri.push(g); continue; }
      const m = s.match(/^-\s*(.+?)\s*\|\s*(\S+)$/);
      if (!m || !g) { d.textContent = `${i + 1}. satır anlaşılmadı: “${s.slice(0, 60)}”`; return; }
      g.baglantilar.push({ ad: m[1], adres: m[2] });
    }
    e.target.disabled = true; d.textContent = "Kaydediliyor…";
    try { const j = await veriYaz({ dosya: "arastirma-okumalar", veri, sha: OK_SHA }); OK_SHA = j.sha; d.textContent = j.degismedi ? "Değişiklik yok." : "Kaydedildi; 1–2 dakika içinde sitede."; }
    catch (err) { d.textContent = err.message; }
    e.target.disabled = false;
  });

  /* ---------- Site sekmesi: yayın durumu, duyurular, şehit kayıtları ---------- */
  const sitePost = async (govde) => {
    const r = await yfetch("/yonetim/api/site", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" }, body: JSON.stringify(govde) });
    const j = await r.json().catch(() => ({})); if (!r.ok || !j.ok) throw new Error(j.hata || "Olmadı."); return j;
  };
  const ST_AD = { basarili: "Yayında", hata: "Hata: yayına alınamadı", suruyor: "Yayına alınıyor…", yok: "Yayın kaydı yok", izin_yok: "Görülemiyor (anahtarın “Checks: read” izni yok)", bilinmiyor: "Bilinmiyor" };
  async function stYukle() {
    $("#st-liste").innerHTML = "<li>Yükleniyor…</li>";
    try {
      const j = await (await yfetch("/yonetim/api/site?yayin=1", { cache: "no-store" })).json(); if (!j.ok) throw new Error(j.hata);
      $("#st-liste").innerHTML = j.liste.map((c) => `<li><b>${new Date(c.zaman).toLocaleString("tr-TR")}</b> <small>${esc(c.kim)} · ${esc(c.sha)}</small><br>${esc(c.mesaj)}<br>
        <span class="st-${esc(c.durum)}">${esc(ST_AD[c.durum] || c.durum)}</span>${c.adres && c.durum === "hata" ? ` · <a href="${esc(c.adres)}" target="_blank" rel="noopener">ayrıntı</a>` : ""}</li>`).join("");
      const son = j.liste[0]; ST_SON = son || null; $("#site-uyari").textContent = son && son.durum === "hata" ? "!" : ""; if (!$("#s-basla").hidden) baslaCiz();
      if (j.liste.some((c) => c.durum === "suruyor")) { clearTimeout(stYukle.z); stYukle.z = setTimeout(() => { if (!$("#s-site").hidden) stYukle(); }, 30000); }
    } catch (e) { $("#st-liste").innerHTML = `<li>Okunamadı: ${esc(e.message)}</li>`; }
  }
  $("#st-yenile").addEventListener("click", stYukle);

  let DU = [];
  function duCiz() {
    $("#du-liste").innerHTML = DU.slice(0, 30).map((d, i) => `<li><b>${esc(d.tarih)}</b> <a href="${esc(d.yol)}" target="_blank" rel="noopener">${esc(d.baslik)}</a>
      ${d.metin ? `<br><small>${esc(d.metin.slice(0, 200))}</small>` : ""} <button type="button" class="tehlike ince" data-dusil="${i}">Kaldır</button></li>`).join("") || "<li>Duyuru yok.</li>";
  }
  async function duYukle() {
    try { const j = await (await yfetch("/yonetim/api/site?duyuru=1", { cache: "no-store" })).json(); if (!j.ok) throw new Error(j.hata); DU = j.liste; duCiz(); }
    catch (e) { $("#du-liste").innerHTML = `<li>Okunamadı: ${esc(e.message)}</li>`; }
  }
  $("#du-ekle").addEventListener("click", async (e) => {
    const baslik = $("#du-baslik").value.trim(), d = $("#du-durum"); if (!baslik) { $("#du-baslik").focus(); return; }
    e.target.disabled = true; d.textContent = "Yayınlanıyor…";
    try { const j = await sitePost({ islem: "duyuru_ekle", baslik, yol: $("#du-yol").value.trim(), metin: $("#du-metin").value.trim() });
      DU.unshift(j.kayit); duCiz(); $("#du-baslik").value = $("#du-yol").value = $("#du-metin").value = ""; d.textContent = "Yayınlandı; 1–2 dakika içinde “Yeni eklenenler”de."; }
    catch (err) { d.textContent = err.message; }
    e.target.disabled = false;
  });
  $("#du-liste").addEventListener("click", async (e) => {
    const i = e.target.dataset.dusil; if (i === undefined) return; const x = DU[+i];
    if (!confirm(`“${x.baslik}” duyurusu kaldırılsın mı?`)) return;
    e.target.disabled = true;
    try { await sitePost({ islem: "duyuru_sil", tarih: x.tarih, baslik: x.baslik }); DU.splice(+i, 1); duCiz(); bildir("Duyuru kaldırıldı."); }
    catch (err) { bildir(err.message, true); e.target.disabled = false; }
  });

  let SH = null;
  const shKart = (r, i) => `<div class="bilgi-kart" data-i="${i}" style="grid-template-columns:1fr"><div class="alan">
    <p class="no">${i < 0 ? "Yeni kayıt" : `${esc(r[1])} <small>Kayıt ${esc(r[0])}</small>`}</p>
    <div class="sh-alanlar">${SH.h.map((h, j) => j === 0 ? "" : `<label>${esc(h)}<input data-j="${j}" value="${esc(r[j] === "-" ? "" : r[j])}"></label>`).join("")}</div>
    <p class="dugmeler"><button type="button" class="ince" data-shkaydet>${i < 0 ? "Kaydı ekle ve yayınla" : "Düzeltmeyi kaydet"}</button></p><p class="durum"></p></div></div>`;
  function shCiz() {
    if (!SH) return;
    const q = kucuk($("#sh-ara").value.trim());
    $("#sh-say").textContent = `(${SH.r.length} kayıt)`;
    if (q.length < 2) { $("#sh-liste").innerHTML = "<p>Aramak için en az iki harf yazın.</p>"; return; }
    const L = SH.r.map((r, i) => [r, i]).filter(([r]) => r[0] === q || kucuk(r.slice(1, 8).join(" ")).includes(q));
    $("#sh-liste").innerHTML = L.slice(0, 15).map(([r, i]) => shKart(r, i)).join("") + (L.length > 15 ? `<p>${L.length} kayıt bulundu; ilk 15’i gösteriliyor. Aramayı daraltın.</p>` : L.length ? "" : "<p>Kayıt bulunamadı.</p>");
  }
  async function shYukle() {
    $("#sh-liste").innerHTML = "<p>Yükleniyor…</p>";
    try { const j = await (await yfetch("/yonetim/api/site?sehit=1", { cache: "no-store" })).json(); if (!j.ok) throw new Error(j.hata); SH = { h: j.h, r: j.r }; shCiz(); }
    catch (e) { $("#sh-liste").innerHTML = `<p>Okunamadı: ${esc(e.message)}</p>`; }
  }
  $("#sh-ara").addEventListener("input", shCiz);
  $("#sh-yeni").addEventListener("click", () => { if (!SH) return; $("#sh-liste").innerHTML = shKart(SH.h.map(() => "-"), -1); $("#sh-liste input")?.focus(); });
  $("#sh-liste").addEventListener("click", async (e) => {
    if (e.target.dataset.shkaydet === undefined) return;
    const k = e.target.closest(".bilgi-kart"), i = +k.dataset.i, d = k.querySelector(".durum");
    const yeni = SH.h.map((_, j) => j === 0 ? (i < 0 ? "" : SH.r[i][0]) : (k.querySelector(`[data-j="${j}"]`).value.trim() || "-"));
    if (yeni[1] === "-") { d.textContent = "Ad soyad gerekli."; return; }
    if (i >= 0 && JSON.stringify(yeni) === JSON.stringify(SH.r[i])) { d.textContent = "Değişiklik yok."; return; }
    e.target.disabled = true; d.textContent = "Kaydediliyor…";
    try {
      const j = await sitePost(i < 0 ? { islem: "sehit_ekle", yeni } : { islem: "sehit_duzenle", eski: SH.r[i], yeni });
      if (i < 0) { SH.r.push(j.satir); k.dataset.i = SH.r.length - 1; k.querySelector(".no").innerHTML = `${esc(j.satir[1])} <small>Kayıt ${esc(j.satir[0])}</small>`; e.target.textContent = "Düzeltmeyi kaydet"; }
      else SH.r[i] = j.satir;
      d.textContent = "Kaydedildi; 1–2 dakika içinde Şehit Bilgi Kapısı’nda.";
    } catch (err) { d.textContent = err.message; }
    e.target.disabled = false;
  });

  /* ---------- okurların yıl tahminleri ---------- */
  const YO_AD = { 1920: "1920’ler ve öncesi", 1930: "1930’lar", 1940: "1940’lar", 1950: "1950’ler", 1960: "1960’lar", 1970: "1970’ler", 1980: "1980’ler", 1990: "1990’lar ve sonrası" };
  let TAHMIN = [];
  async function yillarYukle(sessiz) {
    try { TAHMIN = await (await yfetch("/yonetim/api/yillar", { cache: "no-store" })).json(); } catch { TAHMIN = []; }
    TAHMIN = TAHMIN.filter((t) => { const f = FOTO.get(t.no); return f && !f.yil; });
    $("#yt-say").textContent = TAHMIN.length ? `(${TAHMIN.length})` : "";
    if (sessiz) return;
    $("#yt-liste").innerHTML = TAHMIN.map((t) => { const f = FOTO.get(t.no), L = Object.entries(t.s).sort((a, b) => b[1] - a[1]), top = L.reduce((a, x) => a + x[1], 0), [ey] = L[0];
      return `<div class="bilgi-kart" data-no="${esc(t.no)}"><a href="/foto/${esc(t.no)}/" target="_blank"><img src="${M}/k/${f.id}.webp" alt=""></a>
      <div class="alan"><p class="no">No. ${esc(t.no)} <small>${top} tahmin</small></p>
      <small>${L.map(([y, n]) => `${YO_AD[y] || y}: <b>${n}</b>`).join(" · ")}</small>
      ${f.a ? `<small>Açıklama: ${esc(f.a.slice(0, 140))}</small>` : ""}
      <label>Yazılacak yıl<input data-yil inputmode="numeric" maxlength="4" value="${esc(ey)}"></label>
      <p class="dugmeler"><button type="button" data-yaz>Yaz</button><button type="button" class="tehlike" data-ysil>Sil</button></p></div></div>`; }).join("") || "<p>Bekleyen yıl tahmini yok.</p>";
  }
  $("#yt-liste").addEventListener("click", async (e) => {
    const k = e.target.closest(".bilgi-kart"); if (!k || !(e.target.dataset.yaz !== undefined || e.target.dataset.ysil !== undefined)) return;
    const no = k.dataset.no, f = FOTO.get(no);
    if (e.target.dataset.yaz !== undefined) {
      const y = k.querySelector("[data-yil]").value.trim();
      if (!/^\d{4}$/.test(y)) { bildir("Dört haneli bir yıl yazın.", true); return; }
      ekle({ tur: "foto", no, alan: "yil", deger: y, once: f.yil || "" }, `No. ${no} yılı: ${y} (okur tahmini)`); f.yil = y; f.degisti = true;
    } else if (!confirm("Bu tahminler silinsin mi?")) return;
    e.target.disabled = true;
    await yfetch("/yonetim/api/yillar", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" }, body: JSON.stringify({ islem: "sil", no }) });
    k.remove(); TAHMIN = TAHMIN.filter((t) => t.no !== no); $("#yt-say").textContent = TAHMIN.length ? `(${TAHMIN.length})` : "";
  });

  /* ---------- panelden yükleme ---------- */
  let YUK = [];
  const kucult = (f) => new Promise((coz) => {
    const im = new Image();
    im.onload = () => { const o = Math.min(1, 2400 / Math.max(im.naturalWidth, im.naturalHeight));
      if (o === 1 && f.type === "image/jpeg" && f.size < 5e6) return coz(f);
      const c = document.createElement("canvas"); c.width = Math.round(im.naturalWidth * o); c.height = Math.round(im.naturalHeight * o);
      c.getContext("2d").drawImage(im, 0, 0, c.width, c.height);
      c.toBlob((b) => coz(b ? new File([b], "foto.jpg", { type: "image/jpeg" }) : f), "image/jpeg", 0.9); };
    im.onerror = () => coz(f); im.src = URL.createObjectURL(f);
  });
  function yukCiz() {
    $("#y-liste").innerHTML = YUK.map((y, i) => `<div class="yukle-oge"><img src="${y.url}" alt=""><label>Açıklama<textarea rows="3" data-i="${i}">${esc(y.a)}</textarea></label><button type="button" class="ince" data-cikar="${i}" aria-label="Çıkar">✕</button></div>`).join("");
    $("#y-gonder").disabled = !YUK.length;
  }
  const yukEkle = (dosyalar) => { for (const f of [...dosyalar].filter((x) => x.type.startsWith("image/")).slice(0, 20 - YUK.length)) YUK.push({ f, url: URL.createObjectURL(f), a: "" }); yukCiz(); };
  $("#y-dosya").addEventListener("change", (e) => { yukEkle(e.target.files); e.target.value = ""; });
  const bir = $("#y-birak");
  bir.addEventListener("dragover", (e) => { e.preventDefault(); bir.classList.add("ustunde"); });
  bir.addEventListener("dragleave", () => bir.classList.remove("ustunde"));
  bir.addEventListener("drop", (e) => { e.preventDefault(); bir.classList.remove("ustunde"); yukEkle(e.dataTransfer.files); });
  $("#y-liste").addEventListener("input", (e) => { if (e.target.dataset.i) YUK[+e.target.dataset.i].a = e.target.value; });
  $("#y-liste").addEventListener("click", (e) => { if (e.target.dataset.cikar) { YUK.splice(+e.target.dataset.cikar, 1); yukCiz(); } });
  $("#y-gonder").addEventListener("click", async () => {
    if (YUK.some((y) => !y.a.trim()) && !confirm("Bazı fotoğrafların açıklaması boş. Yine de yüklensin mi?")) return;
    const b = $("#y-gonder"), d = $("#y-durum"); b.disabled = true; d.textContent = "Fotoğraflar hazırlanıyor…";
    const v = new FormData();
    v.append("album", $("#y-album").value); v.append("gonderen", $("#y-gonderen").value);
    const kucukler = await Promise.all(YUK.map((y) => kucult(y.f)));
    kucukler.forEach((f, i) => { v.append("foto", f); v.append(`a_${i}`, YUK[i].a); });
    d.textContent = "Yükleniyor…";
    try {
      const r = await yfetch("/yonetim/api/yukle", { method: "POST", headers: { "x-gelen": "1" }, body: v });
      const j = await r.json().catch(() => ({}));
      if (!r.ok || !j.ok) throw new Error(j.hata || `Sunucu ${r.status}`);
      d.innerHTML = `Yüklendi: ${j.nolar.map((n) => `<a href="/foto/${n}/" target="_blank">No. ${n}</a>`).join(", ")}. 1–2 dakika içinde sitede.`;
      YUK = []; yukCiz();
    } catch (e) { d.textContent = "Yüklenemedi: " + e.message; b.disabled = false; }
  });

  function yukle(d) {
    V = d; M = d.m; FOTO = new Map(); SECILI.clear();
    for (const [no, id, album, a, w, h, yil, mekan, elle, dondur, kirp, ekAlbumler = []] of d.foto) FOTO.set(no, { no, id, album, a: a || "", w, h, yil: yil || "", mekan: mekan || [], elleMekan: !!(elle && elle[1]), dondur: dondur || 0, kirp: kirp || null, ekAlbumler, yayindaAlbum: 1 + ekAlbumler.length });
    MEKAN = d.mekanlar || []; BENZER = (d.benzer || []).filter(([x, y]) => !farkli().includes(x + "-" + y));
    kopyaSay();
    ALB = d.albumler.map(([slug, ad, grup, aciklama, n, kapak]) => ({ slug, ad, grup, aciklama, n, kapak }));
    COP = d.cop.map(([no, id, a, album]) => ({ no, id, a, album }));
    ILK_GECMIS = d.gecmis[0] ? d.gecmis[0].zaman : "";
    albumCiz(); fotoCiz(); copCiz(); gecmisCiz();
  }
  fetch("veri.json?t=" + Date.now(), { cache: "no-store" }).then((r) => r.json()).then((d) => {
    yukle(d);
    let s = "basla"; try { s = sessionStorage.getItem("yonetim-sekme") || "basla"; } catch { /* yok */ }
    if (location.hash.length > 1) s = location.hash.slice(1);
    bildirimYenile();  // menüdeki sayılar, zil ve sekme başlığı
    sekme(s);
  }).catch(() => bildir("Veri yüklenemedi. Sayfayı yenileyin.", true));

  /* ---------- okur bilgisi elle ekleme (Facebook yorumu vb.) ---------- */
  $("#d-bilgi-ekle").addEventListener("click", async () => {
    const metin = $("#d-bilgi").value.trim(), kim = $("#d-bilgi-kim").value.trim(), d = $("#d-bilgi-durum");
    if (!DZ || !metin) { $("#d-bilgi").focus(); return; }
    d.textContent = "Ekleniyor…";
    try {
      const r = await yfetch("/yonetim/api/bilgiler", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" },
        body: JSON.stringify({ islem: "elle", no: DZ.no, fid: DZ.id, metin, gonderen: kim }) });
      const x = await r.json();
      if (!x.ok) throw new Error(x.hata || "hata");
      $("#d-bilgi").value = ""; $("#d-bilgi-kim").value = "";
      d.textContent = "Eklendi. Fotoğrafın altında 1–2 dakika içinde görünür.";
    } catch (e) { d.textContent = "Eklenemedi: " + e.message; }
  });

  /* ---------- Şehrin hafızası ---------- */
  const HF_ALAN = {
    zaman: [["yil", "Yıl", 1], ["baslik", "Başlık", 3], ["not", "Not", 0], ["foto", "Fotoğraf No.", 2]],
    adlar: [["eski", "Eski ad", 2], ["yeni", "Bugünkü adı", 2], ["not", "Not", 0], ["foto", "Fotoğraf No.", 2]],
    kaybolan: [["ad", "Ad", 2], ["yer", "Yer", 2], ["yil", "Yıl", 1], ["not", "Not", 0], ["foto", "Fotoğraf No.", 2]],
    carsi: [["ad", "Ad", 3], ["not", "Not", 0], ["foto", "Fotoğraf No.", 2]],
  };
  let HF = null, HF_DEGISTI = false;
  function hfCiz() {
    if (!HF) HF = JSON.parse(JSON.stringify(V.sehir || {}));
    const b = $("#hf-bolum").value, L = (HF[b] ||= []), A = HF_ALAN[b];
    const kucukResim = (nolar) => (nolar || []).slice(0, 4).map((n) => { const f = FOTO.get(n); return f ? `<img src="${M}/k/${f.id}.webp" alt="" title="No. ${n}">` : `<span class="yok">No. ${esc(n)}?</span>`; }).join("");
    $("#hf-liste").innerHTML = L.map((x, i) => `<li data-i="${i}"><div class="hf-alanlar">${A.map(([k, ad, gen]) => {
      const v = k === "foto" ? (x.foto || []).join(", ") : (x[k] || "");
      return gen === 0 ? `<label class="tam">${ad}<textarea data-k="${k}" rows="2">${esc(v)}</textarea></label>` : `<label class="g${gen}">${ad}<input data-k="${k}" value="${esc(v)}"></label>`;
    }).join("")}</div><div class="hf-alt"><span class="hf-resim">${kucukResim(x.foto)}</span>
      <button class="ince" data-yukari ${i ? "" : "disabled"} aria-label="Yukarı">↑</button><button class="ince" data-asagi ${i < L.length - 1 ? "" : "disabled"} aria-label="Aşağı">↓</button>
      <button class="tehlike ince" data-sil>Sil</button></div></li>`).join("") || "<p>Bu bölümde madde yok.</p>";
  }
  const hfDegisti = () => { HF_DEGISTI = true; $("#hf-kaydet").disabled = false; $("#hf-durum").textContent = "Kaydedilmemiş değişiklik var."; };
  $("#hf-bolum").addEventListener("change", () => { if (HF_DEGISTI && !confirm("Bu bölümdeki kaydedilmemiş değişiklikler kaybolsun mu?")) return; HF = null; HF_DEGISTI = false; $("#hf-kaydet").disabled = true; $("#hf-durum").textContent = ""; hfCiz(); });
  $("#hf-liste").addEventListener("input", (e) => {
    const li = e.target.closest("li"), k = e.target.dataset.k; if (!li || !k) return;
    const x = HF[$("#hf-bolum").value][+li.dataset.i];
    x[k] = k === "foto" ? e.target.value.split(/[\s,;]+/).filter(Boolean) : e.target.value; hfDegisti();
  });
  $("#hf-liste").addEventListener("change", (e) => { if (e.target.dataset.k === "foto") hfCiz(); });
  $("#hf-liste").addEventListener("click", (e) => {
    const li = e.target.closest("li"); if (!li) return;
    const L = HF[$("#hf-bolum").value], i = +li.dataset.i;
    if (e.target.dataset.sil !== undefined) { if (!confirm("Bu madde silinsin mi?")) return; L.splice(i, 1); }
    else if (e.target.dataset.yukari !== undefined && i > 0) [L[i - 1], L[i]] = [L[i], L[i - 1]];
    else if (e.target.dataset.asagi !== undefined && i < L.length - 1) [L[i + 1], L[i]] = [L[i], L[i + 1]];
    else return;
    hfDegisti(); hfCiz();
  });
  $("#hf-yeni").addEventListener("click", () => {
    const b = $("#hf-bolum").value; (HF[b] ||= []).unshift({ foto: [] }); hfDegisti(); hfCiz();
    $("#hf-liste input, #hf-liste textarea")?.focus();
  });
  $("#hf-kaydet").addEventListener("click", async () => {
    const b = $("#hf-bolum").value, d = $("#hf-durum");
    let L = HF[b];
    if (b === "zaman") L = [...L].sort((a, c) => (parseInt(a.yil, 10) || 0) - (parseInt(c.yil, 10) || 0));  // çizelge yıla göre
    $("#hf-kaydet").disabled = true; d.textContent = "Kaydediliyor…";
    try {
      const r = await yfetch("/yonetim/api/hafiza", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" }, body: JSON.stringify({ bolum: b, liste: L }) });
      const x = await r.json(); if (!x.ok) throw new Error(x.hata || "hata");
      V.sehir[b] = JSON.parse(JSON.stringify(L)); HF = null; HF_DEGISTI = false; hfCiz();
      d.textContent = `Kaydedildi (${x.sayi} madde). Site 1–2 dakika içinde güncellenir.`;
    } catch (e) { d.textContent = "Kaydedilemedi: " + e.message; $("#hf-kaydet").disabled = false; }
  });

  /* ---------- videolar ---------- */
  const ytKimlik = (s) => { const m = String(s || "").trim().match(/(?:v=|youtu\.be\/|shorts\/|embed\/|live\/)([A-Za-z0-9_-]{11})/) || String(s || "").trim().match(/^([A-Za-z0-9_-]{11})$/); return m ? m[1] : ""; };
  async function vdIstek(govde) {
    const r = await yfetch("/yonetim/api/videolar", { method: "POST", headers: { "content-type": "application/json", "x-gelen": "1" }, body: JSON.stringify(govde) });
    const x = await r.json(); if (!x.ok) throw new Error(x.hata || "hata"); return x;
  }
  function vdCiz() {
    const q = kucuk($("#v-ara").value), L = (V.videolar || []).filter(([, b]) => !q || kucuk(b).includes(q));
    $("#v-liste").innerHTML = L.map(([yt, b, a]) => `<li data-yt="${esc(yt)}"><img src="https://i.ytimg.com/vi/${esc(yt)}/mqdefault.jpg" alt="" loading="lazy">
      <div><input data-v="baslik" value="${esc(b)}" aria-label="Başlık"><textarea data-v="aciklama" rows="2" aria-label="Açıklama">${esc(a)}</textarea>
      <p class="dugmeler"><a class="ince dugme" href="https://www.youtube.com/watch?v=${esc(yt)}" target="_blank" rel="noopener">YouTube’da aç</a>
      <button type="button" class="ince" data-vkaydet>Değişikliği kaydet</button><button type="button" class="tehlike ince" data-vsil>Siteden kaldır</button></p></div></li>`).join("") || "<p>Video yok.</p>";
  }
  $("#v-ara").addEventListener("input", vdCiz);
  $("#v-link").addEventListener("change", async () => {
    const yt = ytKimlik($("#v-link").value); if (!yt) { $("#v-durum").textContent = "Bu bir YouTube bağlantısına benzemiyor."; return; }
    $("#v-durum").textContent = "";
    if ($("#v-baslik").value.trim()) return;
    try { const d = await (await fetch(`https://www.youtube.com/oembed?format=json&url=${encodeURIComponent("https://www.youtube.com/watch?v=" + yt)}`)).json(); if (d.title) $("#v-baslik").value = d.title; } catch { /* başlık elle yazılır */ }
  });
  $("#v-ekle").addEventListener("click", async () => {
    const yt = ytKimlik($("#v-link").value), baslik = $("#v-baslik").value.trim(), d = $("#v-durum");
    if (!yt) { d.textContent = "Önce YouTube bağlantısını yapıştırın."; return; }
    if (!baslik) { d.textContent = "Başlık yazın."; $("#v-baslik").focus(); return; }
    d.textContent = "Ekleniyor…";
    try {
      await vdIstek({ islem: "ekle", youtube: yt, baslik, aciklama: $("#v-aciklama").value });
      (V.videolar ||= []).unshift([yt, baslik, $("#v-aciklama").value]); vdCiz();
      $("#v-link").value = $("#v-baslik").value = $("#v-aciklama").value = "";
      d.textContent = "Eklendi. Videolar sayfasında 1–2 dakika içinde görünür.";
    } catch (e) { d.textContent = "Eklenemedi: " + e.message; }
  });
  $("#v-liste").addEventListener("click", async (e) => {
    const li = e.target.closest("li"); if (!li) return;
    const yt = li.dataset.yt, v = V.videolar.find((x) => x[0] === yt);
    try {
      if (e.target.dataset.vsil !== undefined) {
        if (!confirm(`“${v[1]}” siteden kaldırılsın mı? (YouTube’da durur.)`)) return;
        e.target.disabled = true; await vdIstek({ islem: "sil", youtube: yt });
        V.videolar = V.videolar.filter((x) => x[0] !== yt); vdCiz(); bildir("Kaldırıldı; site 1–2 dakika içinde güncellenir.");
      } else if (e.target.dataset.vkaydet !== undefined) {
        const b = li.querySelector('[data-v="baslik"]').value.trim(), a = li.querySelector('[data-v="aciklama"]').value;
        e.target.disabled = true; await vdIstek({ islem: "duzenle", youtube: yt, baslik: b, aciklama: a });
        v[1] = b; v[2] = a; e.target.disabled = false; bildir("Kaydedildi; site 1–2 dakika içinde güncellenir.");
      }
    } catch (err) { e.target.disabled = false; bildir("Olmadı: " + err.message, true); }
  });
})();
