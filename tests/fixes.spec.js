import { test, expect } from "./fixtures.js";
import { excludedPaths } from "../scripts/site-config.mjs";

// Regression tests for the review findings: smooth scroll without GSAP, the honest guestbook message,
// escaped GitHub repo cards, a checked sessionStorage cache, and developer folders kept out of the published site.

const repo = (over = {}) => ({ name: "good-repo", html_url: "https://github.com/Mirulfiz04/good-repo", language: "Dart", pushed_at: "2026-11-01T10:00:00Z", fork: false, description: "", ...over });
const stubRepos = (page, body) =>
  page.route("https://api.github.com/**", (route) => (body ? route.fulfill({ json: body }) : route.abort()));
const showRepos = (page) => page.evaluate(() => document.querySelector("#projects").scrollIntoView());

test.describe("Smooth scroll without GSAP", () => {
  test.skip(({ isMobile }) => isMobile, "wheel input is a desktop thing");

  test("wheel scrolling still moves the page when Lenis loads but GSAP does not", async ({ page }) => {
    // the CDNs are blocked by the fixtures, so GSAP is missing. This stand-in for Lenis, like the real one, swallows
    // the wheel event and only moves the page when raf() is called, which is what motion.js must keep doing every frame.
    await page.addInitScript(() => {
      window.Lenis = class {
        constructor() {
          this.velocity = 0;
          this.goal = 0;
          addEventListener("wheel", (e) => { e.preventDefault(); this.goal += e.deltaY; }, { passive: false });
        }
        raf() { scrollTo(0, Math.ceil(scrollY + (this.goal - scrollY) * 0.5)); }
        stop() {}
        start() {}
        scrollTo() {}
        on() {}
      };
    });
    await page.goto("/");
    await page.mouse.move(400, 300);
    await page.mouse.wheel(0, 800);
    await expect.poll(() => page.evaluate(() => scrollY)).toBeGreaterThan(0);
  });
});

test.describe("Guestbook without a form service", () => {
  test("opens an email draft but does not claim the review was sent", async ({ page, pageErrors }) => {
    await page.goto("/");
    await page.locator('label[for="r5"]').click();
    await page.fill('#rvForm [name="name"]', "Ada");
    await page.fill('#rvForm [name="comment"]', "Lovely portfolio, well done.");
    await page.locator('#rvForm [type="submit"]').click();

    const msg = page.locator("#rvMsg");
    await expect(msg).toContainText(/email draft/i);
    await expect(msg).toContainText(/nothing has been sent/i);
    await expect(msg).not.toContainText(/thank you/i);
    await expect(page.locator('#rvForm [name="comment"]')).toHaveValue("Lovely portfolio, well done.");
    await expect(page.locator('#rvForm [name="name"]')).toHaveValue("Ada");
    expect(await page.evaluate(() => localStorage.getItem("badges") || "")).toContain("review"); // B-11: earned by writing it
    expect(pageErrors).toEqual([]);
  });
});

test.describe("GitHub repo cards", () => {
  test("repo data is escaped before it goes into the page", async ({ page }) => {
    await stubRepos(page, [repo({
      name: "evil",
      html_url: 'https://github.com/x/y" onmouseover="window.__pwn=1" data-x="',
      language: '<img src=x onerror="window.__pwn=1">'
    })]);
    await page.goto("/");
    await showRepos(page);
    const link = page.locator("#ghList a").first();
    await expect(link).toBeAttached();
    expect(await link.getAttribute("onmouseover")).toBeNull();
    await expect(page.locator("#ghList img")).toHaveCount(0);
    await expect(link).toContainText('<img src=x onerror="window.__pwn=1">');
    expect(await page.evaluate(() => window.__pwn)).toBeUndefined();
  });
});

