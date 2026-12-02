// Interactive "How it works" demos, shown at the top of a project's popup (js/script.js calls window.projectDemos[id](root)).
// Visual first: a visitor sees how each system works by trying it, without reading the description. Every result is simulated
// in the browser (nothing is sent anywhere), and each demo says so.
(() => {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const wait = (ms) => new Promise((r) => setTimeout(r, reduce ? 0 : ms));
  const rm = (n) => new Intl.NumberFormat("ms-MY", { style: "currency", currency: "MYR" }).format(n);
  const mount = (root, html) => { root.innerHTML = html; return [(s) => root.querySelector(s), (s) => [...root.querySelectorAll(s)]]; };
  const picks = (items, label) => `<div class="fi-picks" role="group" aria-label="${label}">${items.map(([emoji, name, extra = ""], i) =>
    `<button type="button" class="fi-pick" data-i="${i}" aria-pressed="${i === 0}" aria-label="${name}"><span class="fi-img${extra}" aria-hidden="true">${emoji}</span></button>`).join("")}</div>`;
  const choose = (qa, root, cb) => root.querySelector(".fi-picks").addEventListener("click", (e) => {
    const b = e.target.closest(".fi-pick");
    if (!b) return;
    qa(".fi-pick").forEach((x) => x.setAttribute("aria-pressed", x === b));
    cb(+b.dataset.i);
  });
  const note = (t) => `<p class="demo-note">${t}</p>`;

  /* ---------- FarmIntel: pick a photo, classify it, watch it go through the pipeline ---------- */
  const samples = [
    { emoji: "🍎", name: "apple", rotten: false, top: [["Fresh apple", 96], ["Rotten apple", 3], ["Fresh tomato", 1]] },
    { emoji: "🍌", name: "banana", rotten: true, top: [["Rotten banana", 91], ["Fresh banana", 7], ["Rotten apple", 2]] },
    { emoji: "🍅", name: "tomato", rotten: false, top: [["Fresh tomato", 88], ["Fresh apple", 8], ["Rotten tomato", 4]] },
    { emoji: "🍊", name: "orange", rotten: true, top: [["Rotten orange", 84], ["Fresh orange", 12], ["Rotten tomato", 4]] }
  ];
  function farmintel(root) {
    const [q, qa] = mount(root, `
      <h3 class="demo-h">▶ Try it: pick a photo, then classify it</h3>
      ${picks(samples.map((s) => [s.emoji, `${s.rotten ? "Spoiled" : "Fresh"} ${s.name}`, s.rotten ? " rot" : ""]), "Sample photos")}
      <ol class="fi-pipe">
        <li><div class="fi-box"><span class="fi-img fi-in" aria-hidden="true"></span></div><b>Photo</b><small>from the camera or a file</small></li>
        <li><div class="fi-box"><span class="fi-img fi-in fi-small" aria-hidden="true"></span><em class="fi-size">224 × 224</em></div><b>Resize</b><small>the size the model expects</small></li>
        <li><div class="fi-box fi-net" aria-hidden="true">${[3, 4, 2].map((n) => `<span>${"<i></i>".repeat(n)}</span>`).join("")}</div><b>CNN</b><small>spots colour, mould and bruises</small></li>
        <li><div class="fi-box fi-res"><b class="fi-label">?</b><span class="fi-bar"><i></i></span><small class="fi-conf"></small></div><b>Result</b><small>saved to a CSV log</small></li>
      </ol>
      <button class="btn primary fi-go" type="button">▶ Classify</button>
      <ol class="fi-top" aria-live="polite" aria-label="Top 3 predictions"></ol>
      ${note("Simulated with sample results. The real app runs a Teachable Machine CNN trained on a Kaggle set of 14 fruits and vegetables, each fresh or rotten.")}`);
    const steps = qa(".fi-pipe > li"), label = q(".fi-label"), bar = q(".fi-bar i");
    let pick = 0, busy = false;
    const reset = () => {
      steps.forEach((s) => s.classList.remove("on", "done"));
      label.textContent = "?"; label.className = "fi-label";
      bar.style.transform = "scaleX(0)";
      q(".fi-conf").textContent = ""; q(".fi-top").innerHTML = "";
    };
    const load = () => qa(".fi-in").forEach((el) => { el.textContent = samples[pick].emoji; el.classList.toggle("rot", samples[pick].rotten); });
    choose(qa, root, (i) => { if (busy) return; pick = i; load(); reset(); });
    q(".fi-go").addEventListener("click", async () => {
      if (busy) return;
      busy = true; reset();
      for (const [i, ms] of [[0, 450], [1, 600], [2, 1100]]) { // light up each stage in turn
        steps[i].classList.add("on");
        await wait(ms);
        steps[i].classList.replace("on", "done");
      }
      const s = samples[pick], conf = s.top[0][1];
      steps[3].classList.add("on");
      label.textContent = s.rotten ? "Rotten" : "Fresh";
      label.classList.add(s.rotten ? "bad" : "good");
      bar.style.transform = `scaleX(${conf / 100})`;
      q(".fi-conf").textContent = `${conf}% sure`;
      q(".fi-top").innerHTML = s.top.map(([l, c]) => `<li><span>${l}</span><b>${c}%</b></li>`).join("");
      await wait(400);
      steps[3].classList.replace("on", "done");
      busy = false;
    });
    load();
  }

  /* ---------- MEDS: change the face and the heart rate, watch the fused reading ---------- */
  function meds(root) {
    const faces = [["😊", "Happy"], ["😐", "Neutral"], ["😢", "Sad"], ["😠", "Angry"]];
    const [q, qa] = mount(root, `
      <h3 class="demo-h">▶ Try it: change the face and the heart rate</h3>
      ${picks(faces.map(([e, n]) => [e, `${n} face`]), "Face the camera sees")}
      <div class="dm-sliders">
        <label>Face model certainty <output class="m-cv">85%</output><input class="m-c" type="range" min="40" max="99" value="85" /></label>
        <label>Heart rate from the ESP32 sensor <output class="m-hv">78 bpm</output><input class="m-h" type="range" min="60" max="130" value="78" /></label>
      </div>
      <div class="dm-out" aria-live="polite"><b class="m-res"></b><span class="m-why"></span></div>
      ${note("Simulated. In MEDS the face model runs on the phone (TFLite), heart rate comes from an ESP32 + MAX30102, and heart rate only nudges an uncertain face reading, never a confident one.")}`);
    let face = 0;
    const update = () => {
      const conf = +q(".m-c").value, hr = +q(".m-h").value, f = faces[face][1], aroused = f === "Angry";
      q(".m-cv").textContent = `${conf}%`;
      q(".m-hv").textContent = `${hr} bpm`;
      let res = `${f} · ${conf}%`, why = "Heart rate is in between, so it changes nothing.";
      if (conf >= 70) why = "The face is confident, so heart rate only confirms it.";
      else if (hr >= 100 && !aroused) { res = "“Are you OK?”"; why = "The face is unsure and the heart rate is high: the signals disagree, so this is when the app checks in."; }
      else if ((hr >= 100 && aroused) || (hr < 85 && !aroused)) { res = `${f} · ${Math.min(conf + 10, 99)}%`; why = "Heart rate agrees with the face, so it nudges the certainty up."; }
      q(".m-res").textContent = res;
      q(".m-why").textContent = why;
    };
    choose(qa, root, (i) => { face = i; update(); });
    root.addEventListener("input", update);
    update();
  }

  /* ---------- iPetro: switch role, move a report through its states; the server enforces who may do what ---------- */
  function ipetro(root) {
    const states = ["Draft", "Submitted", "Approved", "Rejected"];
    const [q, qa] = mount(root, `
      <h3 class="demo-h">▶ Try it: move a report through review</h3>
      <div class="dm-row" role="group" aria-label="Signed in as">
        <button type="button" class="dm-tab" data-role="Inspector" aria-pressed="true">👷 Inspector</button>
        <button type="button" class="dm-tab" data-role="Reviewer" aria-pressed="false">🧑‍💼 Reviewer</button>
      </div>
      <ol class="dm-states">${states.map((s) => `<li data-s="${s}">${s}</li>`).join("")}</ol>
      <div class="dm-row">
        <button type="button" class="btn ip-act" data-a="submit">📤 Submit</button>
        <button type="button" class="btn ip-act" data-a="approve">✅ Approve</button>
        <button type="button" class="btn ip-act" data-a="reject">↩️ Reject</button>
        <button type="button" class="btn ip-act" data-a="pdf">🧾 Export PDF</button>
      </div>
      <p class="dm-out" aria-live="polite"><span class="ip-msg">Report #247 is a draft. Try approving it as the inspector.</span></p>
      ${note("Simulated. In the real app these checks live in the Laravel controllers, so hiding a button in React is never the only guard.")}`);
    let role = "Inspector", state = "Draft";
    const show = () => qa(".dm-states li").forEach((li) => li.classList.toggle("on", li.dataset.s === state));
    const say = (t, bad) => { q(".ip-msg").textContent = t; q(".dm-out").classList.toggle("bad", !!bad); };
    q(".dm-row").addEventListener("click", (e) => {
      const b = e.target.closest(".dm-tab");
      if (!b) return;
      role = b.dataset.role;
      qa(".dm-tab").forEach((x) => x.setAttribute("aria-pressed", x === b));
      say(`Signed in as ${role.toLowerCase()}.`);
    });
    root.addEventListener("click", (e) => {
      const a = e.target.closest(".ip-act")?.dataset.a;
      if (!a) return;
      const rule = {
        submit: [role === "Inspector", ["Draft", "Rejected"].includes(state), "Submitted", "Submitted for review."],
        approve: [role === "Reviewer", state === "Submitted", "Approved", "Approved by the reviewer."],
        reject: [role === "Reviewer", state === "Submitted", "Rejected", "Sent back to the inspector to fix."],
        pdf: [true, state === "Approved", state, "PDF exported: the same document inspectors hand over."]
      }[a];
      if (!rule[0]) return say(`403 Forbidden: only a ${role === "Inspector" ? "reviewer" : "inspector"} can do that. The server says no, not just the button.`, true);
      if (!rule[1]) return say(`Not allowed while the report is “${state}”. Each state allows only certain next steps.`, true);
      state = rule[2];
      show();
      say(rule[3]);
    });
    show();
  }

  /* ---------- Sup Tulang ZZ: order from a table, watch it reach the kitchen, staff mark it paid ---------- */
  function suptulang(root) {
    const menu = [["🍲", "Sup tulang", 12], ["🍚", "Nasi putih", 2], ["🧋", "Teh ais", 3.5]];
    const [q] = mount(root, `
      <h3 class="demo-h">▶ Try it: order from table 7</h3>
      <div class="dm-two">
        <div class="dm-panel"><b class="dm-ph">📱 Customer · scanned table 7’s QR</b>
          <ul class="dm-menu">${menu.map(([e, n, p], i) => `<li><span>${e} ${n} <small>${rm(p)}</small></span><button type="button" class="dm-add" data-i="${i}" aria-label="Add ${n}">+</button><output class="dm-qty" data-q="${i}">0</output></li>`).join("")}</ul>
          <p class="dm-tot">Subtotal <b class="st-sub">${rm(0)}</b><br />SST 6% <b class="st-sst">${rm(0)}</b><br />Total <b class="st-tot">${rm(0)}</b></p>
          <button class="btn primary st-go" type="button" disabled>Place order</button>
          <p class="st-track muted small" aria-live="polite"></p>
        </div>
        <div class="dm-panel"><b class="dm-ph">🍳 Kitchen display</b>
          <ol class="dm-board"><li class="muted small">No orders yet</li></ol>
          <button class="btn st-paid" type="button" hidden>Staff: mark as paid</button>
        </div>
      </div>
      ${note("Simulated. The real system is a PHP REST API over MySQL; the kitchen and tracking screens poll it for updates, and a confirmation email goes out with PHPMailer.")}`);
    const qty = menu.map(() => 0);
    const total = () => qty.reduce((s, n, i) => s + n * menu[i][2], 0);
    const draw = () => {
      const sub = total();
      q(".st-sub").textContent = rm(sub); q(".st-sst").textContent = rm(sub * 0.06); q(".st-tot").textContent = rm(sub * 1.06);
      qty.forEach((n, i) => { q(`[data-q="${i}"]`).textContent = n; });
      q(".st-go").disabled = !sub;
    };
    root.addEventListener("click", async (e) => {
      const add = e.target.closest(".dm-add");
      if (add) { qty[+add.dataset.i]++; draw(); return; }
      if (e.target.closest(".st-go")) {
        const items = qty.map((n, i) => n && `${n}× ${menu[i][1]}`).filter(Boolean).join(", ");
        q(".st-go").disabled = true;
        q(".dm-board").innerHTML = `<li class="dm-ticket"><b>#12 · table 7</b><span>${items}</span><em class="dm-chip">Received</em></li>`;
        for (const s of ["Received", "Cooking", "Ready"]) {
          q(".dm-chip").textContent = s;
          q(".st-track").textContent = `Your order: ${s.toLowerCase()}`;
          await wait(900);
        }
        q(".st-paid").hidden = false;
        return;
      }
      if (e.target.closest(".st-paid")) {
        q(".dm-chip").textContent = "Paid ✓";
        q(".dm-chip").classList.add("good");
        q(".st-paid").hidden = true;
        q(".st-track").textContent = "Paid. Thank you!";
        qty.fill(0); draw();
      }
    });
    draw();
  }

  /* ---------- NanaDash: add pineapple products, pick delivery or pickup, watch the admin move the order along ---------- */
  function nanadash(root) {
    const shop = [["🍍", "Whole pineapple", 8], ["🧃", "Pineapple juice", 5], ["🥧", "Pineapple tarts", 12]];
    const [q] = mount(root, `
      <h3 class="demo-h">▶ Try it: order from the app</h3>
      <ul class="dm-menu">${shop.map(([e, n, p], i) => `<li><span>${e} ${n} <small>${rm(p)}</small></span><button type="button" class="dm-add" data-i="${i}" aria-label="Add ${n}">+</button><output class="dm-qty" data-q="${i}">0</output></li>`).join("")}</ul>
      <fieldset class="dm-row dm-opt"><legend class="small muted">How do you want it?</legend>
        <label><input type="radio" name="nd-way" value="delivery" checked /> 🛵 Delivery</label>
        <label><input type="radio" name="nd-way" value="pickup" /> 🏪 Pickup</label>
      </fieldset>
      <button class="btn primary nd-go" type="button" disabled>Place order</button>
      <ol class="dm-states nd-track"></ol>
      <p class="dm-out" aria-live="polite"><span class="nd-msg">Add something to the cart.</span></p>
      ${note("Simulated. The real app is Flutter on top of a PHP REST API and an 8-table MySQL database; the business moves each order along from its own admin screens.")}`);
    const qty = shop.map(() => 0);
    root.addEventListener("click", async (e) => {
      const add = e.target.closest(".dm-add");
      if (add) {
        qty[+add.dataset.i]++;
        q(`[data-q="${add.dataset.i}"]`).textContent = qty[+add.dataset.i];
        q(".nd-go").disabled = false;
        q(".nd-msg").textContent = `Cart: ${rm(qty.reduce((s, n, i) => s + n * shop[i][2], 0))}`;
        return;
      }
      if (!e.target.closest(".nd-go")) return;
      const pickup = q('input[name="nd-way"]:checked').value === "pickup";
      const flow = pickup ? ["Placed", "Preparing", "Ready for pickup", "Picked up"] : ["Placed", "Preparing", "Out for delivery", "Delivered"];
      q(".nd-go").disabled = true;
      q(".nd-track").innerHTML = flow.map((s) => `<li>${s}</li>`).join("");
      const lis = [...q(".nd-track").children];
      for (const [i, s] of flow.entries()) {
        lis.forEach((li, k) => li.classList.toggle("on", k === i));
        q(".nd-msg").textContent = i ? `Admin updated the order: ${s.toLowerCase()}.` : "Order placed. The business sees it on its admin screen.";
        await wait(1000);
      }
      qty.fill(0);
      root.querySelectorAll(".dm-qty").forEach((o) => { o.textContent = "0"; });
    });
  }

  /* ---------- Clinic: book a slot; watch the REST request, the database, and the doctor's calendar ---------- */
  function clinic(root) {
    const slots = ["09:00", "10:00", "11:00"], taken = new Set(["09:00"]);
    const [q, qa] = mount(root, `
      <h3 class="demo-h">▶ Try it: book an appointment</h3>
      <div class="dm-two">
        <div class="dm-panel"><b class="dm-ph">🧑 Patient app</b>
          <div class="dm-row" role="group" aria-label="Pick a time">${slots.map((s) => `<button type="button" class="dm-tab cl-slot" data-s="${s}" aria-pressed="${s === "10:00"}">${s}</button>`).join("")}</div>
          <button class="btn primary cl-go" type="button">Book</button>
        </div>
        <div class="dm-panel"><b class="dm-ph">🩺 Doctor app · today</b><ul class="dm-cal">${slots.map((s) => `<li data-c="${s}">${s} <em>${taken.has(s) ? "Booked" : "Free"}</em></li>`).join("")}</ul></div>
      </div>
      <ol class="dm-log" aria-live="polite" aria-label="What happens"></ol>
      ${note("Simulated. The real system is a Java HttpServer REST API with MySQL, shared by separate Swing apps for patients and doctors; booking rules live on the server, so the two apps can never disagree.")}`);
    let pick = "10:00", busy = false;
    const log = (t, cls = "") => q(".dm-log").insertAdjacentHTML("beforeend", `<li class="${cls}">${t}</li>`);
    root.addEventListener("click", async (e) => {
      const s = e.target.closest(".cl-slot");
      if (s) { pick = s.dataset.s; qa(".cl-slot").forEach((x) => x.setAttribute("aria-pressed", x === s)); return; }
      if (!e.target.closest(".cl-go") || busy) return;
      busy = true;
      q(".dm-log").innerHTML = "";
      log(`<code>POST /appointments {"time":"${pick}"}</code> · patient app → server`);
      await wait(700);
      if (taken.has(pick)) { log(`<code>409 Conflict</code> · ${pick} is already booked, so the server refuses. No double booking.`, "bad"); busy = false; return; }
      log(`<code>INSERT INTO appointments …</code> · server → MySQL`);
      await wait(700);
      log(`<code>201 Created</code> · server → patient app`, "good");
      await wait(700);
      taken.add(pick);
      log(`<code>GET /appointments</code> · the doctor app refreshes and sees ${pick}`);
      const c = q(`[data-c="${pick}"]`);
      c.querySelector("em").textContent = "Booked";
      c.classList.add("new");
      busy = false;
    });
  }

  /* ---------- SIMS: sell, watch stock fall, see the low-stock alert raise a purchase order; restock ---------- */
  function sims(root) {
    const [q] = mount(root, `
      <h3 class="demo-h">▶ Try it: run the shop floor</h3>
      <div class="dm-stock"><b class="sm-n">12</b><span class="small muted">units of Mineral water 1.5L</span>
        <span class="sm-bar"><i></i><em title="Reorder level: 5"></em></span></div>
      <div class="dm-row">
        <button type="button" class="btn sm-sell">🛒 Scan a sale (−1)</button>
        <button type="button" class="btn sm-in">🚚 Receive delivery (+20)</button>
      </div>
      <p class="dm-out" aria-live="polite"><span class="sm-msg">Stock is healthy. Reorder level is 5.</span></p>
      <ol class="dm-log sm-po" aria-label="Purchase orders"></ol>
      ${note("SIMS was a requirements and design project. This shows the behaviour it specifies: barcode or RFID tracking, a low-stock alert, and an automatic purchase order to the supplier.")}`);
    let stock = 12, po = 0, open = false;
    const draw = () => {
      q(".sm-n").textContent = stock;
      q(".sm-bar i").style.transform = `scaleX(${Math.min(stock, 40) / 40})`;
      q(".dm-stock").classList.toggle("low", stock <= 5);
    };
    root.addEventListener("click", (e) => {
      if (e.target.closest(".sm-sell")) {
        if (!stock) { q(".sm-msg").textContent = "Out of stock: the sale is refused until a delivery arrives."; return; }
        stock--;
        if (stock <= 5 && !open) {
          open = true; po++;
          q(".sm-po").insertAdjacentHTML("beforeend", `<li>PO-${String(po).padStart(4, "0")} · 20 units sent to the supplier automatically</li>`);
          q(".sm-msg").textContent = `⚠️ Low stock (${stock}). A purchase order went out on its own.`;
        } else q(".sm-msg").textContent = stock <= 5 ? `⚠️ Low stock (${stock}). The order is already on its way.` : `Sold one. ${stock} left.`;
      }
      if (e.target.closest(".sm-in")) {
        stock += 20; open = false;
        q(".sm-msg").textContent = `Delivery received: ${stock} in stock.`;
      }
      draw();
    });
    draw();
  }

  /* ---------- Network: follow a packet from a branch PC to the head-office server ---------- */
  function network(root) {
    const hops = [
      ["💻", "Branch 1 PC", "e.g. 10.0.10.0/26", "A PC in Branch 1 asks the head-office server for a file."],
      ["🔀", "Branch router", "default gateway", "Its router sees the address isn’t local, so it sends the packet over the WAN."],
      ["🌐", "WAN link", "e.g. a /30 subnet", "The link between sites gets a tiny /30 subnet: VLSM gives every network only the addresses it needs."],
      ["🏢", "HQ router", "routes by subnet", "The head-office router checks its routing table and forwards to the server farm."],
      ["🗄️", "Server farm", "its own segment", "The servers sit in their own segment, so other departments can’t reach them directly."]
    ];
    const [q, qa] = mount(root, `
      <h3 class="demo-h">▶ Try it: follow one packet</h3>
      <ol class="fi-pipe dm-steps" style="--n:${hops.length}">${hops.map(([icon, label, sub], i) => `
        <li><button type="button" class="fi-box dm-node" data-i="${i}" aria-label="Step ${i + 1}: ${label}"><span class="fi-img fi-small" aria-hidden="true">${icon}</span></button><b>${label}</b><small>${sub}</small></li>`).join("")}
      </ol>
      <p class="dm-out" aria-live="polite"><span class="nw-say"></span></p>
      <div class="dm-row"><button type="button" class="btn primary nw-play">▶ Send a packet</button><button type="button" class="btn nw-next">Next hop →</button></div>
      ${note("Example addresses. The real design was built and tested in Cisco Packet Tracer: a multi-floor head office and two branches over a WAN, with VLSM subnetting and segmented departments.")}`);
    const steps = qa(".dm-steps > li");
    let cur = -1, busy = false;
    const go = (i) => {
      cur = i;
      steps.forEach((s, k) => { s.classList.toggle("on", k === i); s.classList.toggle("done", k < i); });
      q(".nw-say").textContent = `${i + 1}/${hops.length} · ${hops[i][3]}`;
    };
    root.addEventListener("click", async (e) => {
      const node = e.target.closest(".dm-node");
      if (node && !busy) return go(+node.dataset.i);
      if (e.target.closest(".nw-next") && !busy) return go((cur + 1) % hops.length);
      if (!e.target.closest(".nw-play") || busy) return;
      busy = true;
      for (let i = 0; i < hops.length; i++) { go(i); await wait(1300); }
      busy = false;
    });
    go(0);
  }

  /* ---------- Events: buy a ticket; bad input gets a clear message; the admin report updates ---------- */
  function events(root) {
    const shows = [["Tech talk", 8], ["Charity run", 14], ["Music night", 5]];
    const [q, qa] = mount(root, `
      <h3 class="demo-h">▶ Try it: buy a ticket</h3>
      <div class="dm-two">
        <form class="dm-panel dm-form" novalidate>
          <b class="dm-ph">🎟️ Participant</b>
          <label>Event <select class="ev-show">${shows.map(([n], i) => `<option value="${i}">${n}</option>`).join("")}</select></label>
          <label>IC number <input class="ev-ic" inputmode="numeric" autocomplete="off" spellcheck="false" maxlength="14" placeholder="any 12 digits, not your real IC…" /></label>
          <p class="dm-err" aria-live="polite"></p>
          <button class="btn primary" type="submit">Buy ticket · ${rm(15)}</button>
        </form>
        <div class="dm-panel"><b class="dm-ph">📊 Admin report · tickets sold</b>
          <ul class="dm-bars">${shows.map(([n, c], i) => `<li><span>${n}</span><i style="--v:${c}" data-b="${i}"></i><b data-n="${i}">${c}</b></li>`).join("")}</ul>
        </div>
      </div>
      ${note("Simulated, and nothing you type leaves this page. The real system is C++ over a normalised MySQL schema, with participant, volunteer and admin modules.")}`);
    const sold = shows.map(([, c]) => c);
    q(".dm-form").addEventListener("submit", (e) => {
      e.preventDefault();
      const ic = q(".ev-ic").value.replace(/\D/g, "");
      if (ic.length !== 12) {
        q(".dm-err").textContent = "IC Number must be 12 digits long!";
        q(".ev-ic").setAttribute("aria-invalid", "true");
        q(".ev-ic").focus();
        return;
      }
      q(".ev-ic").removeAttribute("aria-invalid");
      const i = +q(".ev-show").value;
      sold[i]++;
      q(`[data-n="${i}"]`).textContent = sold[i];
      q(`[data-b="${i}"]`).style.setProperty("--v", sold[i]);
      qa(".dm-bars li").forEach((li, k) => li.classList.toggle("new", k === i));
      q(".dm-err").textContent = "";
      q(".ev-ic").value = "";
      q(".dm-err").insertAdjacentHTML("afterbegin", `<span class="good">✓ Ticket issued for ${shows[i][0]}. The admin report updated.</span>`);
    });
  }

  window.projectDemos = { farmintel, meds, ipetro, suptulang, nanadash, clinic, sims, network, events };
})();
