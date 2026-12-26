/* Revalidate only derivatives whose own archive watermark was removed. */
function temizMedyaUrl(url) {
  const m = url.match(/\/medya\/(?:b\/[-A-Za-z0-9_]+\.jpg|t\/[-A-Za-z0-9_]+\.webp)$/);
  return m && typeof temizMedyaYollari !== "undefined" && temizMedyaYollari.has(m[0]) ? url + "?temiz=1" : url;
}
const siteEnglish = document.documentElement.lang === "en";
const siteLabel = (tr, en) => siteEnglish ? en : tr;
const siteLocale = siteLabel("tr-TR", "en-GB");
const photoPath = (no) => siteLabel("/foto/", "/en/photo/") + no + "/";
const siteMonths = siteEnglish
  ? ["January","February","March","April","May","June","July","August","September","October","November","December"]
  : ["Ocak","Şubat","Mart","Nisan","Mayıs","Haziran","Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık"];
/* fotoğraf numarası: "1579", "No. 1579", "no 15", "#15" → "1579" / "0015"; numara değilse null */
function fotoNo(s) {
  const m = String(s || "").trim().match(/^(?:(?:foto(?:ğraf)?\s*)?no\s*[.:]?|#)?\s*(\d{1,4})$/i);
  return m ? m[1].padStart(4, "0") : null;
}
/* okur bilgisi: ortak gönderici. Ad bir kez yazılır, sonra hatırlanır. Bilgi yönetici onayından sonra fotoğrafın altında yayımlanır. */
function adDoldur(form) { try { const a = localStorage.getItem("okur-ad"); if (a && form.ad && !form.ad.value) form.ad.value = a; } catch (e) { /* yok */ } }
async function bilgiGonder(no, metin, ad, tuzak) {
  try { if (ad) localStorage.setItem("okur-ad", ad); } catch (e) { /* yok */ }
  const r = await fetch("/api/bilgi", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ no, metin, ad, web_sitesi: tuzak || "" }) });
  const j = await r.json().catch(() => ({}));
  if (r.ok && j.ok) return null;
  return j.neden === "sinir" ? siteLabel("Bugün çok sayıda gönderim yapıldı; yarın yeniden deneyin.", "Too many submissions today. Please try again tomorrow.") : siteLabel("Gönderilemedi; biraz sonra yeniden deneyin.", "Your note could not be sent. Try again in a little while.");
}
document.addEventListener("submit", async (e) => {
  const f = e.target.closest(".hizli-bilgi"); if (!f) return;
  e.preventDefault();
  const d = f.querySelector(".hb-durum"), b = f.querySelector("button[type=submit]"), metin = f.metin.value.trim();
  if (metin.length < 3) { d.textContent = siteLabel("Bildiğinizi kısaca yazın.", "Tell us briefly what you know."); f.metin.focus(); return; }
  b.disabled = true; d.textContent = siteLabel("Gönderiliyor…", "Sending…");
  const hata = await bilgiGonder(f.dataset.no, metin, f.ad.value.trim());
  b.disabled = false;
  if (hata) { d.textContent = hata; return; }
  f.metin.value = ""; d.textContent = siteLabel("Teşekkürler! Onaylanınca fotoğrafın altında adınızla görünecek.", "Thank you. Your note will appear with your name once approved.");
  if (f.dataset.sonraki !== undefined) f.dispatchEvent(new CustomEvent("gonderildi"));
});
/* Eski Denizli — küçük yardımcılar */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const kucuk = (s) => (s || "").toLocaleLowerCase("tr-TR");
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  /* görünüm: gün ışığı / karanlık oda */
  const tema = $("#tema");
  if (tema) tema.addEventListener("click", () => {
    const koyu = document.documentElement.dataset.tema === "koyu" ||
      (!document.documentElement.dataset.tema && matchMedia("(prefers-color-scheme: dark)").matches);
    const yeni = koyu ? "acik" : "koyu";
    document.documentElement.dataset.tema = yeni;
    try { localStorage.setItem("tema", yeni); } catch { /* yok say */ }
  });

  /* fotoğraf büyütme: önceki / sonraki, klavye, kaydırma */
  const dlg = $("#buyut");
  if (dlg) {
    let grup = [], sira = 0;
    const g = $(".ok-g", dlg), i = $(".ok-i", dlg);
    const goster = (b) => {
      $("img", dlg).src = b.dataset.buyut;
      $("img", dlg).alt = b.dataset.ad;
      $$(".no", dlg).forEach((x) => (x.textContent = b.dataset.no));
      $("figcaption b", dlg).textContent = b.dataset.ad;
      $(".bilgi", dlg).textContent = b.dataset.bilgi || "";
      const sl = $(".sayfa-link", dlg);
      if (sl) { sl.hidden = !b.dataset.sayfa; if (b.dataset.sayfa) sl.href = b.dataset.sayfa; }
      g.hidden = sira <= 0; i.hidden = sira >= grup.length - 1;
      const fig = b.closest("figure[id]");
      if (fig) history.replaceState(null, "", "#" + fig.id);
      const hb = $(".hizli-bilgi", dlg);
      if (hb) { const no = (b.dataset.sayfa || "").match(/\d{4,5}/); hb.dataset.no = no ? no[0] : ""; hb.hidden = !no; hb.reset(); adDoldur(hb); $(".hb-durum", hb).textContent = ""; }
    };
    const git = (d) => { const y = sira + d; if (y >= 0 && y < grup.length) { sira = y; goster(grup[sira]); } };
    document.addEventListener("click", (e) => {
      const b = e.target.closest("[data-buyut]");
      if (!b || dlg.contains(b)) return;
      grup = $$("[data-buyut]").filter((x) => !x.closest("[hidden]")); sira = grup.indexOf(b);
      goster(b); dlg.showModal();
    });
    g.addEventListener("click", () => git(-1)); i.addEventListener("click", () => git(1));
    dlg.addEventListener("keydown", (e) => { if (e.key === "ArrowLeft") git(-1); if (e.key === "ArrowRight") git(1); });
    let x0 = null;
    dlg.addEventListener("touchstart", (e) => { x0 = e.touches[0].clientX; }, { passive: true });
    dlg.addEventListener("touchend", (e) => { if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) git(dx < 0 ? 1 : -1); x0 = null; });
    dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener("close", () => history.replaceState(null, "", location.pathname + location.search));
    const h = location.hash && document.getElementById(location.hash.slice(1));
    if (h && h.querySelector("[data-buyut]")) setTimeout(() => h.querySelector("[data-buyut]").click(), 300);
  }

  /* albümlerde arama */
  const fq = $("#fq");
  if (fq) {
    const sonuc = $("#fsonuc"), sayac = $("#fsayac");
    let V = null, zaman;
    const yukle = () => V ? Promise.resolve(V) : fetch("/veri/fotolar.json").then((r) => r.json()).then((d) => {
      V = d; V.ara = d.f.map((f) => kucuk(f[3] + " " + (f[4] || "") + " " + d.a[f[1]][1])); return V; });
    const yazi = (f) => f[3] || ("Tanıyor musunuz? (" + f[4] + ")");
    const kart = (d, f0) => { const f = [f0[0], f0[1], f0[2], yazi(f0)]; return `<figure class="kare"><a class="baski-ac" href="/foto/${f[0]}/"><img src="${d.m}/k/${f[2]}.webp" alt="${esc(f[3].slice(0, 120))}" loading="lazy"></a><figcaption><span class="no">No. ${f[0]}</span>${esc(f[3].length > 90 ? f[3].slice(0, 90) + "…" : f[3])}<br><a href="/fotograflar/${d.a[f[1]][0]}/#f${f[0]}">${esc(d.a[f[1]][1])}</a></figcaption></figure>`; };
    const ara = () => {
      const t = kucuk(fq.value.trim()), no = fotoNo(fq.value);
      if (t.length < 2 && !no) { sonuc.hidden = true; sayac.textContent = ""; return; }
      yukle().then((d) => {
        const ts = t.split(/\s+/), bu = no && d.f.find((f) => f[0] === no);
        const b = (t.length < 2 ? [] : d.f.filter((f, k) => f !== bu && ts.every((x) => d.ara[k].includes(x))));
        if (bu) b.unshift(bu);
        sayac.textContent = b.length ? `${b.length.toLocaleString("tr-TR")} fotoğraf bulundu` + (b.length > 60 ? " · ilk 60 tanesi" : "") : "Bu sözcükle fotoğraf bulunamadı. Başka bir yazımla deneyin.";
        sonuc.innerHTML = b.slice(0, 60).map((f) => kart(d, f)).join("");
        sonuc.hidden = !b.length;
      });
    };
    fq.addEventListener("input", () => { clearTimeout(zaman); zaman = setTimeout(ara, 200); });
    fq.addEventListener("focus", yukle, { once: true });
  }

  /* Şehit Bilgi Kapısı */
  const liste = $("#liste");
  if (!liste) return;
  const q = $("#q"), savas = $("#savas"), ilce = $("#ilce"), sayac = $("#sayac"), daha = $("#daha");
  const SAYFA = 50;
  let H = [], R = [], ARA = [], bulunan = [], gosterilen = SAYFA;
  const v = (r, ad) => { const x = r[H.indexOf(ad)]; return x && x !== "-" ? x : ""; };
  const guzel = (s) => s.split(" ").map((w) => w ? w[0] + kucuk(w.slice(1)) : w).join(" ");
  const ESKI = { kızılhisar: ["serinhisar"], serinhisar: ["kızılhisar"], gaysar: ["kayser"], "yeşilyuva": ["kayser"] };
  const doldur = (sel, ad) => {
    const say = {};
    R.forEach((r) => { const x = v(r, ad); if (x) say[x] = (say[x] || 0) + 1; });
    Object.keys(say).sort((a, b) => a.localeCompare(b, "tr")).forEach((k) => {
      const o = document.createElement("option"); o.value = k; o.textContent = `${guzel(k)} (${say[k]})`; sel.append(o);
    });
  };
  const ALAN = ["BABA ADI", "LAKABI", "DOĞUM TARİHİ", "İLÇE", "MAHALLE - KÖY", "SINIF", "RÜTBE", "CEPHE", "ŞEHADET TARİHİ", "ŞEHADET YERİ", "BİRLİK", "KOLORDU", "FIRKA", "ALAY", "TABUR", "BÖLÜK"];
  const EN_FIELD = {"BABA ADI":"Father’s name","LAKABI":"Byname","DOĞUM TARİHİ":"Date of birth","İLÇE":"District","MAHALLE - KÖY":"Neighbourhood or village","SINIF":"Branch of service","RÜTBE":"Rank","CEPHE":"Front","ŞEHADET TARİHİ":"Date of death","ŞEHADET YERİ":"Place of death","BİRLİK":"Unit","KOLORDU":"Corps","FIRKA":"Division","ALAY":"Regiment","TABUR":"Battalion","BÖLÜK":"Company"};
  const ciz = () => {
    const t = kucuk(q.value.trim());
    const ts = t ? [t].concat(ESKI[t] || []) : [];
    bulunan = R.map((r, i) => i).filter((i) => {
      const r = R[i];
      return (!savas.value || v(r, "HARP") === savas.value) && (!ilce.value || v(r, "İLÇE") === ilce.value)
        && (!ts.length || ts.some((x) => ARA[i].includes(x)));
    });
    liste.innerHTML = bulunan.slice(0, gosterilen).map((i) => {
      const r = R[i];
      const yer = [v(r, "MAHALLE - KÖY"), v(r, "İLÇE")].filter(Boolean).map(guzel).join(", ") || "Denizli";
      const dl = ALAN.map((f) => v(r, f) ? `<div><dt>${esc(siteEnglish ? (EN_FIELD[f] || f) : guzel(f))}</dt><dd>${esc(v(r, f))}</dd></div>` : "").join("");
      return `<li><details id="k${esc(v(r, "ID"))}"><summary><b>${esc(v(r, "AD SOYAD"))}</b><span class="kno">No. ${esc(v(r, "ID"))}</span><span class="yer">${esc(yer)}</span>` +
        `<span class="savas">${esc(v(r, "HARP"))}${v(r, "ŞEHADET TARİHİ") ? " · " + esc(v(r, "ŞEHADET TARİHİ")) : ""}</span></summary>` +
        `<dl>${dl}<p class="paylas"><a href="?q=${encodeURIComponent(v(r, "ID"))}">${siteLabel("Bu kaydın bağlantısı","Link to this record")}</a></p></dl></details></li>`;
    }).join("");
    if (bulunan.length === 1) { const d = $("details", liste); if (d) d.open = true; }
    const n = bulunan.length.toLocaleString(siteLocale);
    if (!bulunan.length) {
      sayac.innerHTML = siteLabel(`“${esc(q.value.trim())}” ile eşleşen kayıt bulunamadı. Arşivde köy adları dönemin yazımıyla geçer; kayıt olmadığı anlamına gelmeyebilir.<br>`, "No matching records. Try the historical spelling of the village or remove a filter.<br>") +
        (ilce.value || savas.value ? `<button type="button" class="dugme dugme-cizgi" data-temizle>${siteLabel("Süzgeçleri kaldır","Remove filters")}</button>` : "") +
        (q.value ? `<button type="button" class="dugme dugme-cizgi" data-sil>${siteLabel("Aramayı temizle","Clear search")}</button>` : "");
    } else {
      sayac.textContent = bulunan.length === R.length ? siteLabel(`${n} kaydın tamamı · bir kayda dokunun, ayrıntılar açılsın`, `All ${n} records · select a record for details`) : siteLabel(`${n} kayıt bulundu`, `${n} matching records`);
    }
    daha.hidden = bulunan.length <= gosterilen;
    $$(".ilce-dugme button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.ilce === ilce.value));
    const u = new URLSearchParams();
    if (q.value.trim()) u.set("q", q.value.trim());
    if (ilce.value) u.set("ilce", ilce.value);
    if (savas.value) u.set("savas", savas.value);
    history.replaceState(null, "", location.pathname + (u.toString() ? "?" + u : ""));
  };
  const bastan = () => { gosterilen = SAYFA; ciz(); };
  fetch("/veri/sehitler.json").then((r) => r.json()).then((d) => {
    H = d.h; R = d.r; ARA = R.map((r) => kucuk(r.join(" ")));
    doldur(savas, "HARP"); doldur(ilce, "İLÇE");
    const u = new URLSearchParams(location.search);
    if (u.get("q")) q.value = u.get("q");
    if (u.get("ilce")) ilce.value = u.get("ilce");
    if (u.get("savas")) savas.value = u.get("savas");
    ciz();
  }).catch(() => { sayac.textContent = siteLabel("Kayıtlar yüklenemedi. Sayfayı yenileyin.","Records could not be loaded. Reload the page to try again."); });
  let zaman;
  q.addEventListener("input", () => { clearTimeout(zaman); zaman = setTimeout(bastan, 140); });
  savas.addEventListener("change", bastan); ilce.addEventListener("change", bastan);
  $$(".ilce-dugme button").forEach((b) => b.addEventListener("click", () => { ilce.value = ilce.value === b.dataset.ilce ? "" : b.dataset.ilce; bastan(); }));
  sayac.addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    if (b.hasAttribute("data-temizle")) { ilce.value = ""; savas.value = ""; }
    if (b.hasAttribute("data-sil")) q.value = "";
    bastan(); q.focus();
  });
  daha.addEventListener("click", () => { gosterilen += SAYFA; ciz(); });
})();

