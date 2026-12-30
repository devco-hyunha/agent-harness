"""검증기 시험용 임시 저장소 복사 헬퍼"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))


def copy_repo(dst: Path) -> None:
    """검증 대상 정본과 사본을 임시 디렉터리로 복사"""
    for rel in ("AGENTS.md", "CLAUDE.md", "README.md", "VERSION", ".gitattributes"):
        shutil.copyfile(REPO_ROOT / rel, dst / rel)
    for folder in (
        "harness",
        "skills",
        "templates",
        "adapters",
        ".agents",
        ".claude",
        ".cursor",
        "scripts",
        "tests",
    ):
        shutil.copytree(
            REPO_ROOT / folder,
            dst / folder,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
