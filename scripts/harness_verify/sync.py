"""하네스 사본 안전 동기화 (정본 사전 검증 + 변경·잉여 사본 휴지통 백업)"""

from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from .io_utils import extract_marker_blocks, read_utf8_safe, sha256_bytes
from .trash import backup_to_trash, move_to_trash


def _copy_with_backup(root: Path, src: Path, dst: Path, reason: str, tag: str) -> None:
    """대상 파일 내용이 다르면 덮어쓰기 전 휴지통에 백업 후 복사"""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.is_file() and sha256_bytes(dst) != sha256_bytes(src):
        move_to_trash(root, dst, reason, tag)
    shutil.copyfile(src, dst)


def _sync_tree_safe(root: Path, src: Path, dst: Path, tag: str) -> None:
    """정본 트리 복사 및 잉여·변경 사본 휴지통 백업"""
    dst.mkdir(parents=True, exist_ok=True)
    src_rels = {p.relative_to(src).as_posix() for p in src.rglob("*") if p.is_file()}
    for existing in [p for p in sorted(dst.rglob("*")) if p.is_file()]:
        if existing.relative_to(dst).as_posix() not in src_rels:
            move_to_trash(root, existing, "동기화 시 정본에 없는 사본 정리", tag)
    for rel in sorted(src_rels):
        _copy_with_backup(root, src / rel, dst / rel, "동기화 전 변경된 사본 백업", tag)
    for d in sorted((p for p in dst.rglob("*") if p.is_dir()), reverse=True):
        if not any(d.iterdir()):
            d.rmdir()


def run_sync(root: Path) -> list[str]:
    """정본 내용 사전 검증 후 3벌·마커·Cursor mdc를 안전하게 동기화"""
    src_skills = root / "skills"
    tmpl_path = root / "templates/AGENTS.harness.md"
    agents_path = root / "AGENTS.md"
    adapter_dir = root / "adapters/cursor"

    if not src_skills.is_dir() or not any(src_skills.glob("*/SKILL.md")):
        return ["[sync] 정본 skills/ 폴더가 없거나 비어 동기화를 중단했습니다."]
    tmpl_text, tmpl_err = read_utf8_safe(tmpl_path)
    if tmpl_err or tmpl_text is None:
        return [f"[sync] templates/AGENTS.harness.md 읽기 실패: {tmpl_err}"]
    if not tmpl_text.strip():
        return ["[sync] templates/AGENTS.harness.md 파일이 비어 동기화를 중단했습니다."]
    tmpl_blocks, tmpl_mk_err = extract_marker_blocks(tmpl_text)
    if tmpl_mk_err or len(tmpl_blocks) != 1:
        detail = f"err={tmpl_mk_err}" if tmpl_mk_err else f"count={len(tmpl_blocks)}"
        return [f"[sync] templates/AGENTS.harness.md 마커 오류로 중단 ({detail})"]
    agents_text, agents_err = read_utf8_safe(agents_path)
    if agents_err or agents_text is None:
        return [f"[sync] AGENTS.md 읽기 실패: {agents_err}"]
    blocks, mk_err = extract_marker_blocks(agents_text)
    if mk_err or len(blocks) != 1:
        detail = f"err={mk_err}" if mk_err else f"count={len(blocks)}"
        return [f"[sync] AGENTS.md 마커 오류로 동기화 중단 ({detail})"]
    adapter_mdcs = {p.name: p for p in sorted(adapter_dir.glob("*.mdc"))} if adapter_dir.is_dir() else {}
    if not adapter_mdcs:
        return ["[sync] 정본 adapters/cursor/*.mdc가 없어 동기화를 중단했습니다."]

    tag = datetime.now().strftime("%Y-%m-%d") + "-sync"
    for mirror in (".agents/skills", ".claude/skills"):
        _sync_tree_safe(root, src_skills, root / mirror, tag)
        print(f"[sync] skills -> {mirror}")

    updated_bytes = agents_text.replace(blocks[0], tmpl_text.strip(), 1).replace("\r\n", "\n").encode("utf-8")
    if updated_bytes != agents_path.read_bytes():
        backup_to_trash(root, agents_path, "동기화 전 AGENTS.md 마커 변경 백업", tag)
        agents_path.write_bytes(updated_bytes)
    print("[sync] templates/AGENTS.harness.md -> AGENTS.md marker")

    cursor_dir = root / ".cursor/rules"
    cursor_dir.mkdir(parents=True, exist_ok=True)
    for existing in sorted(cursor_dir.glob("*.mdc")):
        if existing.name not in adapter_mdcs:
            move_to_trash(root, existing, "동기화 시 정본에 없는 Cursor 규칙 정리", tag)
    for name, src in adapter_mdcs.items():
        _copy_with_backup(root, src, cursor_dir / name, "동기화 전 변경된 Cursor 규칙 백업", tag)
        print(f"[sync] adapters/cursor/{name} -> .cursor/rules/{name}")
    return []
