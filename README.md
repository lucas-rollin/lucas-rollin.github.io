# Lucas Rollin Ferreira · Portfolio & Curriculum Vitae

The personal portfolio, resume website, and Typst CV pipeline of **Lucas Rollin Ferreira** (Full-Stack Developer, Data Analyst and Civil Engineer), accessible at [lucas-rollin.github.io](https://lucas-rollin.github.io/).

## Architecture & Single Source of Truth

- **Canonical Data (`data/`):**
  - `data/career.yaml`: Single bilingual master dataset (`en`, `pt-BR`) for experience, projects, education, certificates, skills, and public contact links.
  - `data/portfolio.yaml`: Portfolio-only presentation metadata (about paragraphs, image galleries, institution logos, archive ordering) keyed by the same canonical IDs.
  - `scripts/validate.py` and `scripts/build_portfolio_data.py` validate schemas/assets/IDs and compile `data/generated/*.json` (gitignored) consumed by Zola templates via `load_data()` (see [scripts/README.md](scripts/README.md)).
- **Curriculum Vitae (`cv/`):**
  - Built with [Typst](https://typst.app/) (`0.15.1`), pinned `LiberationSans` fonts, and role profiles under `data/profiles/` (`general`, `swe`, `civil`, `data`); see [cv/README.md](cv/README.md) for authoring and compilation commands.
  - Public PDFs (`static/pdf/resume.pdf` and `static/pdf/curriculo.pdf`) are generated automatically from `data/profiles/general.yaml` during build/deploy and are gitignored.
  - Tailored application profiles under `data/profiles/applications/*.yaml` are gitignored so job applications stay local/private.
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
├── cv/                           # Typst CV template, fonts & schemas (see cv/README.md)
├── data/
│   ├── career.yaml               # Canonical bilingual career pool
│   ├── portfolio.yaml            # Portfolio media, layout & archive config
│   ├── profiles/                 # Role CV profiles & local applications/
│   └── generated/                # Build-time JSON datasets for Zola (gitignored)
├── schemas/                      # JSON schemas for career.yaml & portfolio.yaml
├── scripts/                      # Python build, validation, CV & dev tools (see scripts/README.md)
├── static/                       # CSS, JS, images, and PDFs (resume/curriculo generated)
├── templates/                    # Tera v2 HTML templates
├── package.json                  # Node/npm build & check scripts
├── pyproject.toml                # uv Python dependencies & djlint config
└── zola.toml                     # Zola configuration & i18n dictionaries
```

## Development

### Prerequisites

- [Zola](https://www.getzola.org/documentation/getting-started/installation/) (`>= 0.23.6`)
- [Typst CLI](https://typst.app/) (`0.15.1`) & `poppler-utils` (`pdftotext`, for CV checks)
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
| **Start Dev Server** | `npm run watch` |
| **Production Build** | `npm run build` |
| **Run All CI Checks** | `npm run check` |

- **CV commands & tailoring:** see [cv/README.md](cv/README.md)
- **Individual Python scripts:** see [scripts/README.md](scripts/README.md)

### Portfolio Data & Live Reload

Zola templates load compiled datasets from `data/generated/*.json` via `load_data()` rather than reading `data/*.yaml` directly. Always use `npm run watch` (instead of bare `zola serve`) during development: it builds `data/generated/*.json` and public PDFs first, then runs Tailwind, esbuild, `build_portfolio_data.py --watch`, and `zola serve --extra-watch-path data/generated` together so edits to `data/career.yaml` or `data/portfolio.yaml` automatically regenerate JSON and trigger a Zola reload. Extra flags after `--` are forwarded to `zola serve` (for example, `npm run watch -- --open`).
