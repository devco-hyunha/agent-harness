"""하네스 검증용 파일 읽기·해시·파싱·대상 수집 도구"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .constants import FRONTMATTER_RE, MARKER_BEGIN, MARKER_END


def sha256_bytes(path: Path) -> str:
    """파일 바이트 SHA-256 해시 반환"""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_utf8_safe(path: Path) -> tuple[str | None, str | None]:
    """UTF-8 텍스트 안전 읽기 (실패 시 오류 메시지 반환)"""
    try:
        return path.read_text(encoding="utf-8"), None
    except (OSError, UnicodeDecodeError) as exc:
        return None, f"{type(exc).__name__}: {exc}"


def extract_marker_blocks(text: str) -> tuple[list[str], str | None]:
    """문서의 모든 마커 구간 추출 (짝 불일치 시 오류 반환)"""
    begins = [m.start() for m in re.finditer(re.escape(MARKER_BEGIN), text)]
    ends = [m.start() for m in re.finditer(re.escape(MARKER_END), text)]
    if len(begins) != len(ends):
        return [], f"마커 짝 불일치 (begin={len(begins)}, end={len(ends)})"
    blocks: list[str] = []
    for start, end in zip(begins, ends):
        if end < start:
            return [], "마커 순서 오류 (end가 begin보다 앞섬)"
        blocks.append(text[start : end + len(MARKER_END)])
    return blocks, None


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, str | None]:
    """SKILL.md YAML frontmatter 단순 파싱"""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None, "frontmatter 누락"
    data: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if not line.strip():
            continue
        if ":" not in line:
            return None, f"잘못된 frontmatter 줄: {line}"
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip()
    return data, None


def collect_canonical_files(root: Path) -> list[Path]:
    """검증 대상 정본 파일 목록 수집"""
    targets: list[Path] = []
    for rel in ("AGENTS.md", "CLAUDE.md", "README.md", "VERSION", ".gitattributes"):
        p = root / rel
        if p.exists():
            targets.append(p)
    for folder, suffixes in (
        ("harness", {".md"}),
        ("skills", {".md"}),
        ("templates", {".md"}),
        ("adapters/cursor", {".mdc", ".json"}),
        ("scripts", {".py"}),
        ("tests", {".py"}),
    ):
        base = root / folder
        if base.exists():
            for p in sorted(base.rglob("*")):
                if p.is_file() and p.suffix in suffixes and "__pycache__" not in p.parts:
                    targets.append(p)
    return targets


def tree_hashes(base: Path) -> dict[str, str]:
    """폴더 내 모든 파일의 상대경로-해시 맵 반환"""
    if not base.exists():
        return {}
    return {
        p.relative_to(base).as_posix(): sha256_bytes(p)
        for p in sorted(base.rglob("*"))
        if p.is_file()
    }