test.describe("Cached GitHub repos", () => {
  const cache = (page, value) => page.addInitScript((v) => sessionStorage.setItem("gh-repos", v), value);

  test("a cache that is not a list of repos is ignored and refetched", async ({ page }) => {
    await cache(page, '{"oops":1}');
    await stubRepos(page, [repo()]);
    await page.goto("/");
    await showRepos(page);
    await expect(page.locator("#ghList li").first()).toContainText("good-repo");
  });

  test("a cached entry with a javascript: link is ignored and refetched", async ({ page }) => {
    await cache(page, JSON.stringify([repo({ name: "evil", html_url: "javascript:window.__pwn=1" })]));
    await stubRepos(page, [repo()]);
    await page.goto("/");
    await showRepos(page);
    await expect(page.locator("#ghList li").first()).toContainText("good-repo");
    await expect(page.locator('#ghList a[href^="javascript:"]')).toHaveCount(0);
  });

  test("a good cache is still used without asking GitHub again", async ({ page }) => {
    await cache(page, JSON.stringify([repo({ name: "from-cache" })]));
    await stubRepos(page, null); // any request to the API fails, so only the cache can fill the list
    await page.goto("/");
    await showRepos(page);
    await expect(page.locator("#ghList li").first()).toContainText("from-cache");
  });
});

test.describe("Guestbook sort", () => {
  const review = (n) => ({ name: `Visitor ${n}`, comment: "Nice portfolio, thank you.", rating: n, date: `2026-0${n}-01` });
  const visibleProjects = (page) => page.locator(".p-card:not([hidden])").count();

  test("is not shown while there are fewer than 2 reviews (the real reviews.json is empty)", async ({ page }) => {
    await page.goto("/");
    await expect(page.locator("#rvList .empty")).toBeAttached();
    await expect(page.locator(".rv-sort")).toBeHidden();
  });

  test("sorting reviews leaves every project visible and the project filter alone", async ({ page }) => {
    await page.route("**/reviews.json", (route) => route.fulfill({ json: [review(1), review(2)] }));
    await page.goto("/");
    const total = await page.locator(".p-card").count();
    expect(total).toBeGreaterThan(1);
    await expect(page.locator(".rv-sort")).toBeVisible();

    await page.locator('.rv-sort [data-sort="top"]').click();
    await expect(page.locator('.rv-sort [data-sort="top"]')).toHaveAttribute("aria-pressed", "true");
    expect(await visibleProjects(page)).toBe(total);
    await expect(page.locator('.proj-head [data-filter="all"]')).toHaveAttribute("aria-pressed", "true");
    await expect(page.locator('.proj-head .chip[aria-pressed="true"]')).toHaveCount(1);
  });

  test("the project chips still filter the projects", async ({ page }) => {
    await page.goto("/");
    const total = await page.locator(".p-card").count();
    await page.locator('.proj-head [data-filter="web"]').click();
    await expect(page.locator('.proj-head [data-filter="web"]')).toHaveAttribute("aria-pressed", "true");
    await expect.poll(() => visibleProjects(page)).toBeLessThan(total); // the filter may animate through a view transition
    expect(await visibleProjects(page)).toBeGreaterThan(0);
    await page.locator('.proj-head [data-filter="all"]').click();
    await expect.poll(() => visibleProjects(page)).toBe(total);
  });
});

test.describe("Published files", () => {
  test("docs and backend are kept out of the published site", () => {
    expect(excludedPaths(process.cwd())).toEqual(expect.arrayContaining(["docs", "backend"]));
  });
});

test.describe("Menu on a landscape phone (B-01)", () => {
  test.skip(({ isMobile }) => isMobile, "sets its own viewport sizes");
  for (const [width, height] of [[844, 390], [740, 360]]) {
    test(`the open menu fits ${width}x${height} and scrolls to its last link`, async ({ page }) => {
      await page.setViewportSize({ width, height });
      await page.goto("/");
      await page.locator(".menu-btn").click();
      const nav = page.locator("#nav");
      await expect(nav).toHaveClass(/open/);
      await nav.evaluate((n) => Promise.all(n.getAnimations().map((a) => a.finished))); // the menu slides in; measure it at rest
      const box = await nav.evaluate((n) => ({ bottom: n.getBoundingClientRect().bottom, scrolls: n.scrollHeight > n.clientHeight }));
      expect(box.bottom).toBeLessThanOrEqual(height);
      expect(box.scrolls).toBe(true); // still the full list, now reachable by scrolling it
      await nav.evaluate((n) => n.scrollTo(0, n.scrollHeight));
      await expect(page.locator("#nav a").last()).toBeInViewport({ ratio: 1 });
      await expect(nav).toHaveAttribute("data-lenis-prevent", ""); // smooth scroll must leave the menu's own scrolling alone
    });
  }
});