/* eski ve yeni: kaydırmalı karşılaştırma */
document.querySelectorAll(".ey-alan input").forEach((r) => {
  const alan = r.parentElement;
  const ayarla = () => alan.style.setProperty("--x", r.value + "%");
  r.addEventListener("input", ayarla);
  ayarla();
});

/* bağlantıyı kopyala */
document.querySelectorAll("[data-kopyala]").forEach((b) => b.addEventListener("click", async () => {
  const eski = b.lastChild.textContent;
  try { await navigator.clipboard.writeText(b.dataset.kopyala); b.lastChild.textContent = "Kopyalandı"; }
  catch { prompt("Bağlantıyı kopyalayın:", b.dataset.kopyala); }
  setTimeout(() => { b.lastChild.textContent = eski; }, 1800);
}));

/* bugün arşivden: yılın gününe göre ve "başka bir fotoğraf" */
(() => {
  const k = document.querySelector("[data-gunun]");
  if (!k) return;
  const ay = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];
  let L = null;
  const goster = (x) => {
    const [no, id, a, alb] = x;
    k.querySelector("[data-gunun-baslik]").textContent = a;
    k.querySelector("[data-gunun-no]").textContent = "Fotoğraf No. " + no;
    k.querySelector("[data-gunun-album]").textContent = alb;
    const img = k.querySelector("[data-gunun-img]");
    img.src = img.src.replace(/[^/]+\.jpg$/, id + ".jpg"); img.alt = a;
    k.querySelectorAll("[data-gunun-link]").forEach((l) => (l.href = "/foto/" + no + "/"));
    const f = k.querySelector(".gunun-form");
    if (f) { f.dataset.no = no; f.metin.value = ""; f.querySelector(".hb-durum").textContent = "";
      k.querySelector("[data-gunun-soru]").textContent = x.tanima ? "Bu fotoğraf hakkında ne biliyorsunuz?" : "Bu fotoğrafa ekleyeceğiniz bir bilgi var mı?"; }
  };
  const gf = k.querySelector(".gunun-form"); if (gf) adDoldur(gf);
  let T = null;
  const tanima = k.querySelector("[data-gunun-tanima]");
  if (tanima) tanima.addEventListener("click", () => (T ? Promise.resolve(T) : fetch("/veri/taniyor.json").then((r) => r.json()).then((d) => (T = d))).then((d) => {
    const [no, id, alb] = d[Math.floor(Math.random() * d.length)];
    const x = [no, id, "Bu fotoğrafı tanıyor musunuz?", alb]; x.tanima = true; goster(x);
    k.querySelector("[data-gunun-img]").scrollIntoView({ behavior: "smooth", block: "center" });
    setTimeout(() => k.querySelector("#gn-metin").focus({ preventScroll: true }), 500);
  }));
  const yukle = () => L ? Promise.resolve(L) : fetch("/veri/gunun.json").then((r) => r.json()).then((d) => (L = d));
  const bugun = new Date();
  const gun = Math.floor((bugun - new Date(bugun.getFullYear(), 0, 0)) / 864e5);
  k.querySelector("[data-gun]").textContent = bugun.getDate() + " " + ay[bugun.getMonth()];
  yukle().then((d) => goster(d[(gun - 1) % d.length])).catch(() => {});
  k.querySelector("[data-gunun-baska]").addEventListener("click", () =>
    yukle().then((d) => goster(d[Math.floor(Math.random() * d.length)])));
})();

/* mekânlar haritası (Leaflet + OpenStreetMap) */
window.addEventListener("load", () => {
  const el = document.getElementById("harita");
  if (!el || !window.L) return;
  const pinler = JSON.parse(el.dataset.pinler);
  const h = L.map(el, { scrollWheelZoom: false }).setView([37.75, 29.25], 8);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 16, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
  }).addTo(h);
  const renk = { sehir: "#B51F25", antik: "#1d3349", ilce: "#6c5a3d" };
  const sinir = [];
  pinler.forEach((p) => {
    const r = Math.max(7, Math.min(18, 5 + Math.sqrt(p.n) * 1.1));
    const m = L.circleMarker(p.k, { radius: r, color: "#fff", weight: 2, fillColor: renk[p.t] || "#B51F25", fillOpacity: .9 }).addTo(h);
    const a = document.createElement("a");
    a.href = p.u; a.textContent = `${p.ad} · ${p.n} fotoğraf →`;
    m.bindPopup(a);
    m.bindTooltip(p.ad, { direction: "top", offset: [0, -r] });
    sinir.push(p.k);
  });
  if (sinir.length) h.fitBounds(sinir, { padding: [30, 30] });
});

/* tanıyor musunuz: günün 12 fotoğrafı */
(() => {
  const yer = document.getElementById("tn-gun");
  if (!yer) return;
  const M = yer.dataset.medya;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  let L = [], bas = 0;
  const ciz = () => {
    const parca = [];
    for (let i = 0; i < Math.min(12,L.length); i++) parca.push(L[(bas + i) % L.length]);
    yer.innerHTML = parca.map(([no, id, alb]) => `<figure class="kare"><a class="baski-ac" href="${photoPath(no)}"><img src="${M}/k/${id}.webp" alt="${siteLabel("Açıklaması olmayan fotoğraf","Uncaptioned photograph")}, ${esc(alb)}" loading="lazy"></a><figcaption><span class="no">No. ${no}</span><em>${siteLabel("Tanıyor musunuz?","Do you recognise it?")}</em><br><small>${esc(alb)}</small></figcaption></figure>`).join("");
  };
  fetch(siteLabel("/veri/taniyor.json","/veri/identify-en.json")).then((r) => r.json()).then((d) => {
    // her gün aynı karışık sıra, gün gün ilerler
    let t = 20261128;
    const rnd = () => ((t = (t * 1103515245 + 12345) % 2147483648) / 2147483648);
    L = d.map((x) => [rnd(), x]).sort((a, b) => a[0] - b[0]).map((x) => x[1]);
    const gun = Math.floor(Date.now() / 864e5);
    bas = (gun * 12) % L.length;
    ciz();
  });
  document.getElementById("tn-baska").addEventListener("click", () => { bas = (bas + 12) % L.length; ciz(); yer.scrollIntoView({ behavior: "smooth", block: "start" }); });
})();

/* vekillerde arama */
(() => {
  const q = document.getElementById("vq");
  if (!q) return;
  const lis = [...document.querySelectorAll("#vliste li.vk")];
  const bol = [...document.querySelectorAll("#vliste .vk-devir")];
  const say = document.getElementById("vsayac");
  const k = (s) => (s || "").toLocaleLowerCase("tr-TR");
  const ara = lis.map((li) => k(li.dataset.ara));
  q.addEventListener("input", () => {
    const ts = k(q.value.trim()).split(/\s+/).filter(Boolean);
    let n = 0;
    lis.forEach((li, i) => { const g = ts.every((t) => ara[i].includes(t)); li.hidden = !g; if (g) n++; });
    bol.forEach((b) => { b.hidden = !b.querySelector("li.vk:not([hidden])"); });
    say.textContent = ts.length ? `${n} vekil bulundu` : `${lis.length} vekil`;
  });
})();

/* videolar: dokununca YouTube oynatıcısını yükle */
document.querySelectorAll(".vd-oynat").forEach((b) => b.addEventListener("click", () => {
  const f = document.createElement("iframe");
  f.src = `https://www.youtube-nocookie.com/embed/${b.dataset.yt}?autoplay=1&rel=0`;
  f.title = b.getAttribute("aria-label").replace("Oynat: ", "");
  f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
  f.allowFullscreen = true;
  b.replaceWith(f);
}));

/* bütün arşivde arama */
(() => {
  const q = document.getElementById("aq");
  if (!q) return;
  const yer = document.getElementById("asonuc"), say = document.getElementById("asayac");
  const k = (s) => (s || "").toLocaleLowerCase("tr-TR");
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  let A = null, F = null, S = null;
  const yukle = () => Promise.all([
    A || fetch("/veri/ara.json").then((r) => r.json()).then((d) => (A = d)),
    F || fetch("/veri/fotolar.json").then((r) => r.json()).then((d) => { F = d; F.ara = d.f.map((f) => k(f[3] + " " + (f[4] || "") + " " + d.a[f[1]][1])); d.f.forEach((f) => { if (!f[3]) f[3] = "Tanıyor musunuz? (" + f[4] + ")"; }); }),
    S || fetch("/veri/sehitler.json").then((r) => r.json()).then((d) => { S = d; S.ara = d.r.map((r) => k(r.join(" "))); }),
  ]);
  const kes = (metin, t) => {
    const i = k(metin).indexOf(t);
    if (i < 0) return esc(metin.slice(0, 160));
    const bas = Math.max(0, i - 70);
    return (bas ? "…" : "") + esc(metin.slice(bas, i)) + "<mark>" + esc(metin.slice(i, i + t.length)) + "</mark>" + esc(metin.slice(i + t.length, i + t.length + 90)) + "…";
  };
  const ara = () => {
    const ham = q.value.trim(), t = k(ham);
    history.replaceState(null, "", t ? "?q=" + encodeURIComponent(ham) : location.pathname);
    const no = fotoNo(ham);
    if (t.length < 2 && !no) { yer.innerHTML = ""; say.textContent = ""; return; }
    yukle().then(() => {
      const ts = t.split(/\s+/), bu = no && F.f.find((f) => f[0] === no);
      const metin = t.length >= 2, uy = (s) => metin && ts.every((x) => s.includes(x));
      const mekan = A.mekan.filter((m) => uy(k(m[1])));
      const album = A.album.filter((a) => uy(k(a[1])));
      const foto = F.f.filter((f, i) => f !== bu && uy(F.ara[i]));
      if (bu) foto.unshift(bu);
      const seh = S.r.filter((r, i) => uy(S.ara[i]));
      const vek = A.vekil.filter((v) => uy(k(v.join(" "))));
      const kit = A.kitap.filter((s) => uy(k(s[3])));
      const bolum = (baslik, n, ic, daha) => n ? `<section class="ara-bolum"><h2>${baslik} <small>${n.toLocaleString("tr-TR")}</small></h2>${ic}${daha || ""}</section>` : "";
      let h = "";
      h += bolum("Mekânlar", mekan.length, `<p class="ara-cip">${mekan.map((m) => `<a href="/mekan/${m[0]}/">${esc(m[1])} <small>${m[2]}</small></a>`).join("")}</p>`);
      h += bolum("Albümler", album.length, `<p class="ara-cip">${album.map((a) => `<a href="/fotograflar/${a[0]}/">${esc(a[1])} <small>${a[2]}</small></a>`).join("")}</p>`);
      h += bolum("Fotoğraflar", foto.length, `<div class="album-sayfa">${foto.slice(0, 24).map((f) => `<figure class="kare"><a class="baski-ac" href="/foto/${f[0]}/"><img src="${F.m}/k/${f[2]}.webp" alt="${esc(f[3].slice(0, 120))}" loading="lazy"></a><figcaption><span class="no">No. ${f[0]}</span>${esc(f[3].length > 90 ? f[3].slice(0, 90) + "…" : f[3])}</figcaption></figure>`).join("")}</div>`,
        foto.length > 24 ? `<p><a class="ok-link" href="/fotograflar/">Albüm aramasında devamı (${foto.length})</a></p>` : "");
      h += bolum("Şehit kayıtları", seh.length, `<p>${seh.slice(0, 6).map((r) => esc(r[1])).join(", ")}${seh.length > 6 ? "…" : ""}</p>`,
        `<p><a class="ok-link" href="/sehit-bilgi-kapisi/?q=${encodeURIComponent(ham)}">${seh.length.toLocaleString("tr-TR")} kaydın hepsi Şehit Bilgi Kapısı’nda</a></p>`);
      h += bolum("Milletvekilleri", vek.length, `<ul class="ara-liste">${vek.slice(0, 12).map((v) => `<li><b>${esc(v[0])}</b> ${esc([v[1], v[2]].filter(Boolean).join(" · "))}</li>`).join("")}</ul>`,
        `<p><a class="ok-link" href="/vekiller/?q=${encodeURIComponent(ham)}">Vekiller sayfasında aç</a></p>`);
      h += bolum("Kitap sayfaları", kit.length, `<ul class="ara-liste">${kit.slice(0, 8).map((s) => `<li><a href="/kitaplik/${s[0]}/#s${s[2]}"><b>${esc(s[1])}, sayfa ${s[2]}</b></a><br>${kes(s[3], ts[0])}</li>`).join("")}</ul>`);
      const top = mekan.length + album.length + foto.length + seh.length + vek.length + kit.length;
      say.textContent = top ? `“${ham}” için ${top.toLocaleString("tr-TR")} sonuç` : `“${ham}” için sonuç bulunamadı. Başka bir yazımla deneyin (örn. Kızılhisar / Serinhisar).`;
      yer.innerHTML = h;
    });
  };
  let z;
  q.addEventListener("input", () => { clearTimeout(z); z = setTimeout(ara, 250); });
  const u = new URLSearchParams(location.search).get("q");
  if (u) { q.value = u; ara(); }
})();

/* vekiller: ?q= ile gelen arama */
(() => {
  const q = document.getElementById("vq");
  const u = new URLSearchParams(location.search).get("q");
  if (q && u) { q.value = u; q.dispatchEvent(new Event("input")); }
})();

/* çevrimdışı açılma için servis çalışanı */
if ("serviceWorker" in navigator && location.protocol === "https:") {
  window.addEventListener("load", () => navigator.serviceWorker.register("/sw.js").catch(() => {}));
}

/* fotoğraf sayfası: tam ekran yakınlaştırma (dokununca büyür, sürükleyerek gezilir; telefonda iki parmakla da) */
/* fotoğraf sayfası: ←/→ tuşları ve parmakla kaydırma albümde önceki/sonraki fotoğrafa geçer */
(() => {
  const sayfa = document.querySelector(".foto-sayfa");
  if (!sayfa) return;
  const git = (yon) => { const a = sayfa.querySelector(yon < 0 ? ".foto-ok-g" : ".foto-ok-i"); if (a) location.href = a.href; };
  document.addEventListener("keydown", (e) => {
    if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    if (e.target.closest("input, textarea, select, [contenteditable]") || document.querySelector(".zum:not([hidden]), dialog[open]")) return;
    if (e.key === "ArrowLeft") git(-1); else if (e.key === "ArrowRight") git(1);
  });
  const fig = sayfa.querySelector(".foto-buyuk");
  let x0 = null, y0 = null;
  fig.addEventListener("touchstart", (e) => { if (e.touches.length === 1) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; } }, { passive: true });
  fig.addEventListener("touchend", (e) => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null;
    if (Math.abs(dx) > 60 && Math.abs(dx) > 1.5 * Math.abs(dy)) git(dx < 0 ? 1 : -1);
  }, { passive: true });
})();

