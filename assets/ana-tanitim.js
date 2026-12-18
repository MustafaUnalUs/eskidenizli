(() => {
  const card = document.querySelector("#tanitim-filmi");
  if (!card) return;
  const link = card.querySelector(".tanitim-kart");
  const video = card.querySelector("video");
  link.addEventListener("click", (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    video.hidden = false;
    card.querySelector(".tanitim-kunye").hidden = false;
    if (!video.hasAttribute("src")) video.src = link.href;
    video.focus({ preventScroll: true });
    if (video.getBoundingClientRect().bottom > window.innerHeight) video.scrollIntoView({ block: "nearest" });
    video.play().catch(() => {}); // Native controls remain available if the browser declines playback.
  });
})();
