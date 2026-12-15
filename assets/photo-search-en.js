(() => {
  const form = document.querySelector("#en-search");
  if (!form) return;
  const input = form.elements.q;
  const status = document.querySelector("#en-search-status");
  const results = document.querySelector("#en-search-results");
  const norm = s => String(s).toLowerCase().replace(/ı/g, "i").normalize("NFD").replace(/\p{M}/gu, "");
  const elt = (tag, value) => { const el = document.createElement(tag); if (value) el.textContent = value; return el; };
  let rows, pending;
  async function search() {
    const q = input.value.trim();
    if (!q) { status.textContent = ""; results.replaceChildren(); return; }
    status.textContent = "Searching…";
    try {
      pending ??= fetch("/veri/photos-en.json").then(r => { if (!r.ok) throw Error("unavailable"); return r.json(); })
        .then(data => data.map(r => [...r, norm([r[0], r[2], r[3], r[4], r[5]].join(" "))]))
        .catch(err => { pending = null; throw err; });
      rows ??= await pending;
    } catch { status.textContent = "Search is temporarily unavailable. Try again."; return; }
    if (input.value.trim() !== q) return;
    const exact = q.match(/^(?:#|no\.?\s*)(\d{1,4})$/i);
    const tokens = norm(q).split(/\s+/);
    let matches = rows.filter(r => exact ? r[0] === exact[1].padStart(4,"0") : tokens.every(t => r[6].includes(t)));
    if (!exact && /^\d{4}$/.test(q)) matches.sort((a,b) => Number(b[0] === q) - Number(a[0] === q));
    results.replaceChildren(...matches.slice(0, 40).map(([no,id,en,tr,album,slug,mode]) => {
      const card = elt("figure"); card.className = "kare";
      const link = elt("a"); link.href = "/en/photo/" + encodeURIComponent(no) + "/";
      const img = elt("img"); img.src = "/medya/k/" + encodeURIComponent(id) + ".webp";
      img.loading = "lazy"; img.alt = (en || "Archive photograph No. " + no).slice(0,140);
      link.append(img);
      const cap = elt("figcaption"); const tag = elt("span", "No. " + no); tag.className = "no";
      const description = elt("span", (en || tr || "No caption").slice(0, 180));
      if (!en && tr) { description.lang = "tr"; description.append(elt("small", " (in Turkish)")); }
      if (mode === "machine" || mode === "partial") description.append(elt("small", " (automatic translation)"));
      const albumLink = elt("a", album); albumLink.href = "/en/albums/" + encodeURIComponent(slug) + "/";
      cap.append(tag, description, elt("br"), albumLink); card.append(link, cap); return card;
    }));
    status.textContent = !matches.length ? "No matching photographs." :
      matches.length.toLocaleString("en-GB") + (matches.length === 1 ? " photograph" : " photographs") + (matches.length > 40 ? " · showing the first 40" : "");
  }
  let timer;
  form.addEventListener("submit", e => { e.preventDefault(); clearTimeout(timer); search(); });
  input.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(search, 180); });
  const q = new URLSearchParams(location.search).get("q");
  if (q) { input.value = q; search(); }
})();
