// Looping motion videos (hero background, MEDS data flow): theme-aware, lazy and visibility-aware.
// Markup: <video class="mv" data-motion="hero|meds" [data-still]> in index.html; data-still adds the
// theme's poster image (assets/motion/<name>-poster-<theme>.png), which reduced-motion visitors see.
(() => {
  const root = document.documentElement;
  // data saver counts like reduced motion: no autoplaying video, the MEDS figure shows its poster only
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches || navigator.connection?.saveData === true;
  root.classList.toggle("calm", reduce); // the voice waveform (CSS only) stands still
  const vids = [...document.querySelectorAll("video[data-motion]")];
  const ad = document.querySelector("video.ad");
  if (!vids.length) return;
  const url = (v) => `assets/motion/${v.dataset.motion}-${v.dataset.t}.mp4?v=2`;
  let held = false; // the visitor pressed "Pause animation"
  const play = (v) => { if (!reduce && !held && v.dataset.on) v.play().catch(() => {}); };
  // fade the hero loop in once its first frame is really on screen, instead of popping in
  vids.forEach((v) => v.addEventListener("playing", () => v.classList.add("on"), { once: true }));

  // the loops, marquee, canvas and tickers all run for longer than 5 s, so one control pauses them all (WCAG 2.2.2)
  const toggles = [...document.querySelectorAll("[data-motion-toggle]")];
  toggles.forEach((b) => {
    b.hidden = reduce; // reduced motion and data saver autoplay nothing, so there is nothing to pause
    b.addEventListener("click", () => {
      held = !held;
      toggles.forEach((x) => { x.textContent = held ? "Play animation" : "Pause animation"; });
      vids.forEach((v) => (held ? v.pause() : play(v)));
      adSync();
      root.classList.toggle("paused", held); // CSS animations and the timers in script.js follow this class
      if (!held) dispatchEvent(new Event("motion:resume"));
    });
  });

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
  document.addEventListener("visibilitychange", () => { vids.forEach((v) => (document.hidden ? v.pause() : play(v))); adSync(); });

  // the MEDS ad (video.ad, has its own controls): plays muted while half of it is on screen, once through.
  // A pause by the visitor sticks: scrolling away and back doesn't restart it.
  let adIn = false, adStopped = false;
  ad?.addEventListener("pause", () => { if (adIn && !held && !document.hidden && !ad.ended) adStopped = true; });
  ad?.addEventListener("play", () => { adStopped = false; });
  function adSync() {
    if (!ad || reduce) return;
    if (adIn && !held && !adStopped && !ad.ended && !document.hidden) ad.play().catch(() => {});
    else if (!ad.paused) ad.pause();
  }
  const adIo = new IntersectionObserver(([e]) => { adIn = e.isIntersecting; adSync(); }, { threshold: 0.5 });

  const start = () => { vids.forEach((v) => io.observe(v)); if (ad && !reduce) adIo.observe(ad); };
  // hold the hero loop until the entrance has finished so it doesn't compete for bandwidth
  root.classList.contains("intro-on") ? addEventListener("intro:done", start, { once: true }) : start();
})();
