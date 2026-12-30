"""상시 컨텍스트 글자 합계 상한 검사"""

from __future__ import annotations

from pathlib import Path

from .constants import MAX_ALWAYS_ON_CHARS
from .io_utils import extract_marker_blocks, read_utf8_safe


def check_budget(root: Path, desc_total: int) -> tuple[list[str], int]:
    """상시 글자 합계 상한 검증"""
    errors: list[str] = []
    agents_text, a_err = read_utf8_safe(root / "AGENTS.md")
    if a_err or agents_text is None:
        return [f"[budget] AGENTS.md 읽기 실패: {a_err}"], 0
    blocks, _ = extract_marker_blocks(agents_text)
    marker = blocks[0] if len(blocks) == 1 else ""

    claude_path = root / "CLAUDE.md"
    claude = ""
    if claude_path.exists():
        c_text, c_err = read_utf8_safe(claude_path)
        if c_err or c_text is None:
            errors.append(f"[budget] CLAUDE.md 읽기 실패: {c_err}")
        else:
            claude = c_text

    mdc_total = 0
    cursor_dir = root / ".cursor/rules"
    if cursor_dir.exists():
        for p in sorted(cursor_dir.glob("*.mdc")):
            m_text, m_err = read_utf8_safe(p)
            if m_err or m_text is None:
                errors.append(f"[budget] {p.relative_to(root).as_posix()} 읽기 실패: {m_err}")
            else:
                mdc_total += len(m_text)

    total = len(marker) + len(claude) + mdc_total + desc_total
    if total > MAX_ALWAYS_ON_CHARS:
        errors.append(f"[budget] 상시 글자 합계 초과: {total} > {MAX_ALWAYS_ON_CHARS}")
    return errors, total
