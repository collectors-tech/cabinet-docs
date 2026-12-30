# cabinet-docs

Public documentation site for **Cabinet** hosted at **`https://docs.cabinet.directory`**, mirroring `sambafied/sambafied-docs`.

## Structure

- `index.html`, `404.html`, `docs/*/index.html`, `search/index.html` — Compiled static site
- `img/desktop-guide/*.png` — SHA-256-verified Linux UI captures from approved visual review rounds
- `site-output.json` — Schema v1 manifest with SHA-256 hashes of every compiled static file
- `llms.txt`, `llms-full.txt`, `search-index.json`, `sitemap.xml`, `robots.txt` — Discovery and search artifacts
- `content/docs/*.md` & `content/illustrations.json` — Local Markdown sources and capture slot provenance
- `scripts/build-site.py` — Zero-dependency Python 3 static site compiler
- `scripts/verify-docs.py` — Verifies `site-output.json` hashes, internal links, PNG SHA-256s, and `feedback.cabinet.directory` deep links
- `scripts/sync-from-cabinet.sh` — Refreshes approved screenshots from a local capture round (with `--reviewed-manifest-sha256` gate), rebuilds, and verifies
- `wrangler.json` — Cloudflare Workers Static Assets config for `docs.cabinet.directory`
- `SETUP-CHECKLIST.md` — Step-by-step Cloudflare DNS & deployment checklist

## Local build & verification (Linux)

```bash
python3 scripts/build-site.py
python3 scripts/verify-docs.py
```

To refresh approved screenshots from a verified local capture round:

```bash
# Step 1: Print and inspect manifest SHA-256
./scripts/sync-from-cabinet.sh --captures ../cabinet/visual-review-rounds/<round>/bundle

# Step 2: Apply after human review, rebuild, and verify
./scripts/sync-from-cabinet.sh --captures ../cabinet/visual-review-rounds/<round>/bundle --reviewed-manifest-sha256 <printed-sha256>
```
