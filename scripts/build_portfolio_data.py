#!/usr/bin/env python3
"""Generate localized JSON datasets for Zola templates from data/career.yaml and data/portfolio.yaml."""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parent.parent
CAREER_PATH = ROOT / "data" / "career.yaml"
PORTFOLIO_PATH = ROOT / "data" / "portfolio.yaml"
OUT_DIR = ROOT / "data" / "generated"

LANG_MAP = {
    "en": "en",
    "pt": "pt-BR",
}

MONTHS = {
    "en": {
        "01": "JAN", "02": "FEB", "03": "MAR", "04": "APR",
        "05": "MAY", "06": "JUN", "07": "JUL", "08": "AUG",
        "09": "SEP", "10": "OCT", "11": "NOV", "12": "DEC",
    },
    "pt-BR": {
        "01": "JAN", "02": "FEV", "03": "MAR", "04": "ABR",
        "05": "MAI", "06": "JUN", "07": "JUL", "08": "AGO",
        "09": "SET", "10": "OUT", "11": "NOV", "12": "DEZ",
    },
}

PRESENT_WORD = {
    "en": "PRESENT",
    "pt-BR": "PRESENTE",
}

SITE_ORIGIN = "https://lucas-rollin.github.io"


def load_yaml(path: Path) -> Any:
    """Load a YAML file using SafeLoader."""
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def resolve(val: Any, lang: str) -> Any:
    """Resolve a localized {en, pt-BR} mapping or pass through scalars/lists."""
    if isinstance(val, dict) and ("en" in val or "pt-BR" in val):
        return val[lang]
    return val


def to_site_url(url: str) -> str:
    """Convert absolute lucas-rollin.github.io static document URLs into site-relative paths."""
    if url.startswith(f"{SITE_ORIGIN}/pdf/"):
        return url.removeprefix(SITE_ORIGIN)
    return url


def derive_display_link(url: str) -> str:
    """Derive a concise display label from an external URL or static asset path."""
    if not url:
        return ""
    if url.startswith("/"):
        return PurePosixPath(url).name
    return urlparse(url).netloc


def format_date_range(dates: list[Any], lang: str) -> str:
    """Format [start, end] into uppercase portfolio date range."""
    def fmt_token(tok: Any) -> str:
        s = str(tok)
        if s == "present":
            return PRESENT_WORD[lang]
        if "-" in s:
            year, month = s.split("-", 1)
            return f"{MONTHS[lang][month]} {year}"
        return s

    return f"{fmt_token(dates[0])} — {fmt_token(dates[1])}"


def format_note_description(note: str) -> str:
    """Format a compact CV note (e.g. 'GPA 8.8/10.0') into portfolio punctuation ('GPA: 8.8/10.0.')."""
    head, _, tail = note.partition(" ")
    formatted = f"{head}: {tail}" if tail else note
    return formatted if formatted.endswith(".") else f"{formatted}."


def resolve_project_stack(canon: dict[str, Any], lang: str) -> list[str]:
    """Return canonical project stack as a list of strings."""
    stack = resolve(canon.get("stack", []), lang)
    if isinstance(stack, list):
        return stack
    return [part.strip() for part in str(stack).split(",") if part.strip()]


