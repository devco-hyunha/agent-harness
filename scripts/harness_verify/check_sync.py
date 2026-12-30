"""정본·사본 동기화, 필수 프로파일, 표 일치 검사"""

from __future__ import annotations

from pathlib import Path

from .constants import REQUIRED_PROFILES, TOOL_ROW_RE
from .io_utils import extract_marker_blocks, read_utf8_safe, sha256_bytes, tree_hashes


def check_sync_and_tables(root: Path) -> list[str]:
    """필수 프로파일, 3벌 스킬, 마커 1회 일치, Cursor mdc, README 표 검증"""
    errors: list[str] = []

    for prof_rel in REQUIRED_PROFILES:
        prof_path = root / prof_rel
        if not prof_path.is_file():
            errors.append(f"[profile] 필수 프로파일 파일 누락: {prof_rel}")
        else:
            _, p_err = read_utf8_safe(prof_path)
            if p_err:
                errors.append(f"[profile] {prof_rel} 읽기 실패: {p_err}")

    src_hashes = tree_hashes(root / "skills")
    for mirror in (".agents/skills", ".claude/skills"):
        dst_hashes = tree_hashes(root / mirror)
        if src_hashes != dst_hashes:
            missing = len(set(src_hashes) - set(dst_hashes))
            extra = len(set(dst_hashes) - set(src_hashes))
            diff = sum(1 for k in set(src_hashes) & set(dst_hashes) if src_hashes[k] != dst_hashes[k])
            errors.append(f"[sync] {mirror} 불일치 (누락={missing}, 잉여={extra}, 변경={diff})")

    tmpl_text, tmpl_err = read_utf8_safe(root / "templates/AGENTS.harness.md")
    agents_text, agents_err = read_utf8_safe(root / "AGENTS.md")
    if tmpl_err or tmpl_text is None:
        errors.append(f"[sync] templates/AGENTS.harness.md 읽기 실패: {tmpl_err}")
    elif agents_err or agents_text is None:
        errors.append(f"[sync] AGENTS.md 읽기 실패: {agents_err}")
    else:
        blocks, mk_err = extract_marker_blocks(agents_text)
        if mk_err:
            errors.append(f"[sync] AGENTS.md 마커 오류: {mk_err}")
        elif len(blocks) != 1:
            errors.append(f"[sync] AGENTS.md 마커 개수 오류: {len(blocks)}개 (정확히 1개 필요)")
        elif blocks[0].strip() != tmpl_text.strip():
            errors.append("[sync] AGENTS.md 마커 블록과 templates/AGENTS.harness.md 불일치")

    adapter_dir = root / "adapters/cursor"
    adapter_mdcs = {p.name: sha256_bytes(p) for p in sorted(adapter_dir.glob("*.mdc"))} if adapter_dir.is_dir() else {}
    if not adapter_mdcs:
        errors.append("[sync] adapters/cursor/*.mdc 정본 파일 누락")
    cursor_dir = root / ".cursor/rules"
    cursor_mdcs = {p.name: sha256_bytes(p) for p in sorted(cursor_dir.glob("*.mdc"))} if cursor_dir.exists() else {}
    for name in sorted(set(adapter_mdcs) - set(cursor_mdcs)):
        errors.append(f"[sync] .cursor/rules/{name} 누락")
    for name in sorted(set(cursor_mdcs) - set(adapter_mdcs)):
        errors.append(f"[sync] .cursor/rules/{name} 잉여 파일")
    for name in sorted(set(adapter_mdcs) & set(cursor_mdcs)):
        if adapter_mdcs[name] != cursor_mdcs[name]:
            errors.append(f"[sync] .cursor/rules/{name} 해시 불일치")

    harness_text, h_err = read_utf8_safe(root / "harness/HARNESS.md")
    readme_text, r_err = read_utf8_safe(root / "README.md")
    if h_err or harness_text is None:
        errors.append(f"[table] harness/HARNESS.md 읽기 실패: {h_err}")
    elif r_err or readme_text is None:
        errors.append(f"[table] README.md 읽기 실패: {r_err}")
    else:
        h_rows = [m.group(0) for m in TOOL_ROW_RE.finditer(harness_text)]
        r_rows = [m.group(0) for m in TOOL_ROW_RE.finditer(readme_text)]
        if h_rows != r_rows or len(h_rows) != 4:
            errors.append("[table] README.md 지원 표와 harness/HARNESS.md 3절 표 불일치")
    return errors
