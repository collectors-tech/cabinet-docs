# Cloudflare & DNS Setup Checklist — docs.cabinet.directory

> **Status:** Repository built and verified locally. Live Cloudflare deployment and DNS wiring have **not** been executed yet.

## Prerequisites

- Domain `cabinet.directory` added as an active zone in Cloudflare.
- Cloudflare account logged in (via Firefox or `npx wrangler login`).
- Local checkout at `~/projects/collectors-tech/cabinet-docs`.

## Option A — Cloudflare Workers Static Assets (Recommended, matches `wrangler.json`)

1. **Authenticate Wrangler locally (once):**
   ```bash
   cd ~/projects/collectors-tech/cabinet-docs
   npx wrangler login
   ```
2. **Verify compiled output before deploying:**
   ```bash
   python3 scripts/verify-docs.py
   ```
3. **Deploy to `docs.cabinet.directory`:**
   ```bash
   npx wrangler deploy
   ```
   `wrangler.json` declares `routes: [{ "pattern": "docs.cabinet.directory", "custom_domain": true }]`. Cloudflare automatically creates the proxied DNS record and provisions an SSL/TLS certificate for `docs.cabinet.directory`.
   `.assetsignore` ensures `scripts/`, `content/`, `wrangler.json`, and `SETUP-CHECKLIST.md` are never served publicly.

## Option B — Cloudflare Pages (Git-connected)

1. In Cloudflare Dashboard → **Workers & Pages** → **Create** → **Pages** → **Connect to Git**.
2. Select `collectors-tech/cabinet-docs`, production branch `main`.
3. Build command: *(leave empty — static site is pre-compiled and hash-verified in git)*, Build output directory: `.`.
4. Under **Custom domains**, add `docs.cabinet.directory` and accept the automatic CNAME record.

## Option C — GitHub Pages (Fallback, uses `CNAME`)

1. In GitHub → `collectors-tech/cabinet-docs` → **Settings → Pages** → Deploy from branch `main` (`/`).
2. In Cloudflare DNS for `cabinet.directory`, add:
   - `CNAME` `docs` → `collectors-tech.github.io`

## Post-Deploy Verification

- [ ] `https://docs.cabinet.directory/` returns HTTP 200 and renders Cabinet Documentation.
- [ ] `https://docs.cabinet.directory/docs/getting-started/` renders verified PNGs from `/img/desktop-guide/`.
- [ ] `Give feedback on this screenshot` links open `https://feedback.cabinet.directory/p/cabinet/screens?round=...&capture=...&sha256=...` once `cabinet-feedback` is deployed.
- [ ] `https://docs.cabinet.directory/llms.txt`, `/search-index.json`, and `/site-output.json` return HTTP 200.
- [ ] `https://docs.cabinet.directory/wrangler.json` returns HTTP 404 (excluded via `.assetsignore`).
