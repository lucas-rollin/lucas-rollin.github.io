#!/usr/bin/env python3
"""Validate unified career data, CV profiles, and portfolio presentation config."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
CAREER_PATH = ROOT / "data" / "career.yaml"
PORTFOLIO_PATH = ROOT / "data" / "portfolio.yaml"
PROFILES_DIR = ROOT / "cv" / "data" / "profiles"
STATIC_DIR = ROOT / "static"

SUPPORTED_LANGS = ("en", "pt-BR")
VALID_PAPERS = ("a4", "letter")
DATE_RE = re.compile(r"^(present|\d{4}(-\d{2})?)$")


def load_yaml(path: Path) -> Any:
    """Load a YAML file using SafeLoader."""
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def check_localized(val: Any, ctx: str, errors: list[str], strict_bilingual: bool = True) -> None:
    """Validate that a localized scalar or {en, pt-BR} mapping is complete and non-empty."""
    if isinstance(val, dict):
        unknown = set(val.keys()) - set(SUPPORTED_LANGS)
        if unknown:
            errors.append(f"{ctx}: unexpected language keys {sorted(unknown)}")
        for lang in SUPPORTED_LANGS:
            if strict_bilingual and lang not in val:
                errors.append(f"{ctx}: missing '{lang}' translation")
            elif lang in val and (not isinstance(val[lang], str) or not val[lang].strip()):
                errors.append(f"{ctx}.{lang}: must be a non-empty string")
    elif strict_bilingual:
        errors.append(f"{ctx}: expected bilingual mapping with {SUPPORTED_LANGS}")
    elif not isinstance(val, str) or not val.strip():
        errors.append(f"{ctx}: must be a non-empty string or bilingual mapping")


def check_localized_list(val: Any, ctx: str, errors: list[str]) -> None:
    """Validate either a flat list of strings or a {en, pt-BR} mapping of string lists."""
    if isinstance(val, list):
        if not val or not all(isinstance(t, str) and t.strip() for t in val):
            errors.append(f"{ctx}: must be a non-empty list of non-empty strings")
    elif isinstance(val, dict):
        unknown = set(val.keys()) - set(SUPPORTED_LANGS)
        if unknown:
            errors.append(f"{ctx}: unexpected language keys {sorted(unknown)}")
        for lang in SUPPORTED_LANGS:
            items = val.get(lang)
            if not isinstance(items, list) or not items or not all(isinstance(t, str) and t.strip() for t in items):
                errors.append(f"{ctx}.{lang}: must be a non-empty list of non-empty strings")
    else:
        errors.append(f"{ctx}: expected list or bilingual mapping of lists")


def check_links(links: Any, ctx: str, errors: list[str], require_id: bool = False) -> None:
    """Validate link entries (label, http/https url, optional id)."""
    if not isinstance(links, list):
        errors.append(f"{ctx}: expected list")
        return
    for idx, link in enumerate(links):
        item_ctx = f"{ctx}[{idx}]"
        if not isinstance(link, dict):
            errors.append(f"{item_ctx}: expected mapping")
            continue
        if require_id and not link.get("id"):
            errors.append(f"{item_ctx}: missing 'id'")
        if "label" not in link:
            errors.append(f"{item_ctx}: missing 'label'")
        else:
            check_localized(link["label"], f"{item_ctx}.label", errors, strict_bilingual=False)
        url = link.get("url")
        if not isinstance(url, str) or not re.match(r"^https?://", url):
            errors.append(f"{item_ctx}.url: must be an http(s) URL")


def check_static_asset(asset_path: Any, ctx: str, errors: list[str]) -> None:
    """Verify that a leading-slash static asset path exists under static/."""
    if not isinstance(asset_path, str) or not asset_path.startswith("/"):
        errors.append(f"{ctx}: must be a root-relative path starting with '/'")
        return
    if not (STATIC_DIR / asset_path.lstrip("/")).is_file():
        errors.append(f"{ctx}: asset file not found at static{asset_path}")


def collect_unique_ids(entries: list[dict[str, Any]], section: str, errors: list[str]) -> dict[str, dict[str, Any]]:
    """Verify unique non-empty IDs in a section and return an id -> entry index."""
    index: dict[str, dict[str, Any]] = {}
    for i, entry in enumerate(entries):
        entry_id = entry.get("id")
        if not isinstance(entry_id, str) or not entry_id.strip():
            errors.append(f"career.yaml {section}[{i}]: missing or invalid 'id'")
            continue
        if entry_id in index:
            errors.append(f"career.yaml {section}: duplicate id '{entry_id}'")
            continue
        index[entry_id] = entry
    return index


def validate_career(career: Any, errors: list[str]) -> tuple[dict[str, dict[str, Any]], set[str]]:
    """Validate master data/career.yaml and return section ID indexes and all defined tracks."""
    if not isinstance(career, dict):
        errors.append("career.yaml: root must be a mapping")
        return {}, set()

    for key in ("basics", "summary", "experience", "projects", "education", "skills"):
        if key not in career:
            errors.append(f"career.yaml: missing required section '{key}'")

    basics = career.get("basics", {})
    if isinstance(basics, dict):
        for field in ("name", "phone", "email"):
            if not isinstance(basics.get(field), str) or not basics[field].strip():
                errors.append(f"career.yaml basics.{field}: must be a non-empty string")
        if isinstance(basics.get("phone"), str) and not re.sub(r"\D", "", basics["phone"]):
            errors.append("career.yaml basics.phone: must contain digits for WhatsApp URL")
        check_localized(basics.get("location"), "career.yaml basics.location", errors)
        if "tagline" in basics:
            check_localized(basics["tagline"], "career.yaml basics.tagline", errors)
        for idx, lang_item in enumerate(basics.get("languages", [])):
            check_localized(lang_item.get("name"), f"career.yaml basics.languages[{idx}].name", errors, strict_bilingual=False)
            check_localized(lang_item.get("level"), f"career.yaml basics.languages[{idx}].level", errors, strict_bilingual=False)
        check_links(basics.get("links"), "career.yaml basics.links", errors, require_id=True)

    summary = career.get("summary", {})
    if isinstance(summary, dict):
        check_localized(summary.get("default"), "career.yaml summary.default", errors)

    all_tracks: set[str] = set()
    indexes: dict[str, dict[str, Any]] = {"certs": {}}

    exp_list = career.get("experience", [])
    if isinstance(exp_list, list):
        indexes["experience"] = collect_unique_ids(exp_list, "experience", errors)
        for job in exp_list:
            jid = job.get("id", "?")
            all_tracks.update(job.get("tracks", []))
            for field in ("role", "company"):
                check_localized(job.get(field), f"career.yaml experience.{jid}.{field}", errors, strict_bilingual=False)
            if "short_company" in job:
                check_localized(job["short_company"], f"career.yaml experience.{jid}.short_company", errors, strict_bilingual=False)
            dates = job.get("dates")
            if not isinstance(dates, list) or len(dates) != 2 or not all(DATE_RE.match(str(d)) for d in dates):
                errors.append(f"career.yaml experience.{jid}.dates: expected [start, end] matching YYYY[-MM] or 'present'")
            if "url" in job and (not isinstance(job["url"], str) or not re.match(r"^https?://", job["url"])):
                errors.append(f"career.yaml experience.{jid}.url: must be an http(s) URL")
            highlights = job.get("highlights", [])
            if not isinstance(highlights, list) or not highlights:
                errors.append(f"career.yaml experience.{jid}.highlights: must be a non-empty list")
            else:
                collect_unique_ids(highlights, f"experience.{jid}.highlights", errors)
                for b in highlights:
                    bid = b.get("id", "?")
                    all_tracks.update(b.get("tracks", []))
                    check_localized(b.get("text"), f"career.yaml experience.{jid}.highlights.{bid}.text", errors)

    proj_list = career.get("projects", [])
    if isinstance(proj_list, list):
        indexes["projects"] = collect_unique_ids(proj_list, "projects", errors)
        for proj in proj_list:
            pid = proj.get("id", "?")
            all_tracks.update(proj.get("tracks", []))
            check_localized(proj.get("name"), f"career.yaml projects.{pid}.name", errors, strict_bilingual=False)
            if "stack" in proj:
                if isinstance(proj["stack"], list):
                    check_localized_list(proj["stack"], f"career.yaml projects.{pid}.stack", errors)
                else:
                    check_localized(proj["stack"], f"career.yaml projects.{pid}.stack", errors, strict_bilingual=False)
            if "context" in proj:
                check_localized(proj["context"], f"career.yaml projects.{pid}.context", errors, strict_bilingual=False)
            check_localized(proj.get("description"), f"career.yaml projects.{pid}.description", errors)
            if "links" in proj:
                check_links(proj["links"], f"career.yaml projects.{pid}.links", errors)

    edu_list = career.get("education", [])
    if isinstance(edu_list, list):
        indexes["education"] = collect_unique_ids(edu_list, "education", errors)
        for edu in edu_list:
            eid = edu.get("id", "?")
            dates = edu.get("dates")
            if not isinstance(dates, list) or len(dates) != 2 or not all(DATE_RE.match(str(d)) for d in dates):
                errors.append(f"career.yaml education.{eid}.dates: expected [start, end] matching YYYY[-MM] or 'present'")
            check_localized(edu.get("degree"), f"career.yaml education.{eid}.degree", errors, strict_bilingual=False)
            if "institution_full" in edu:
                check_localized(edu["institution_full"], f"career.yaml education.{eid}.institution_full", errors, strict_bilingual=False)
            if "note" in edu:
                check_localized(edu["note"], f"career.yaml education.{eid}.note", errors, strict_bilingual=False)
            if "diploma_url" in edu:
                if not isinstance(edu["diploma_url"], str) or not re.match(r"^https?://", edu["diploma_url"]):
                    errors.append(f"career.yaml education.{eid}.diploma_url: must be an http(s) URL")
                else:
                    indexes["certs"]["ufsc-diploma"] = {"url": edu["diploma_url"], "source": edu}
            if "certs" in edu:
                check_links(edu["certs"], f"career.yaml education.{eid}.certs", errors)
                for c in edu["certs"]:
                    if isinstance(c, dict) and c.get("id"):
                        cid = c["id"]
                        if cid in indexes["certs"]:
                            errors.append(f"career.yaml certs: duplicate cert id '{cid}'")
                        indexes["certs"][cid] = c
            elif not edu.get("institution"):
                errors.append(f"career.yaml education.{eid}: must have 'institution' or 'certs'")

    skills_list = career.get("skills", [])
    if isinstance(skills_list, list):
        indexes["skills"] = collect_unique_ids(skills_list, "skills", errors)
        for skill in skills_list:
            sid = skill.get("id", "?")
            all_tracks.update(skill.get("tracks", []))
            check_localized(skill.get("category"), f"career.yaml skills.{sid}.category", errors)
            check_localized(skill.get("items"), f"career.yaml skills.{sid}.items", errors, strict_bilingual=False)
            if "links" in skill:
                check_links(skill["links"], f"career.yaml skills.{sid}.links", errors)
                for link in skill["links"]:
                    if isinstance(link, dict) and link.get("id"):
                        cid = link["id"]
                        if cid in indexes["certs"]:
                            errors.append(f"career.yaml certs: duplicate cert id '{cid}'")
                        indexes["certs"][cid] = link

    return indexes, all_tracks


def validate_profile(
    path: Path,
    indexes: dict[str, dict[str, Any]],
    all_tracks: set[str],
    errors: list[str],
) -> None:
    """Validate a single CV profile YAML against master career IDs, tracks, and languages."""
    rel = path.relative_to(ROOT)
    prof = load_yaml(path)
    if not isinstance(prof, dict):
        errors.append(f"{rel}: root must be a mapping")
        return

    langs = prof.get("langs", list(SUPPORTED_LANGS))
    if not isinstance(langs, list) or not langs or any(l not in SUPPORTED_LANGS for l in langs):
        errors.append(f"{rel}.langs: must be a non-empty subset of {list(SUPPORTED_LANGS)}")
        langs = list(SUPPORTED_LANGS)

    paper = prof.get("paper")
    if paper is not None and paper not in VALID_PAPERS:
        errors.append(f"{rel}.paper: must be one of {VALID_PAPERS}")

    if "summary" in prof:
        summary = prof["summary"]
        if not isinstance(summary, dict):
            errors.append(f"{rel}.summary: must be a mapping keyed by language")
        else:
            for lang in langs:
                if not isinstance(summary.get(lang), str) or not summary[lang].strip():
                    errors.append(f"{rel}.summary.{lang}: missing translation required by langs={langs}")

    for track_key in ("include_tracks", "exclude_tracks"):
        for tr in prof.get(track_key, []):
            if tr not in all_tracks:
                errors.append(f"{rel}.{track_key}: unknown track '{tr}' (not present in career.yaml)")

    legacy_order = prof.get("order", {})
    if isinstance(legacy_order, dict):
        for sec in ("experience", "projects"):
            for eid in legacy_order.get(sec, []):
                if eid not in indexes.get(sec, {}):
                    errors.append(f"{rel}.order.{sec}: unknown id '{eid}'")
        max_proj = prof.get("max_projects")
        if max_proj is not None and len(legacy_order.get("projects", [])) > max_proj:
            errors.append(
                f"{rel}: order.projects lists {len(legacy_order['projects'])} items "
                f"but max_projects={max_proj} would silently drop entries"
            )

    for sec in ("experience", "projects", "education", "skills"):
        cfg = prof.get(sec)
        if cfg is None:
            continue
        if not isinstance(cfg, dict):
            errors.append(f"{rel}.{sec}: must be a mapping")
            continue
        valid_ids = indexes.get(sec, {})
        for list_key in ("order", "exclude"):
            for eid in cfg.get(list_key, []):
                if eid not in valid_ids:
                    errors.append(f"{rel}.{sec}.{list_key}: unknown id '{eid}'")
        for spec in cfg.get("select", []):
            eid = spec if isinstance(spec, str) else spec.get("id") if isinstance(spec, dict) else None
            if not eid or eid not in valid_ids:
                errors.append(f"{rel}.{sec}.select: unknown id '{eid}'")
                continue
            if sec == "experience" and isinstance(spec, dict):
                bullet_ids = {b["id"] for b in valid_ids[eid].get("highlights", [])}
                for bkey in ("bullets", "exclude_bullets"):
                    for bid in spec.get(bkey, []):
                        if bid not in bullet_ids:
                            errors.append(f"{rel}.experience.select[{eid}].{bkey}: unknown bullet id '{bid}'")
                compact = spec.get("compact")
                if compact is not None and not isinstance(compact, bool):
                    errors.append(f"{rel}.experience.select[{eid}].compact: must be a boolean")
                is_compact = compact is True or ("bullets" in spec and spec["bullets"] == [])
                if compact is True and any(k in spec for k in ("bullets", "exclude_bullets", "max_bullets")):
                    errors.append(
                        f"{rel}.experience.select[{eid}]: 'compact: true' cannot be combined with "
                        "bullets, exclude_bullets, or max_bullets"
                    )
                if "note" in spec:
                    if not is_compact:
                        errors.append(
                            f"{rel}.experience.select[{eid}].note: only supported with 'compact: true' or 'bullets: []'"
                        )
                    check_localized(spec["note"], f"{rel}.experience.select[{eid}].note", errors, strict_bilingual=False)
                    if isinstance(spec["note"], dict):
                        for lang in langs:
                            if lang not in spec["note"]:
                                errors.append(
                                    f"{rel}.experience.select[{eid}].note.{lang}: missing translation required by langs={langs}"
                                )


def validate_portfolio(portfolio: Any, indexes: dict[str, dict[str, Any]], errors: list[str]) -> None:
    """Validate data/portfolio.yaml references against career.yaml IDs and static assets."""
    if not isinstance(portfolio, dict):
        errors.append("portfolio.yaml: root must be a mapping")
        return

    check_static_asset(portfolio.get("avatar"), "portfolio.yaml avatar", errors)
    grad_id = portfolio.get("graduation_id")
    if grad_id not in indexes.get("education", {}):
        errors.append(f"portfolio.yaml graduation_id: unknown education id '{grad_id}'")

    about = portfolio.get("about_paragraphs", {})
    if not isinstance(about, dict):
        errors.append("portfolio.yaml about_paragraphs: must be a mapping")
    else:
        for lang in SUPPORTED_LANGS:
            paras = about.get(lang)
            if not isinstance(paras, list) or not paras or not all(isinstance(p, str) and p.strip() for p in paras):
                errors.append(f"portfolio.yaml about_paragraphs.{lang}: must be a non-empty list of strings")

    for item in portfolio.get("experience", []):
        eid = item.get("id")
        canon = indexes.get("experience", {}).get(eid)
        if canon is None:
            errors.append(f"portfolio.yaml experience: unknown id '{eid}'")
        else:
            if not canon.get("url"):
                errors.append(f"portfolio.yaml experience[{eid}]: career.yaml entry missing 'url'")
            if "title" not in item and not canon.get("short_company"):
                errors.append(f"portfolio.yaml experience[{eid}]: missing 'title' and career.yaml lacks 'short_company'")
        if "title" in item:
            check_localized(item["title"], f"portfolio.yaml experience[{eid}].title", errors, strict_bilingual=False)
        check_localized(item.get("description"), f"portfolio.yaml experience[{eid}].description", errors)
        check_localized_list(item.get("tags"), f"portfolio.yaml experience[{eid}].tags", errors)

    projs = portfolio.get("projects", {})
    for item in projs.get("featured", []):
        pid = item.get("id")
        canon = indexes.get("projects", {}).get(pid)
        if canon is None:
            errors.append(f"portfolio.yaml projects.featured: unknown id '{pid}'")
        else:
            if "url" not in item and not canon.get("links"):
                errors.append(f"portfolio.yaml projects.featured[{pid}]: missing 'url' and career.yaml lacks 'links'")
            if "tags" not in item and not canon.get("stack"):
                errors.append(f"portfolio.yaml projects.featured[{pid}]: missing 'tags' and career.yaml lacks 'stack'")
        check_localized(item.get("description"), f"portfolio.yaml projects.featured[{pid}].description", errors)
        if "tags" in item:
            check_localized_list(item["tags"], f"portfolio.yaml projects.featured[{pid}].tags", errors)
        for midx, m in enumerate(item.get("media", [])):
            check_static_asset(m.get("src"), f"portfolio.yaml projects.featured[{pid}].media[{midx}].src", errors)
            check_localized(m.get("alt"), f"portfolio.yaml projects.featured[{pid}].media[{midx}].alt", errors)
            check_localized(m.get("caption"), f"portfolio.yaml projects.featured[{pid}].media[{midx}].caption", errors)

    for item in projs.get("archive", []):
        pid = item.get("id")
        canon = indexes.get("projects", {}).get(pid)
        if canon is None:
            errors.append(f"portfolio.yaml projects.archive: unknown id '{pid}'")
        else:
            if "tags" not in item and not canon.get("stack"):
                errors.append(f"portfolio.yaml projects.archive[{pid}]: missing 'tags' and career.yaml lacks 'stack'")
        check_localized(item.get("description"), f"portfolio.yaml projects.archive[{pid}].description", errors)
        if "tags" in item:
            check_localized_list(item["tags"], f"portfolio.yaml projects.archive[{pid}].tags", errors)

    for item in portfolio.get("education", {}).get("featured", []):
        eid = item.get("id")
        canon = indexes.get("education", {}).get(eid)
        if canon is None:
            errors.append(f"portfolio.yaml education.featured: unknown id '{eid}'")
        elif "description" not in item and not canon.get("note"):
            errors.append(f"portfolio.yaml education.featured[{eid}]: missing 'description' and career.yaml lacks 'note'")
        check_static_asset(item.get("logo"), f"portfolio.yaml education.featured[{eid}].logo", errors)
        if "description" in item:
            check_localized(item["description"], f"portfolio.yaml education.featured[{eid}].description", errors)

    for item in portfolio.get("certificates", {}).get("archive", []):
        cid = item.get("id")
        if cid not in indexes.get("certs", {}):
            errors.append(f"portfolio.yaml certificates.archive: unknown cert id '{cid}'")
        check_localized_list(item.get("tags"), f"portfolio.yaml certificates.archive[{cid}].tags", errors)


def main() -> int:
    errors: list[str] = []
    career = load_yaml(CAREER_PATH)
    indexes, all_tracks = validate_career(career, errors)

    profile_files = sorted(PROFILES_DIR.glob("*.yaml")) + sorted((PROFILES_DIR / "applications").glob("*.yaml"))
    if not profile_files:
        errors.append("No profile YAML files found under cv/data/profiles/")

    for pfile in profile_files:
        validate_profile(pfile, indexes, all_tracks, errors)

    portfolio = load_yaml(PORTFOLIO_PATH)
    validate_portfolio(portfolio, indexes, errors)

    if errors:
        print("Validation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"Validated {CAREER_PATH.relative_to(ROOT)}, {PORTFOLIO_PATH.relative_to(ROOT)}, "
        f"and {len(profile_files)} profile(s) successfully."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
