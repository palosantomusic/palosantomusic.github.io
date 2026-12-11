# Palo Santo website

Static GitHub Pages site. No build step except the Spanish pages.

- `index.html`, `our-rhythms.html`, `work.html` and the project pages `work/<slug>/index.html`
  (English) are the source of truth.
- Everything under `es/` is **generated**. After editing any text, markup or
  the `es:{...}` dictionary in an English page, run:

  ```bash
  python3 tools/build_es.py
  ```

  and commit the regenerated `es/` files with the change.
- A new project page needs an entry in `PAGES` in `tools/build_es.py`, a card in `work.html`
  and two URLs (EN + ES) in `sitemap.xml`.
- Every visible string needs a `data-i18n` key with EN and ES entries in that page's `T` dictionary.
- Design rules live in `DESIGN.md`. The design skills are in `.claude/skills/`.
