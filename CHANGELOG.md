# Changelog and timeline

Everything that has changed on this site, newest first, with the issue or pull request that explains it.
Times are **Malaysia time (UTC+8)**. Since 24 Nov 2026 every change has an issue (the first three, #2 to #4, were written up right after they were merged); earlier work is recorded by commit only.

**Keeping it current:** add one line under **Unreleased** in every pull request (the PR template reminds you). When the pull request is merged, move the line under that day's heading.

## Unreleased

Drafts, not merged yet. Each line belongs to its own branch: keep a line only when its branch is the one merging, and move it under that day's heading.

- **Changed:** every project card now shows a 3D scene (still on the card, loops on hover or focus) in place of the screenshot or emoji; each Details popup has a click-through "Try how it works" demo with simulated data, and keeps the real screenshot where there is one. Card text is a little darker. The scenes share one cartoon style: a blinking, smiling character in each and sparkles when the result shows *(branch `feat/card-visuals`)*
- **Fixed:** on iPhone Safari, the 3D loops in the project popups no longer sit in a black box *(branch `fix/ios-loop-box`)*
- **Added:** a 3D loop in the Details popup of each of the other eight projects, rendered in Blender (`assets/motion/src/projects3d.py`), next to the existing 2D one. Light and dark versions; poster only under reduced motion and data saver *(branch `feat/projects-3d`)*
- **Added:** two 3D loops in the MEDS case study, rendered in Blender: the ESP32 heart-rate sensor (`assets/motion/src/sensor3d.py`) and a phone scanning a face with the seven emotion classes around it (`emotion3d.py`). Light and dark versions; poster only under reduced motion and data saver; the loops now start only once they are on screen *(branch `feat/hero-3d`)*
- **Fixed:** on phones, "(required)" stays on the same line as its form label, the trophy pill slides away while you scroll down so it no longer covers buttons and headings, and the terminal button no longer shows a keyboard key *(branch `fix/phone-layout`)*
- **Changed:** the AirDroiTech internship card and the terminal `experience` command now list automation, CI/CD and DevOps, hardware and software integration over MQTT, Datadog and AWS *(branch `feat/internship-update`)*
- **Changed:** the header sound button now shows the word "Sound" next to the icon (icon only below 340px wide), so the visible text matches its accessible name *(branch `feat/sound-label`)*
- **Added:** a proper link-preview image (`assets/og.png`, 1200x630, made by `scripts/make-og.mjs`), so WhatsApp, LinkedIn and X show a wide card instead of a small square portrait *(branch `feat/share-image`)*
- **Added:** an optional sound toggle in the header. Off by default, never plays by itself, remembered, silent under reduced motion, data saver and Pause animation. Soft ticks, a heartbeat pulse and a voice-like tone are made in the browser, so no audio file is downloaded *(branch `feat/sound-toggle`)*
- **Added:** a small voice waveform on the hero, the MEDS card and the architecture voice node. It is CSS only, stops under Pause animation, reduced motion and data saver, and is hidden from screen readers *(branch `feat/voice-waveform`)*
- **Changed:** MEDS text now says heart rate comes from three sensor sources (ESP32 over Wi-Fi, ESP32 over Bluetooth, smartwatch over Bluetooth, still in progress), not three models *(branch `feat/meds-hr-sources`)*
- **Fixed:** sitemap date refreshed and the home page is declared `og:type` website, since a person page needs profile fields it does not have *(branch `fix/github-cache-and-seo-bits`)*
- **Added:** a real icon file (`assets/icon.svg`) and a web manifest, 404 page description and theme colour, and richer Person data for search engines (id, description, image) *(branch `feat/favicon-manifest-jsonld`)*
- **Fixed:** audit quick wins: light-theme text contrast, Send review no longer covered by the trophy on phones, skip link moves focus, one h1, noindex on the old redirect pages, and the entrance video skipped on data-saver *([#50](../../pull/50), branch `fix/audit-a11y-seo-polish`)*
- **Changed:** the MEDS architecture diagram now shows voice: the Flutter app node lists camera, microphone and sensor, and the on-device TFLite node lists the face and voice models ([#48](../../issues/48)) *(branch `feat/meds-voice-diagram`)*
- **Changed:** MEDS case study brought in line with the MEDS repo: ~38k lines of Dart, 39 test files, 7 CI/CD jobs, and the new Supabase security-test job in the pipeline demo *(branch `claude/eager-albattani-3yo2ur`)*
- **Changed:** the live-site check now proves the exact commit. The build stamps the CSS and JS links with the short commit ID, so nobody bumps `?v=` by hand ([#15](../../issues/15)) *(branch `feat/stamp-commit-sha`)*
- **Fixed:** wheel scrolling when GSAP is blocked, the guestbook claiming a review was sent when only an email draft opened, unescaped GitHub card fields, the guestbook sort buttons hiding every project, the phone landscape menu that could not scroll, and canonical links on the old redirect pages *(branch `fix/review-findings`, last commit `d725eed`)*
- **Fixed:** on a phone, a proof folder's files now open directly under the tapped folder, a folder closes when tapped again, hidden elements such as the visit counter card really disappear, and the folder icon stays inside its front panel *(branch `fix/folders`, last commit `e35715a`)*
- **Added:** optional motion: "Set the mood" on the MEDS widget and hero network, "Send a heartbeat" in the architecture explorer, and project cards that travel when the filter changes. The site still works without the motion libraries *(branch `feat/motion-p1`, last commit `f5f6568`)*
- **Added:** AWS backend code for the guestbook and visit counter, with tests in CI. It is **not deployed and not connected to the site** *(branch `feat/aws-backend`)*

- **Fixed:** personal ID numbers removed from report and photo files *(branch `fix/hide-student-number`)*
- **Fixed:** the Critic badge is earned when the review email draft opens (B-11) *(branch `fix/critic-badge`)*
- **Fixed:** the typing headline no longer moves the page, most visible in Safari (B-13) *(branch `fix/safari-page-jump`)*

## 24 Nov 2026: fixes, logos, a playful skills section and a proper workflow

| Time | What happened | Where |
|---|---|---|
| 20:33 | Proof folders: photos no longer spill out of the cards on phones, and the tilt no longer sticks after a tap | [#2](../../issues/2), `253d8a7` |
| 20:35 | Technology logo on every skill pill, self-hosted with credits | [#3](../../issues/3), `3d61aee` |
| 20:41 | Skills section made playful: colour groups, springy pills, sparkles, **Surprise me**, **Toolbox tourist** badge (now 14 badges) | [#4](../../issues/4), `6b15580` |
| 20:48 | Pull request opened as a draft | [PR #1](../../pull/1) |
| 20:50 | Pull request merged; GitHub Pages deploy succeeded about 40 seconds later | [PR #1](../../pull/1) |
| 20:50 | Issues opened to record the work: #2 (bug), #3 and #4 (enhancements), #5 (check on a real phone) | [#2](../../issues/2) [#3](../../issues/3) [#4](../../issues/4) [#5](../../issues/5) |
| 20:51 | #2, #3 and #4 closed as completed | |
| 20:53 | Issue opened for CI, tests and the contribution workflow | [#6](../../issues/6) |
| 20:53 | Bug found by the new linter and recorded: Download CV did nothing | [#7](../../issues/7) |
| 20:58 | Download CV fixed, HTML made valid, lint, asset check and browser tests added | [#7](../../issues/7), `91da484` `4222cb4` `4d88bcd` |
| 21:01 | Follow-up recorded: gate the deploy on CI | [#8](../../issues/8) |
| 21:02 | CI workflow, templates, Dependabot and docs added; pull request opened as a draft; first CI run started | [PR #9](../../pull/9), `794551e` |
| 21:03 | First CI run on GitHub passed: lint, HTML and assets, browser tests, and the **CI passed** summary | [PR #9](../../pull/9) |
| 21:08 | CI/CD pipeline added: deploy now waits for CI, deploys only from `main`, then verifies the live site | [#8](../../issues/8), [PR #9](../../pull/9), `d5a7c2b` |
| 21:10 | Pipeline dry run by hand on the branch: CI and Build site passed, Deploy and Verify were skipped as designed, nothing was published | [run #19](https://github.com/Mirulfiz04/E-portfolio-AMIRULHAFIZ/actions/runs/45400506631) |
| 23:22 | [PR #9](../../pull/9) merged into `main` (merge commit `e322405`); #6, #7 and #8 closed with it. The pipeline's first run on `main` passed, including Verify the live site (run 45424820627, as recorded in #15) | [PR #9](../../pull/9), [#6](../../issues/6) [#7](../../issues/7) [#8](../../issues/8) |
| 23:23 | Dependabot opened five pull requests that bump GitHub Actions versions (#10 to #14); CI is green on each, none merged yet | [#10](../../pull/10) [#11](../../pull/11) [#12](../../pull/12) [#13](../../pull/13) [#14](../../pull/14) |
| 23:29 | Issue opened to make the live-site check exact by stamping asset links with the commit ID | [#15](../../issues/15) |

What [PR #9](../../pull/9) delivered:

- **Fixed:** the **Download CV** buttons never opened the print dialog, because the terminal's `print()` helper overwrote `window.print` ([#7](../../issues/7))
- **Added:** CI on every pull request and push to `main`: ESLint, HTML validation, a missing-file check and browser tests at phone and desktop size ([#6](../../issues/6))
- **Added:** a CI/CD pipeline: pushing to `main` now runs CI, then build, then deploy, then verifies the live site. A failing check stops the deploy, and nothing deploys from any other branch ([#8](../../issues/8))
- **Added:** `scripts/verify-live.mjs`, the post-deploy check that proves the live site is this commit and that developer files are not public ([#8](../../issues/8))
- **Added:** issue forms, a pull request template, Dependabot, `CODEOWNERS` and `CONTRIBUTING.md` describing the whole workflow ([#6](../../issues/6))
- **Added:** this changelog and timeline
- **Changed:** buttons and inputs now have explicit types so `index.html` is valid HTML

## 23 Nov 2026: guestbook, photos as proof, and motion

- 17:05 Motion layer: Lenis smooth scroll and GSAP scroll effects (`55dde1c`)
- 16:57 Proof folders, a drag-around photo desk and passport-stamp badges (`0bbacb3`)
- 16:52 Photo evidence attached to experience; skills and education made interactive (`326259e`)
- 16:47 Photo from the Dean's Award day (`0b826e0`)
- 13:53 Four photos from the CIP 2026 and Arduino school programmes (`c393cc7`)
- 11:51 Mobile layout fixes: shorter lessons list, wrapping tabs, uncropped covers (`99c4e43`)
- 11:34 Approve-first guestbook, visit counter, quiz and card tilt (`3a741ec`)
- 09:20 Navigation folded into the menu below 1080px (`463d190`)

## 22 Nov 2026: the portfolio is rebuilt as an interactive single page

- 23:00 "What I learned" shown for every project (`93ef484`)
- 22:50 Real photos, studio portrait, YouTube talks and two more projects (`234c7e3`)
- 22:42 MEDS case study, command palette, achievements and two more projects (`90a5f71`)
- 22:24 CV export, live GitHub activity, photos, mobile menu and SEO (`fcfe36c`)
- 21:06 Portfolio rebuilt as an interactive single page (`068796e`)

## Earlier in 2026: the first version

- 23 Jul: `index.html` and README updated (`3befe9f`, `f5bda1c`)
- 21 Apr: CGPA updated and small fixes (`f553a6e`, `5f72758`)
- 9 Jan: small fix (`9c4e147`)
- 4 Jan: first commit, GitHub Pages deploy workflow added, and the first round of JavaScript fixes (`89cd7a3` to `5c43493`). The repository was then called `E-portfolio-assignment-HCI`.

## Issue and pull request ledger

| # | Type | Title | Opened | Closed or merged |
|---|---|---|---|---|
| [PR #1](../../pull/1) | Pull request | Fix Proof folders on phones, add skill logos, make Skills playful | 24 Nov 20:48 | merged 24 Nov 20:50 |
| [#2](../../issues/2) | Bug | Proof folders: photos spill out of the cards and the tilt sticks after a tap on phones | 24 Nov 20:50 | closed 24 Nov 20:51 |
| [#3](../../issues/3) | Enhancement | Skills: show a logo on every skill pill | 24 Nov 20:50 | closed 24 Nov 20:51 |
| [#4](../../issues/4) | Enhancement | Skills: make the section playful | 24 Nov 20:50 | closed 24 Nov 20:51 |
| [#5](../../issues/5) | To do | Check Proof folders and Skills on a real phone after deploy | 24 Nov 20:50 | open |
| [#6](../../issues/6) | Enhancement | Add CI, automated tests and a proper contribution workflow | 24 Nov 20:53 | closed 24 Nov 23:22 with PR #9 |
| [#7](../../issues/7) | Bug | Download CV button does nothing: `print()` overwrites `window.print` | 24 Nov 20:53 | closed 24 Nov 23:22 with PR #9 |
| [#8](../../issues/8) | Enhancement | Gate the GitHub Pages deploy on CI | 24 Nov 21:01 | closed 24 Nov 23:22 with PR #9 |
| [PR #9](../../pull/9) | Pull request | Add CI, automated tests and a contribution workflow; fix broken Download CV | 24 Nov 21:02 | merged 24 Nov 23:22 (`e322405`) |
| [#15](../../issues/15) | Enhancement | Make the live-site check exact: stamp asset links with the commit ID at build time | 24 Nov 23:29 | open |
| [PR #10](../../pull/10) | Dependabot | ci: bump actions/upload-artifact from 4 to 7 | 24 Nov 23:23 | open |
| [PR #11](../../pull/11) | Dependabot | ci: bump actions/upload-pages-artifact from 3 to 5 | 24 Nov 23:23 | open |
| [PR #12](../../pull/12) | Dependabot | ci: bump actions/deploy-pages from 4 to 5 | 24 Nov 23:23 | open |
| [PR #13](../../pull/13) | Dependabot | ci: bump actions/configure-pages from 5 to 6 | 24 Nov 23:23 | open |
| [PR #14](../../pull/14) | Dependabot | ci: bump actions/checkout from 4 to 7 | 24 Nov 23:23 | open |
