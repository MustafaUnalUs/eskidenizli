/* Ana sayfa araştırma dosyaları: dokunmatik kaydırmaya ek olarak ok düğmeleri. */
(() => {
  const liste = document.getElementById("ar-kartlar");
  const nav = liste?.previousElementSibling;
  const sol = nav?.querySelector('[data-ar-adim="-1"]');
  const sag = nav?.querySelector('[data-ar-adim="1"]');
  if (!sol || !sag) return;
  const kartlar = Array.from(liste.children);
  const sinir = () => Math.max(0, liste.scrollWidth - liste.clientWidth);
  const durum = () => {
    const en = sinir();
    nav.hidden = en < 2;
    sol.disabled = liste.scrollLeft < 2;
    sag.disabled = liste.scrollLeft >= en - 2;
  };
  const kaydir = (yon) => {
    const x = liste.scrollLeft;
    const ilk = kartlar[0].getBoundingClientRect().left;
    const duraklar = [...new Set(kartlar.map(kart => Math.min(sinir(), kart.getBoundingClientRect().left - ilk)))];
    const hedef = yon > 0 ? duraklar.find(y => y > x + 2) : duraklar.reverse().find(y => y < x - 2);
    if (hedef !== undefined) liste.scrollTo({ left: hedef, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth" });
  };
  sol.addEventListener("click", () => kaydir(-1));
  sag.addEventListener("click", () => kaydir(1));
  liste.addEventListener("scroll", durum, { passive: true });
  new ResizeObserver(durum).observe(liste);
  durum();
})();
