"""휴지통 이동·백업·기록 및 기록 실패 시 원상 복구 도구"""

from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

TRASH_HEADER = "# 휴지통 기록\n\n| 시각 | 원 경로 | 보관 경로 | 이유 | 근거 |\n|---|---|---|---|---|\n"


def _prepare_trash(root: Path, target: Path, tag: str) -> tuple[str, Path, Path, str]:
    """휴지통 목적지 경로와 기존 기록 본문 준비"""
    rel = target.relative_to(root).as_posix()
    dest = root / ".local/trash" / tag / rel
    suffix = 2
    while dest.exists():
        dest = root / ".local/trash" / f"{tag}-{suffix}" / rel
        suffix += 1
    readme = root / ".local/trash/README.md"
    readme.parent.mkdir(parents=True, exist_ok=True)
    existing = readme.read_text(encoding="utf-8") if readme.exists() else TRASH_HEADER
    return rel, dest, readme, existing


def _append_trash_log(readme: Path, existing: str, rel: str, dest_rel: str, reason: str) -> None:
    """휴지통 README.md에 이동·백업 이력 1줄 기록"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"| {now} | {rel} | {dest_rel} | {reason} | verify_harness --sync |\n"
    readme.write_bytes((existing + entry).replace("\r\n", "\n").encode("utf-8"))


def move_to_trash(root: Path, target: Path, reason: str, tag: str) -> None:
    """영구 삭제 대신 .local/trash/로 옮기고 기록 실패 시 원 경로로 복구"""
    rel, dest, readme, existing = _prepare_trash(root, target, tag)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(target), str(dest))
    try:
        _append_trash_log(readme, existing, rel, dest.relative_to(root).as_posix(), reason)
    except OSError:
        shutil.move(str(dest), str(target))
        raise


def backup_to_trash(root: Path, target: Path, reason: str, tag: str) -> None:
    """원본을 유지한 채 사본을 .local/trash/에 백업하고 실패 시 백업본 정리"""
    rel, dest, readme, existing = _prepare_trash(root, target, tag)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(target, dest)
    try:
        _append_trash_log(readme, existing, rel, dest.relative_to(root).as_posix(), reason)
    except OSError:
        dest.unlink(missing_ok=True)
        raise
