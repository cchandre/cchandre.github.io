# Cristel Chandre — Personal Academic Website

[![Deploy site](https://github.com/cchandre/cchandre.github.io/actions/workflows/deploy.yml/badge.svg)](https://github.com/cchandre/cchandre.github.io/actions/workflows/deploy.yml)
[![Sync HAL & GitHub](https://github.com/cchandre/cchandre.github.io/actions/workflows/sync-content.yml/badge.svg)](https://github.com/cchandre/cchandre.github.io/actions/workflows/sync-content.yml)

Source repository for the personal academic website of **Cristel Chandre** (Research Professor / *Directeur de Recherche* at CNRS, [Institut de Mathématiques de Marseille — I2M](https://www.i2m.univ-amu.fr)), built with [Jekyll](https://jekyllrb.com/) and [al-folio](https://github.com/alshedivat/al-folio) (v1.x) and hosted on GitHub Pages at **[cristel.chandre.fr](https://cristel.chandre.fr/)**.

---

## Site Structure

| Section | Page | Data / Source |
| --- | --- | --- |
| **About** | `_pages/about.md`, `_layouts/about.liquid` | `_data/socials.yml`, 4 most recent publications from `_bibliography/papers.bib` |
| **CV** | `_pages/cv.md` | `_data/cv.yml` (includes Print / Save PDF view) |
| **Research** | `_pages/research.md` | `_data/research_highlights.yml`, `assets/img/highlights/` |
| **Publications** | `_pages/publications.md` | `_bibliography/papers.bib` (HAL sync + `_bibliography/manual_entries.bib`), `_data/venues.yml` |
| **Software** | `_pages/repositories.md` | `_data/software.yml`, `assets/img/software/` |
| **Notebooks** | `_pages/notebook_articles.md` | Interactive Chirikov Standard Map explorer & notebook article references |
| **Press** | `_pages/press_review.md` | `_data/press.yml` (categorized readings with filters) |

### Styling
- Custom minimalist styling with PyPOLAR orange (`#FF7F4F`) lives in `_sass/_themes.scss` and `_sass/_custom.scss`, imported by `assets/css/main.scss`.
- When editing `_sass/_custom.scss`, bump the revision comment in `assets/css/main.scss` so `jekyll-cache-bust` generates a new stylesheet hash automatically.

---

## Updating Content

### In-page Admin Tools (Research Highlights & Press)
Research Highlights and Press items can be added, edited, or removed directly from the live website using a fine-grained GitHub Personal Access Token (`Contents: Read & write` on `cchandre/cchandre.github.io`), autofilled via macOS Keychain / Touch ID:

- Press **`Shift + A`**, click the discreet lock icon at the bottom-right of the Research or Press page, or append `?admin=1` (Manage mode) / `?admin=add` (Add modal) to the URL.
- Use **Auto-fill** inside the Add/Edit modal to populate fields from a DOI via Crossref.
- Changes commit directly to `_data/research_highlights.yml` or `_data/press.yml` and trigger automatic redeployment (~1–2 min).

### Automated Monthly Synchronization
The workflow `.github/workflows/sync-content.yml` runs on the **1st of each month at 03:00 UTC** (and can be run manually from GitHub Actions):
- `scripts/sync_hal.py` refreshes `_bibliography/papers.bib` from the HAL API while preserving pre-2003 entries from `_bibliography/manual_entries.bib`.
- `scripts/sync_github_repos.py` refreshes `_data/software.yml` (stars, descriptions, and new public repositories) from the GitHub API.
- If either file changes, the workflow commits the updates and triggers `.github/workflows/deploy.yml` to rebuild and publish to `gh-pages`.

---

## Deployment

Pushes to the `main` branch automatically build the site via `.github/workflows/deploy.yml` (Ruby 3.3, Jekyll, PurgeCSS) and publish the static output to the `gh-pages` branch (`cristel.chandre.fr`).

---

## License & Credits

Built on [al-folio](https://github.com/alshedivat/al-folio) (MIT License). See [LICENSE](LICENSE) for details.
