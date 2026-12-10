# Curriculum Vitae (Typst Pipeline)

Single-column, strictly one-page curriculum vitae built with [Typst](https://typst.app/) (`0.15+`) reading directly from the repository's shared bilingual dataset ([`../data/career.yaml`](../data/career.yaml)).

## Structure

- `data/profiles/`: Reusable role tracks (`general.yaml`, `swe.yaml`, `civil.yaml`, `data.yaml`) and gitignored local `applications/` profiles.
- `fonts/`: Pinned `LiberationSans-*.ttf` fonts.
- `schemas/profile.schema.json`: JSON schema for profile YAML files.
- `src/cv.typ`: Single-column Typst layout with 1-page overflow check.
- `dist/`: Gitignored local PDF builds.

## Usage

Run from the repository root (`uv run python scripts/cv.py ...`):

```bash
uv run python scripts/cv.py validate              # Validate career.yaml, portfolio.yaml, and all profiles
uv run python scripts/cv.py prompt --lang en      # Print web-LLM prompt for tailoring (also --paper, --spec, --copy)
uv run python scripts/cv.py apply acme en         # Compile cv/data/profiles/applications/acme.yaml
uv run python scripts/cv.py build                 # Compile all role/general tracks into cv/dist/
uv run python scripts/cv.py build-applications    # Compile all profiles under cv/data/profiles/applications/
uv run python scripts/cv.py public                # Compile static/pdf/{resume,curriculo}.pdf
uv run python scripts/cv.py text-check            # Build all variants and verify text and accents
uv run python scripts/cv.py watch                 # Live preview with overflow banner (strict=false)
uv run python scripts/cv.py clean                 # Remove generated PDFs in cv/dist/ and static/pdf/
```
