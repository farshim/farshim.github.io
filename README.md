# farshim.github.io

Personal academic site for Pooya Farshim, built with Jekyll and served by GitHub Pages.

Originally a fork of [AcademicPages](https://github.com/academicpages/academicpages.github.io)
(itself a fork of [Minimal Mistakes](https://github.com/mmistakes/minimal-mistakes)).
The theme layer has since been replaced with a hand-written one; no vendored
framework code remains.

## Local development

```sh
bundle install
bundle exec jekyll serve --config _config.yml,_config.dev.yml
```

Then open <http://localhost:4000>.

## Layout of the repository

| Path | Purpose |
|---|---|
| `_pages/` | All site content. One file per page; each declares its own `permalink`. |
| `_layouts/` | `default.html` (page shell) and `page.html` (content + optional sidebar). |
| `_includes/` | `head`, `masthead`, `profile`, `footer`. |
| `_sass/` | `_tokens`, `_base`, `_layout`, `_content`, `_print`. |
| `assets/css/main.scss` | Imports the five partials. The only stylesheet. |
| `_data/navigation.yml` | Main nav. `url` must match the target page's `permalink`. |

There are **no collections**. Every page is written by hand in `_pages/`, so
adding a publication means editing `_pages/research.md` directly. Update the
co-author list at the end of that page as well: the number in parentheses
counts the joint papers.

## Local copies of IACR papers

The publications page keeps its original IACR links and adds an “on-site
pdf” link for each verified PDF under `files/iacr/`. If you add or replace
papers manually, update those links with:

```sh
python3 scripts/sync_iacr_links.py
```

Commit the PDFs and the updated publications page to publish them on GitHub
Pages.

The other directly linked downloads are stored in `files/external/`: the
open-access copy of the functional-encryption paper from the INESC TEC
repository and the three public keys from keys.openpgp.org. Their original
links remain on the site. Refresh the public-key copies if their source keys
change.

arXiv preprints are stored as `files/arxiv/<id>.pdf`. Their on-site link
uses the class `pub__arxiv-copy`, which `sync_iacr_links.py` leaves alone.

## Access for AI agents

`robots.txt` allows all crawlers, AI agents included, to fetch each page and
file. `llms.txt` lists the papers with absolute links to their on-site PDFs.
After adding or changing a paper, run

```sh
python3 scripts/build_paper_index.py
```

It checks that each on-site PDF link in `_pages/` points to a PDF in the
repository and rewrites `llms.txt`. If a link is broken, it lists the link,
exits with status 1 and leaves `llms.txt` unchanged. Commit `llms.txt`
together with the publications page.

## Design system

Tokens live in [`_sass/_tokens.scss`](_sass/_tokens.scss) as CSS custom
properties, so the palette can be changed in one place and is overridden
wholesale for dark mode and for print.

- **Type** — system-font stacks only: a transitional serif for headings and
  titles, a neutral sans for body and UI. No web fonts, so no extra requests
  and no layout shift. Sizes are fluid via `clamp()` rather than stepped at
  breakpoints.
- **Colour** — warm ivory ground (`#faf9f5`) with near-black ink. Every token
  used for text meets WCAG AA in both light and dark themes. Note that the
  clay accent `#d97757` is only 2.96:1 on the ivory ground, so it is reserved
  for decoration (rules, hover borders, underline tints) and never used for
  text; links use `--accent-text` (`#a34f2a`, 5.37:1).
- **Layout** — CSS Grid and Flexbox. Line length is capped by `--measure`
  (~68 characters). The two-column layout collapses to one below `56rem`, and
  the nav becomes a disclosure panel below `40rem`.

## Adding a page

Create a file in `_pages/` with front matter:

```yaml
---
layout: page
title: "Title"
permalink: /some-path/
author_profile: true   # false drops the sidebar and centres the content
mathjax: true          # optional; loads MathJax 3 only on this page
---
```

Then add it to `_data/navigation.yml` if it belongs in the main nav.
