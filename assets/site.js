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
      V = d; V.ara = d.f.map((f) => kucuk(f[3] + " " + d.a[f[1]][1])); return V; });
    const kart = (d, f) => `<figure class="kare"><button type="button" class="baski-ac" data-buyut="${d.m}/b/${f[2]}.jpg" data-no="Fotoğraf No. ${f[0]}" data-sayfa="/foto/${f[0]}/" data-ad="${esc(f[3])}" data-bilgi="${esc(d.a[f[1]][1])}"><img src="${d.m}/k/${f[2]}.webp" alt="${esc(f[3].slice(0, 120))}" loading="lazy"></button><figcaption><span class="no">No. ${f[0]}</span>${esc(f[3].length > 90 ? f[3].slice(0, 90) + "…" : f[3])}<br><a href="/fotograflar/${d.a[f[1]][0]}/#f${f[0]}">${esc(d.a[f[1]][1])}</a></figcaption></figure>`;
    const ara = () => {
      const t = kucuk(fq.value.trim());
      if (t.length < 2) { sonuc.hidden = true; sayac.textContent = ""; return; }
      yukle().then((d) => {
        const ts = t.split(/\s+/);
        const b = d.f.filter((f, k) => ts.every((x) => d.ara[k].includes(x)));
        sayac.textContent = b.length ? `${b.length.toLocaleString("tr-TR")} fotoğraf bulundu` + (b.length > 60 ? " · ilk 60 tanesi" : "") : "Bu sözcükle açıklaması olan fotoğraf yok. Başka bir yazımla deneyin.";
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
      const dl = ALAN.map((f) => v(r, f) ? `<div><dt>${esc(guzel(f))}</dt><dd>${esc(v(r, f))}</dd></div>` : "").join("");
      return `<li><details id="k${esc(v(r, "ID"))}"><summary><b>${esc(v(r, "AD SOYAD"))}</b><span class="kno">No. ${esc(v(r, "ID"))}</span><span class="yer">${esc(yer)}</span>` +
        `<span class="savas">${esc(v(r, "HARP"))}${v(r, "ŞEHADET TARİHİ") ? " · " + esc(v(r, "ŞEHADET TARİHİ")) : ""}</span></summary>` +
        `<dl>${dl}<p class="paylas"><a href="?q=${encodeURIComponent(v(r, "ID"))}">Bu kaydın bağlantısı</a></p></dl></details></li>`;
    }).join("");
    if (bulunan.length === 1) { const d = $("details", liste); if (d) d.open = true; }
    const n = bulunan.length.toLocaleString("tr-TR");
    if (!bulunan.length) {
      sayac.innerHTML = `“${esc(q.value.trim())}” ile eşleşen kayıt bulunamadı. Arşivde köy adları dönemin yazımıyla geçer; kayıt olmadığı anlamına gelmeyebilir.<br>` +
        (ilce.value || savas.value ? `<button type="button" class="dugme dugme-cizgi" data-temizle>Süzgeçleri kaldır</button>` : "") +
        (q.value ? `<button type="button" class="dugme dugme-cizgi" data-sil>Aramayı temizle</button>` : "");
    } else {
      sayac.textContent = bulunan.length === R.length ? `${n} kaydın tamamı · bir kayda dokunun, ayrıntılar açılsın` : `${n} kayıt bulundu`;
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
  }).catch(() => { sayac.textContent = "Kayıtlar yüklenemedi. Sayfayı yenileyin."; });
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
  };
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
  const renk = { sehir: "#a8432a", antik: "#1d3349", ilce: "#6c5a3d" };
  const sinir = [];
  pinler.forEach((p) => {
    const r = Math.max(7, Math.min(18, 5 + Math.sqrt(p.n) * 1.1));
    const m = L.circleMarker(p.k, { radius: r, color: "#fff", weight: 2, fillColor: renk[p.t] || "#a8432a", fillOpacity: .9 }).addTo(h);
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
    for (let i = 0; i < 12 && L.length; i++) parca.push(L[(bas + i) % L.length]);
    yer.innerHTML = parca.map(([no, id, alb]) => `<figure class="kare"><button type="button" class="baski-ac" data-buyut="${M}/b/${id}.jpg" data-no="Fotoğraf No. ${no}" data-sayfa="/foto/${no}/" data-ad="${esc(alb)}" data-bilgi="Bu fotoğrafın açıklaması yok. Tanıyorsanız yazın."><img src="${M}/k/${id}.webp" alt="Açıklaması olmayan fotoğraf, ${esc(alb)}" loading="lazy"></button><figcaption><span class="no">No. ${no}</span><em>Tanıyor musunuz?</em><br><small>${esc(alb)}</small></figcaption></figure>`).join("");
  };
  fetch("/veri/taniyor.json").then((r) => r.json()).then((d) => {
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
  const lis = [...document.querySelectorAll("#vliste > li")];
  const say = document.getElementById("vsayac");
  const k = (s) => (s || "").toLocaleLowerCase("tr-TR");
  const ara = lis.map((li) => k(li.dataset.ara));
  q.addEventListener("input", () => {
    const ts = k(q.value.trim()).split(/\s+/).filter(Boolean);
    let n = 0;
    lis.forEach((li, i) => { const g = ts.every((t) => ara[i].includes(t)); li.hidden = !g; if (g) n++; });
    say.textContent = ts.length ? `${n} kart bulundu` : `${lis.length} kart`;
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
