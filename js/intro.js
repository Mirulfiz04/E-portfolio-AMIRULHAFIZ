// Entrance: plays an opaque H.264 (made in EffectCraft) blended onto the page background, once per
// session, then lifts away to reveal the page. The inline <head> script decides whether it runs
// (adds html.intro-on); this file plays and dismisses it, then fires "intro:done".
(() => {
  const root = document.documentElement;
  const el = document.getElementById("intro");
  if (!el || !root.classList.contains("intro-on")) return;
  const video = el.querySelector("video");
  let closed = false;

  const close = () => {
    if (closed) return;
    closed = true;
    try { sessionStorage.setItem("intro", "1"); } catch (e) {}
    el.classList.add("done");
    // wait for the lift (0.85 s in css) before freeing scroll and telling the rest of the page
    setTimeout(() => { root.classList.remove("intro-on"); dispatchEvent(new Event("intro:done")); }, 850);
  };

  const theme = (root.dataset.theme ? root.dataset.theme === "light" : matchMedia("(prefers-color-scheme: light)").matches) ? "light" : "dark";
  video.dataset.mv = theme;
  video.src = `assets/motion/entrance-${theme}.mp4?v=2`;
  video.addEventListener("ended", () => setTimeout(close, 300));
  video.addEventListener("error", close);
  video.play().catch(close);

  el.addEventListener("click", close);
  addEventListener("keydown", (e) => { if (e.key === "Escape") close(); });
  setTimeout(close, 8000); // failsafe: never trap the visitor behind a stalled video
})();
