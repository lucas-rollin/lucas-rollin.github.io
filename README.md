# Lucas Rollin Ferreira · Portfolio & Curriculum Vitae

The personal portfolio, resume website, and Typst CV pipeline of **Lucas Rollin Ferreira** (Full-Stack Developer, Data Analyst and Civil Engineer), accessible at [lucas-rollin.github.io](https://lucas-rollin.github.io/).

## Architecture & Single Source of Truth

- **Canonical Data (`data/`):**
  - `data/career.yaml`: Single bilingual master dataset (`en`, `pt-BR`) for experience, projects, education, certificates, skills, and public contact links.
  - `data/portfolio.yaml`: Portfolio-only presentation metadata (about paragraphs, image galleries, institution logos, archive ordering) keyed by the same canonical IDs.
  - `scripts/validate.py` validates bilingual parity, schema rules, static image assets, and ID cross-references across `career.yaml`, `portfolio.yaml`, and all CV profiles.
  - `scripts/build_portfolio_data.py` compiles `data/generated/*.json` (gitignored) consumed by Zola templates via `load_data()`.
- **Curriculum Vitae (`cv/`):**
  - Built with [Typst](https://typst.app/) (`0.15.1`), pinned `LiberationSans` fonts, and role profiles under `cv/data/profiles/` (`general`, `swe`, `civil`, `data`).
  - Public PDFs (`static/pdf/resume.pdf` and `static/pdf/curriculo.pdf`) are generated automatically from `cv/data/profiles/general.yaml` during build/deploy and are gitignored.
  - Tailored application profiles under `cv/data/profiles/applications/*.yaml` are gitignored so job applications stay local/private.
- **Static Site (`content/`, `templates/`, `static/`):**
  - [Zola](https://www.getzola.org/) (`>= 0.23.6`) with Tera v2 templates, [Tailwind CSS v4](https://tailwindcss.com/) + [DaisyUI v5](https://daisyui.com/), and [Alpine.js v3](https://alpinejs.dev/) bundled via [esbuild](https://esbuild.github.io/).

## Project Structure

```text
.
├── .github/workflows/
│   ├── ci.yml                    # Validation, CV 1-page/text checks, linters & Zola check
│   └── deploy.yml                # Automated GitHub Pages build & deploy (on portfolio/general changes)
├── .vscode/                      # Tinymist font/root config & YAML schema bindings
├── content/                      # Zola routes & long-form Markdown articles
├── cv/                           # Typst CV template, fonts, profiles & justfile
├── data/
│   ├── career.yaml               # Canonical bilingual career pool
│   ├── portfolio.yaml            # Portfolio media, layout & archive config
│   └── generated/                # Build-time JSON datasets for Zola (gitignored)
├── schemas/                      # JSON schemas for career.yaml & portfolio.yaml
├── scripts/
│   ├── validate.py               # Unified data + profile + asset validator
│   └── build_portfolio_data.py   # Zola JSON generator
├── static/                       # CSS, JS, images, and PDFs (resume/curriculo generated)
├── templates/                    # Tera v2 HTML templates
├── package.json                  # Node/npm build & check scripts
├── pyproject.toml                # uv Python dependencies & djlint config
└── zola.toml                     # Zola configuration & i18n dictionaries
```

## Development

### Prerequisites

- [Zola](https://www.getzola.org/documentation/getting-started/installation/) (`>= 0.23.6`)
- [Typst CLI](https://typst.app/) (`0.15.1`)
- [just](https://just.systems/) (`>= 1.59`) & `poppler-utils` (`pdftotext`, for CV checks)
- [Node.js](https://nodejs.org/) (`>= 22`) & `npm`
- [uv](https://docs.astral.sh/uv/)

### Installation

```bash
git clone https://github.com/lucas-rollin/lucas-rollin.github.io.git
cd lucas-rollin.github.io
npm install
uv sync
```

### Commands Overview

| Task | Command |
| :--- | :--- |
| **Validate Data & Profiles** | `uv run python scripts/validate.py` |
| **Build Public Portfolio PDFs** | `npm run build:pdf` |
| **Build & Verify All CVs** | `just -f cv/justfile text-check` |
| **Start Dev Server** | `npm run watch` |
| **Production Build** | `npm run build:site` |
| **Run All CI Checks** | `npm run check` |

### Tailored Application Profiles

Place company-specific vacancy profiles under `cv/data/profiles/applications/<company>.yaml` (gitignored) and compile with `just -f cv/justfile apply <company> en`.