(() => {
  const ac = document.querySelector(".zum-ac");
  if (!ac) return;
  const kat = document.createElement("div");
  kat.className = "zum"; kat.hidden = true;
  kat.innerHTML = '<div class="zum-alan"><img alt=""></div><div class="zum-dugme"><button type="button" data-z="-">−</button><button type="button" data-z="+">+</button><button type="button" data-z="x" aria-label="Kapat">✕</button></div>';
  document.body.append(kat);
  const alan = kat.querySelector(".zum-alan"), img = kat.querySelector("img");
  let olcek = 1;
  const uygula = (yeni, cx, cy) => {
    const r = alan.getBoundingClientRect();
    const ox = (alan.scrollLeft + (cx ?? r.width / 2)) / (img.offsetWidth || 1);
    const oy = (alan.scrollTop + (cy ?? r.height / 2)) / (img.offsetHeight || 1);
    olcek = Math.min(4, Math.max(1, yeni));
    img.style.width = olcek === 1 ? "" : (alan.clientWidth * olcek) + "px";
    img.style.maxHeight = olcek === 1 ? "" : "none";
    kat.classList.toggle("buyuk", olcek > 1);
    alan.scrollLeft = ox * img.offsetWidth - (cx ?? r.width / 2);
    alan.scrollTop = oy * img.offsetHeight - (cy ?? r.height / 2);
  };
  ac.addEventListener("click", () => {
    img.src = ac.dataset.zum; img.alt = ac.querySelector("img").alt;
    kat.hidden = false; document.body.style.overflow = "hidden"; olcek = 1; uygula(1);
    kat.querySelector('[data-z="x"]').focus();
  });
  const kapat = () => { kat.hidden = true; document.body.style.overflow = ""; };
  kat.addEventListener("click", (e) => {
    const b = e.target.closest("[data-z]");
    if (b) { if (b.dataset.z === "x") kapat(); else uygula(olcek * (b.dataset.z === "+" ? 1.6 : 1 / 1.6)); return; }
    if (e.target === img && !surukledi) { const r = alan.getBoundingClientRect(); uygula(olcek > 1 ? 1 : 2.5, e.clientX - r.left, e.clientY - r.top); }
    else if (e.target === alan && olcek === 1) kapat();
  });
  document.addEventListener("keydown", (e) => { if (!kat.hidden && e.key === "Escape") kapat(); });
  alan.addEventListener("wheel", (e) => { if (kat.hidden) return; e.preventDefault(); const r = alan.getBoundingClientRect(); uygula(olcek * (e.deltaY < 0 ? 1.15 : 1 / 1.15), e.clientX - r.left, e.clientY - r.top); }, { passive: false });
  let surukledi = false, bas = null;
  alan.addEventListener("pointerdown", (e) => { if (e.pointerType !== "mouse" || olcek === 1) return; bas = [e.clientX, e.clientY, alan.scrollLeft, alan.scrollTop]; surukledi = false; });
  window.addEventListener("pointermove", (e) => { if (!bas) return; const dx = e.clientX - bas[0], dy = e.clientY - bas[1]; if (Math.abs(dx) + Math.abs(dy) > 4) surukledi = true; alan.scrollLeft = bas[2] - dx; alan.scrollTop = bas[3] - dy; });
  window.addEventListener("pointerup", () => { bas = null; setTimeout(() => (surukledi = false), 0); });
})();

/* paylaşım planı: bu haftaya kaydır, metni kopyala, görseli paylaş */
(() => {
  const pl = document.querySelector(".pl");
  if (!pl) return;
  const bugun = new Date(); bugun.setHours(0, 0, 0, 0);
  const haftalar = [...pl.querySelectorAll(".pl-hafta")];
  const bu = haftalar.find((h, i) => { const s = haftalar[i + 1]; return new Date(h.dataset.hafta) <= bugun && (!s || new Date(s.dataset.hafta) > bugun); }) || haftalar[0];
  if (bu) { bu.classList.add("bu-hafta"); setTimeout(() => bu.scrollIntoView({ block: "start" }), 200); }
  const kopyala = async (li, b) => {
    const t = li.querySelector("textarea");
    try { await navigator.clipboard.writeText(t.value); } catch { t.select(); document.execCommand("copy"); }
    if (b) { const e = b.textContent; b.textContent = "Kopyalandı ✓"; setTimeout(() => (b.textContent = e), 1600); }
  };
  pl.addEventListener("click", async (e) => {
    const b = e.target.closest("button"); if (!b) return;
    const li = b.closest(".pl-kart");
    if (b.hasAttribute("data-metin")) return kopyala(li, b);
    if (b.dataset.paylas) {
      await kopyala(li);
      try {
        const blob = await (await fetch(b.dataset.paylas)).blob();
        const dosya = new File([blob], b.dataset.paylas.split("/").pop(), { type: "image/jpeg" });
        if (navigator.canShare && navigator.canShare({ files: [dosya] })) {
          await navigator.share({ files: [dosya], text: li.querySelector("textarea").value });
        } else { window.open(b.dataset.paylas, "_blank"); }
      } catch { /* kullanıcı vazgeçti */ }
    }
  });
})();

/* YouTube yardımcısı: numarayla süz, kopyala */
(() => {
  const q = document.getElementById("ytq");
  if (!q) return;
  const lis = [...document.querySelectorAll("#ytliste > li")];
  q.addEventListener("input", () => {
    const t = q.value.trim().toLocaleLowerCase("tr-TR");
    lis.forEach((li) => (li.hidden = t && !li.dataset.ara.toLocaleLowerCase("tr-TR").includes(t)));
  });
  document.getElementById("ytliste").addEventListener("click", async (e) => {
    const b = e.target.closest("[data-kopya]"); if (!b) return;
    const t = b.closest("li").querySelectorAll("textarea")[+b.dataset.kopya];
    try { await navigator.clipboard.writeText(t.value); } catch { t.select(); document.execCommand("copy"); }
    const eski = b.textContent; b.textContent = "Kopyalandı ✓"; setTimeout(() => (b.textContent = eski), 1500);
  });
})();

/* ana sayfa: zaman cetveli */
(() => {
  const k = document.querySelector("[data-zaman]");
  if (!k) return;
  const yil = k.querySelector("[data-z-yil]"), img = k.querySelector("[data-z-img]"), bas = k.querySelector("[data-z-baslik]"), bil = k.querySelector("[data-z-bilgi]");
  const linkler = document.querySelectorAll("[data-z-link]"), onyil = document.querySelector("[data-z-onyil]");
  const dugmeler = [...document.querySelectorAll(".cetvel button")];
  const medya = (img.getAttribute("src").match(/^(.*)\/b\//) || [, "/medya"])[1];
  let D = null, d = (dugmeler.find((b) => b.getAttribute("aria-pressed") === "true") || {}).dataset?.d, i = 0;
  const yukle = () => D ? Promise.resolve(D) : fetch("/veri/onyillar.json").then((r) => r.json()).then((x) => (D = x));
  const goster = () => {
    const L = D[d]; if (!L || !L.length) return;
    const [no, id, a, y, alb] = L[i % L.length];
    const src = temizMedyaUrl(`${medya}/b/${id}.jpg`);
    const on = new Image();
    on.onload = () => {
      img.src = src; img.alt = a; yil.textContent = y; yil.style.setProperty("--foto", `url(${src})`);
      bas.textContent = a; bil.textContent = `Fotoğraf ${no}, ${alb}.`;
      linkler.forEach((l) => (l.href = `/foto/${no}/`));
      if (onyil) { onyil.href = d >= 1900 && d < 1990 ? `/yillar/${d}ler/` : "/yillar/"; onyil.textContent = `${d}’lerin bütün fotoğrafları`; }
    };
    on.src = src;
  };
  dugmeler.forEach((b) => b.addEventListener("click", () => {
    if (b.disabled) return;
    d = b.dataset.d; dugmeler.forEach((x) => x.setAttribute("aria-pressed", x === b));
    yukle().then(() => { i = Math.floor(Math.random() * D[d].length); goster(); });
  }));
  k.querySelector("[data-z-baska]").addEventListener("click", () => yukle().then(() => { i++; goster(); }));
  const sec = dugmeler.find((b) => b.getAttribute("aria-pressed") === "true");
  if (sec) sec.parentElement.parentElement.scrollLeft = sec.offsetLeft - 120;
})();

/* tam menü: Menü düğmesi bütün sayfaları açar */
(function () {
  const d = document.getElementById("menu-dugme"), m = document.getElementById("tum-menu");
  if (!d || !m) return;
  const kapat = () => { m.hidden = true; d.setAttribute("aria-expanded", "false"); document.documentElement.classList.remove("menu-acik"); };
  d.addEventListener("click", (e) => {
    e.stopPropagation();
    const ac = m.hidden;
    m.hidden = !ac; d.setAttribute("aria-expanded", String(ac)); document.documentElement.classList.toggle("menu-acik", ac);
    if (ac) { const ilk = m.querySelector("a"); if (ilk) ilk.focus({ preventScroll: true }); }
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !m.hidden) { kapat(); d.focus(); } });
  document.addEventListener("click", (e) => { if (!m.hidden && !m.contains(e.target)) kapat(); });
  m.addEventListener("click", (e) => { if (e.target.closest("a")) kapat(); });
})();

/* büyük yazı: tek dokunuşla bütün yazılar büyür; tercih hatırlanır */
(function () {
  const d = document.getElementById("yazi-dugme");
  if (!d) return;
  const h = document.documentElement;
  const yaz = () => { const b = h.dataset.yazi === "buyuk"; d.setAttribute("aria-pressed", String(b)); d.setAttribute("aria-label", b ? siteLabel("Yazıları normale döndür", "Restore standard text size") : siteLabel("Yazıları büyüt", "Increase text size")); d.title = d.getAttribute("aria-label"); };
  yaz();
  d.addEventListener("click", () => {
    if (h.dataset.yazi === "buyuk") delete h.dataset.yazi; else h.dataset.yazi = "buyuk";
    try { localStorage.setItem("yazi", h.dataset.yazi || "normal"); } catch (e) { /* özel pencere */ }
    yaz();
  });
})();

/* fotoğraf gönderme formu: fotoğraflar tarayıcıda küçültülür (en uzun kenar 2400 px), sonra /api/gonder'e yüklenir */
(function () {
  const form = document.getElementById("gform");
  if (!form) return;
  const dosya = document.getElementById("gf-dosya"), onizle = document.getElementById("gf-onizleme"),
    durum = document.getElementById("gf-durum"), dugme = document.getElementById("gf-gonder"), tamam = document.getElementById("gf-tamam");
  let secilen = [];
  const goster = () => {
    onizle.innerHTML = "";
    secilen.forEach((f, i) => {
      const k = document.createElement("figure"), im = document.createElement("img"), x = document.createElement("button");
      im.src = URL.createObjectURL(f); im.alt = ""; x.type = "button"; x.textContent = "×"; x.setAttribute("aria-label", siteLabel("Bu fotoğrafı çıkar", "Remove this photograph"));
      x.addEventListener("click", () => { secilen.splice(i, 1); goster(); });
      k.append(im, x); onizle.append(k);
    });
    form.classList.toggle("secildi", secilen.length > 0);
  };
  dosya.addEventListener("change", () => {
    secilen = secilen.concat([...dosya.files].filter((f) => f.type.startsWith("image/"))).slice(0, 6);
    dosya.value = ""; goster(); durum.textContent = "";
  });
  const kucult = (f) => new Promise((coz) => {
    const im = new Image();
    im.onload = () => {
      const o = Math.min(1, 2400 / Math.max(im.naturalWidth, im.naturalHeight));
      if (o === 1 && f.type === "image/jpeg" && f.size < 4e6) return coz(f);
      const c = document.createElement("canvas"); c.width = Math.round(im.naturalWidth * o); c.height = Math.round(im.naturalHeight * o);
      c.getContext("2d").drawImage(im, 0, 0, c.width, c.height);
      c.toBlob((b) => coz(b ? new File([b], (f.name || "foto").replace(/\.\w+$/, "") + ".jpg", { type: "image/jpeg" }) : f), "image/jpeg", 0.88);
    };
    im.onerror = () => coz(f);
    im.src = URL.createObjectURL(f);
  });
  const NEDEN = { "kurulmadi": siteLabel("Siteden gönderme henüz açılmadı.", "Photo submissions are not available yet."), "foto-yok": siteLabel("Lütfen en az bir fotoğraf seçin.", "Choose at least one photograph."), "cok-foto": siteLabel("En fazla 6 fotoğraf gönderebilirsiniz.", "You can send up to 6 photographs."),
    "tur": siteLabel("Bu dosya türü desteklenmiyor; JPEG ya da PNG fotoğraf seçin.", "This file type is not supported. Choose a JPEG or PNG image."), "buyuk": siteLabel("Fotoğraflardan biri çok büyük.", "One of the images is too large."), "sinir": siteLabel("Bugün çok sayıda gönderim yapıldı; yarın yeniden deneyin.", "Too many submissions today. Please try again tomorrow.") };
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!secilen.length) { durum.textContent = NEDEN["foto-yok"]; return; }
    if (siteEnglish && !form.izin.checked) { durum.textContent = "Please confirm that we may publish your photograph."; form.izin.focus(); return; }
    dugme.disabled = true; durum.textContent = siteLabel("Fotoğraflar hazırlanıyor…", "Preparing photographs…");
    const v = new FormData(form); v.delete("foto");
    for (const f of await Promise.all(secilen.map(kucult))) v.append("foto", f);
    durum.textContent = siteLabel("Gönderiliyor… Bağlantınıza göre biraz sürebilir.", "Sending… This may take a moment.");
    try {
      const r = await fetch("/api/gonder", { method: "POST", body: v });
      const j = await r.json().catch(() => ({}));
      if (r.ok && j.ok) { form.hidden = true; tamam.hidden = false; tamam.scrollIntoView({ behavior: "smooth", block: "center" }); return; }
      if (siteEnglish) durum.textContent = NEDEN[j.neden] || "Your photographs could not be sent. Please try again.";
      else durum.innerHTML = (NEDEN[j.neden] || "Gönderilemedi.") + " İsterseniz <a href=\"https://wa.me/mustafaunal_tr\" target=\"_blank\" rel=\"noopener\">WhatsApp’tan</a> gönderin.";
    } catch (err) {
      durum.textContent = siteLabel("Bağlantı koptu; internetinizi kontrol edip yeniden deneyin.", "The connection dropped. Check your internet connection and try again.");
    }
    dugme.disabled = false;
  });
})();

