# petehazzard.com — Cutover Checklist (Astro → AWS Amplify)

Build verified 2026-12-13: `npm run build` → **181 pages built** (180 archived URLs + `/home-page` redirect stub). Artifact: `dist-artifact.tar.gz`, SHA-256 `31ae3b50211ab6b3e9436160f748ed6ad04898e4239133840867e944e54f749d` (rebuilt 2026-12-13 after the image self-hosting pass below; dist now 19 MB incl. 18 MB of self-hosted images).

---

## ✅ DONE 2026-12-13 (repo + staging deploy, Happy)

- **GitHub repo created:** https://github.com/dennisyu/petehazzard.com (public, under `dennisyu` — the same account/pattern as `dennisyu/lukassantosuosso.com` and `dennisyu/nicksantosuosso.com`, the fleet's most recent live client sites). `main` = Astro source (307 files, commit `3fccc2d7ca2ff202a6eb86bfc353e4630a1d7989`); `gh-pages` = built `dist/` (464 files, commit `10d367730cf21381e36992b84bf333e7240144db`). Pushed via the GitHub Git Data API using the fleet `custom.github` credential (no `gh` CLI login / no SSH key exists on the Happy VM). Excludes honored: `node_modules/`, `dist/` (on main), `dist-artifact.tar.gz` via new `.gitignore`. Added: `amplify.yml` (build `npm ci` → `npm run build`, artifact `dist`) and `.github/workflows/deploy-pages.yml` (Astro → Pages on push to main).
- **Sitemap added:** `@astrojs/sitemap` installed and wired into `astro.config.mjs`; build now emits `/sitemap-index.xml` + `/sitemap-0.xml`. Rebuilt artifact: `dist-artifact.tar.gz` SHA-256 `ea83e8494a95c90b89920b18e7c48de3442756d2150704a7308a260892e5411c` (15 MB). Build still 181 pages, zero Squarespace CDN references in `dist/`.
- **Deploy rail determination (checked against live evidence, not just PROCESS.md):** the protected **AWS Amplify writer rail is NOT live for any fleet site** (`~/workspace/astro-migration/MAP.md`: "the protected production Amplify writer is NOT live and NO site has completed an Astro production migration"; 0 fleet sites on Astro) and **cannot be executed from the Happy VM** — verified 2026-12-13: no AWS CLI installed, no `~/.aws/` credentials. The **interim guarded SSM publisher is Codex-only** (David Carroll STATUS-2026-11-08: "Happy holds no SSM rail on this VM"; that deploy stalled on seat capacity and thedavidcarroll.com was never deployed). The rail that has actually shipped recent client sites is **GitHub Pages under `dennisyu`** (Lukas/Nick sites, live Dec 11, 2026, Pages legacy build, CNAME to custom domain). Pete's staging therefore uses GitHub Pages; production can still move to Amplify later using `amplify.yml` once the Amplify rail/creds exist — the repo and build are rail-agnostic.
- **Staging LIVE:** https://dennisyu.github.io/petehazzard.com/ (GitHub Pages, source = `gh-pages` branch root, build status `built`, HTTPS enforced). Verified anonymously 2026-12-13 ~19:14 PT:
  | Route | Status | Title |
  |---|---|---|
  | `/` | 200 | Pete Hazzard \| Leadership Speaker, Author, Conductor |
  | `/about-me/` | 200 | About Pete Hazzard \| Conductor and Fine Arts Leader |
  | `/blog/` | 200 | Leadership Wired Blog |
  | `/blog/adaptability-in-leadership-be-a-buddy-not-a-cousin-eddie/` | 200 | Adaptability in Leadership: Be a Buddy, Not a Cousin Eddie |
  | `/music/` | 200 | Music |
  | `/music/p/a-prelude-to-christmas-joy/` | 200 | A Prelude to Christmas Joy! |
  | `/speaker/` | 200 | Leadership Keynotes and Training |
  | `/home-page/` | 200 | Redirect stub — meta-refresh `0;url=/`, canonical `https://www.petehazzard.com/` (correct at production root) |
  | `/images/2-0ef7cc5c3c.png` (sample of 280 self-hosted images) | 200 | — |
  | `/sitemap-index.xml` | 200 | — |
  **Staging-only caveat:** the site uses root-absolute paths (`/images/…`, `/about-me/…`) by design for `petehazzard.com`. Under the `dennisyu.github.io/petehazzard.com/` subpath those in-page links/images resolve to the `github.io` root and will not load in a browser on staging, even though every page and image file itself returns 200 at its staged path (verified above). This resolves automatically when served from the domain root (custom domain or Amplify). Do not "fix" this by adding a base path — that would break production URLs.

## 📋 PREPARED — custom-domain DNS (do NOT apply until the DNS step is run by the Squarespace lane)

