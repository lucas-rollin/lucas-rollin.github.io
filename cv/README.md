# Curriculum Vitae (Typst Pipeline)

Single-column, strictly one-page curriculum vitae built with [Typst](https://typst.app/) (`0.15+`) reading directly from the repository's shared bilingual dataset ([`../data/career.yaml`](../data/career.yaml)).

## Structure

- `data/profiles/`: Reusable role tracks (`general.yaml`, `swe.yaml`, `civil.yaml`, `data.yaml`) and gitignored local `applications/` profiles.
- `fonts/`: Pinned `LiberationSans-*.ttf` fonts.
- `schemas/profile.schema.json`: JSON schema for profile YAML files.
- `src/cv.typ`: Single-column Typst layout with 1-page overflow check.
- `dist/`: Gitignored local PDF builds.

## Usage

Run from the repository root (`just -f cv/justfile ...`) or inside `cv/`:

```bash
just -f cv/justfile validate      # Validate career.yaml, portfolio.yaml, and all profiles
just -f cv/justfile prompt en     # Print compact web-LLM prompt for tailoring an application
just -f cv/justfile apply acme en # Compile cv/data/profiles/applications/acme.yaml
just -f cv/justfile build         # Compile all role/general tracks into cv/dist/
just -f cv/justfile public        # Compile static/pdf/{resume,curriculo}.pdf
just -f cv/justfile text-check    # Build all variants and verify text and accents
just -f cv/justfile watch         # Live preview with overflow banner (strict=false)
```