/* fotoğraf sayfası formu (aşağıdaki ortak gönderici kullanılır) */
document.querySelectorAll(".bilgi-form").forEach(adDoldur);
document.querySelectorAll(".bilgi-form").forEach((form) => form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const d = form.querySelector(".bilgi-durum"), b = form.querySelector("button[type=submit]"), v = new FormData(form);
  if ((v.get("metin") || "").trim().length < 3) { d.textContent = siteLabel("Lütfen bildiklerinizi yazın.", "Please tell us what you know."); form.querySelector("textarea").focus(); return; }
  b.disabled = true; d.textContent = siteLabel("Gönderiliyor…", "Sending…");
  try {
    const hata = await bilgiGonder(form.dataset.no, v.get("metin"), (v.get("ad") || "").trim(), v.get("web_sitesi"));
    if (!hata) { form.innerHTML = siteEnglish ? "<p class=\"bilgi-tamam\"><b>Thank you.</b> Your note will appear here with your name once approved.</p>" : "<p class=\"bilgi-tamam\"><b>Teşekkürler!</b> Bilginiz bize ulaştı; onaylanınca bu fotoğrafın altında adınızla görünecek.</p>"; return; }
    d.textContent = hata;
  } catch { d.textContent = siteLabel("Bağlantı koptu; yeniden deneyin.", "The connection dropped. Please try again."); }
  b.disabled = false;
}));

/* Tanıyor musunuz?: açıklamasız fotoğraflar tek tek; yaz-gönder ya da geç. Görülenler hatırlanır. */
(function () {
  const k = document.getElementById("tanima");
  if (!k) return;
  const M = k.dataset.medya, form = k.querySelector(".tn-form"), resim = document.getElementById("tn-resim");
  let L = [], i = 0, gorulen = [];
  try { gorulen = JSON.parse(localStorage.getItem("tn-gorulen") || "[]"); } catch (e) { /* yok */ }
  const kaydet = (no) => { gorulen.push(no); gorulen = gorulen.slice(-3000); try { localStorage.setItem("tn-gorulen", JSON.stringify(gorulen)); } catch (e) { /* yok */ } };
  const goster = () => {
    if (i >= L.length) { k.querySelector(".tn-foto").innerHTML = siteLabel("<p class=\"bilgi-tamam\">Bütün fotoğraflara baktınız, çok teşekkürler! Aşağıdaki albümlerden de göz atabilirsiniz.</p>","<p class=\"bilgi-tamam\">You have seen every photograph in this queue. Thank you!</p>"); form.hidden = true; return; }
    const [no, id, alb] = L[i];
    resim.src = temizMedyaUrl(`${M}/b/${id}.jpg`); k.querySelector(".tn-link").href = photoPath(no);
    document.getElementById("tn-no").textContent = `${siteLabel("Fotoğraf No.","Photograph No.")} ${no} · ${alb}`;
    form.dataset.no = no; form.metin.value = "";
    const yk = document.getElementById("tn-yil");
    if (yk) { yk.dataset.no = no; yk.hidden = !!L[i][3]; yoHazirla(yk); }
    document.getElementById("tn-sayac").textContent = siteLabel(`${(L.length - i).toLocaleString("tr-TR")} fotoğraf bekliyor`, `${(L.length-i).toLocaleString(siteLocale)} photographs left`);
    if (L[i + 1]) new Image().src = temizMedyaUrl(`${M}/b/${L[i + 1][1]}.jpg`);
  };
  const sonraki = () => { if (!L[i]) return; kaydet(L[i][0]); i++; goster(); };
  fetch(siteLabel("/veri/taniyor.json","/veri/identify-en.json")).then((r) => r.json()).then((d) => {
    const g = new Set(gorulen);
    L = d.filter((x) => !g.has(x[0]));
    for (let j = L.length - 1; j > 0; j--) { const r = Math.floor(Math.random() * (j + 1)); [L[j], L[r]] = [L[r], L[j]]; }
    adDoldur(form); goster();
  });
  document.getElementById("tn-gec").addEventListener("click", () => { form.querySelector(".hb-durum").textContent = ""; sonraki(); });
  form.addEventListener("gonderildi", () => setTimeout(sonraki, 900));
})();

/* Sizce hangi yıllar?: tek dokunuşla yıl tahmini. Verilen tahmin hatırlanır; okurların toplam tahmini gösterilir. */
const YO_AD = { 1920: "1920’ler ve öncesi", 1930: "1930’lar", 1940: "1940’lar", 1950: "1950’ler", 1960: "1960’lar", 1970: "1970’ler", 1980: "1980’ler", 1990: "1990’lar ve sonrası" };
function yoLabel(y) { return siteEnglish ? (Number(y) === 1920 ? "1920s and earlier" : Number(y) === 1990 ? "1990s and later" : y + "s") : (YO_AD[y] || y); }
function yoOku() { try { return JSON.parse(localStorage.getItem("yil-oy") || "{}"); } catch (e) { return {}; } }
function yoHazirla(k) {
  const no = k.dataset.no, v = yoOku()[no], d = k.querySelector(".yo-durum");
  k.querySelectorAll("button[data-y]").forEach((b) => { b.disabled = !!v; b.setAttribute("aria-pressed", String(String(v) === b.dataset.y)); });
  d.innerHTML = v ? (siteEnglish ? `Your estimate: ${yoLabel(v)}. Thank you!` : `Tahmininiz: ${YO_AD[v]}. Teşekkürler!`) : "";
}
function yoSonuc(k, s) {
  const top = Object.values(s).reduce((a, b) => a + b, 0) || 1, enc = Math.max(...Object.values(s), 1);
  k.querySelector(".yo-durum").innerHTML = siteLabel("Teşekkürler! Okurların tahmini:", "Thank you! Readers’ estimates:") + Object.entries(s).sort((a, b) => b[1] - a[1]).map(([y, n]) =>
    `<span class="yo-cubuk"><span>${yoLabel(y)}</span><span class="c" style="width:${Math.round(100 * n / enc)}%"></span><span>${n}</span></span>`).join("");
}
document.addEventListener("click", async (e) => {
  const b = e.target.closest(".yil-oy button[data-y]"); if (!b) return;
  const k = b.closest(".yil-oy"), no = k.dataset.no, y = Number(b.dataset.y), d = k.querySelector(".yo-durum");
  k.querySelectorAll("button[data-y]").forEach((x) => { x.disabled = true; x.setAttribute("aria-pressed", String(x === b)); });
  d.textContent = siteLabel("Gönderiliyor…", "Sending…");
  try {
    const r = await fetch("/api/yil", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ no, y }) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok || !j.ok) throw new Error();
    const o = yoOku(); o[no] = y; try { localStorage.setItem("yil-oy", JSON.stringify(o)); } catch (e2) { /* yok */ }
    yoSonuc(k, j.s || { [y]: 1 });
    k.dispatchEvent(new CustomEvent("yil-verildi", { bubbles: true }));
  } catch (e2) {
    d.textContent = siteLabel("Gönderilemedi; biraz sonra yeniden deneyin.", "Your note could not be sent. Try again in a little while.");
    k.querySelectorAll("button[data-y]").forEach((x) => { x.disabled = false; x.setAttribute("aria-pressed", "false"); });
  }
});
document.querySelectorAll(".yil-oy:not(.tn-yil)").forEach(yoHazirla);

/* Ailemi bul: soyadı ya da ad yazınca eşleşen aileler */
(function () {
  const q = document.getElementById("aile-q"); if (!q) return;
  const kat = (s) => s.replace(/I/g, "ı").replace(/İ/g, "i").toLowerCase().replace(/[çğıöşüâîû]/g, (c) => "cgiosuaiu"["çğıöşüâîû".indexOf(c)]);
  const sonuc = document.getElementById("aile-sonuc"), esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  let V = null;
  const ara = () => {
    const t = kat(q.value.trim());
    if (t.length < 2) { sonuc.innerHTML = ""; return; }
    const L = V.map(([sl, ad, n, kisi]) => {
      const sk = kat(ad), eslesen = kisi.filter((k) => kat(k).split(" ").some((w) => w.startsWith(t)) || kat(k).includes(t));
      const puan = sk === t ? 3 : sk.startsWith(t) ? 2 : eslesen.length ? 1 : 0;
      return { sl, ad, n, kisi: eslesen.length ? eslesen : kisi, puan };
    }).filter((x) => x.puan).sort((a, b) => b.puan - a.puan || b.n - a.n).slice(0, 30);
    sonuc.innerHTML = L.length ? `<ul>${L.map((x) => `<li><a href="/ailemi-bul/${x.sl}/"><b>${esc(x.ad)}</b> · ${x.n} fotoğraf<small>${esc(x.kisi.slice(0, 6).join(", "))}${x.kisi.length > 6 ? "…" : ""}</small></a></li>`).join("")}</ul>`
      : `<p>Bu adla bir kayıt bulamadık. <a href="/ara/?q=${encodeURIComponent(q.value.trim())}">Bütün arşivde arayın</a> ya da ailenizin fotoğraflarını <a href="/gonder/">gönderin</a>.</p>`;
  };
  q.addEventListener("input", () => { if (V) ara(); else fetch("/veri/aileler.json").then((r) => r.json()).then((d) => { V = d; ara(); }); });
  const p = new URLSearchParams(location.search).get("q"); if (p) { q.value = p; q.dispatchEvent(new Event("input")); }
})();

/* Ana sayfa: her yenilemede önceki gösterimden farklı bir arşiv albümü */
(() => {
  const k = document.querySelector("[data-va]"), v = document.getElementById("va-veri");
  if (!k || !v) return;
  let L; try { L = JSON.parse(v.textContent); } catch { return; }
  if (!L.length) return;
  const M = (k.querySelector(".va-kolaj img") || {}).src?.replace(/\/k\/[^/]+$/, "") || "/medya";
  const anahtar = "eski-denizli:son-album";
  let onceki;
  try { onceki = sessionStorage.getItem(anahtar); } catch {}
  const adaylar = L.length > 1 ? L.filter((a) => a.s !== onceki) : L;
  const a = adaylar[Math.floor(Math.random() * adaylar.length)];
  const u = siteLabel("/fotograflar/", "/en/albums/") + a.s + "/";
  try { sessionStorage.setItem(anahtar, a.s); } catch {}
  if (k.querySelector("[data-va-ad]").getAttribute("href") === u) return;
  k.querySelectorAll("[data-va-link]").forEach((x) => { x.href = u; });
  k.querySelector("[data-va-ad]").textContent = a.a;
  k.querySelector("[data-va-t]").textContent = a.t;
  k.querySelector("[data-va-n]").textContent = a.n;
  k.querySelector(".va-kolaj").replaceChildren(...a.f.map((id) => { const im = new Image(); im.src = M + "/k/" + id + ".webp"; im.alt = ""; im.loading = "lazy"; return im; }));
})();
// Geri düğmesi: siteden gelindiyse bir önceki sayfaya döner, değilse albümlere/ana sayfaya gider
(function(){var g=document.getElementById('geri-dugme');if(!g)return;
g.addEventListener('click',function(e){var r=document.referrer;
try{if(r&&new URL(r).origin===location.origin&&history.length>1){e.preventDefault();history.back();}}catch(x){}});})();

/* Paylaş düğmesi: her sayfada */
(function () {
  const b = document.getElementById("paylas-dugme"); if (!b) return;
  function bildir(t) {
    let d = document.getElementById("paylas-bildirim");
    if (!d) { d = document.createElement("div"); d.id = "paylas-bildirim"; d.setAttribute("role", "status"); document.body.appendChild(d); }
    d.textContent = t; d.classList.add("acik"); clearTimeout(d._t); d._t = setTimeout(() => d.classList.remove("acik"), 2600);
  }
  b.addEventListener("click", async () => {
    const url = location.href.split("#")[0];
    const baslik = document.title;
    const etiket = b.dataset.paylasEtiketi;
    const metin = etiket ? etiket + "\n\n" + baslik : "";
    const kopya = metin ? metin + "\n" + url : url;
    if (navigator.share) {
      try { await navigator.share(metin ? { title: baslik, text: metin, url } : { title: baslik, url }); } catch (e) {}
      return;
    }
    try {
      await navigator.clipboard.writeText(kopya);
      bildir(metin ? "Paylaşım metni ve bağlantı kopyalandı." : "Bağlantı kopyalandı. İstediğiniz yere yapıştırabilirsiniz.");
    } catch (e) {
      window.open("https://wa.me/?text=" + encodeURIComponent(metin ? kopya : baslik + " " + url), "_blank", "noopener");
    }
  });
})();

/* istatistik: Google Analytics yalnız ziyaretçi kabul ederse yüklenir (KVKK); tercih Künye sayfasından değiştirilebilir */
(() => {
  const ID = "G-X6GFHX103K", K = "ed-istatistik";
  const en = document.documentElement.lang === "en";
  const oku = () => { try { return localStorage.getItem(K); } catch { return null; } };
  const yaz = (v) => { try { if (v) localStorage.setItem(K, v); else localStorage.removeItem(K); } catch { /* yok */ } };
  function yukle() {
    window["ga-disable-" + ID] = false;
    if (window.gtag) return;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", ID, { allow_google_signals: false, allow_ad_personalization_signals: false });
    const sc = document.createElement("script"); sc.async = true; sc.src = "https://www.googletagmanager.com/gtag/js?id=" + ID; document.head.append(sc);
  }
  function kapat() {  // kabulden vazgeçen: ölçümü durdur, çerezleri sil
    window["ga-disable-" + ID] = true;
    document.cookie.split(";").map((c) => c.split("=")[0].trim()).filter((c) => /^_ga/.test(c))
      .forEach((c) => { for (const d of ["", "; domain=." + location.hostname.replace(/^www\./, "")]) document.cookie = c + "=; Max-Age=0; path=/" + d; });
  }
  function sor() {
    if (document.querySelector(".cerez")) return;
    const k = document.createElement("div"); k.className = "cerez"; k.setAttribute("role", "dialog"); k.setAttribute("aria-label", en ? "Analytics consent" : "İstatistik izni");
    k.innerHTML = en
      ? '<p>May we use Google Analytics cookies to count visits and see which photographs are viewed? We do not use them for advertising. <a href="/en/about/#analytics">Details</a></p>'
        + '<p class="cerez-dugme"><button type="button" class="dugme" data-cerez="evet">Allow analytics</button><button type="button" class="dugme dugme-cizgi" data-cerez="hayir">No thanks</button></p>'
      : '<p>Siteyi kaç kişinin ziyaret ettiğini ve hangi fotoğraflara bakıldığını ölçmek için Google Analytics çerezi kullanmak istiyoruz. Reklam yok, kimliğiniz paylaşılmaz. <a href="/kunye/#istatistik">Ayrıntı</a></p>'
      + '<p class="cerez-dugme"><button type="button" class="dugme" data-cerez="evet">Kabul ediyorum</button><button type="button" class="dugme dugme-cizgi" data-cerez="hayir">Hayır</button></p>';
    k.addEventListener("click", (e) => {
      const b = e.target.closest("[data-cerez]"); if (!b) return;
      yaz(b.dataset.cerez); if (b.dataset.cerez === "evet") yukle(); else kapat();
      k.remove(); const t = document.querySelector("[data-istatistik-durum]"); if (t) t.textContent = durumMetni();
    });
    document.body.append(k);
  }
  const durumMetni = () => en
    ? ({ evet: "Analytics is allowed.", hayir: "Analytics is off." }[oku()] || "You have not set an analytics preference.")
    : ({ evet: "Şu an: ölçüme izin verdiniz.", hayir: "Şu an: ölçüme izin vermediniz." }[oku()] || "Şu an: henüz bir tercih yapmadınız.");
  if (location.pathname.startsWith("/yonetim") || location.pathname.startsWith("/gelen")) return;
  const t = oku();
  if (t === "evet") yukle(); else if (t !== "hayir") setTimeout(sor, 1200);
  const d = document.querySelector("[data-istatistik-durum]"); if (d) d.textContent = durumMetni();
  document.addEventListener("click", (e) => { if (e.target.closest("[data-istatistik-tercih]")) { yaz(null); kapat(); sor(); } });
})();

