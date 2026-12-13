// A click-through "how it works" demo in each project popup. Simulated data only, never the real app.
// Each node is [step title, picture, [lines], [[button, next node], ...]]; script.js calls mountDemo() when a popup opens.
const DEMOS = {
  meds: {
    start: ["Pick what the camera sees", "📷", ["The phone app reads an emotion from the face on the device."],
      [["A clear smile", "sure"], ["A hard-to-read face", "unsure"]]],
    sure: ["The face model is confident", "😀", ["Face: Happy, 92%", "Now the heart-rate sensor sends a reading."],
      [["Heart rate calm", "sureOut"], ["Heart rate raised", "sureOut"]]],
    sureOut: ["Fusion: the confident face wins", "✅", ["Result: Happy", "Heart rate never overrides a confident face reading."], []],
    unsure: ["The face model is unsure", "😐", ["Face: Angry 45%, Neutral 40%", "Heart rate can give it a nudge."],
      [["Heart rate calm", "calm"], ["Heart rate raised", "raised"]]],
    calm: ["Fusion: nudged towards calm", "😌", ["Result: Neutral", "A calm heart rate tips an uncertain reading."], []],
    raised: ["Fusion: nudged towards aroused", "😠", ["Result: Angry", "A raised heart rate tips an uncertain reading."], []]
  },
  ipetro: {
    start: ["Upload an inspection photo", "🖼️", ["Sample photo: a pipe section."], [["Upload sample photo", "mark"]]],
    mark: ["Mark the finding on the photo", "🔍", ["The image editor runs in the browser."], [["Mark the crack", "draft"]]],
    draft: ["Report status: Draft", "📝", ["Finding: crack on pipe section.", "The report is ready to submit."], [["Submit for review", "submitted"]]],
    submitted: ["Report status: Submitted", "📨", ["Only a reviewer or admin can approve it."], [["Approve as reviewer", "approved"], ["Reject as reviewer", "rejected"]]],
    approved: ["Report status: Approved", "✅", ["The report can be exported."], [["Export PDF", "pdf"]]],
    rejected: ["Report status: Rejected", "❌", ["The server recorded the reviewer's decision."], []],
    pdf: ["PDF exported", "📄", ["The finished report, with the marked photo."], []]
  },
  suptulang: {
    start: ["You sit at table 5", "🔳", ["Every table has its own printed QR code."], [["Scan the QR code", "menu"]]],
    menu: ["Menu opens on your phone", "🍲", ["Search, categories and add-ons."], [["Add Sup Daging, RM 8.00", "cart"]]],
    cart: ["Cart and checkout", "🛒", ["Sup Daging  RM 8.00", "SST 6%  RM 0.48", "Total  RM 8.48"], [["Pay by online banking", "kitchen"], ["Pay by e-wallet", "kitchen"]]],
    kitchen: ["Order on the kitchen display", "👨‍🍳", ["Table 5: 1 × Sup Daging", "You can track the order on your phone."], [["Open the staff dashboard", "staff"]]],
    staff: ["Staff dashboard", "🧾", ["Staff log in, update the order status and check payment."], [["Mark as paid", "paid"]]],
    paid: ["Order paid", "✅", ["Table 5: RM 8.48, paid."], []]
  },
  nanadash: {
    start: ["Browse the products", "🛍️", ["The customer opens the app."], [["Add a sample product", "cart"]]],
    cart: ["Choose how to get it", "🛒", ["1 × sample product"], [["Place a delivery order", "admin"]]],
    admin: ["The order reaches the admin screen", "📋", ["The business manages products, news and orders."], [["Admin: update the status", "going"]]],
    going: ["Order status updated", "🚚", ["The customer's order now shows: out for delivery."], [["Admin: mark delivered", "done"]]],
    done: ["Delivered", "📦", ["Order complete."], []]
  },
  clinic: {
    start: ["Patient app: pick a time", "🗓️", ["Free today: 09:00 and 10:00."], [["Book 09:00", "nine"], ["Book 10:00", "ten"]]],
    nine: ["Request sent to the REST server", "🖥️", ["The server saves the 09:00 appointment."], [["Open the doctor app", "docNine"]]],
    ten: ["Request sent to the REST server", "🖥️", ["The server saves the 10:00 appointment."], [["Open the doctor app", "docTen"]]],
    docNine: ["Doctor app", "🩺", ["New appointment: 09:00."], [["Move it to 10:00", "movedTen"]]],
    docTen: ["Doctor app", "🩺", ["New appointment: 10:00."], [["Move it to 09:00", "movedNine"]]],
    movedTen: ["Rescheduled to 10:00", "🔁", ["Both apps read the same server, so they agree."], []],
    movedNine: ["Rescheduled to 09:00", "🔁", ["Both apps read the same server, so they agree."], []]
  },
  sims: {
    start: ["Stock: 8 boxes", "📦📦📦📦📦📦📦📦", ["Reorder level: 5 boxes."], [["Scan 2 boxes out", "six"]]],
    six: ["Stock: 6 boxes", "📦📦📦📦📦📦", ["The barcode or RFID scan updates stock at once."], [["Scan 2 more out", "low"]]],
    low: ["Low-stock alert: 4 boxes", "📦📦📦📦⚠️", ["Below the reorder level of 5.", "A purchase order is created automatically."], [["View the purchase order", "po"]]],
    po: ["Purchase order for the supplier", "🧾", ["The supplier sees purchase orders only."], [["Receive 8 boxes", "full"]]],
    full: ["Stock: 12 boxes", "📦📦📦📦📦📦📦📦📦📦📦📦", ["Stock restored. The owner sees sales trends on a dashboard."], []]
  },
  network: {
    start: ["Who is sending?", "🌐", ["One head office and two branches, linked over a WAN."], [["Branch 1", "b1"], ["Branch 2", "b2"], ["Sales at head office", "sales"]]],
    b1: ["Branch 1 sends a request", "🏬 → 🛰️ → 🏢", ["Branch 1 → WAN → head office → server farm."], [["Get the reply", "reply"]]],
    b2: ["Branch 2 sends a request", "🏬 → 🛰️ → 🏢", ["Branch 2 → WAN → head office → server farm."], [["Get the reply", "reply"]]],
    sales: ["Sales sends a request", "💼 → 🔀 → 🗄️", ["It stays inside head office: sales segment → router → server farm."], [["Get the reply", "reply"]]],
    reply: ["Reply received", "✅", ["The server farm answers along the same path."], [["See VLSM sizing", "vlsm"]]],
    vlsm: ["VLSM: size each subnet to fit", "🧮", ["Example only: 50 hosts → /26 (62 usable).", "20 hosts → /27 (30 usable).", "10 hosts → /28 (14 usable)."], []]
  },
  farmintel: {
    start: ["Pick a fruit to check", "🍎 🍌", ["Sample pictures and scores, not real model output."], [["Fresh apple", "apple"], ["Bruised apple", "badApple"], ["Fresh banana", "banana"], ["Mouldy banana", "badBanana"]]],
    apple: ["Healthy apple", "🍎 ✅", ["Sample confidence: 96%."], [["Save to history", "saved"]]],
    badApple: ["Rotten apple", "🍎 ❌", ["Sample confidence: 91%. Bruising gives it away."], [["Save to history", "saved"]]],
    banana: ["Healthy banana", "🍌 ✅", ["Sample confidence: 94%."], [["Save to history", "saved"]]],
    badBanana: ["Rotten banana", "🍌 ❌", ["Sample confidence: 89%. Mould and colour change give it away."], [["Save to history", "saved"]]],
    saved: ["Saved to the CSV history", "📄", ["The desktop app keeps each result."], []]
  },
  events: {
    start: ["Participant registers", "🧑", ["Registration asks for a 12-digit IC number. Pick a made-up one."], [["Try a 9-digit number", "bad"], ["Try a 12-digit number", "ok"]]],
    bad: ["Input rejected", "⚠️", ["IC Number must be 12 digits long!"], [["Try a 12-digit number", "ok"]]],
    ok: ["Registered and logged in", "✅", ["The record goes into the MySQL database."], [["Buy a ticket", "ticket"]]],
    ticket: ["Ticket sold", "🎟️", ["The sale is stored against the participant."], [["Open the admin report", "report"]]],
    report: ["Admin report", "📊", ["Graphs of ticket sales, attendance and participant engagement."], []]
  }
};
// SIMS was specified and designed, not built, so its demo must say so
const DEMO_NOTE = { sims: "Demo of the designed behaviour with simulated data. SIMS is a specification, not a built app." };

