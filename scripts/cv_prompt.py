#!/usr/bin/env python3
"""Generate a token-lean web-LLM prompt for creating tailored CV application profiles."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
CAREER_PATH = ROOT / "data" / "career.yaml"
SUPPORTED_LANGS = ("en", "pt-BR")
VALID_PAPERS = ("a4", "letter")


def load_yaml(path: Path) -> Any:
    """Load a YAML file using SafeLoader."""
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def resolve(val: Any, lang: str) -> Any:
    """Resolve a localized {en, pt-BR} mapping or return the scalar/list."""
    if isinstance(val, dict) and ("en" in val or "pt-BR" in val):
        return val[lang]
    return val


def format_dates(dates: list[Any], lang: str) -> str:
    """Format [start, end] career dates for compact prompt display."""
    present = "Present" if lang == "en" else "Atual"
    start = present if str(dates[0]) == "present" else str(dates[0])
    end = present if str(dates[1]) == "present" else str(dates[1])
    return f"{start}..{end}"


def format_career_pool(career: dict[str, Any], lang: str) -> str:
    """Render a compact, single-language catalog of valid IDs and text from data/career.yaml."""
    lines: list[str] = ["EXPERIENCE:"]
    for exp in career["experience"]:
        role = resolve(exp["role"], lang)
        company = resolve(exp.get("short_company", exp["company"]), lang)
        dates = format_dates(exp["dates"], lang)
        lines.append(f"- {exp['id']} ({role} @ {company}, {dates})")
        for bullet in exp["highlights"]:
            lines.append(f"    * {bullet['id']}: {resolve(bullet['text'], lang)}")

    lines.append("\nPROJECTS:")
    for proj in career["projects"]:
        stack = resolve(proj.get("stack", []), lang)
        stack_str = ", ".join(stack) if isinstance(stack, list) else str(stack)
        lines.append(
            f"- {proj['id']}: {resolve(proj['name'], lang)} | stack=[{stack_str}] | {resolve(proj['description'], lang)}"
        )

    lines.append("\nEDUCATION:")
    for edu in career["education"]:
        lines.append(f"- {edu['id']}: {resolve(edu['degree'], lang)}")

    lines.append("\nSKILLS:")
    for skill in career["skills"]:
        lines.append(f"- {skill['id']}: {resolve(skill['category'], lang)} -> {resolve(skill['items'], lang)}")

    return "\n".join(lines)


def build_prompt(career: dict[str, Any], lang: str, paper: str, job_spec: str) -> str:
    """Assemble the complete prompt text for pasting into a web LLM."""
    pool = format_career_pool(career, lang)
    paper_line = f"paper: {paper}\n" if paper != "a4" else ""

    return f"""Create a tailored CV profile YAML file matching the exact schema and example below.
Output ONLY raw YAML (no prose, no explanations).

Rules:
1. Only use existing IDs from the Career Pool below. Never invent IDs, roles, employers, or metrics.
2. Target language: `{lang}` (`langs: [{lang}]`, provide `summary.{lang}` only; ~45-55 words).
3. Fit strictly on 1 page:
   - `experience.select`: 2-4 primary jobs (~6-8 bullets total across all jobs). To avoid timeline gaps when older or less-relevant jobs sit in the pool, include them in chronological order with `compact: true` (1-line header + dates, no bullets) instead of omitting them.
   - `projects.select`: 2-3 projects max.
   - `education.select`: 3 items (typically `[uninter-ads, ufsc-civil, harvard-cs50]`).
   - `skills.select`: 3-4 skill categories.
4. Optional per-item overrides are allowed ONLY to align phrasing/keywords truthfully with the job spec:
   - `experience.select[].role` (`{lang}` string)
   - `experience.select[].note` (`{lang}` string; optional 1-line context allowed only when `compact: true`)
   - `projects.select[].description` (`{lang}` string)
   - `skills.select[].items` (`{lang}` string; reorder or emphasize existing truthful skills)

Example YAML structure:
```yml
langs: [{lang}]
{paper_line}summary:
  {lang}: >
    Concise 3-4 line summary tailored to the target role.
experience:
  select:
    - id: aresc
      bullets: [aresc-regsys, aresc-inspection-auto]
    - id: freelance-dev
      bullets: [freelance-webapp, freelance-sql]
    - id: scgas
      compact: true
    - id: dcampos
      compact: true
projects:
  select:
    - django-htmx-nav
    - rota-energetica
education:
  select: [uninter-ads, ufsc-civil, harvard-cs50]
skills:
  select:
    - frontend-web
    - backend-scripting
    - data-bi
    - languages
```

Career Pool ({lang}):
{pool}

Job Specification:
{job_spec}
"""


def copy_to_clipboard(text: str) -> str | None:
    """Copy text to the system clipboard using the first available Linux clipboard utility."""
    candidates = (
        ["wl-copy"],
        ["xclip", "-selection", "clipboard"],
        ["xsel", "--clipboard", "--input"],
    )
    for cmd in candidates:
        if shutil.which(cmd[0]):
            subprocess.run(cmd, input=text, text=True, check=True)
            return cmd[0]
    return None


def add_arguments(parser: argparse.ArgumentParser) -> None:
    """Register CLI arguments for generating a tailored CV web-LLM prompt."""
    parser.add_argument("--lang", choices=SUPPORTED_LANGS, default="en", help="Target CV language")
    parser.add_argument("--paper", choices=VALID_PAPERS, default="a4", help="Target paper size")
    parser.add_argument("--spec", type=str, default=None, help="Path to job spec text file (or '-' for stdin)")
    parser.add_argument("--copy", action="store_true", help="Copy prompt to system clipboard if available")


def run(args: argparse.Namespace) -> int:
    """Execute prompt generation from parsed CLI arguments."""
    if args.spec == "-":
        job_spec = sys.stdin.read().strip()
    elif args.spec:
        spec_path = Path(args.spec)
        if not spec_path.is_file():
            print(f"Error: spec file not found: {spec_path}", file=sys.stderr)
            return 1
        job_spec = spec_path.read_text(encoding="utf-8").strip()
    else:
        job_spec = "<PASTE JOB POSTING HERE>"

    career = load_yaml(CAREER_PATH)
    prompt = build_prompt(career, args.lang, args.paper, job_spec)

    if args.copy:
        tool = copy_to_clipboard(prompt)
        if tool:
            print(f"Copied {args.lang} CV prompt ({len(prompt.splitlines())} lines) using {tool}.", file=sys.stderr)
            return 0
        print("Warning: no clipboard tool found (wl-copy/xclip/xsel); printing to stdout.", file=sys.stderr)

    print(prompt, end="")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    add_arguments(parser)
    return run(parser.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