/* ana sayfa: "Bu hafta en çok bakılanlar" ve son 30 günün ziyaretçi sayısı (/api/populer, Google Analytics toplamları) */
(() => {
  const yer = document.getElementById("populer"), zs = document.getElementById("ziyaretci-sayi");
  if (!yer && !zs) return;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const enAd = siteEnglish && yer ? fetch("/veri/en-basliklar.json").then((r) => (r.ok ? r.json() : {})).catch(() => ({})) : Promise.resolve({});
  Promise.all([fetch("/api/populer").then((r) => (r.ok ? r.json() : null)), enAd]).then(([d, ad]) => {
    if (!d || !d.ok) return;
    if (zs && d.ziyaretci30 >= 100) { zs.querySelector("b").textContent = d.ziyaretci30.toLocaleString("tr-TR"); zs.hidden = false; }
    const L = (d.foto || []).slice(0, 4), M = yer && yer.dataset.medya;
    if (!yer || L.length < 4) return;  // az veriyle şerit gösterilmez
    yer.querySelector(".pop-liste").innerHTML = L.map((f, i) => `<a class="pop-kart" href="${photoPath(esc(f.no))}"><span class="pop-sira">${i + 1}</span>`
      + `<img src="${M}/k/${esc(f.id)}.webp" alt="" loading="lazy"><span class="pop-yazi"><small>No. ${esc(f.no)}</small><span>${esc(siteEnglish ? (ad[f.no] || "Description available in Turkish") : (f.a || "Tanıyor musunuz?"))}</span></span></a>`).join("");
    yer.hidden = false;
  }).catch(() => {});
})();

/* ziyaretçi defteri: ana sayfanın altında; mesajlar hemen yayına girer (panelden silinebilir) */
(() => {
  const kutu = document.querySelector("[data-defter]"); if (!kutu) return;
  const liste = kutu.querySelector(".df-liste"), tumu = kutu.querySelector("[data-df-tumu]"), form = kutu.querySelector("[data-df-form]");
  const durum = form.querySelector(".df-durum");
  const esc = (s) => String(s || "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const ne = (t) => { const g = (Date.now() - new Date(t)) / 864e5;
    if (g < 1) return new Date(t).toDateString() === new Date().toDateString() ? siteLabel("bugün", "today") : siteLabel("dün", "yesterday");
    if (g < 2) return siteLabel("dün", "yesterday"); if (g < 30) return Math.floor(g) + siteLabel(" gün önce", " days ago");
    return new Date(t).toLocaleDateString(siteLocale, { day: "numeric", month: "long", year: "numeric" }); };
  const li = (m, yeni) => `<li${yeni ? ' class="df-yeni"' : ""}>“${esc(m.metin)}”<span class="df-kim"><b>${esc(m.ad || siteLabel("Bir ziyaretçi", "A visitor"))}</b>${m.yer ? ", " + esc(m.yer) : ""} · ${ne(m.tarih)}</span></li>`;
  let toplam = 0;
  const ciz = (L) => {
    liste.innerHTML = L.length ? L.map((m) => li(m)).join("") : siteLabel('<li class="df-bos">Defterin ilk sayfası boş. İlk satırı siz yazın.</li>', '<li class="df-bos">The guestbook is empty. Write the first message.</li>');
    liste.classList.add("kisa"); liste.classList.remove("acik");
    const gorunen = matchMedia("(max-width: 899px)").matches ? 2 : 4;
    tumu.hidden = L.length <= gorunen; tumu.textContent = `${siteLabel("Bütün mesajlar", "All messages")} (${toplam || L.length})`;
  };
  fetch("/api/defter").then((r) => r.json()).then((j) => { toplam = j.toplam || 0; ciz(j.mesajlar || []); }).catch(() => { liste.innerHTML = siteLabel('<li class="df-bos">Mesajlar şu an yüklenemedi.</li>', '<li class="df-bos">Messages could not be loaded.</li>'); });
  tumu.addEventListener("click", () => { liste.classList.remove("kisa"); liste.classList.add("acik"); tumu.hidden = true; });
  const NEDEN = { kisa: siteLabel("Mesajınız çok kısa.", "Your message is too short."), baglanti: siteLabel("Mesajda bağlantı (internet adresi) olamaz.", "Please remove any links from your message."), kaba: siteLabel("Mesajda uygun olmayan bir söz var.", "Please remove offensive language."), sinir: siteLabel("Bugün için mesaj sınırına ulaştınız; yarın yeniden yazabilirsiniz.", "You have reached today’s message limit. Try again tomorrow.") };
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const v = Object.fromEntries(new FormData(form)), b = form.querySelector("button[type=submit]");
    b.disabled = true; durum.textContent = siteLabel("Gönderiliyor…", "Sending…");
    try {
      const r = await fetch("/api/defter", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(v) });
      const j = await r.json().catch(() => ({}));
      if (r.ok && j.ok) {
        if (j.mesaj) { const bos = liste.querySelector(".df-bos"); if (bos) bos.remove(); liste.insertAdjacentHTML("afterbegin", li(j.mesaj, true)); }
        form.reset(); durum.textContent = siteLabel("Teşekkürler, mesajınız deftere yazıldı.", "Thank you. Your message has been added to the guestbook.");
        setTimeout(() => { form.closest("details").open = false; durum.textContent = ""; }, 2500);
      } else durum.textContent = NEDEN[j.neden] || siteLabel("Gönderilemedi, biraz sonra yeniden deneyin.", "Your message could not be sent. Try again in a moment.");
    } catch { durum.textContent = siteLabel("Bağlantı sorunu; biraz sonra yeniden deneyin.", "Connection problem. Try again in a moment."); }
    b.disabled = false;
  });
})();


// Ana sayfa: her gün başka bir manşet fotoğrafı
(function () {
  const v = document.getElementById("gz-veri"), m = document.querySelector("[data-gz-manset]"); if (!v || !m) return;
  let L; try { L = JSON.parse(v.textContent); } catch (e) { return; }
  const zaman = new Date(), iso = new Intl.DateTimeFormat("sv-SE", {timeZone:"Europe/Istanbul",year:"numeric",month:"2-digit",day:"2-digit"}).format(zaman);
  const b = new Date(iso + "T12:00:00Z"), gunDegeri = b.getTime() - 12 * 3600000;
  const g = Math.round((gunDegeri - Date.UTC(2026, 0, 1)) / 864e5);
  let secim = {};
  try { secim = JSON.parse(document.getElementById("gz-edit")?.textContent || "{}")[iso] || {}; } catch {}
  const f = secim.foto || L[((g % L.length) + L.length) % L.length]; if (!f) return;
  const img = m.querySelector("[data-gz-img]"), src = temizMedyaUrl(img.src.replace(/\/b\/[^/]+\.jpg.*$/, "/b/" + f.id + ".jpg"));
  if (img.src !== src) { img.src = src; }
  img.width = f.w; img.height = f.h; img.alt = f.a;
  m.querySelector("[data-gz-baslik]").textContent = f.b;
  const edit = secim.no === f.no ? secim : { agiz: secim.agiz };
  m.querySelector("[data-gz-k]").textContent = edit.altyazi || f.k;
  const sur = m.querySelector("[data-gz-surmanset]");
  if (sur) { sur.textContent = edit.surmanset || ""; sur.hidden = !edit.surmanset; }
  const agiz = document.querySelector("[data-gz-agiz]");
  if (agiz) {
    const a = edit.agiz;
    agiz.hidden = !(a?.kelime && a?.anlam && a?.kaynak && /^https:\/\//.test(a?.url || ""));
    if (!agiz.hidden) {
      agiz.querySelector("[data-gz-kelime]").textContent = a.kelime;
      agiz.querySelector("[data-gz-anlam]").textContent = ": " + a.anlam + (a.yore ? " (" + a.yore + ")" : "");
      const link = agiz.querySelector("[data-gz-dil-kaynak]"); link.href = a.url; link.title = a.kaynak;
      const ornek = agiz.querySelector("[data-gz-ornek-satir]");
      if (ornek) {
        ornek.hidden = !(a.ornek && typeof a.ornek_url === "string" && a.ornek_url.startsWith("https://"));
        if (!ornek.hidden) {
          ornek.querySelector("[data-gz-ornek]").textContent = a.ornek;
          const kaynak = ornek.querySelector("[data-gz-ornek-kaynak]");
          kaynak.href = a.ornek_url; kaynak.textContent = a.ornek_kaynak || "Örnek cümlenin kaynağı";
        }
      }
    }
  }
  m.querySelector("[data-gz-no]").textContent = "No. " + f.no;
  m.querySelector("[data-gz-link]").href = photoPath(f.no);
  const altKose = document.querySelector("[data-gz-alt-gundem]");
  if (altKose && altKose.dataset.gzAltGun !== iso) altKose.hidden = true;
  const sy = document.querySelector("[data-gz-sayi]");
  if (sy) sy.textContent = siteLabel("Sayı ", "Issue ") + (Math.round((gunDegeri - Date.UTC(2014, 10, 2)) / 864e5) + 1).toLocaleString(siteLocale);
  const yl = document.querySelector("[data-gz-yil]");
  if (yl) yl.textContent = siteLabel("Yıl ", "Year ") + (b.getUTCFullYear() - 2014 + ((b.getUTCMonth() > 10 || (b.getUTCMonth() === 10 && b.getUTCDate() >= 2)) ? 1 : 0));
  const t = document.querySelector("[data-gz-tarih]");
  if (t) t.textContent = b.toLocaleDateString(siteLocale, { day: "numeric", month: "long", year: "numeric", weekday: "long", timeZone: "UTC" }).replace(siteEnglish ? /$^/ : /,/g, "");
})();

// Ana sayfa: takvimden bir yaprak, burası neresi, önceki sayıların manşetleri
(function () {
  const v = document.getElementById("gz-ek"); if (!v) return;
  let D; try { D = JSON.parse(v.textContent); } catch (e) { return; }
  const AY = siteMonths;
  const b = new Date(), bu = Date.UTC(b.getFullYear(), b.getMonth(), b.getDate()), gun = Math.round((bu - Date.UTC(2026, 0, 1)) / 864e5);
  const sec = (L, n) => L[((n % L.length) + L.length) % L.length];
  const k = (id) => D.medya + "/k/" + id + ".webp";
  // Takvim: bugüne denk gelen yerel olay; yoksa Vikipedi'den Denizli, Türkiye ya da dünyadan bir olay; o da olmazsa zaman çizelgesi
  const tk = document.querySelector("[data-gz-takvim]");
  if (tk) {
    const q = (s) => tk.querySelector(s), ay = b.getMonth() + 1, gn = b.getDate();
    const goster = (ust, baslik, not, img, link, kaynak) => {
      q("[data-tk-ust]").textContent = ust; q("[data-tk-baslik]").textContent = baslik; q("[data-tk-not]").textContent = not;
      const im = q("[data-tk-img]"); if (img) { im.src = img; im.hidden = false; } else { im.removeAttribute("src"); im.hidden = true; }
      q("[data-tk-link]").href = link; q("[data-tk-link]").classList.toggle("resimsiz", !img);
      let k = q("[data-tk-kaynak]"); if (k) k.hidden = !kaynak;
      tk.hidden = false;
    };
    const yerel = (D.takvim || []).filter((x) => x[0] === ay && x[1] === gn);
    const zamandan = () => { const z = sec(D.zaman || [], gun); if (z) goster(siteLabel("Şehrin zamanından", "From the city timeline"), z[0] + ": " + z[1], z[2] || "", k(z[4]), siteLabel("/zaman-cizelgesi/", "/en/timeline/"), false); };
    if (yerel.length) {
      const x = sec(yerel, b.getFullYear());
      goster(siteLabel("Tarihte bugün · Denizli", "On this day in Denizli"), x[1] + " " + AY[x[0] - 1] + " " + x[2], x[5] + ".", k(x[4]), photoPath(x[3]), false);
    } else if (siteEnglish) {
      zamandan();
    } else {
      const sayfa = gn + " " + AY[ay - 1], anahtar = "tb:" + sayfa;
      const temizle = (s) => s.replace(/<ref[^>]*\/>/g, "").replace(/<ref[\s\S]*?<\/ref>/g, "").replace(/\{\{[^}]*\}\}/g, "")
        .replace(/\[\[(?:[^\]|]*\|)?([^\]]*)\]\]/g, "$1").replace(/'{2,}/g, "").replace(/&nbsp;/g, " ").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
      const KOTU = /savaş|ayaklan|öldür|öldü|katl|saldır|bomba|darbe|idam|terör|hapis|çatışma|işgal|soykırım|suikast|kaza|yangın|patlama|deprem|isyan|infaz|esir|asker|dava|sanık|parti|hükûmet|hükümet|kabine|seçim|güvenlik|başbakan|bakan|ordu|genelkurmay|mahkeme|tutukla|sıkıyönetim|muhtıra/i;
      const TR = /türk|osmanlı|ankara|istanbul|izmir|atatürk|cumhuriyet|tbmm|anadolu|bursa|konya|trabzon|edirne/i;
      const sec2 = (L) => L.length ? L[(gun % L.length + L.length) % L.length] : null;
      const isle = (w) => {
        const i = w.indexOf("== Olaylar =="), s = i < 0 ? "" : w.slice(i + 13), son = s.search(/\n==[^=]/), blok = son < 0 ? s : s.slice(0, son);
        const L = [];
        blok.split("\n").forEach((l) => {
          const m = l.match(/^\*\s*\[\[(\d{3,4})\]\]\s*[-–—:]\s*(.+)$/); if (!m) return;
          const y = +m[1], t = temizle(m[2]); if (y < 1800 || y > 2005 || !t || t.length > 240 || KOTU.test(t)) return;
          L.push([y, t]);
        });
        const dz = L.filter((x) => /denizli|pamukkale/i.test(x[1])), tr = L.filter((x) => TR.test(x[1]));
        let x, ust;
        if ((x = sec2(dz))) ust = "Tarihte bugün · Denizli"; else if ((x = sec2(tr))) ust = "Tarihte bugün · Türkiye"; else if ((x = sec2(L))) ust = "Tarihte bugün · Dünya";
        if (!x) return zamandan();
        goster(ust, sayfa + " " + x[0], x[1].replace(/[.\s]*$/, "") + ".", null, "https://tr.wikipedia.org/wiki/" + encodeURIComponent(sayfa.replace(/ /g, "_")), true);
      };
      let onbellek = null; try { onbellek = localStorage.getItem(anahtar); } catch (e) { /* yok */ }
      if (onbellek) isle(onbellek);
      else fetch("https://tr.wikipedia.org/w/api.php?action=parse&page=" + encodeURIComponent(sayfa) + "&prop=wikitext&format=json&formatversion=2&origin=*")
        .then((r) => (r.ok ? r.json() : null)).then((d) => {
          const w = d && d.parse && d.parse.wikitext; if (!w) return zamandan();
          const i = w.indexOf("== Olaylar =="), kisa = i < 0 ? "" : w.slice(i, i + 20000);
          try { localStorage.setItem(anahtar, kisa); } catch (e) { /* yok */ }
          isle(kisa);
        }).catch(zamandan);
    }
  }
  // Okura soru: yılı bilinmeyen fotoğraf
  const bl = document.querySelector("[data-gz-bilmece]");
  if (bl && (D.bilmece || []).length) {
    const x = sec(D.bilmece, gun * 7);
    bl.querySelector("[data-bl-img]").src = temizMedyaUrl(D.medya + "/b/" + x[1] + ".jpg");
    bl.querySelector("[data-bl-not]").textContent = x[2] ? x[2].replace(/[.\s]+$/, "") + "." : "";
    bl.querySelector("[data-bl-no]").textContent = siteLabel("Fotoğraf No. ", "Photograph No. ") + x[0];
    bl.querySelector("[data-bl-link]").href = bl.querySelector("[data-bl-yaz]").href = photoPath(x[0]);
    const yk = bl.querySelector(".yil-oy"); if (yk) { yk.dataset.no = x[0]; if (typeof yoHazirla === "function") yoHazirla(yk); }
    bl.hidden = false;
  }
  // Önceki sayıların manşetleri
  const on = document.querySelector("[data-gz-onceki]"), mv = document.getElementById("gz-veri");
  if (on && mv) {
    let M; try { M = JSON.parse(mv.textContent); } catch (e) { M = []; }
    if (M.length > 7) {
      const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
      let h = "";
      for (let i = 1; i <= 6; i++) {
        const f = sec(M, gun - i), t = new Date(bu - i * 864e5);
        h += `<li><a href="${photoPath(esc(f.no))}"><img src="${k(esc(f.id))}" alt="" loading="lazy"><small>${t.getUTCDate()} ${AY[t.getUTCMonth()]}</small><span>${esc(f.b)}</span></a></li>`;
      }
      on.querySelector("ol").innerHTML = h; on.hidden = false;
    }
  }
})();

