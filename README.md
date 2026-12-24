# Roberto Vallado — CV

Bilingual (EN/FR) CV with one source of truth, `resume.yml`, rendered to both PDFs and a website.

**Live:** [cv.robertovallado.dev](https://cv.robertovallado.dev)

Forked from [lissy93/cv](https://github.com/Lissy93/cv) by Alicia Sykes (MIT).

## How it fits together

```
resume.yml ──┬── lib/generate.py + template.jinja → XeLaTeX → out/Roberto-Vallado-CV-{EN,FR}.pdf
             └── web/ (SvelteKit) reads it at build time → cv.robertovallado.dev
web/src/lib/locales/{en,fr}.json → site-only text (intro, achievements page, contact, how I work, UI labels)
```

French content lives next to the English as `-fr` fields (`personal-statement-fr`, `position-fr`, `highlights-fr`, `text-fr`…). `generate.py --lang fr` swaps them in for the PDF; the site does the same for its FR toggle.

## Where to edit

| What | Where |
|---|---|
| Name, headline, links | `resume.yml` → `basics` |
| Summary, jobs, education, skills, home-page achievements | `resume.yml` (+ `-fr` fields) |
| Intro, achievements page, contact, how I work, UI labels | `web/src/lib/locales/en.json` and `fr.json` |
| PDF layout and colours | `template.jinja`, `tex/resume-format.cls` |
| Site colours | `web/src/styles/variables.scss` |
| Share image / favicon | `make banner` / `make favicon` (re-run after changing the headline) |

The `/achievements` page and the home-page achievements come from different files; update both.

## Local

Needs Python 3.11+, Node 20+ and XeLaTeX (TeX Live or MiKTeX).

```bash
make install    # Python deps
make validate   # check resume.yml against schema.json
make pdf        # both PDFs → out/ and web/static/ (pdf-en / pdf-fr for one)

cd web && npm install && npm run dev
```

The dev server reads `resume.yml` directly, so edits show on refresh.

## Deploy

Pushing to `main` or `dev` runs `.github/workflows/build-site.yml`: it builds both PDFs, builds the static site and publishes it to the `gh-pages` branch, which GitHub Pages serves at the custom domain (`web/static/CNAME`, DNS `CNAME cv → robertovallado.github.io`).

The workflow only triggers on changes to `web/**`, `resume.yml` or the workflow itself. After changing only `template.jinja`, `tex/` or `lib/`, run it by hand from the Actions tab (*Run workflow*).

## License

MIT, see [`LICENSE`](LICENSE).
