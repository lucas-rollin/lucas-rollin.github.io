#!/usr/bin/env python3
"""CLI task runner for validating, compiling, watching, and verifying Typst CVs."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

import cv_prompt
import validate

ROOT = Path(__file__).resolve().parent.parent
CV_DIR = ROOT / "cv"
PROFILES_DIR = CV_DIR / "data" / "profiles"
APPLICATIONS_DIR = PROFILES_DIR / "applications"
DIST_DIR = CV_DIR / "dist"
STATIC_PDF_DIR = ROOT / "static" / "pdf"
TYPST_SRC = CV_DIR / "src" / "cv.typ"
FONTS_DIR = CV_DIR / "fonts"

EXPECTED_TYPST = "0.15.1"
SUPPORTED_LANGS = ("en", "pt-BR")
PT_ACCENT_RE = re.compile(r"Engenheiro Civil|Experiência|Competências Técnicas|Formação Acadêmica", re.IGNORECASE)


def load_yaml(path: Path) -> Any:
    """Load a YAML file using SafeLoader."""
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def run_validate() -> None:
    """Run unified career, portfolio, and profile validation in-process."""
    code = validate.main()
    if code != 0:
        raise SystemExit(code)


def check_typst_version() -> None:
    """Warn if the installed Typst CLI version differs from the CI pin."""
    res = subprocess.run(["typst", "--version"], capture_output=True, text=True, check=True)
    parts = res.stdout.strip().split()
    actual = parts[1] if len(parts) >= 2 else res.stdout.strip()
    if actual != EXPECTED_TYPST:
        print(f"Warning: expected typst {EXPECTED_TYPST}, found {actual}", file=sys.stderr)


def compile_cv(track: str, lang: str, out_path: Path, strict: bool = True) -> Path:
    """Compile a single Typst CV variant and return its output path."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "typst",
            "compile",
            "--root",
            str(ROOT),
            "--font-path",
            str(FONTS_DIR),
            str(TYPST_SRC),
            str(out_path),
            "--input",
            f"lang={lang}",
            "--input",
            f"track={track}",
            "--input",
            f"strict={'true' if strict else 'false'}",
        ],
        check=True,
    )
    return out_path


def build_profile_dir(
    profile_dir: Path,
    filename_prefix: str,
    track_prefix: str = "",
    only_lang: str | None = None,
) -> list[Path]:
    """Compile all YAML profiles in a directory across their configured languages."""
    outputs: list[Path] = []
    for path in sorted(profile_dir.glob("*.yaml")):
        stem = path.stem
        prof = load_yaml(path) or {}
        langs = prof.get("langs", list(SUPPORTED_LANGS))
        if only_lang is not None:
            langs = [lang for lang in langs if lang == only_lang]
        for lang in langs:
            out = DIST_DIR / f"{filename_prefix}{stem}-{lang}.pdf"
            outputs.append(compile_cv(f"{track_prefix}{stem}", lang, out, strict=True))
    return outputs


def build_full_pdfs(only_lang: str | None = None) -> list[Path]:
    """Compile unfiltered, multi-page full-history CV PDFs into cv/dist/."""
    langs = [only_lang] if only_lang is not None else list(SUPPORTED_LANGS)
    return [
        compile_cv("none", lang, DIST_DIR / f"cv-full-{lang}.pdf", strict=True)
        for lang in langs
    ]


def build_public_pdfs() -> list[Path]:
    """Compile public portfolio PDFs from the general profile into static/pdf/."""
    return [
        compile_cv("general", "en", STATIC_PDF_DIR / "resume.pdf", strict=True),
        compile_cv("general", "pt-BR", STATIC_PDF_DIR / "curriculo.pdf", strict=True),
    ]


def cmd_validate(_args: argparse.Namespace) -> int:
    run_validate()
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    run_validate()
    check_typst_version()
    if args.applications:
        built = build_profile_dir(APPLICATIONS_DIR, "cv-app-", track_prefix="applications/", only_lang=args.lang)
        kind = "application CV PDF(s)"
    elif args.full:
        built = build_full_pdfs(only_lang=args.lang)
        kind = "full CV PDF(s)"
    else:
        built = build_profile_dir(PROFILES_DIR, "cv-", only_lang=args.lang)
        kind = "role CV PDF(s)"
    print(f"Built {len(built)} {kind} in {DIST_DIR.relative_to(ROOT)}/.")
    return 0


