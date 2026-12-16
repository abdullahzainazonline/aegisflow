"""Skill registry metadata and script-path inspector for AegisFlow."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
SCRIPT_REF_RE = re.compile(r"(?:scripts|templates)/[A-Za-z0-9_.\-/]+")


@dataclass(frozen=True)
class SkillAuditResult:
    name: str
    path: Path
    valid: bool
    errors: list[str]


def inspect_skill_dir(skill_dir: Path) -> SkillAuditResult:
    """Validate a single skill directory's SKILL.md frontmatter and referenced local paths."""
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return SkillAuditResult(name=skill_dir.name, path=skill_dir, valid=False, errors=["Missing SKILL.md"])

    text = skill_md.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        return SkillAuditResult(
            name=skill_dir.name,
            path=skill_dir,
            valid=False,
            errors=["Missing or malformed YAML frontmatter in SKILL.md"],
        )

    try:
        meta = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        return SkillAuditResult(name=skill_dir.name, path=skill_dir, valid=False, errors=[f"Invalid YAML: {exc}"])

    if not isinstance(meta, dict):
        errors.append("Frontmatter must be a YAML mapping")
    else:
        if not meta.get("name"):
            errors.append("Frontmatter missing required `name` field")
        elif meta["name"] != skill_dir.name:
            errors.append(f"Frontmatter name `{meta['name']}` does not match directory `{skill_dir.name}`")
        if not meta.get("description"):
            errors.append("Frontmatter missing required `description` field")

    for rel_ref in SCRIPT_REF_RE.findall(text):
        target = skill_dir / rel_ref
        if not target.exists():
            errors.append(f"Referenced path `{rel_ref}` does not exist in {skill_dir.name}")

    return SkillAuditResult(name=skill_dir.name, path=skill_dir, valid=not errors, errors=errors)


def inspect_all_skills(skills_root: Path, only_names: set[str] | None = None) -> list[SkillAuditResult]:
    """Inspect all skill directories under skills_root (or a filtered subset)."""
    if not skills_root.exists():
        return []
    results: list[SkillAuditResult] = []
    for entry in sorted(skills_root.iterdir()):
        if not entry.is_dir() or entry.name.startswith("."):
            continue
        if only_names is not None and entry.name not in only_names:
            continue
        results.append(inspect_skill_dir(entry))
    return results
