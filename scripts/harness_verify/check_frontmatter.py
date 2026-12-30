"""스킬 frontmatter, 줄·글자 수, 개수 검사"""

from __future__ import annotations

from pathlib import Path

from .constants import (
    EXPECTED_SKILL_COUNT,
    MAX_DESC_CHARS,
    MAX_SKILL_CHARS,
    MAX_SKILL_LINES,
    NAME_RE,
)
from .io_utils import parse_frontmatter, read_utf8_safe


def check_frontmatter_and_limits(root: Path) -> tuple[list[str], int, int]:
    """스킬 frontmatter, 줄·글자 수, 스킬 개수 검증"""
    errors: list[str] = []
    desc_total = 0
    skills_dir = root / "skills"
    if not skills_dir.exists():
        return ["[frontmatter] skills/ 폴더 누락"], 0, 0

    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    if len(skill_dirs) != EXPECTED_SKILL_COUNT:
        errors.append(f"[skills] 스킬 개수 불일치: {len(skill_dirs)} != {EXPECTED_SKILL_COUNT}")

    for skill_dir in skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"[frontmatter] SKILL.md 누락: skills/{skill_dir.name}")
            continue
        text, read_err = read_utf8_safe(skill_md)
        if read_err or text is None:
            errors.append(f"[encoding] {skill_md.relative_to(root).as_posix()}: {read_err}")
            continue
        lines = text.splitlines()
        if len(lines) > MAX_SKILL_LINES:
            errors.append(f"[limit] skills/{skill_dir.name}/SKILL.md: {len(lines)}줄 > {MAX_SKILL_LINES}줄")
        if len(text) > MAX_SKILL_CHARS:
            errors.append(f"[limit] skills/{skill_dir.name}/SKILL.md: {len(text)}자 > {MAX_SKILL_CHARS}자")

        fm, err = parse_frontmatter(text)
        if err or fm is None:
            errors.append(f"[frontmatter] skills/{skill_dir.name}/SKILL.md: {err}")
            continue
        if set(fm.keys()) != {"name", "description"}:
            errors.append(f"[frontmatter] skills/{skill_dir.name}/SKILL.md: 허용 키 위반 ({sorted(fm.keys())})")
        name = fm.get("name", "")
        desc = fm.get("description", "")
        if name != skill_dir.name or not NAME_RE.match(name):
            errors.append(f"[frontmatter] skills/{skill_dir.name}/SKILL.md: name 불일치 ({name})")
        if not (1 <= len(desc) <= MAX_DESC_CHARS):
            errors.append(f"[frontmatter] skills/{skill_dir.name}/SKILL.md: description 길이 위반 ({len(desc)})")
        desc_total += len(desc)
    return errors, desc_total, len(skill_dirs)