// Ana sayfa: manşeti gazete sayfası görünümünde resim olarak paylaş; bu sayıyı yazdır
(function () {
  const pb = document.querySelector("[data-gz-paylas]"), yb = document.querySelector("[data-gz-yazdir]"), du = document.querySelector(".gz-pdurum");
  if (!pb && !yb) return;
  const metin = (s) => (s || "").trim();
  const sar = (c, t, x, y, gen, sat, enCok) => {  // metni satırlara böl, yaz; son y'yi döndür
    const k = t.split(/\s+/); let l = "", n = 0;
    for (let i = 0; i < k.length; i++) {
      const d = l ? l + " " + k[i] : k[i];
      if (c.measureText(d).width > gen && l) { c.fillText(l, x, y); y += sat; l = k[i]; if (++n >= enCok - 1) { l = k.slice(i).join(" "); if (c.measureText(l).width > gen) { while (c.measureText(l + "…").width > gen && l.length) l = l.slice(0, -1); l = l.replace(/\s+\S*$/, "") + "…"; } break; } }
      else l = d;
    }
    if (l) { c.fillText(l, x, y); y += sat; }
    return y;
  };
  const kulak = (c, x, y, w, h, s, KR) => {  // gazete kulağı: çift çerçeve, üç satır (sitedeki .gz-kulak)
    c.strokeStyle = KR; c.lineWidth = 2; c.strokeRect(x, y, w, h); c.strokeRect(x + 7, y + 7, w - 14, h - 14);
    c.fillStyle = KR; c.textAlign = "center"; const o = x + w / 2;
    c.font = "400 " + Math.round(h * .15) + "px 'Old Standard'"; c.letterSpacing = "3px"; c.fillText(s[0], o, y + h * .32); c.fillText(s[2], o, y + h * .82);
    c.fillStyle = "#16243A"; c.font = "700 " + Math.round(h * .27) + "px Playfair"; c.letterSpacing = "0px"; c.fillText(s[1], o, y + h * .6);
  };
  const kulakYazi = () => [...document.querySelectorAll(".gz-kulak")].map((k) => [...k.children].map((e) => metin(e.textContent).toLocaleUpperCase("tr")));
  const resim = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
  const bekle = async () => {  // hava ve tarihte bugün kutusu dolsun (en çok 5 sn)
    for (let i = 0; i < 25; i++) {
      const h = document.querySelector("[data-gz-hava]"), t = document.querySelector("[data-gz-takvim]"), d = document.querySelector(".df-liste .df-bos");
      if ((!h || !h.hidden) && (!t || !t.hidden) && !d) return; await new Promise((r) => setTimeout(r, 200));
    }
  };
  async function yap() {
    const W = 1080, H = 1680, P = 64, KR = "#B51F25", LV = "#16243A", KG = "#F4F1EA";
    const alanlar = {gun: new Intl.DateTimeFormat("sv-SE", {timeZone:"Europe/Istanbul",year:"numeric",month:"2-digit",day:"2-digit"}).format(new Date()), kutular:{}};
    const kutu = (ad, x1, y1, x2, y2) => { alanlar.kutular[ad] = [Math.max(0,x1), Math.max(0,y1), Math.min(W,x2), Math.min(H,y2)].map(Math.round); };
    const m = document.querySelector("[data-gz-manset]");
    const bas = metin(m.querySelector("[data-gz-baslik]").textContent), alt = metin(m.querySelector("[data-gz-k]").textContent);
    const no = metin(m.querySelector("[data-gz-no]").textContent), img = m.querySelector("[data-gz-img]");
    const ust = m.querySelector("[data-gz-surmanset]:not([hidden])");
    const dil = document.querySelector("[data-gz-agiz]:not([hidden])");
    const ornek = dil?.querySelector("[data-gz-ornek-satir]:not([hidden]) [data-gz-ornek]");
    const ornekYazi = ornek ? "Örnek: “" + metin(ornek.textContent) + "”" : "";
    const dilYazi = dil ? "Denizli Ağzından · " + metin(dil.querySelector("[data-gz-kelime]").textContent + dil.querySelector("[data-gz-anlam]").textContent) : "";
    const tarih = metin((document.querySelector("[data-gz-tarih]") || {}).textContent), sayi = metin((document.querySelector(".gz-sayi") || {}).textContent);
    await Promise.all(["900 60px Playfair", "400 30px 'Old Standard'", "italic 400 30px 'Old Standard'", "700 30px 'Old Standard'", "700 24px Archivo"].map((f) => document.fonts.load(f, "ÇŞİĞÜÖçşığüö").catch(() => null)));
    const jal = (u) => Promise.race([fetch(u).then((r) => (r.ok ? r.json() : null)).catch(() => null), new Promise((r) => setTimeout(() => r(null), 5000))]);
    const [gundem, fiyat] = await Promise.all([jal("/api/gundem"), jal("/api/fiyat"), bekle()]);
    if (gundem) for (const bolge of ["denizli","turkiye"]) gundem[bolge] = (gundem[bolge] || []).filter(h => h.kaynak && h.baslik && /^https:\/\//.test(h.url || "") && !/yeni bildiriminiz yok|anasayfa|ana sayfa|bildirimlerim|çerez tercihleri|giriş yap|üye ol|abonelik işlemleri|tüm haberler/i.test(h.baslik));
    await Promise.all(["400 20px Archivo", "700 20px Archivo"].map((f) => document.fonts.load(f, "ÇŞİĞÜÖçşığüö").catch(() => null)));
    const hv = document.querySelector("[data-gz-hava]"), tk = document.querySelector("[data-gz-takvim]");
    const hava = hv && !hv.hidden ? hv : null, tb = tk && !tk.hidden ? { u: metin(tk.querySelector("[data-tk-ust]").textContent), b: metin(tk.querySelector("[data-tk-baslik]").textContent), n: metin(tk.querySelector("[data-tk-not]").textContent) } : null;
    const svg = document.querySelector(".gz-baslik svg");
    let logo = null;
    if (svg) { const k = svg.cloneNode(true); k.setAttribute("fill", LV); k.setAttribute("xmlns", "http://www.w3.org/2000/svg"); logo = await resim("data:image/svg+xml;charset=utf-8," + encodeURIComponent(k.outerHTML.replace(/currentColor/g, LV))).catch(() => null); }
    const foto = await resim(img.currentSrc || img.src).catch(() => null);
    const cv = document.createElement("canvas"); cv.width = W; cv.height = H; const c = cv.getContext("2d");
    c.fillStyle = KG; c.fillRect(0, 0, W, H);
    c.fillStyle = KR; c.fillRect(P, 48, W - 2 * P, 10);
    let y = 80;
    const kw = 168, kh = 132, K = kulakYazi();
    if (logo) { const lw = W - 2 * P - 2 * kw - 40, lh = lw * (logo.height / logo.width || .22); c.drawImage(logo, (W - lw) / 2, y + (kh - lh) / 2, lw, lh); }
    if (K[0]) kulak(c, P, y, kw, kh, K[0], KR); if (K[1]) kulak(c, W - P - kw, y, kw, kh, K[1], KR);
    y += kh + 16;
    c.fillStyle = KR; c.fillRect(P, y, W - 2 * P, 50);
    c.fillStyle = "#fff"; c.font = "700 24px 'Old Standard'"; c.textAlign = "center"; c.letterSpacing = "6px";
    c.fillText(siteLabel("DENİZLİ’NİN ORTAK HAFIZASI", "DENİZLİ’S SHARED MEMORY"), W / 2, y + 34); c.letterSpacing = "0px"; y += 50 + 14;
    c.fillStyle = LV; c.fillRect(P, y, W - 2 * P, 2); y += 40;
    c.font = "italic 400 26px 'Old Standard'"; c.textAlign = "left"; c.fillText(tarih, P, y);
    c.textAlign = "center"; c.fillText(sayi, W / 2 + 40, y);
    c.textAlign = "right"; c.font = "700 24px 'Old Standard'"; c.fillText("www.eskidenizli.com", W - P, y); y += 18;
    c.fillStyle = KR; c.fillRect(P, y, W - 2 * P, 2); c.fillRect(P, y + 6, W - 2 * P, 2); y += 52;
    c.textAlign = "left"; c.fillStyle = KR; c.font = "700 24px Archivo"; c.letterSpacing = "5px"; c.fillText((siteLabel("Günün fotoğrafı · ", "Photograph of the day · ") + no).toLocaleUpperCase("tr"), P, y); c.letterSpacing = "0px"; y += 22;
    if (ust) { c.font = "700 20px Archivo"; c.fillText(metin(ust.textContent), P, y + 4, W - 2 * P); y += 30; }
    if (dilYazi) {
      const y1=y-21;
      c.font = "700 20px Archivo"; c.fillText(dilYazi, P, y + 4, W - 2 * P); y += 30;
      if (ornekYazi) { c.font = "italic 400 20px 'Old Standard'"; c.fillText(ornekYazi,P,y+2,W-2*P); y+=27; }
      kutu("agiz", P-8, y1, W-P+8, y-10);
    }
    const mansetBasY = y - 10;
    c.fillStyle = LV; c.font = "900 68px Playfair"; c.textBaseline = "top"; y = sar(c, bas, P, y, W - 2 * P, 78, 2) + 12; c.textBaseline = "alphabetic";
    // iki sütun: solda fotoğraf, altı ve önceki manşetler; sağda tarihte bugün, hava, okura soru
    const altKose = document.querySelector("[data-gz-alt-gundem]:not([hidden])");
    const GB = altKose ? 230 : gundem && ((gundem.denizli || []).length || (gundem.turkiye || []).length) ? 226 : 0, yb = H - 124 - (GB ? GB + 24 : 0), LW = 600, AR = 44, RW = W - 2 * P - LW - AR, xR = P + LW + AR, y0 = y;
    c.fillStyle = LV; c.fillRect(xR - AR / 2, y0, 1, yb - y0);
    let yl = y0;
    if (foto) {
      const fwMax = LW * .88, fhMax = Math.max(60, Math.min(440, yb - y0 - (document.querySelector(".df-liste li:not(.df-bos)") ? 282 : 122)));
      const r = Math.min(fwMax / foto.width, fhMax / foto.height), fw = foto.width * r, fh = foto.height * r;
      const fx = P + (LW - fw) / 2;
      c.filter = "grayscale(1) contrast(1.05)"; c.drawImage(foto, fx, yl, fw, fh); c.filter = "none";
      c.strokeStyle = LV; c.lineWidth = 2; c.strokeRect(fx, yl, fw, fh); yl += fh + 22;
    }
    c.textAlign = "left"; c.fillStyle = "#4A5363"; c.font = "italic 400 27px 'Old Standard'"; yl = sar(c, alt.replace(/[.!?]$/, "") + ".", P, yl, LW, 33, 3) + 6;
    kutu("manset", P-8, mansetBasY, W-P+8, yl+4);
    const etiket = (t, x, yy, en = x < xR ? LW : RW) => { t = t.toLocaleUpperCase("tr"); c.fillStyle = KR; c.font = "700 18px Archivo";
      for (const ls of [4, 3, 2, 1, 0]) { c.letterSpacing = ls + "px"; if (c.measureText(t).width <= en) break; }
      c.fillText(t, x, yy); c.letterSpacing = "0px"; };
    const mk = document.querySelector(".df-liste li:not(.df-bos)");
    const hb = gundem ? [...(gundem.denizli || []).slice(0, 2).map((h) => ({ ...h, yer: "Denizli" })), ...(gundem.turkiye || []).slice(0, 2).map((h) => ({ ...h, yer: "Türkiye" }))] : [];
    if (mk && yb - yl > 150) {  // okuyucu mektubu (ziyaretçi defterindeki en son mesaj)
      const kb = mk.querySelector(".df-kim b"), kim = metin(kb ? kb.textContent : ""), ky = metin(((mk.querySelector(".df-kim") || {}).textContent || "").split("·")[0]).replace(kim, "").replace(/^,\s*/, "");
      const t = metin(mk.childNodes[0] ? mk.childNodes[0].textContent : "").replace(/^[“"]|[”"]$/g, "");
      c.fillStyle = LV; c.fillRect(P, yl, LW, 2); yl += 34; etiket(siteLabel("Ziyaretçi defterinden", "From the guestbook"), P, yl); yl += 36;
      const sat = Math.max(1, Math.min(5, Math.floor((yb - yl - 26) / 29)));
      c.fillStyle = LV; c.font = "italic 400 23px 'Old Standard'"; yl = sar(c, "“" + t + "”", P, yl, LW, 29, sat);
      c.textAlign = "right"; c.font = "700 20px 'Old Standard'"; c.fillText("— " + kim + (ky ? ", " + ky : ""), P + LW, yl + 2); c.textAlign = "left";
    }
    // sağ sütun
    let yr = y0 + 22;
    if (tb) {
      const tarihY = yr - 22;
      etiket(tb.u || siteLabel("Tarihte bugün", "On this day"), xR, yr); yr += 46;
      c.fillStyle = LV; c.font = "900 30px Playfair"; yr = sar(c, tb.b, xR, yr, RW, 36, 3) + 4;
      c.font = "400 22px 'Old Standard'"; yr = sar(c, tb.n, xR, yr, RW, 27, 5) + 6;
      kutu("tarih", xR-10, tarihY, xR+RW+10, yr+2);
      c.fillStyle = LV; c.fillRect(xR, yr, RW, 1); yr += 34;
    }
    if (hava) {
      etiket(siteLabel("Bugün Denizli’de", "Today in Denizli"), xR, yr); yr += 60;
      const en = hava.dataset.en, ek = hava.dataset.ek, d = hava.dataset.d || (metin(hava.textContent).split(",")[1] || "").trim();
      c.fillStyle = LV; c.font = "900 54px Playfair";
      if (en !== undefined) { c.fillText(en + "°", xR, yr); const g = c.measureText(en + "°").width + 14; c.fillStyle = "#4A5363"; c.font = "italic 400 22px 'Old Standard'"; c.fillText(siteLabel("en yüksek", "high"), xR + g, yr - 8); }
      else c.fillText(metin(hava.textContent).replace(/^Denizli:\s*/, "").split(",")[0], xR, yr);
      yr += 38; c.fillStyle = "#4A5363"; c.font = "italic 400 23px 'Old Standard'";
      yr = sar(c, en !== undefined ? siteLabel("En düşük ", "Low ") + ek + "°" + (d ? ", " + d : "") : (d ? d.charAt(0).toLocaleUpperCase("tr") + d.slice(1) : ""), xR, yr, RW, 29, 2);
      if (hava.dataset.dg) yr = sar(c, siteLabel("Güneş ", "Sun ") + hava.dataset.dg.replace(":", ".") + " – " + hava.dataset.bt.replace(":", "."), xR, yr, RW, 29, 1);
      yr += 8;
      c.fillStyle = LV; c.fillRect(xR, yr, RW, 1); yr += 34;
    }
    if (fiyat && (fiyat.dolar || fiyat.altin)) {
      etiket(siteLabel("Günün fiyatları", "Today’s rates"), xR, yr); yr += 40;
      const tl = (n, k) => n ? n.toLocaleString("tr-TR", { minimumFractionDigits: k, maximumFractionDigits: k }) + " TL" : "";
      [[siteLabel("Dolar", "US dollar"), tl(fiyat.dolar, 2)], ["Euro", tl(fiyat.euro, 2)], [siteLabel("Gram altın", "Gold per gram"), tl(fiyat.altin, 0)]].filter((x) => x[1]).forEach(([a, v]) => {
        c.fillStyle = LV; c.font = "400 23px 'Old Standard'"; c.textAlign = "left"; c.fillText(a, xR, yr);
        c.font = "700 23px 'Old Standard'"; c.textAlign = "right"; c.fillText(v, xR + RW, yr);
        const a1 = xR + c.measureText(a).width + 12; c.font = "400 23px 'Old Standard'"; const a2 = xR + RW - c.measureText(v).width - 18; c.textAlign = "left";
        c.fillStyle = "#4A5363"; for (let x = a1 + 8; x < a2; x += 9) c.fillRect(x, yr - 5, 2, 2);
        yr += 34;
      });
      c.fillStyle = "#4A5363"; c.font = "italic 400 18px 'Old Standard'"; c.fillText(siteLabel("Döviz: TCMB satış kuru", "FX rates: Central Bank selling rate"), xR, yr - 6); yr += 18;
      c.fillStyle = LV; c.fillRect(xR, yr, RW, 1); yr += 34;
    }
    const bl = document.querySelector("[data-gz-bilmece]:not([hidden])");
    if (bl && yb - yr > 108) {
      etiket(siteLabel("Okura soru", "Question for readers"), xR, yr); yr += 22;
      const bi = await resim(bl.querySelector("[data-bl-img]").src).catch(() => null), no = metin(bl.querySelector("[data-bl-no]").textContent);
      const genis = bi && yb - yr > 330;  // yer varsa büyük, yoksa küçük resim ve yanında soru
      const iw = genis ? RW : 128, ih = genis ? Math.min(RW / .75, yb - yr - 130) : Math.min(100, yb - yr - 22), tx = genis ? xR : xR + iw + 16, tw = genis ? RW : RW - iw - 16;
      let ty = yr + (genis ? ih + 40 : 24);
      if (bi) { const r = iw / ih, ir = bi.width / bi.height; let sx = 0, sy = 0, sw = bi.width, sh = bi.height;
        if (ir > r) { sw = bi.height * r; sx = (bi.width - sw) / 2; } else { sh = bi.width / r; sy = (bi.height - sh) / 2; }
        c.filter = "grayscale(1)"; c.drawImage(bi, sx, sy, sw, sh, xR, yr, iw, ih); c.filter = "none"; c.strokeStyle = LV; c.lineWidth = 1; c.strokeRect(xR, yr, iw, ih); }
      if (genis) {
        c.fillStyle = LV; c.font = "900 28px Playfair"; ty = sar(c, siteLabel("Bu fotoğraf hangi yıllardan?", "When was this photograph taken?"), tx, ty, tw, 34, 3) + 2;
        c.fillStyle = "#4A5363"; c.font = "italic 400 21px 'Old Standard'"; sar(c, siteLabel("Tahmininizi eskidenizli.com’da yazın · ", "Leave your estimate at eskidenizli.com · ") + no, tx, ty, tw, 27, 3);
      } else {
        c.fillStyle = LV; c.font = "900 21px Playfair"; ty = sar(c, siteLabel("Bu fotoğraf hangi yıllardan?", "When was this photograph taken?"), tx, yr + 20, tw, 25, 3);
        c.fillStyle = "#4A5363"; c.font = "italic 400 17px 'Old Standard'"; c.fillText(no.replace(/^Fotoğraf\s*/i, ""), tx, Math.min(ty + 4, yr + ih));
      }
    }
    if (altKose) {
      const text = (key) => metin(altKose.querySelector("[data-gz-alt-" + key + "]")?.textContent);
      const ay = H - 124 - GB, w = (W - 2*P - 16)/2, xr = P + w + 16;
      c.textAlign = "left"; c.textBaseline = "alphabetic";
      c.fillStyle = LV; c.fillRect(P, ay, w, 28);
      c.fillStyle = KR; c.fillRect(xr, ay, w, 28);
      c.font = "700 17px Archivo"; c.fillStyle = "#fff";
      c.fillText("ARŞİVDEN BUGÜNE", P+9, ay+20);
      c.fillText("GÜNCEL HABERLER", xr+9, ay+20);
      c.fillStyle = LV; c.font = "900 27px Playfair";
      const ey=sar(c, text("eski"), P+8, ay+62, w-16, 27, 2);
      const eskiY=Math.max(ay+77,ey);
      const af = altKose.querySelector("[data-gz-alt-foto]");
      const ar = af ? await resim(af.currentSrc || af.src).catch(() => null) : null;
      let sx = P+8;
      if (ar) {
        const sc=Math.min(140/ar.width, Math.min(88,ay+178-eskiY)/ar.height), aw=ar.width*sc, ah=ar.height*sc;
        c.drawImage(ar, P+8, eskiY, aw, ah); sx += aw+14;
      }
      c.fillStyle = LV; c.font="400 19px Archivo";
      sar(c,text("kunye"),sx,eskiY+16,P+w-8-sx,23,3);
      c.font = "900 27px Playfair"; const hy=sar(c,text("haber"),xr+8,ay+62,w-16,27,2);
      c.font = "400 20px 'Old Standard'"; const my=sar(c,text("metin"),xr+8,hy+6,w-16,25,3);
      c.font = "400 17px Archivo"; c.fillText("Kaynak: "+text("kaynak"),xr+8,Math.min(my+17,ay+176),w-16);
      c.fillStyle=LV; c.fillRect(P,ay+186,W-2*P,1);
      c.font = "400 18px 'Old Standard'"; c.fillText(text("bag"),P+5,ay+211,W-2*P-10);
      kutu("guncel",xr-6,ay-7,W-P+5,ay+184);
    } else if (GB && hb.length) {  // bugünün gündemi: bilerek bugünün görünümüyle, koyu bant
      const by = H - 124 - GB, bw = W - 2 * P, KOYU = "#1B2436", ACIK = "#AEB7C4";
      c.fillStyle = KOYU; c.fillRect(P, by, bw, GB);
      c.fillStyle = KR; c.fillRect(P, by, 6, GB);
      const b0 = new Date(), ix = P + 26;
      c.textAlign = "left"; c.fillStyle = "#F5C518"; c.font = "700 19px Archivo"; c.letterSpacing = "3px"; c.fillText(siteLabel("CANLI GÜNDEM", "NEWS HEADLINES (TURKISH)"), ix, by + 40);
      const gw0 = c.measureText(siteLabel("CANLI GÜNDEM", "NEWS HEADLINES (TURKISH)")).width; c.letterSpacing = "0px";
      c.fillStyle = ACIK; c.font = "400 16px Archivo"; c.fillText(b0.toLocaleDateString("tr-TR", { day: "2-digit", month: "2-digit", year: "numeric" }), ix + gw0 + 18, by + 40);
      c.textAlign = "right"; c.fillText(siteLabel("Yeniyi eskitiyoruz.", "From today’s press"), P + bw - 24, by + 40); c.textAlign = "left";
      c.fillStyle = "#3A4558"; c.fillRect(ix, by + 58, bw - 50, 1);
      const cw = (bw - 26 - 24) / hb.length;
      hb.forEach((h, i) => {
        const x = ix + i * cw + (i ? 16 : 0), gw = cw - (i ? 32 : 16);
        if (i) { c.fillStyle = "#3A4558"; c.fillRect(ix + i * cw, by + 74, 1, GB - 96); }
        c.fillStyle = KR; c.fillRect(x, by + 80, 10, 10); c.fillStyle = "#F3C9C4"; c.font = "700 14px Archivo"; c.letterSpacing = "3px"; c.fillText(h.yer.toLocaleUpperCase("tr"), x + 18, by + 90); c.letterSpacing = "0px";
        c.fillStyle = "#FFFFFF"; c.font = "700 17px Archivo"; sar(c, h.baslik, x, by + 116, gw, 22, 4);
        c.fillStyle = ACIK; c.font = "400 14px Archivo"; c.fillText(h.kaynak || "", x, by + GB - 18);
      });
    }
    c.fillStyle = LV; c.fillRect(P, H - 100, W - 2 * P, 2);
    const lg = await resim("/img/logo-objektif-256.webp").catch(() => null), lx = lg ? P + 66 : P;
    if (lg) c.drawImage(lg, P, H - 86, 52, 52);
    c.textAlign = "left"; c.fillStyle = LV; c.font = "700 19px 'Old Standard'"; c.fillText(siteLabel("Eskiyi arşivliyoruz, yeniyi eskitiyoruz. · Eski Denizli · Kuruluşu 2 Kasım 2014 · www.eskidenizli.com", "Eski Denizli · Founded 2 November 2014 · www.eskidenizli.com"), lx, H - 64);
    c.fillStyle = "#4A5363"; c.font = "italic 400 16px 'Old Standard'";
    c.fillText(siteLabel("Bu sayfa basılı bir gazete değildir. Eski Denizli fotoğraf arşivi her gün arşivden bir fotoğrafı", "This is a digital front page from the Eski Denizli photo archive."), lx, H - 42);
    c.fillText(siteLabel("bu eski gazete görünümüyle paylaşır. Fotoğraflar okurlarımızın katkılarıyla derlenmiştir.","Photographs were contributed by our readers."), lx, H - 22);
    window.edGazeteOdak = alanlar;
    return new Promise((ok) => cv.toBlob(ok, "image/jpeg", .9));
  }

  // Yazdır: bilgisayarda tarayıcının yazdırma penceresi; telefonda (iPhone'da uygulama içinde yazdırma çalışmaz) A4 resmi paylaş menüsüne gider, oradan Yazdır seçilir
  async function yapA4() {
    const W = 1240, H = 1754, P = 70, KR = "#B51F25", LV = "#16243A", SL = "#4A5363";
    const m = document.querySelector("[data-gz-manset]");
    const bas = metin(m.querySelector("[data-gz-baslik]").textContent), alt = metin(m.querySelector("[data-gz-k]").textContent);
    const no = metin(m.querySelector("[data-gz-no]").textContent), img = m.querySelector("[data-gz-img]");
    const ust = m.querySelector("[data-gz-surmanset]:not([hidden])");
    const dil = document.querySelector("[data-gz-agiz]:not([hidden])");
    const ornek = dil?.querySelector("[data-gz-ornek-satir]:not([hidden]) [data-gz-ornek]");
    const ornekYazi = ornek ? "Örnek: “" + metin(ornek.textContent) + "”" : "";
    const dilYazi = dil ? "Denizli Ağzından · " + metin(dil.querySelector("[data-gz-kelime]").textContent + dil.querySelector("[data-gz-anlam]").textContent) : "";
    const tarih = metin((document.querySelector("[data-gz-tarih]") || {}).textContent), sayi = metin((document.querySelector(".gz-sayi") || {}).textContent);
    await Promise.all(["900 60px Playfair", "400 30px 'Old Standard'", "italic 400 30px 'Old Standard'", "700 30px 'Old Standard'", "700 24px Archivo"].map((f) => document.fonts.load(f, "ÇŞİĞÜÖçşığüö").catch(() => null)));
    const svg = document.querySelector(".gz-baslik svg"); let logo = null;
    if (svg) { const k = svg.cloneNode(true); k.setAttribute("xmlns", "http://www.w3.org/2000/svg"); logo = await resim("data:image/svg+xml;charset=utf-8," + encodeURIComponent(k.outerHTML.replace(/currentColor/g, LV))).catch(() => null); }
    const foto = await resim(img.currentSrc || img.src).catch(() => null);
    const cv = document.createElement("canvas"); cv.width = W; cv.height = H; const c = cv.getContext("2d");
    c.fillStyle = "#fff"; c.fillRect(0, 0, W, H);
    c.fillStyle = KR; c.fillRect(P, 50, W - 2 * P, 9);
    let y = 76;
    { const kw = 190, kh = 150, K = kulakYazi(), lw = 680, lh = logo ? lw * (logo.height / logo.width || .22) : 0;
      if (logo) c.drawImage(logo, (W - lw) / 2, y + (kh - lh) / 2, lw, lh);
      if (K[0]) kulak(c, P, y, kw, kh, K[0], KR); if (K[1]) kulak(c, W - P - kw, y, kw, kh, K[1], KR); y += kh + 14; }
    c.fillStyle = KR; c.fillRect(P, y, W - 2 * P, 46);
    c.fillStyle = "#fff"; c.font = "700 22px 'Old Standard'"; c.textAlign = "center"; c.letterSpacing = "6px";
    c.fillText(siteLabel("DENİZLİ’NİN ORTAK HAFIZASI · FOTOĞRAF, HATIRA VE HAVADİS", "DENİZLİ’S SHARED MEMORY · PHOTOGRAPHS AND MEMORIES"), W / 2, y + 31); c.letterSpacing = "0px"; y += 46 + 12;
    c.fillStyle = LV; c.fillRect(P, y, W - 2 * P, 2); y += 36;
    c.font = "italic 400 26px 'Old Standard'"; c.textAlign = "left"; c.fillText(tarih, P, y);
    c.textAlign = "center"; c.fillText(sayi, W / 2, y); c.textAlign = "right"; c.font = "700 24px 'Old Standard'"; c.fillText("www.eskidenizli.com", W - P, y); y += 16;
    c.fillStyle = KR; c.fillRect(P, y, W - 2 * P, 2); c.fillRect(P, y + 6, W - 2 * P, 2); y += 50;
    c.textAlign = "left"; c.fillStyle = KR; c.font = "700 22px Archivo"; c.letterSpacing = "5px"; c.fillText((siteLabel("Günün fotoğrafı · ", "Photograph of the day · ") + no).toLocaleUpperCase("tr"), P, y); c.letterSpacing = "0px"; y += 18;
    if (ust) { c.font = "700 20px Archivo"; c.fillText(metin(ust.textContent), P, y + 4, W - 2 * P); y += 30; }
    if (dilYazi) { c.font = "700 20px Archivo"; c.fillText(dilYazi, P, y + 4, W - 2 * P); y += 30; }
    if (ornekYazi) { c.font = "italic 400 20px 'Old Standard'"; c.fillText(ornekYazi,P,y+2,W-2*P); y+=27; }
    c.fillStyle = LV; c.font = "900 64px Playfair"; c.textBaseline = "top"; y = sar(c, bas, P, y, W - 2 * P, 74, 2) + 10; c.textBaseline = "alphabetic";
    if (foto) {
      const r = Math.min((W - 2 * P) * .88 / foto.width, 515 / foto.height);
      const fw = foto.width * r, fh = foto.height * r, fx = (W - fw) / 2;
      c.filter = "grayscale(1) contrast(1.05)"; c.drawImage(foto, fx, y, fw, fh); c.filter = "none";
      c.strokeStyle = LV; c.lineWidth = 2; c.strokeRect(fx, y, fw, fh); y += fh + 22;
    }
    c.fillStyle = SL; c.font = "italic 400 26px 'Old Standard'"; y = sar(c, alt.replace(/[.!?]$/, "") + ".", P, y, W - 2 * P, 34, 2) + 10;
    c.fillStyle = LV; c.fillRect(P, y, W - 2 * P, 3); c.fillRect(P, y + 7, W - 2 * P, 1); y += 50;
    // iki sütun: okuyucu mektupları ve tarihte bugün
    const sg = (W - 2 * P - 50) / 2, x2 = P + sg + 50, y0 = y;
    c.fillStyle = KR; c.font = "700 20px Archivo"; c.letterSpacing = "4px"; c.fillText(siteLabel("ZİYARETÇİ DEFTERİ","GUESTBOOK"), P, y); c.fillText(siteLabel("TARİHTE BUGÜN","ON THIS DAY"), x2, y); c.letterSpacing = "0px";
    c.fillStyle = LV; c.font = "900 40px Playfair"; c.fillText(siteLabel("Okuyucu Mektupları","Letters from readers"), P, y + 48);
    let y1 = y + 100;
    document.querySelectorAll(".df-liste li:not(.df-bos)").forEach((li, i) => {
      if (i > 1 || y1 > H - 200) return;
      const kim = metin((li.querySelector(".df-kim") || {}).textContent), t = metin(li.textContent.replace(kim, ""));
      c.fillStyle = LV; c.font = "400 26px 'Old Standard'"; y1 = sar(c, t, P, y1, sg, 34, 4);
      c.fillStyle = SL; c.font = "italic 400 22px 'Old Standard'"; c.fillText("— " + kim, P, y1); y1 += 46;
    });
    const tk = document.querySelector("[data-gz-takvim]");
    if (tk && !tk.hidden) {
      c.fillStyle = LV; c.font = "900 40px Playfair"; c.fillText(metin(tk.querySelector("[data-tk-baslik]").textContent), x2, y + 48);
      c.font = "400 26px 'Old Standard'"; sar(c, metin(tk.querySelector("[data-tk-not]").textContent), x2, y + 100, sg, 34, 6);
    }
    c.fillStyle = LV; c.fillRect(P + sg + 24, y0 - 24, 1, H - 130 - y0);
    c.fillRect(P, H - 110, W - 2 * P, 1);
    c.fillStyle = SL; c.font = "italic 400 20px 'Old Standard'"; c.textAlign = "center";
    c.fillText("Sahibi ve yazı işleri: Mustafa Ünal · Acıpayam Kültür Yayınları · Kuruluşu 2 Kasım 2014, Denizli", W / 2, H - 72);
    return new Promise((ok) => cv.toBlob(ok, "image/jpeg", .92));
  }
  const dokunmatik = navigator.standalone === true || matchMedia("(display-mode: standalone)").matches || /FBAN|FBAV|FB_IAB|Instagram|WhatsApp|Line\/|Twitter|LinkedInApp|GSA\/|Claude|wv\)/i.test(navigator.userAgent);  // yazdırmanın açılmadığı yerler: ana ekran simgesi, uygulama içi tarayıcılar
  if (yb) yb.addEventListener("click", async () => {
    if (!dokunmatik) { window.print(); return; }
    yb.disabled = true; if (du) du.textContent = "Sayfa hazırlanıyor…";
    try {
      const b = await yapA4(), ad = "eski-denizli-gunun-sayisi.jpg", f = new File([b], ad, { type: "image/jpeg" });
      if (navigator.canShare && navigator.canShare({ files: [f] })) { await navigator.share({ files: [f] }); if (du) du.textContent = ""; }
      else { const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = ad; document.body.appendChild(a); a.click(); a.remove(); if (du) du.textContent = "Sayfa indirildi, oradan yazdırabilirsiniz."; }
    } catch (e) { if (du) du.textContent = e && e.name === "AbortError" ? "" : "Sayfa hazırlanamadı."; }
    yb.disabled = false;
  });
  if (!pb) return;
  pb.addEventListener("click", async () => {
    pb.disabled = true; if (du) du.textContent = "Hazırlanıyor…";
    try {
      const b = await yap(), ad = "eski-denizli-manset.jpg", f = new File([b], ad, { type: "image/jpeg" });
      const m = document.querySelector("[data-gz-manset]"), url = new URL(m.querySelector("[data-gz-link]").getAttribute("href"), location.href).href;
      const yazi = "Eski Denizli, günün manşeti: " + metin(m.querySelector("[data-gz-baslik]").textContent) + " " + url;
      if (navigator.canShare && navigator.canShare({ files: [f] })) { await navigator.share({ files: [f], text: yazi }); if (du) du.textContent = ""; }
      else { const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = ad; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); if (du) du.textContent = "Resim indirildi."; }
    } catch (e) { if (du) du.textContent = e && e.name === "AbortError" ? "" : "Resim hazırlanamadı."; }
    pb.disabled = false;
  });
})();

