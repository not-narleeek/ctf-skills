#!/usr/bin/env python3
"""
Validate the CTF skill collection against the Agent Skills spec + pi rules.

Checks every skills/<name>/SKILL.md:
  - SKILL.md exists
  - YAML frontmatter parses and has required `name` + `description`
  - name: 1-64 chars, lowercase a-z/0-9/hyphens, no leading/trailing/consecutive
    hyphens  (regex: ^[a-z0-9]+(-[a-z0-9]+)*$)
  - description: <= 1024 chars
  - warns on optional fields (license, compatibility) and on name != dir name

Exits non-zero if any ERROR is found. Warnings go to stderr but don't fail.

Run:  python3 scripts/validate-skills.py   (or: npm run check-skills)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover
    yaml = None  # type: ignore

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
NAME_MAX = 64
DESC_MAX = 1024
ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"


def parse_frontmatter(text: str) -> tuple[dict | None, str | None]:
    """Return (frontmatter_dict, error)."""
    if not text.startswith("---"):
        return None, "missing leading '---' frontmatter delimiter"
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, "frontmatter not closed with a second '---'"
    raw = parts[1]
    if yaml is not None:
        try:
            data = yaml.safe_load(raw) or {}
        except yaml.YAMLError as e:
            return None, f"YAML parse error: {e}"
        if not isinstance(data, dict):
            return None, "frontmatter is not a mapping"
        return data, None
    # Minimal fallback parser (top-level scalar fields only)
    data: dict = {}
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            continue
        k, _, v = line.partition(":")
        data[k.strip()] = v.strip().strip("\"'")
    return data, None


def validate(skill_dir: Path) -> list[str]:
    """Return a list of issue strings (prefixed ERROR/WARN). Empty = clean."""
    issues: list[str] = []
    name = skill_dir.name
    skillmd = skill_dir / "SKILL.md"
    if not skillmd.is_file():
        return [f"ERROR: {name}/SKILL.md not found"]

    text = skillmd.read_text(encoding="utf-8")
    fm, err = parse_frontmatter(text)
    if err:
        return [f"ERROR: {name}: {err}"]

    # required: name
    skill_name = fm.get("name")
    if not skill_name:
        issues.append(f"ERROR: {name}: missing required 'name'")
    else:
        skill_name = str(skill_name)
        if len(skill_name) > NAME_MAX:
            issues.append(f"ERROR: {name}: name exceeds {NAME_MAX} chars ({len(skill_name)})")
        if not NAME_RE.match(skill_name):
            issues.append(
                f"ERROR: {name}: invalid name '{skill_name}' (lowercase a-z/0-9/hyphens, "
                "no leading/trailing/consecutive hyphens)"
            )
        if skill_name != name:
            issues.append(
                f"WARN: {name}: frontmatter name '{skill_name}' differs from directory '{name}' "
                "(pi allows this; the Agent Skills standard disallows it)"
            )

    # required: description
    desc = fm.get("description")
    if not desc or not str(desc).strip():
        issues.append(f"ERROR: {name}: missing required 'description' (skill will not load)")
    elif len(str(desc)) > DESC_MAX:
        issues.append(f"ERROR: {name}: description exceeds {DESC_MAX} chars ({len(str(desc))})")

    # optional fields (warn only)
    for opt in ("license", "compatibility"):
        if opt not in fm:
            issues.append(f"WARN: {name}: no '{opt}' field (optional)")

    # allowed-tools sanity: must be space-delimited string
    at = fm.get("allowed-tools")
    if at is not None and not isinstance(at, str):
        issues.append(f"WARN: {name}: 'allowed-tools' should be a space-delimited string")

    return issues


def main() -> int:
    if not SKILLS_DIR.is_dir():
        print(f"ERROR: skills directory not found at {SKILLS_DIR}", file=sys.stderr)
        return 2

    skill_dirs = sorted(d for d in SKILLS_DIR.iterdir() if d.is_dir())
    if not skill_dirs:
        print("ERROR: no skill directories found under skills/", file=sys.stderr)
        return 2

    errors = 0
    warnings = 0
    print(f"Validating {len(skill_dirs)} skill(s) under skills/...\n")
    print(f"{'skill':<20} {'name':<20} status")
    print("-" * 60)
    for d in skill_dirs:
        text = (d / "SKILL.md").read_text(encoding="utf-8") if (d / "SKILL.md").is_file() else ""
        fm, _ = parse_frontmatter(text)
        nm = str((fm or {}).get("name", "?")) if fm else "?"
        issues = validate(d)
        errs = [i for i in issues if i.startswith("ERROR")]
        warns = [i for i in issues if i.startswith("WARN")]
        errors += len(errs)
        warnings += len(warns)
        status = "OK" if not errs else f"{len(errs)} error(s)"
        if warns and not errs:
            status += f" / {len(warns)} warn"
        marker = "✖" if errs else "✓"
        print(f"{marker} {d.name:<18} {nm:<20} {status}")
        for i in issues:
            print(f"    {i}")

    print("-" * 60)
    print(f"\n{len(skill_dirs)} skills: {errors} error(s), {warnings} warning(s)")
    if errors:
        print("RESULT: FAIL", file=sys.stderr)
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
