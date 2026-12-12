import { test, expect } from "./fixtures.js";

test("(required) and (optional) sit on the same line as their form label", async ({ page }) => {
  await page.goto("/");
  const offsets = await page.locator(".rv-form label .muted").evaluateAll((spans) => spans.map((s) => {
    const word = document.createRange();
    word.selectNodeContents(s.previousSibling);
    return Math.abs(word.getBoundingClientRect().top - s.getBoundingClientRect().top);
  }));
  expect(offsets).toHaveLength(3);
  for (const dy of offsets) expect(dy).toBeLessThan(5);
});

test("on a phone the trophy pill leaves while scrolling down and returns", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");
  const trophy = page.locator("#trophy");
  const to = (y) => page.evaluate((v) => window.scrollTo({ top: v, behavior: "instant" }), y);
  await expect(trophy).toBeInViewport();

  await to(1500);
  await expect(trophy).not.toBeInViewport();
  await to(1300);
  await expect(trophy).toBeInViewport();

  await to(2000);
  await expect(trophy).not.toBeInViewport();
  await trophy.focus(); // keyboard users can still reach it
  await expect(trophy).toBeInViewport();
  await trophy.blur();

  await to(0);
  await expect(trophy).toBeInViewport();
});

test("on a wide screen the trophy pill stays put while scrolling", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("/");
  await page.evaluate(() => window.scrollTo({ top: 1500, behavior: "instant" }));
  await expect(page.locator(".topbar")).toHaveClass(/scrolled/);
  await expect(page.locator("#trophy")).toBeInViewport();
});