// Ana sayfa: her gün başka bir eski-yeni çifti; künye şeridinde Denizli hava durumu (Open-Meteo)
(function () {
  const v = document.getElementById("ey-veri"), k = document.querySelector("[data-ey-ana]");
  if (v && k) {
    let L = []; try { L = JSON.parse(v.textContent); } catch (e) { /* yok */ }
    const b = new Date(), g = Math.round((Date.UTC(b.getFullYear(), b.getMonth(), b.getDate()) - Date.UTC(2026, 0, 1)) / 864e5);
    const c = L.length ? L[((g % L.length) + L.length) % L.length] : null, y = k.querySelector("[data-ey-y]"), e = k.querySelector("[data-ey-e]");
    if (c && y && !y.src.includes("/" + c.id + "-y.")) {
      const m = y.src.replace(/\/ey\/[^/]+$/, "/ey/");
      k.querySelector(".ey").style.setProperty("--oran", c.w + "/" + c.h);
      [y, e].forEach((i) => { i.width = c.w; i.height = c.h; });
      y.src = m + c.id + "-y.jpg"; e.src = m + c.id + "-e.jpg"; y.alt = "Bugün: " + c.b; e.alt = "Eskiden: " + c.b;
      k.querySelector("[data-ey-b]").textContent = c.b;
      const a = k.querySelector("[data-ey-link]"); a.href = "/foto/" + c.no + "/"; a.textContent = "Fotoğraf No. " + c.no;
    }
  }
  const h = document.querySelector("[data-gz-hava]"); if (!h) return;
  const durumEn = ["clear", "partly cloudy", "overcast", "fog", "drizzle", "rain", "snow", "rain showers", "snow showers", "thunderstorms"];
  const DURUM = (k) => siteEnglish ? durumEn[k === 0 ? 0 : k <= 2 ? 1 : k === 3 ? 2 : k <= 48 ? 3 : k <= 57 ? 4 : k <= 67 ? 5 : k <= 77 ? 6 : k <= 82 ? 7 : k <= 86 ? 8 : 9] : k === 0 ? "açık" : k <= 2 ? "az bulutlu" : k === 3 ? "kapalı" : k <= 48 ? "sisli" : k <= 57 ? "çiseliyor" : k <= 67 ? "yağmurlu" : k <= 77 ? "karlı" : k <= 82 ? "sağanak" : k <= 86 ? "kar sağanağı" : "gök gürültülü";
  fetch("https://api.open-meteo.com/v1/forecast?latitude=37.776&longitude=29.086&current=temperature_2m,weather_code&daily=temperature_2m_max,temperature_2m_min,weather_code,sunrise,sunset&forecast_days=1&timezone=Europe%2FIstanbul")
    .then((r) => (r.ok ? r.json() : null)).then((d) => {
      const c = d && d.current; if (!c || typeof c.temperature_2m !== "number") return;
      h.textContent = "Denizli: " + Math.round(c.temperature_2m) + "°, " + DURUM(c.weather_code); h.hidden = false;
      const g = d.daily; if (g && g.temperature_2m_max) { h.dataset.en = Math.round(g.temperature_2m_max[0]); h.dataset.ek = Math.round(g.temperature_2m_min[0]); h.dataset.d = DURUM(g.weather_code[0]); if (g.sunrise) { h.dataset.dg = String(g.sunrise[0]).slice(11, 16); h.dataset.bt = String(g.sunset[0]).slice(11, 16); } }
    }).catch(() => {});
})();