test.describe("Redirect stubs (B-03)", () => {
  for (const stub of ["about", "academic", "contact", "qualities", "works"]) {
    test(`${stub}.html has an absolute canonical without a fragment`, async ({ request }) => {
      const html = await (await request.get(`/${stub}.html`)).text();
      const href = html.match(/<link rel="canonical" href="([^"]*)"/)?.[1];
      expect(href).toBe("https://mirulfiz04.github.io/E-portfolio-AMIRULHAFIZ/");
      expect(html).toContain("url=index.html#"); // the visitor is still sent to the right section
    });
  }
});

test.describe("Typing headline (B-13)", () => {
  test("keeps one height for every greeting and role, so the page below never jumps", async ({ page }) => {
    await page.goto("/");
    await page.addStyleTag({ content: ".hero h1 { letter-spacing: 0.04em }" }); // stands in for a wider fallback font
    for (const width of [321, 320, 360, 389, 390, 430, 480, 540, 599, 600, 680, 760, 820, 960, 961, 1024, 1280, 1440, 1920]) {
      await page.setViewportSize({ width, height: 800 });
      await page.waitForFunction((w) => innerWidth === w, width);
      await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))); // WebKit resizes asynchronously
      const heights = await page.evaluate(() => {
        /* global hellos, roles */
        const h1 = document.querySelector(".hero h1"), type = document.querySelector("#type"), hello = document.querySelector("#hello");
        const seen = new Set();
        for (const [word] of hellos) for (const role of roles) for (let i = 0; i <= role.length; i++) {
          hello.textContent = word; type.textContent = role.slice(0, i);
          seen.add(Math.round(h1.getBoundingClientRect().height));
        }
        return [...seen];
      });
      expect(heights, `${width}px`).toHaveLength(1);
    }
  });
});

for (const [name, word] of [["sensor", "ESP32"], ["emotion", "Emotion detection"]]) {
  test(`the 3D ${name} loop has its four files and an honest caption`, async ({ page, request }) => {
    await page.goto("/");
    const caption = page.locator(`figure:has(video[data-motion="${name}"]) figcaption`);
    await expect(caption).toContainText(word);
    await expect(caption).toContainText("illustration");
    for (const theme of ["dark", "light"]) {
      for (const f of [`${name}-${theme}.mp4`, `${name}-poster-${theme}.png`]) expect((await request.get(`/assets/motion/${f}`)).status(), f).toBe(200);
    }
  });

  test(`reduced motion shows only the still of the 3D ${name} loop`, async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto("/");
    const video = page.locator(`video[data-motion="${name}"]`);
    await video.scrollIntoViewIfNeeded();
    await expect(video).toHaveAttribute("poster", new RegExp(`${name}-poster-(dark|light)\\.png`));
    await expect(video).not.toHaveAttribute("src", /./);
  });
}

const PROJECTS = ["meds", "ipetro", "suptulang", "nanadash", "clinic", "sims", "network", "farmintel", "events"];
const openDetails = (page, id) => page.locator(`.p-more[data-open-project="${id}"]`).click();

test("every project has a 3D cover and loop in both themes, on a backdrop iOS Safari can blend with", async ({ page, request }) => {
  await page.goto("/");
  for (const id of PROJECTS) {
    for (const theme of ["dark", "light"]) {
      for (const f of [`d3-${id}-${theme}.mp4`, `d3-${id}-poster-${theme}.jpg`]) expect((await request.get(`/assets/motion/${f}`)).status(), f).toBe(200);
    }
    await expect(page.locator(`.p-card img[data-art="${id}"]`)).toHaveAttribute("src", new RegExp(`d3-${id}-poster-(dark|light)\\.jpg`));
  }
  const cover = page.locator(".p-card .p-cover").first();
  await expect(cover).toHaveCSS("isolation", "isolate");
  await expect(cover).not.toHaveCSS("background-color", "rgba(0, 0, 0, 0)");
});

test("the card stills follow the theme button", async ({ page }) => {
  await page.emulateMedia({ colorScheme: "dark" });
  await page.goto("/");
  const still = page.locator('.p-card img[data-art="sims"]');
  await expect(still).toHaveAttribute("src", /poster-dark/);
  await page.locator("#themeBtn").click();
  await expect(still).toHaveAttribute("src", /poster-light/);
  await expect(still).toHaveAttribute("data-mv", "light");
});