Record the full current Squarespace DNS zone FIRST (Blocker 3 below) and preserve every MX/TXT record exactly. Then, depending on the production host chosen:

**Option A — GitHub Pages (the rail staging already uses; matches Lukas/Nick):**
- Apex `petehazzard.com`: `A 185.199.108.153`, `A 185.199.109.153`, `A 185.199.110.153`, `A 185.199.111.153`; `AAAA 2606:50c0:8000::153`, `AAAA 2606:50c0:8001::153`, `AAAA 2606:50c0:8002::153`, `AAAA 2606:50c0:8003::153`
- `www`: `CNAME www → dennisyu.github.io`
- Repo side (already prepared): add a `CNAME` file containing `petehazzard.com` to the `gh-pages` branch root (or set the custom domain in repo Settings → Pages) in the same window as the DNS change; GitHub then provisions the TLS certificate automatically.

**Option B — AWS Amplify (fleet target pattern, when the Amplify rail exists):**
- Create the Amplify app from this repo (`amplify.yml` is in place), add domains `petehazzard.com` + `www.petehazzard.com`; Amplify issues per-domain values at that moment — paste exactly what it shows:
  - Domain-validation `CNAME` (name/value generated by Amplify, form `_xxxxxxxx.petehazzard.com → _yyyyyyyy.acm-validations.aws.`)
  - `www`: `CNAME www → <branch>.<app-id>.amplifyapp.com` (target shown in Amplify console)
  - Apex: Amplify provides an `ANAME/ALIAS` target (`<app-id>.amplifyapp.com`); Squarespace DNS has no ALIAS at apex, so either use the A-record IP Amplify displays during domain setup or keep the apex on GitHub Pages (Option A) — decide at cutover, do not improvise.

## 📋 PREPARED — Search Console + GA4 (Dennis's Dec 13 standing rule; NOT yet created)

Could not be completed from this VM without a Dennis login: creating a Search Console property / GA4 property under the fleet Google account (668sierra@gmail.com) requires an interactive Google sign-in (the brothers' sites were done in Dennis's signed-in Chrome session); no Search Console / Analytics API credential is available to this agent. Prepared steps, in order, for whoever runs it in that session:
1. GA4: analytics.google.com → Admin → Create property "Pete Hazzard" (petehazzard.com, US timezone) → Web stream `https://www.petehazzard.com` → copy the `G-…` measurement ID → send it to the site lane, who adds the gtag snippet to `src/layouts/Base.astro` `<head>`, rebuilds, redeploys, and verifies the tag fires on the live homepage. (No tag is installed yet — no measurement ID exists.)
2. Search Console: search.google.com/search-console → Add property → Domain `petehazzard.com` → verify via the DNS TXT record Google issues (add it in Squarespace Domains → DNS alongside the cutover records; do not remove other TXT records) → submit sitemap `https://www.petehazzard.com/sitemap-index.xml` (now generated by the build) → request indexing for `/`, `/about-me/`, `/speaker/`, `/music/`, `/blog/`.

Fleet pattern used (not invented): **Astro + AWS Amplify** per `~/workspace/astro-migration/PROCESS.md` §3 — content in the site's own GitHub repo, one checksummed artifact, protected deploy rail; local example checked: `~/workspace/david-carroll-astro` (astro ^5.13.5, `site`, `trailingSlash: 'always'`, directory build format — this site mirrors it).

## ⚠️ Blockers before Squarespace is cancelled (site goes dark / breaks if skipped)
1. ~~**Download all images off the Squarespace CDN.**~~ **DONE 2026-12-13 (image self-hosting pass).** Collected every unique image URL from the archive's `*.images.txt` files (3,687 lines) plus `img src`/`srcset`/`og:image` references in the archived raw HTML: 1,076 raw URL variants → **280 canonical assets** (279 Squarespace CDN + 1 Amazon book-cover hero). **All 280 downloaded OK (HTTP 200, 17.7 MB total, zero failures)** into `public/images/` with hash-suffixed collision-safe filenames; manifest at `scripts/image-manifest.json` (source URL → local path, status, bytes, source pages), lookup at `scripts/image-map.json`. `scripts/generate.py` now rewrites hero references to the local `/images/…` paths. Verified: `npm run build` → 181 pages; `grep -r "images.squarespace-cdn.com" dist/` = **0**, `static1.squarespace.com` = **0**, no missing local image files. The site no longer depends on the Squarespace CDN, so cancelling the website plan will not break its images.
2. **Replace the form handler placeholder.** `/speaker/` form posts to `https://formspree.io/f/REPLACE_ME` — no handler existed in the archive or fleet notes. Create a real Formspree form (or AWS Lambda + SES handler), insert the ID, submit a live test, confirm receipt.
3. **Record the full current DNS zone first** (screenshot/export from Squarespace Domains): A, CNAME, MX, TXT. If Pete uses Google Workspace / any email on this domain, MX + SPF/DKIM/DMARC records must be recreated exactly — losing them breaks his email, not just the website.
4. **Refund clock:** Squarespace invoice #261878379, **$352.85 paid Dec 7, 2026** (Dec 7, 2026–Dec 7, 2027; separate $20 domain renewal already paid). Website-plan refund windows after renewal are typically short — verify Squarespace's renewal-refund policy as written in their terms and file the refund request **immediately after cutover is verified live**, do not let the window lapse while staging drags.