/* Geçmiş sayılar: oklarla, klavyeyle ve parmakla ileri geri; adres #YYYY-AA-GG */
(() => {
  const k = document.querySelector("[data-gs]"), v = document.getElementById("gs-veri");
  if (!k || !v) return;
  let L; try { L = JSON.parse(v.textContent); } catch { return; }
  if (!L.length) return;
  const $ = (s) => k.querySelector(s), img = $("[data-gs-img]"), onc = $("[data-gs-onceki]"), son = $("[data-gs-sonraki]");
  const AY = siteMonths;
  let i = 0;
  const goster = (n, gecmis) => {
    i = Math.max(0, Math.min(L.length - 1, n)); const x = L[i], [y, a, g] = x.g.split("-").map(Number);
    img.src = "/manset-arsiv/" + x.g + ".jpg" + (x.r || ""); img.alt = siteEnglish ? `Eski Denizli front page, ${g} ${AY[a - 1]} ${y}` : g + " " + AY[a - 1] + " " + y + " tarihli Eski Denizli sayısı";
    $("[data-gs-tarih]").textContent = x.t; $("[data-gs-sayi]").textContent = x.s; $("[data-gs-manset]").textContent = x.b;
    const f = $("[data-gs-foto]"); f.href = x.l || "#"; f.hidden = !x.l;
    $("[data-gs-indir]").href = "/manset-arsiv/" + x.g + ".jpg" + (x.r || ""); $("[data-gs-indir]").setAttribute("download", "eski-denizli-" + x.g + ".jpg");
    onc.disabled = i >= L.length - 1; son.disabled = i <= 0;  // liste yeniden eskiye sıralı
    document.querySelectorAll("[data-gs-git]").forEach((e) => e.toggleAttribute("aria-current", e.dataset.gsGit === x.g));
    [L[i + 1], L[i - 1]].forEach((z) => { if (z) new Image().src = "/manset-arsiv/" + z.g + ".jpg" + (z.r || ""); });  // komşuları önceden yükle
    if (gecmis !== false) history.replaceState(null, "", "#" + x.g);
  };
  onc.addEventListener("click", () => goster(i + 1));
  son.addEventListener("click", () => goster(i - 1));
  document.addEventListener("keydown", (e) => {
    if (e.target.closest("input, textarea")) return;
    if (e.key === "ArrowLeft") goster(i + 1); else if (e.key === "ArrowRight") goster(i - 1);
  });
  document.querySelectorAll("[data-gs-git]").forEach((e) => e.addEventListener("click", (ev) => {
    ev.preventDefault(); goster(L.findIndex((x) => x.g === e.dataset.gsGit)); k.scrollIntoView({ behavior: "smooth", block: "start" });
  }));
  let x0 = null;
  img.addEventListener("touchstart", (e) => { x0 = e.touches[0].clientX; }, { passive: true });
  img.addEventListener("touchend", (e) => {
    if (x0 === null) return; const d = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(d) > 50) goster(d > 0 ? i + 1 : i - 1);  // sağa kaydır: önceki gün
  });
  const h = location.hash.slice(1), n = L.findIndex((x) => x.g === h);
  goster(n >= 0 ? n : 0, n >= 0);
})();



/* telefon: üst kısım aşağı kaydırınca gizlenir, yukarı kaydırınca geri gelir (menü açıkken ya da içinde odak varken gizlenmez) */
(() => {
  const u = document.querySelector(".ust"), m = document.getElementById("tum-menu");
  if (!u || !window.matchMedia) return;
  const dar = matchMedia("(max-width: 640px)");
  let y = window.scrollY, bekliyor = false;
  const bak = () => {
    bekliyor = false;
    const n = window.scrollY, acik = m && !m.hidden, odak = u.contains(document.activeElement) && document.activeElement !== document.body;
    if (!dar.matches || n < 120 || acik || odak) { u.classList.remove("ust-gizli"); y = n; }
    else if (n > y + 10) { u.classList.add("ust-gizli"); y = n; }
    else if (n < y - 10) { u.classList.remove("ust-gizli"); y = n; }
  };
  addEventListener("scroll", () => { if (!bekliyor) { bekliyor = true; requestAnimationFrame(bak); } }, { passive: true });
  u.addEventListener("focusin", () => u.classList.remove("ust-gizli"));
})();
