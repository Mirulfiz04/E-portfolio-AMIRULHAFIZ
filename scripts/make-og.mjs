// Renders scripts/og-template.html to assets/og.png (1200x630) with the Playwright already in devDependencies.
// Run: node scripts/make-og.mjs
import { chromium } from "@playwright/test";
import { fileURLToPath, pathToFileURL } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
await page.goto(pathToFileURL(join(here, "og-template.html")).href);
await page.screenshot({ path: join(here, "..", "assets", "og.png") });
await browser.close();