function mountDemo(host, id) {
  const nodes = DEMOS[id];
  if (!nodes || !host) return;
  host.innerHTML = `<h3 class="m-h" id="demoH">▶️ Try how it works</h3>
    <p class="demo-tag">${DEMO_NOTE[id] || "Demo with simulated data, not the real app."}</p>
    <div class="demo-screen" aria-live="polite" aria-atomic="true"></div>
    <div class="demo-actions"></div>`;
  const screen = host.querySelector(".demo-screen"), actions = host.querySelector(".demo-actions"), trail = ["start"];
  const button = (label, to, cls) => `<button class="btn ${cls}" type="button" data-to="${to}">${label}</button>`;
  const paint = () => {
    const [title, art, lines, next] = nodes[trail.at(-1)];
    screen.innerHTML = `<p class="demo-art" aria-hidden="true">${art}</p><p class="demo-step"><small>Step ${trail.length}</small> <b>${title}</b></p>${lines.map((l) => `<p>${l}</p>`).join("")}`;
    actions.innerHTML = next.map(([label, to]) => button(label, to, "primary")).join("") +
      (trail.length > 1 ? button("← Back", "back", "") + button("Start over", "start", "") : "");
  };
  actions.addEventListener("click", (e) => {
    const to = e.target.closest("button")?.dataset.to;
    if (!to) return;
    if (to === "back") trail.pop();
    else if (to === "start") trail.length = 1;
    else trail.push(to);
    paint();
    actions.querySelector("button")?.focus(); // the pressed button is gone, so keep keyboard users in the demo
  });
  paint();
}
window.mountDemo = mountDemo;
