# Dinh-Hieu Tran — academic website

A responsive, dependency-free static academic portfolio for GitHub Pages. No build service, database, external fonts or JavaScript frameworks are required.

## Preview
Open `index.html` in a browser, or start a local server from this directory:

```bash
python -m http.server 8000
```

Open http://localhost:8000. The public CV is at `cv.html`.

## Deploy on GitHub Pages
1. The target owner is the GitHub Organization `dinhhieutran`, managed by the existing personal account `trandinhhieu1989`. The site URL is `https://dinhhieutran.github.io/`.
2. The public website repository is `dinhhieutran/dinhhieutran.github.io`.
3. Put the **contents** of this folder in the repository root; do not put the entire folder inside another folder. Keep `.nojekyll`.
4. Commit to `main`. Go to Settings → Pages → Build and deployment → Deploy from a branch → `main` / `(root)` → Save.
5. Check the Pages deployment in Actions, then open the resulting URL. No custom GitHub Actions workflow is necessary for this static implementation.

GitHub docs: https://docs.github.com/en/pages/quickstart

## Maintenance
- `index.html`: homepage copy, project cards, teaching, experience and services.
- `cv.html`: print-friendly, intentionally abridged public CV. Review before publishing.
- `publications.tsv`: publication metadata, one row per item separated by pipes: year, journal/conference, selected yes/no, published/accepted, title, authors, venue, DOI (optional).
- After editing the TSV, run `python update_publications.py`. The generated list is static HTML so it works without JavaScript and is indexable by search engines.
- `styles.css`: responsive layout and light/dark theme.
- `script.js`: mobile navigation, persistent color theme, local publication search and filters, CV printing.
- `assets/profile.jpg`: public GitHub portrait; replace with a current professional headshot if desired.
- `assets/satellite.jpg`: NASA Aqua mission image (https://science.nasa.gov/mission/aqua/). Illustrative; not part of the author's results.
- `assets/tower.jpg`: Nikolai Twin, CellTower.jpg, CC0 (https://commons.wikimedia.org/wiki/File:CellTower.jpg).
- `assets/emit.jpg`: NASA/JPL-Caltech EMIT mineral mapping illustration (https://www.jpl.nasa.gov/news/nasa-dust-detective-delivers-first-maps-from-space-for-climate-science/). Illustrative; not the author's segmentation results.
- `assets/favicon.png`: DT monogram.

## Publication/readiness notes
The 46 entries are drawn from the revised CV dated 25 December 2026 and the old public website; accepted works are distinguished from published works. Some bibliographic metadata is abbreviated, and links without known DOIs lead to an exact-title Scholar search rather than a claimed article landing page. Check all records against publisher pages before launch. The site does not include unpublished quantitative project results, personal mobile phone numbers or referee details. Review current affiliation and all publication statuses before making the site public. No repository has been created or pushed by this draft.
