# Palo Santo website

Static GitHub Pages site. No build step except the Spanish and German pages.

- `index.html`, `our-rhythms.html`, `projects.html` and the project pages `projects/<slug>/index.html`
  (English) are the source of truth.
- Everything under `es/` and `de/` is **generated**. After editing any text, markup or
  the `es:{...}` / `de:{...}` dictionaries in an English page, run:

  ```bash
  python3 tools/build_es.py
  ```

  and commit the regenerated `es/` and `de/` files with the change.
- A new project page needs an entry in `PAGES` in `tools/build_es.py` (with `es` and `de` meta),
  a card in `projects.html`, the `#lang-sw` switcher and three URLs (EN + ES + DE) in `sitemap.xml`.
- Every visible string needs a `data-i18n` key with EN, ES and DE entries in that page's `T` dictionary.
- Design rules live in `DESIGN.md`. The design skills are in `.claude/skills/`.
- Old `/work/` URLs redirect to `/projects/` through small pages written by the build
  (`REDIRECTS` in `tools/build_es.py`). If a page ever moves again, add its old path there.
- `press-kit/` is a hidden page for organisers and press (bios in EN/ES/DE, photos, logo). It is
  `noindex`, left out of `sitemap.xml` and must not be linked from any page. It is not generated.
