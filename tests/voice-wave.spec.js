import { test, expect } from "./fixtures.js";

// The voice waveform is decorative and CSS only: it runs by default, stops under "Pause animation", and stands still for reduced motion.
const state = (page, sel) => page.locator(sel).first().evaluate((el) => { const s = getComputedStyle(el); return { name: s.animationName, play: s.animationPlayState }; });

test.describe("Voice waveform", () => {
  test("runs by default in the hero, on the MEDS card and on the voice node, and is hidden from screen readers", async ({ page }) => {
    await page.goto("/");
    for (const sel of [".hero .wave i", ".meds .wave i", "#arch .wave i"]) {
      expect(await state(page, sel)).toEqual({ name: "wave", play: "running" });
    }
    await expect(page.locator(".wave[aria-hidden='true']")).toHaveCount(3);
  });

  test("Pause animation stops it and Play animation starts it again", async ({ page }) => {
    await page.goto("/");
    const toggle = page.locator("[data-motion-toggle]").first();
    await toggle.click();
    expect((await state(page, ".meds .wave i")).play).toBe("paused");
    await toggle.click();
    expect((await state(page, ".meds .wave i")).play).toBe("running");
  });

  test.describe("reduced motion", () => {
    test.use({ reducedMotion: "reduce" });
    test("bars stand still", async ({ page }) => {
      await page.goto("/");
      expect((await state(page, ".hero .wave i")).name).toBe("none");
      expect((await state(page, ".meds .wave i")).name).toBe("none");
    });
  });
});
