// Motion layer: Lenis smooth scroll + GSAP ScrollTrigger effects.
// Optional by design: if the CDN libraries fail to load, or the visitor prefers reduced motion,
// the site works exactly as before.
(() => {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const fine = matchMedia("(pointer: fine)").matches;
  if (reduce) return;
  const q = (s) => [...document.querySelectorAll(s)];

  /* ---------- Smooth scroll ---------- */
  let lenis = null;
  if (window.Lenis) {
    lenis = new Lenis({ lerp: 0.1 });
    // let dialogs, the photo strip and the palette scroll on their own
    q("dialog, .moments, #palList").forEach((el) => el.setAttribute("data-lenis-prevent", ""));
    // pause page scrolling while any modal dialog is open
    new MutationObserver(() => (document.querySelector("dialog[open]") ? lenis.stop() : lenis.start()))
      .observe(document.body, { subtree: true, attributes: true, attributeFilter: ["open"] });
    // hold scrolling while the entrance plays (overflow:hidden alone doesn't stop Lenis' wheel handling)
    if (document.documentElement.classList.contains("intro-on")) {
      lenis.stop();
      addEventListener("intro:done", () => lenis.start(), { once: true });
    }
    // in-page links: a short gradient wipe covers the page while it jumps to the section
    const sweep = document.getElementById("sweep");
    let sweepTl = null;
    const jump = (t, plain, label = "") => {
      if (plain || !sweep || !window.gsap || sweepTl?.isActive()) return lenis.scrollTo(t, { offset: -80, immediate: !plain });
      const name = sweep.firstElementChild;
      sweepTl = gsap.timeline()
        .set(sweep, { display: "block", yPercent: 100 })
        .add(() => { name.textContent = label; })
        .set(name, { opacity: 0, y: 14 })
        .to(sweep, { yPercent: 0, duration: 0.32, ease: "power3.in" })
        .to(name, { opacity: 1, y: 0, duration: 0.28, ease: "power2.out" }, "-=0.08") // the section's name lands as the panel covers the page
        .add(() => lenis.scrollTo(t, { offset: -80, immediate: true }))
        .to(name, { opacity: 0, y: -10, duration: 0.2, ease: "power1.in" }, "+=0.12")
        .to(sweep, { yPercent: -100, duration: 0.42, ease: "power3.out" }, "-=0.08")
        .set(sweep, { display: "none" });
    };
    document.addEventListener("click", (e) => {
      const a = e.target.closest('a[href^="#"]');
      if (!a || e.defaultPrevented || a.getAttribute("href").length < 2) return;
      const t = document.querySelector(a.getAttribute("href"));
      if (!t) return;
      e.preventDefault();
      history.pushState(null, "", a.getAttribute("href"));
      jump(t, a.classList.contains("skip"), a.textContent.trim().slice(0, 28)); // the keyboard "Skip to content" link glides without the wipe
      if (a.classList.contains("skip")) t.focus({ preventScroll: true }); // so the next Tab starts inside main
    });
  }

  /* ---------- Marquee speeds up with scroll velocity ---------- */
  const track = document.querySelector(".mq-track");
  if (track) {
    let v = 1;
    const tick = () => {
      const anim = track.getAnimations()[0];
      const target = 1 + Math.min(Math.abs(lenis ? lenis.velocity : 0) / 6, 6);
      v += (target - v) * 0.1;
      if (anim) anim.playbackRate = v;
      requestAnimationFrame(tick);
    };
    tick();
  }

  /* ---------- Magnetic buttons ---------- */
  if (fine) {
    q(".btn.primary, .hero .btn, #deskMode, .trophy").forEach((b) => {
      b.addEventListener("pointermove", (e) => {
        const r = b.getBoundingClientRect();
        b.style.translate = `${(e.clientX - r.left - r.width / 2) * 0.25}px ${(e.clientY - r.top - r.height / 2) * 0.35}px`;
      });
      b.addEventListener("pointerleave", () => (b.style.translate = ""));
    });
  }

  if (!window.gsap || !window.ScrollTrigger) {
    // Lenis only moves the page when raf() is called every frame; without GSAP's ticker nothing would call it and wheel scrolling would freeze
    if (lenis) {
      const frame = (t) => { lenis.raf(t); requestAnimationFrame(frame); };
      requestAnimationFrame(frame);
    }
    return;
  }
  gsap.registerPlugin(ScrollTrigger);
  if (lenis) {
    lenis.on("scroll", ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
  }

  /* ---------- Section headings rise in word by word ---------- */
  q(".section h2").forEach((h) => {
    if (h.closest("dialog") || h.children.length) return; // skip headings with markup inside
    h.setAttribute("aria-label", h.textContent);
    h.innerHTML = h.textContent.split(" ").map((w) => `<span class="w" aria-hidden="true"><span>${w}</span></span>`).join(" ");
    gsap.from(h.querySelectorAll(".w > span"), {
      yPercent: 110, rotate: 6, duration: 0.9, ease: "power4.out", stagger: 0.06,
      scrollTrigger: { trigger: h, start: "top 88%" }
    });
  });

  /* ---------- Hero drifts away as you scroll ---------- */
  // .hero-copy only: the old list ".hero-copy, .hero > div" matched the outer .hero-grid first, so the MEDS card and its mood buttons faded too
  const heroIn = document.querySelector(".hero-copy");
  if (heroIn) gsap.to(heroIn, { yPercent: -14, opacity: 0.25, ease: "none", scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true } });

  /* ---------- Folders and stats pop in with a little bounce ---------- */
  gsap.from(".folder", { y: 60, rotate: (i) => [-6, 3, -3][i % 3], opacity: 0, duration: 0.9, ease: "back.out(1.6)", stagger: 0.12,
    scrollTrigger: { trigger: "#folders", start: "top 85%" } });
  gsap.from(".cs-stats li", { scale: 0.6, opacity: 0, duration: 0.7, ease: "back.out(2)", stagger: 0.08,
    scrollTrigger: { trigger: ".cs-stats", start: "top 88%" } });

  /* ---------- Polaroids "develop": blurry and grey at first, then sharpen as the strip scrolls into view ---------- */
  gsap.from(".moment img", { filter: "blur(7px) grayscale(1) brightness(1.4)", opacity: 0.5, duration: 1.4, ease: "power2.out", stagger: 0.1, clearProps: "filter,opacity",
    scrollTrigger: { trigger: "#momentList", start: "top 85%" } });

  /* ---------- Portrait parallax ---------- */
  if (document.querySelector("#about .photo")) gsap.fromTo("#about .photo", { y: 40 }, { y: -40, ease: "none", scrollTrigger: { trigger: "#about", scrub: true } });
})();