## Steps, in order (updated 2026-12-13)
1. ~~Create the site's own GitHub repo (fleet pattern), push `astro-site/`~~ **DONE 2026-12-13** — https://github.com/dennisyu/petehazzard.com (`main` = source, `gh-pages` = built site; see DONE section above).
2. ~~Deploy to a reachable staging URL and verify~~ **DONE 2026-12-13** — GitHub Pages staging live and verified (table above). Amplify app creation remains **blocked**: no AWS access from the fleet agent VM and the protected Amplify writer rail is not live for any site (see rail determination above). If Amplify is still wanted for production, a seat with fleet AWS access creates the app from this repo (`amplify.yml` is ready); otherwise production = GitHub Pages custom domain (Option A above), which is the rail the fleet's live client sites already use.
3. Add custom domain `petehazzard.com` + `www.petehazzard.com` on the chosen host; exact DNS records are **prepared above** (Option A paste-ready; Option B values are issued by Amplify at domain-add time).
4. In Squarespace **Domains → DNS** (Pete's Squarespace admin login — Administrator access was verified Nov 9, 2026): point apex + www per the prepared records, recreating/preserving all MX/TXT records from step 3 of Blockers. **DNS-only point first — do NOT transfer the domain registrar as part of cutover** (registrar transfer locks and adds risk; the $20 domain renewal is already paid through Dec 2027, so transfer can be a separate, later, calm decision). **⚠️ FORM HANDLER STILL OPEN:** `/speaker/` still posts to the placeholder `https://formspree.io/f/REPLACE_ME` (Blocker 2) — create the real form endpoint, insert the ID, rebuild + redeploy, and pass a live test BEFORE or in the same window as the DNS point, or the live site's only lead route will silently fail.
5. Wait for certificate issuance + DNS propagation; verify at the destination (PROCESS.md rule): anonymous fetch of `https://www.petehazzard.com/`, `/blog/`, a blog post, `/music/`, a music product, `/speaker/` — all 200, correct content, images loading from local `/images/` paths at the domain root, and `/home-page/` redirecting to `/`.
6. Submit a test speaking inquiry through the live form and confirm delivery.
7. Per Dennis's Dec 13, 2026 standing rule: create/verify the Google Search Console property, submit the sitemap (`/sitemap-index.xml` — `@astrojs/sitemap` now installed and generating it), and install a GA4 tag on every page — **prepared step-by-step above** (needs a fleet Google sign-in session; no GA4 property exists for Pete yet).
8. Observation window: keep the Squarespace site plan **active and untouched** for at least several days after DNS verifies (rollback = revert the DNS records to the saved Squarespace values from Blocker step 3).
9. Only after the observation window: cancel the Squarespace **website** plan (not the domain registration) and file the refund request for invoice #261878379 ($352.85), citing the Dec 7, 2026 renewal and that the site has migrated off Squarespace. Keep the domain at Squarespace (paid to Dec 2027) unless a separate registrar-transfer decision is made.
10. Update the goal record / fleet registry row for petehazzard.com to Astro + Amplify with the live-verification receipt.

## Known content gaps vs. the archive
- Body images inside blog posts/pages were not separately extracted (archive design: hero/social image per post + image references inside the raw archived HTML). Pages render full text; all in-body image URLs found in the archived HTML were downloaded in the Blocker 1 pass (they are in `public/images/` + the manifest), but wiring them back into post bodies still needs HTML-body extraction for full visual parity — a polish item, not a cutover blocker, since the binaries are now safely self-hosted.
- Music pages are informational rebuilds: price / "Sold Out" / publisher text is preserved, but Squarespace Commerce checkout is **not** rebuilt (most works direct buyers to the publisher, e.g. Hal Leonard). No Stripe/workbook-ad funnel is included — that work was unfinished on Squarespace too (per the Dec 12 status email).
- Blog tag pages reproduce the archived tag-index text; the original tag URLs contain combined hashtag strings (kept verbatim for URL parity).
- Hash-style and template-style blog slugs (7 + 2 noted in INVENTORY.md) were kept verbatim so no existing links break; clean slugs + redirects are a post-cutover improvement, not a cutover change.
- Dates/bylines were stripped in text cleaning for most posts (the archive `.txt` carries only "May 9"-style partial dates); the Squarespace WordPress-format export XML in `hidden_files/` (251 items) is the source to restore full publish dates in a polish pass.