def cmd_apply(args: argparse.Namespace) -> int:
    run_validate()
    check_typst_version()
    out = compile_cv(f"applications/{args.name}", args.lang, DIST_DIR / f"cv-app-{args.name}-{args.lang}.pdf", strict=True)
    print(f"Built {out.relative_to(ROOT)}.")
    return 0


def cmd_watch(args: argparse.Namespace) -> int:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    out = DIST_DIR / f"cv-{args.track}-{args.lang}.pdf"
    try:
        subprocess.run(
            [
                "typst",
                "watch",
                "--root",
                str(ROOT),
                "--font-path",
                str(FONTS_DIR),
                str(TYPST_SRC),
                str(out),
                "--input",
                f"lang={args.lang}",
                "--input",
                f"track={args.track}",
                "--input",
                "strict=false",
            ],
            check=True,
        )
    except KeyboardInterrupt:
        return 0
    return 0


def cmd_public(_args: argparse.Namespace) -> int:
    run_validate()
    check_typst_version()
    built = build_public_pdfs()
    print(f"Built {', '.join(str(p.relative_to(ROOT)) for p in built)}.")
    return 0


def cmd_text_check(_args: argparse.Namespace) -> int:
    run_validate()
    check_typst_version()
    pdfs = (
        build_profile_dir(PROFILES_DIR, "cv-")
        + build_profile_dir(APPLICATIONS_DIR, "cv-app-", track_prefix="applications/")
        + build_full_pdfs()
        + build_public_pdfs()
    )
    for pdf in pdfs:
        res = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True)
        text = res.stdout
        if not text.strip():
            raise RuntimeError(f"Empty extracted text in {pdf}")
        if "Lucas Rollin Ferreira" not in text:
            raise RuntimeError(f"Missing candidate name in {pdf}")
        if "(WhatsApp)" not in text:
            raise RuntimeError(f"Missing WhatsApp label in {pdf}")
        if "-pt-BR" in pdf.name or pdf.name == "curriculo.pdf":
            if not PT_ACCENT_RE.search(text):
                raise RuntimeError(f"Missing expected Portuguese section text/accents in {pdf}")
    print(f"Verified extracted text and accents across {len(pdfs)} PDF(s).")
    return 0


def cmd_clean(_args: argparse.Namespace) -> int:
    removed = 0
    for path in list(DIST_DIR.glob("*.pdf")) + [STATIC_PDF_DIR / "resume.pdf", STATIC_PDF_DIR / "curriculo.pdf"]:
        if path.is_file():
            path.unlink()
            removed += 1
    print(f"Removed {removed} generated PDF(s).")
    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    return cv_prompt.run(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("validate", help="Validate career.yaml, portfolio.yaml, and all profiles").set_defaults(func=cmd_validate)
    p_build = sub.add_parser("build", help="Compile CV PDFs into cv/dist/")
    build_mode = p_build.add_mutually_exclusive_group()
    build_mode.add_argument("--applications", action="store_true", help="Compile all profiles in cv/data/profiles/applications/")
    build_mode.add_argument("--full", action="store_true", help="Compile unfiltered full-history CV PDFs (no 1-page limit)")
    p_build.add_argument("--lang", choices=SUPPORTED_LANGS, default=None, help="Compile only the specified language")
    p_build.set_defaults(func=cmd_build)

    p_apply = sub.add_parser("apply", help="Compile a single application profile")
    p_apply.add_argument("name", help="Profile stem under cv/data/profiles/applications/")
    p_apply.add_argument("lang", nargs="?", default="en", choices=SUPPORTED_LANGS, help="Target language")
    p_apply.set_defaults(func=cmd_apply)

    p_watch = sub.add_parser("watch", help="Live-watch a profile with overflow warning banner")
    p_watch.add_argument("track", nargs="?", default="general", help="Profile path stem under cv/data/profiles/")
    p_watch.add_argument("lang", nargs="?", default="en", choices=SUPPORTED_LANGS, help="Target language")
    p_watch.set_defaults(func=cmd_watch)

    sub.add_parser("public", help="Compile static/pdf/{resume,curriculo}.pdf from general.yaml").set_defaults(func=cmd_public)
    sub.add_parser("text-check", help="Build all variants and verify extracted text and pt-BR accents").set_defaults(func=cmd_text_check)
    sub.add_parser("clean", help="Remove generated PDFs").set_defaults(func=cmd_clean)

    p_prompt = sub.add_parser("prompt", help="Generate a compact web-LLM prompt for tailoring a CV")
    cv_prompt.add_arguments(p_prompt)
    p_prompt.set_defaults(func=cmd_prompt)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
