"""check_sync_and_tables 책임용 시험"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from helpers import copy_repo

from harness_verify.check_sync import check_sync_and_tables


class CheckSyncTest(unittest.TestCase):
    """3벌 동기화·마커·Cursor mdc·표·필수 프로파일 검증 시험"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        copy_repo(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_detects_three_way_skill_mismatch(self) -> None:
        """사본 스킬 변경 시 3벌 불일치 검출"""
        mirror = self.root / ".claude/skills/eli5-clarity/SKILL.md"
        mirror.write_text(mirror.read_text(encoding="utf-8") + "\n수정\n", encoding="utf-8")
        errs = check_sync_and_tables(self.root)
        self.assertTrue(any(".claude/skills 불일치" in e for e in errs))

    def test_detects_marker_duplicate_and_content_mismatch(self) -> None:
        """AGENTS.md 마커 중복 및 템플릿 내용 불일치 검출"""
        agents = self.root / "AGENTS.md"
        orig = agents.read_text(encoding="utf-8")
        agents.write_text(orig.replace("공통 핵심", "변경된 핵심", 1), encoding="utf-8")
        self.assertTrue(any("마커 블록과 templates/AGENTS.harness.md 불일치" in e for e in check_sync_and_tables(self.root)))

        tmpl = (self.root / "templates/AGENTS.harness.md").read_text(encoding="utf-8")
        agents.write_text(orig + "\n" + tmpl, encoding="utf-8")
        self.assertTrue(any("마커 개수 오류" in e for e in check_sync_and_tables(self.root)))

    def test_detects_cursor_mdc_extra_missing_and_hash_diff(self) -> None:
        """Cursor 규칙 잉여·누락·해시 불일치 검출"""
        (self.root / ".cursor/rules/extra.mdc").write_text("extra\n", encoding="utf-8")
        (self.root / ".cursor/rules/tool-call.mdc").unlink()
        ah = self.root / ".cursor/rules/agent-harness.mdc"
        ah.write_text(ah.read_text(encoding="utf-8") + "\n수정\n", encoding="utf-8")
        errs = check_sync_and_tables(self.root)
        self.assertTrue(any("extra.mdc 잉여 파일" in e for e in errs))
        self.assertTrue(any("tool-call.mdc 누락" in e for e in errs))
        self.assertTrue(any("agent-harness.mdc 해시 불일치" in e for e in errs))

    def test_detects_readme_table_mismatch_and_missing_profile(self) -> None:
        """README 주력 도구 표 불일치 및 필수 프로파일 누락 검출"""
        readme = self.root / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8").replace("| Cursor |", "| CursorX |", 1), encoding="utf-8")
        (self.root / "harness/profiles/cloud.md").unlink()
        errs = check_sync_and_tables(self.root)
        self.assertTrue(any("[table]" in e for e in errs))
        self.assertTrue(any("[profile]" in e and "cloud.md" in e for e in errs))

    def test_detects_empty_cursor_adapter_and_rules_dirs(self) -> None:
        """adapters/cursor와 .cursor/rules가 둘 다 비어 있어도 누락 검출"""
        for p in (self.root / "adapters/cursor").glob("*.mdc"):
            p.unlink()
        for p in (self.root / ".cursor/rules").glob("*.mdc"):
            p.unlink()
        errs = check_sync_and_tables(self.root)
        self.assertTrue(any("adapters/cursor/*.mdc 정본 파일 누락" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
