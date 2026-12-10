# Scripts

Python utilities for validating canonical career data, building Zola JSON datasets, running the local dev server, and driving the Typst CV pipeline. Run them via `uv run python scripts/<name>.py`.

| Script | Purpose | Usage |
| :--- | :--- | :--- |
| `validate.py` | Validates bilingual parity, schemas, static asset paths, and ID cross-references across `data/career.yaml`, `data/portfolio.yaml`, and all CV profiles under `cv/data/profiles/` (including `applications/`). | `uv run python scripts/validate.py` |
| `build_portfolio_data.py` | Compiles `data/career.yaml` and `data/portfolio.yaml` into `data/generated/{home,projects,certificates}.{en,pt}.json` for Zola's `load_data()`. Pass `--watch` to poll both YAML files and rewrite changed JSON outputs. | `uv run python scripts/build_portfolio_data.py [--watch]` |
| `dev.py` | Unified dev server: builds initial JSON datasets and public PDFs, then runs Tailwind (`--watch`), esbuild (`--watch`), `build_portfolio_data.py --watch`, and `zola serve --extra-watch-path data/generated` with clean process-group teardown. Extra args are forwarded to `zola serve`. | `uv run python scripts/dev.py [--open]` |
| `cv.py` | Typst CV CLI (`typst 0.15.1`). See [cv/README.md](../cv/README.md) for subcommands and workflows. | `uv run python scripts/cv.py <subcommand>` |
| `cv_prompt.py` | Generates a token-lean web-LLM prompt for tailoring CV application profiles (also exposed as `cv.py prompt`). See [cv/README.md](../cv/README.md). | `uv run python scripts/cv_prompt.py [--copy]` |