def build_cert_index(career: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Build a flat cert_id -> canonical cert record map from education and skills."""
    certs: dict[str, dict[str, Any]] = {}
    for edu in career["education"]:
        if "diploma_url" in edu:
            certs["ufsc-diploma"] = {
                "id": "ufsc-diploma",
                "year": edu["dates"][1],
                "context": edu["institution"],
                "url": edu["diploma_url"],
            }
        for c in edu.get("certs", []):
            if "id" in c:
                certs[c["id"]] = c
    for skill in career["skills"]:
        for link in skill.get("links", []):
            if "id" in link:
                certs[link["id"]] = link
    return certs


def build_home(career: dict[str, Any], portfolio: dict[str, Any], lang: str) -> dict[str, Any]:
    """Assemble homepage dataset for a target career language."""
    basics = career["basics"]
    exp_by_id = {item["id"]: item for item in career["experience"]}
    proj_by_id = {item["id"]: item for item in career["projects"]}
    edu_by_id = {item["id"]: item for item in career["education"]}

    grad = edu_by_id[portfolio["graduation_id"]]
    graduation_title = f"{resolve(grad['degree'], lang)} · {resolve(grad['institution'], lang)}"

    whatsapp_url = f"https://wa.me/{re.sub(r'\D', '', basics['phone'])}"
    social = []
    for link in basics["links"]:
        if link["id"] in ("github", "linkedin"):
            url = link["url"].rstrip("/") if link["id"] == "linkedin" else link["url"]
            social.append({"platform": link["id"], "url": url})
    social.append({"platform": "whatsapp", "url": whatsapp_url})
    social.append({"platform": "email", "url": f"mailto:{basics['email']}"})

    experiences = []
    for entry in portfolio["experience"]:
        canon = exp_by_id[entry["id"]]
        if "title" in entry:
            title = resolve(entry["title"], lang)
        else:
            company_label = resolve(canon.get("short_company", canon["company"]), lang)
            title = f"{resolve(canon['role'], lang)} · {company_label}"
        experiences.append(
            {
                "url": canon["url"],
                "date": format_date_range(canon["dates"], lang),
                "title": title,
                "description": resolve(entry["description"], lang),
                "tags": resolve(entry["tags"], lang),
            }
        )

    featured_projects = []
    for entry in portfolio["projects"]["featured"]:
        canon = proj_by_id[entry["id"]]
        media = [
            {
                "type": m["type"],
                "src": m["src"],
                "alt": resolve(m["alt"], lang),
                "caption": resolve(m["caption"], lang),
            }
            for m in entry["media"]
        ]
        default_url = canon.get("links", [{}])[-1].get("url", "")
        featured_projects.append(
            {
                "title": resolve(entry.get("title", canon["name"]), lang),
                "description": resolve(entry["description"], lang),
                "url": entry.get("url", default_url),
                "tags": resolve(entry["tags"], lang) if "tags" in entry else resolve_project_stack(canon, lang),
                "media": media,
            }
        )

    featured_education = []
    for entry in portfolio["education"]["featured"]:
        canon = edu_by_id[entry["id"]]
        if "description" in entry:
            description = resolve(entry["description"], lang)
        else:
            description = format_note_description(resolve(canon["note"], lang))
        featured_education.append(
            {
                "url": canon["url"],
                "date": resolve(entry["date"], lang) if "date" in entry else format_date_range(canon["dates"], lang),
                "institution": resolve(canon.get("institution_full", canon["institution"]), lang),
                "degree": resolve(entry.get("degree", canon["degree"]), lang),
                "description": description,
                "logo": entry["logo"],
            }
        )

    return {
        "name": basics["name"],
        "tagline": resolve(basics["tagline"], lang),
        "avatar": portfolio["avatar"],
        "location": resolve(basics["location"], lang),
        "graduation_title": graduation_title,
        "languages": [
            {"name": resolve(item["name"], lang), "level": resolve(item["level"], lang)}
            for item in basics["languages"]
        ],
        "social": social,
        "about_paragraphs": portfolio["about_paragraphs"][lang],
        "experience": experiences,
        "projects": featured_projects,
        "education": featured_education,
    }


def build_projects_archive(career: dict[str, Any], portfolio: dict[str, Any], lang: str) -> dict[str, Any]:
    """Assemble projects archive dataset for a target career language."""
    proj_by_id = {item["id"]: item for item in career["projects"]}
    items = []
    for entry in portfolio["projects"]["archive"]:
        canon = proj_by_id[entry["id"]]
        default_url = canon.get("links", [{}])[-1].get("url", "")
        raw_url = resolve(entry["url"], lang) if "url" in entry else default_url
        display_link = resolve(entry["display_link"], lang) if "display_link" in entry else derive_display_link(raw_url)
        item: dict[str, Any] = {
            "year": canon["year"],
            "title": resolve(entry.get("title", canon["name"]), lang),
            "description": resolve(entry["description"], lang),
            "context": resolve(canon["context"], lang),
            "tags": resolve(entry["tags"], lang) if "tags" in entry else resolve_project_stack(canon, lang),
            "url": raw_url,
            "display_link": display_link,
        }
        if entry.get("internal"):
            item["internal"] = True
        items.append(item)

    return {
        "name": career["basics"]["name"],
        "items": items,
    }


def build_certificates_archive(career: dict[str, Any], portfolio: dict[str, Any], lang: str) -> dict[str, Any]:
    """Assemble certificates archive dataset for a target career language."""
    cert_by_id = build_cert_index(career)
    items = []
    for entry in portfolio["certificates"]["archive"]:
        canon = cert_by_id[entry["id"]]
        url = to_site_url(canon["url"])
        display_link = resolve(entry["display_link"], lang) if "display_link" in entry else derive_display_link(url)
        items.append(
            {
                "year": entry.get("year", canon["year"]),
                "title": resolve(entry.get("title", canon.get("label")), lang),
                "context": resolve(entry.get("context", canon.get("context")), lang),
                "tags": resolve(entry["tags"], lang),
                "url": url,
                "display_link": display_link,
            }
        )

    return {
        "name": career["basics"]["name"],
        "items": items,
    }


WATCH_PATHS = (CAREER_PATH, PORTFOLIO_PATH)


def build_all() -> tuple[int, int]:
    """Compile all localized JSON datasets and return (written_count, total_count)."""
    career = load_yaml(CAREER_PATH)
    portfolio = load_yaml(PORTFOLIO_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    written = 0
    total = 0
    for zola_lang, career_lang in LANG_MAP.items():
        datasets = {
            f"home.{zola_lang}.json": build_home(career, portfolio, career_lang),
            f"projects.{zola_lang}.json": build_projects_archive(career, portfolio, career_lang),
            f"certificates.{zola_lang}.json": build_certificates_archive(career, portfolio, career_lang),
        }
        for filename, payload in datasets.items():
            total += 1
            out_path = OUT_DIR / filename
            rendered = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
            if not out_path.is_file() or out_path.read_text(encoding="utf-8") != rendered:
                out_path.write_text(rendered, encoding="utf-8")
                written += 1

    return written, total


def snapshot_mtimes(paths: tuple[Path, ...]) -> dict[Path, tuple[int, int]] | None:
    """Return mtime/size snapshot for all watched files, or None if any is mid-save."""
    snap: dict[Path, tuple[int, int]] = {}
    for path in paths:
        try:
            st = path.stat()
        except FileNotFoundError:
            return None
        snap[path] = (st.st_mtime_ns, st.st_size)
    return snap


def watch_loop(interval: float = 0.5) -> int:
    """Watch canonical YAML files and regenerate JSON datasets on change."""
    last_snap = snapshot_mtimes(WATCH_PATHS)
    try:
        written, total = build_all()
        print(f"[watch:data] Ready ({written}/{total} updated in {OUT_DIR.relative_to(ROOT)}/).", flush=True)
    except Exception as exc:
        print(f"[watch:data] Build failed: {exc}", file=sys.stderr, flush=True)

    print(f"[watch:data] Watching {', '.join(str(p.relative_to(ROOT)) for p in WATCH_PATHS)}...", flush=True)
    try:
        while True:
            time.sleep(interval)
            snap = snapshot_mtimes(WATCH_PATHS)
            if snap is None or snap == last_snap:
                continue
            last_snap = snap
            try:
                written, total = build_all()
                print(
                    f"[watch:data] Rebuilt ({written}/{total} updated in {OUT_DIR.relative_to(ROOT)}/).",
                    flush=True,
                )
            except Exception as exc:
                print(f"[watch:data] Build failed: {exc}", file=sys.stderr, flush=True)
    except KeyboardInterrupt:
        return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Watch data/career.yaml and data/portfolio.yaml and regenerate JSON on change.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.watch:
        return watch_loop()

    _, total = build_all()
    print(f"Generated {total} JSON dataset files in {OUT_DIR.relative_to(ROOT)}/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
