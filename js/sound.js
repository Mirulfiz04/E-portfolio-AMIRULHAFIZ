// Opt-in sound: OFF until the visitor presses the header button, remembered in localStorage, never plays by itself.
// Every cue is a few oscillator notes made with the Web Audio API on a user action, so no audio file is downloaded.
(() => {
  const btn = document.getElementById("soundBtn");
  if (!btn) return;
  const root = document.documentElement;
  // reduced motion and data saver: no sound at all, and no button to turn it on (same rule as the pause button in loops.js)
  if (matchMedia("(prefers-reduced-motion: reduce)").matches || navigator.connection?.saveData === true) { btn.hidden = true; return; }
  const Ctx = window.AudioContext || window.webkitAudioContext;
  if (!Ctx) { btn.hidden = true; return; }

  let on = false;
  try { on = localStorage.getItem("sound") === "1"; } catch (e) {}
  const show = () => { btn.setAttribute("aria-pressed", String(on)); btn.title = on ? "Sound effects: on" : "Sound effects: off"; };
  show();

  let ctx = null, last = 0;
  // the context is only made inside a click or tap, so a saved "on" still waits for the first gesture and never autoplays
  const audio = () => { ctx ||= new Ctx(); if (ctx.state === "suspended") ctx.resume().catch(() => {}); return ctx; };
  // the Pause animation button silences sound too; nothing plays before the visitor has clicked or tapped once
  const ok = () => on && !document.hidden && !root.classList.contains("paused") && (navigator.userActivation?.hasBeenActive ?? true);

  // one soft note: frequency glide f0 -> f1 over dur seconds, quick fade in and out (no clicks), quiet by design
  const note = (f0, f1, dur, vol, at = 0) => {
    const c = audio(), t = c.currentTime + at;
    const o = c.createOscillator(), g = c.createGain();
    o.type = "sine";
    o.frequency.setValueAtTime(f0, t);
    o.frequency.linearRampToValueAtTime(f1, t + dur);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(vol, t + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(c.destination);
    o.start(t);
    o.stop(t + dur + 0.02);
  };
  const tick = () => { const n = performance.now(); if (n - last < 60) return; last = n; note(1200, 900, 0.04, 0.03); };
  const heartbeat = () => { note(70, 45, 0.14, 0.12); note(60, 40, 0.16, 0.09, 0.2); }; // lub-dub
  const voice = () => { note(220, 330, 0.35, 0.05); note(330, 262, 0.3, 0.04, 0.35); };

  btn.addEventListener("click", () => {
    on = !on;
    try { localStorage.setItem("sound", on ? "1" : "0"); } catch (e) {}
    show();
    if (on) tick(); // the confirmation tick doubles as the user gesture that starts the audio context
  });

  document.addEventListener("click", (e) => {
    if (!ok() || e.target.closest("#soundBtn")) return;
    if (e.target.closest(".mood-btn")) heartbeat();
    else if (e.target.closest("button, a.btn, [role=tab]")) tick();
  });
  // hover ticks only for a real mouse on the playful parts: no sound while a keyboard or touch user moves around
  document.addEventListener("pointerover", (e) => { if (ok() && e.pointerType === "mouse" && e.target.closest(".node, .mood-btn")) tick(); });

  // "Send a heartbeat" announces each stop in #beatStatus: pulse at the sensor, a voice-like tone at the on-device models
  const say = document.getElementById("beatStatus");
  if (say) new MutationObserver(() => {
    if (!ok()) return;
    const t = say.textContent;
    if (t.includes("ESP32")) heartbeat(); else if (t.includes("TFLite")) voice();
  }).observe(say, { childList: true, characterData: true, subtree: true });
})();