test("a popup's loop can be paused", async ({ page }) => {
  await page.goto("/");
  await openDetails(page, "events");
  const video = page.locator("#mBody .p-viz video");
  await expect(video).toHaveAttribute("src", /d3-events-(dark|light)\.mp4/);
  await expect.poll(() => video.evaluate((v) => v.paused)).toBe(false);
  await page.locator("#mBody .viz-pause").click();
  await expect.poll(() => video.evaluate((v) => v.paused)).toBe(true);
});

test("reduced motion shows only the stills", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await openDetails(page, "sims");
  await expect(page.locator("#mBody img[data-art]")).toBeVisible();
  await expect(page.locator(".p-viz")).toHaveCount(0);
});

test("every demo is labelled, and each button leads to a step that exists", async ({ page }) => {
  await page.goto("/");
  const problems = await page.evaluate((ids) => ids.flatMap((id) => {
    const nodes = DEMOS[id]; // eslint-disable-line no-undef
    if (!nodes) return [`${id}: no demo`];
    const seen = new Set(["start"]);
    for (const key of seen) for (const [, to] of nodes[key]?.[3] ?? []) seen.add(to);
    return [...[...seen].filter((k) => !nodes[k]).map((k) => `${id}: missing ${k}`), ...Object.keys(nodes).filter((k) => !seen.has(k)).map((k) => `${id}: unreachable ${k}`)];
  }), PROJECTS);
  expect(problems).toEqual([]);
  for (const id of PROJECTS) {
    await openDetails(page, id);
    await expect(page.locator("#mBody .demo-tag")).toContainText(/simulated data/);
    expect(await page.locator("#projectModal").evaluate((m) => m.scrollWidth - m.clientWidth), id).toBe(0);
    await page.locator("#projectModal .close").click();
  }
});

test("a demo steps forward and back by keyboard, keeps focus, and fits the screen", async ({ page }) => {
  await page.goto("/");
  await openDetails(page, "ipetro");
  const step = page.locator("#mBody .demo-step"), press = async (name) => {
    await page.locator("#mBody .demo-actions").getByRole("button", { name }).focus();
    await page.keyboard.press("Enter");
  };
  await press("Upload sample photo");
  await press("Mark the crack");
  await expect(step).toContainText("Draft");
  await expect(page.locator("#mBody .demo-actions button").first()).toBeFocused();
  await press("Submit for review");
  await press("Approve as reviewer");
  await expect(step).toContainText("Approved");
  await press("← Back");
  await expect(step).toContainText("Submitted");
  await press("Start over");
  await expect(step).toContainText("Step 1");
  expect(await page.locator("#projectModal").evaluate((m) => m.scrollWidth - m.clientWidth)).toBe(0);
});

test("demo pictures are not frozen mid-pop while animations are paused", async ({ page }) => {
  await page.goto("/");
  await page.evaluate(() => document.documentElement.classList.add("paused"));
  await openDetails(page, "sims");
  await expect(page.locator("#mBody .demo-art")).toHaveCSS("animation-name", "none");
});

test("project card text is readable in the light theme", async ({ page }) => {
  await page.emulateMedia({ colorScheme: "light", reducedMotion: "reduce" });
  await page.goto("/");
  const worst = await page.evaluate(() => {
    const rgba = (c) => { // computed colours come back as rgb() or color(srgb ...)
      const n = c.match(/[\d.]+/g).map(Number), k = c.startsWith("color(") ? 255 : 1;
      return [n[0] * k, n[1] * k, n[2] * k, n[3] ?? 1];
    };
    const over = (top, under) => under.map((u, i) => top[i] * top[3] + u * (1 - top[3]));
    const lum = (c) => c.map((v) => (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
    return Math.min(...[...document.querySelectorAll(".p-body p:not(.p-lesson), .p-body .tags li")].map((el) => {
      const chain = [];
      for (let e = el; e; e = e.parentElement) chain.unshift(e);
      const opacity = chain.reduce((o, e) => o * getComputedStyle(e).opacity, 1);
      const bg = chain.reduce((b, e) => over(rgba(getComputedStyle(e).backgroundColor), b), [255, 255, 255]);
      const fg = rgba(getComputedStyle(el).color);
      const [hi, lo] = [lum(over([...fg.slice(0, 3), fg[3] * opacity], bg)), lum(bg)].sort((a, b) => b - a);
      return (hi + 0.05) / (lo + 0.05);
    }));
  });
  expect(worst).toBeGreaterThanOrEqual(4.5);
});
