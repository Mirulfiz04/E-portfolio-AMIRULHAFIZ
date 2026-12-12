import { test, expect } from "./fixtures.js";

// Opt-in sound (js/sound.js). A fake AudioContext counts what the page tries to play, so the tests need no speakers.
const fakeAudio = () => {
  window.__n = { ctx: 0, osc: 0 };
  const param = () => ({ setValueAtTime() {}, linearRampToValueAtTime() {}, exponentialRampToValueAtTime() {} });
  window.AudioContext = class {
    constructor() { window.__n.ctx++; this.state = "running"; this.currentTime = 0; this.destination = {}; }
    resume() { return Promise.resolve(); }
    createGain() { return { gain: param(), connect: (x) => x }; }
    createOscillator() { window.__n.osc++; return { frequency: param(), connect: (x) => x, start() {}, stop() {} }; }
  };
};
const count = (page) => page.evaluate(() => window.__n);
const btn = (page) => page.locator("#soundBtn");
const tab = (page) => page.locator("#t-ci"); // any plain button gives a tick when sound is on
const settle = (page) => page.waitForTimeout(120); // ticks are throttled to one per 60 ms

test.describe("Sound toggle", () => {
  test.beforeEach(async ({ page }) => { await page.addInitScript(fakeAudio); });

  test("is off by default, says so, and plays nothing", async ({ page }) => {
    await page.goto("/");
    await expect(btn(page)).toHaveAttribute("aria-pressed", "false");
    await expect(btn(page)).toHaveAccessibleName("Sound");
    await expect(btn(page)).toHaveText("Sound"); // label-in-name: the visible word is the accessible name
    await tab(page).scrollIntoViewIfNeeded();
    await tab(page).click();
    expect(await count(page)).toEqual({ ctx: 0, osc: 0 });
  });

  test("turning it on makes a tick, remembers the choice, and cues follow clicks", async ({ page }) => {
    await page.goto("/");
    await btn(page).click();
    await expect(btn(page)).toHaveAttribute("aria-pressed", "true");
    expect(await page.evaluate(() => localStorage.getItem("sound"))).toBe("1");
    expect((await count(page)).osc).toBeGreaterThan(0);
    let before = (await count(page)).osc;
    await settle(page);
    await tab(page).scrollIntoViewIfNeeded();
    await tab(page).click();
    expect((await count(page)).osc).toBeGreaterThan(before);
    before = (await count(page)).osc;
    await page.locator(".mood-btn").first().click(); // the heartbeat pulse is two thumps (a hover tick may come first)
    expect((await count(page)).osc).toBeGreaterThanOrEqual(before + 2);
    await btn(page).click(); // off again
    await expect(btn(page)).toHaveAttribute("aria-pressed", "false");
    expect(await page.evaluate(() => localStorage.getItem("sound"))).toBe("0");
  });

  test("a saved choice comes back after a reload but nothing plays until the visitor acts", async ({ page }) => {
    await page.goto("/");
    await btn(page).click();
    await page.reload();
    await expect(btn(page)).toHaveAttribute("aria-pressed", "true");
    expect(await count(page)).toEqual({ ctx: 0, osc: 0 });
  });

  test("Pause animation silences it", async ({ page }) => {
    await page.goto("/");
    await btn(page).click();
    await page.locator("[data-motion-toggle]").first().click();
    await settle(page);
    const before = await count(page);
    await tab(page).scrollIntoViewIfNeeded();
    await tab(page).click();
    expect(await count(page)).toEqual(before);
  });

  test.describe("reduced motion", () => {
    test.use({ reducedMotion: "reduce" });
    test("has no sound button", async ({ page }) => {
      await page.goto("/");
      await expect(btn(page)).toBeHidden();
      await tab(page).scrollIntoViewIfNeeded();
      await tab(page).click();
      expect((await count(page)).osc).toBe(0);
    });
  });

  test("data saver has no sound button", async ({ page }) => {
    await page.addInitScript(() => Object.defineProperty(navigator, "connection", { value: { saveData: true }, configurable: true }));
    await page.goto("/");
    await expect(btn(page)).toBeHidden();
  });
});
