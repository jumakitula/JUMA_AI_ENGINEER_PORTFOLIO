# Juma Bakari Kitula — AI Agent Engineer & Research Portfolio

Unified static portfolio and scholarly research site deployed on Vercel at `https://jumaportfolio-sigma.vercel.app/`.

## Highlights
- Interactive animated agent execution trace and engineering project cards
- Google Scholar-compatible standalone publication pages with Highwire Press `citation_*` meta tags and Schema.org JSON-LD
- Open-access PDF hosting (`/papers/`), downloadable BibTeX and RIS citations (`/citations/`), `sitemap.xml`, `robots.txt`, and `vercel.json` headers
- Print-to-PDF HTML CV (`/cv/`)
- Zero-build static HTML/CSS/JS with light/dark theme support

## Add a Future Publication
1. Place the searchable text-based PDF in `papers/<slug>.pdf` (under 5 MB, no Type 3 fonts).
2. Add an entry to `data/publications.json`.
3. Rebuild and validate:
   ```bash
   python3 scripts/build_publications.py
   ```
4. Commit and push to `main` — Vercel redeploys automatically.

## Run Locally
```bash
python3 -m http.server 8000
```
