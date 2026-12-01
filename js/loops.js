// Looping motion videos (hero background, MEDS data flow): theme-aware, lazy and visibility-aware.
// Markup: <video class="mv" data-motion="hero|meds" [data-still]> in index.html; data-still adds the
// theme's poster image (assets/motion/<name>-poster-<theme>.png), which reduced-motion visitors see.
(() => {
  const root = document.documentElement;
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const vids = [...document.querySelectorAll("video[data-motion]")];
  if (!vids.length) return;
  const url = (v) => `assets/motion/${v.dataset.motion}-${v.dataset.t}.mp4?v=2`;
  const play = (v) => { if (!reduce && v.dataset.on) v.play().catch(() => {}); };

  // follow the theme: only the active theme's file is ever fetched
  const sync = () => {
    const t = (root.dataset.theme ? root.dataset.theme === "light" : matchMedia("(prefers-color-scheme: light)").matches) ? "light" : "dark";
    vids.forEach((v) => {
      v.dataset.mv = t;
      if (v.dataset.t === t) return;
      v.dataset.t = t;
      if ("still" in v.dataset) v.poster = `assets/motion/${v.dataset.motion}-poster-${t}.png`;
      if (v.dataset.loaded) { v.src = url(v); play(v); }
    });
  };
  sync();
  new MutationObserver(sync).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
  matchMedia("(prefers-color-scheme: light)").addEventListener("change", sync);

  // load on first sight, pause when off-screen or the tab is hidden (reduced motion: poster only)
  const io = new IntersectionObserver((entries) => entries.forEach(({ target: v, isIntersecting }) => {
    if (!isIntersecting) { delete v.dataset.on; v.pause(); return; }
    v.dataset.on = "1";
    if (reduce) return;
    if (!v.dataset.loaded) { v.dataset.loaded = "1"; v.src = url(v); }
    play(v);
  }), { rootMargin: "100px" });
  document.addEventListener("visibilitychange", () => vids.forEach((v) => (document.hidden ? v.pause() : play(v))));

  const start = () => vids.forEach((v) => io.observe(v));
  // hold the hero loop until the entrance has finished so it doesn't compete for bandwidth
  root.classList.contains("intro-on") ? addEventListener("intro:done", start, { once: true }) : start();
})();
