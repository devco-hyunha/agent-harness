#!/usr/bin/env python3
"""하네스 정본 무결성 검증 및 사본 안전 동기화 CLI"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from harness_verify.check_budget import check_budget
from harness_verify.check_frontmatter import check_frontmatter_and_limits
from harness_verify.check_hygiene import check_forbidden_and_hygiene
from harness_verify.check_sync import check_sync_and_tables
from harness_verify.constants import MAX_ALWAYS_ON_CHARS
from harness_verify.sync import run_sync

ROOT = Path(__file__).resolve().parent.parent


def run_check(root: Path = ROOT) -> int:
    """전체 무결성 검사 실행 및 요약 출력"""
    fm_errors, desc_total, skill_count = check_frontmatter_and_limits(root)
    hyg_errors = check_forbidden_and_hygiene(root)
    sync_errors = check_sync_and_tables(root)
    bud_errors, total_chars = check_budget(root, desc_total)
    all_errors = fm_errors + hyg_errors + sync_errors + bud_errors
    print(
        f"[summary] skills={skill_count}, always_on_chars={total_chars}/{MAX_ALWAYS_ON_CHARS}, errors={len(all_errors)}"
    )
    for err in all_errors:
        print(f"  FAIL: {err}")
    return 1 if all_errors else 0


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    """CLI 인자 파싱 및 실행"""
    parser = argparse.ArgumentParser(description="agent-harness 검증 및 동기화")
    parser.add_argument("--sync", action="store_true", help="정본을 사본 위치로 안전 동기화")
    parser.add_argument("--check", action="store_true", help="무결성 전체 검증")
    args = parser.parse_args(argv)

    if not args.sync and not args.check:
        args.check = True

    if args.sync:
        sync_errors = run_sync(root)
        if sync_errors:
            for err in sync_errors:
                print(f"  FAIL: {err}")
            return 1

    if args.check:
        return run_check(root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
