"""trash(휴지통 이동·백업·롤백) 책임용 시험"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from helpers import copy_repo

from harness_verify.trash import backup_to_trash, move_to_trash


class TrashOpsTest(unittest.TestCase):
    """휴지통 이동·백업 및 기록 실패 시 원상 복구 시험"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        copy_repo(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_move_to_trash_moves_and_logs(self) -> None:
        """대상 파일을 휴지통으로 옮기고 README.md에 기록"""
        target = self.root / ".cursor/rules/custom-user.mdc"
        target.write_text("move me\n", encoding="utf-8")
        move_to_trash(self.root, target, "테스트 이동", "2026-12-28-test")
        self.assertFalse(target.exists())
        log = (self.root / ".local/trash/README.md").read_text(encoding="utf-8")
        self.assertIn(".cursor/rules/custom-user.mdc", log)

    def test_move_to_trash_rolls_back_when_log_write_fails(self) -> None:
        """휴지통 기록 쓰기 실패 시 원 파일을 원래 위치로 복구"""
        target = self.root / ".cursor/rules/custom-user.mdc"
        target.write_text("keep me\n", encoding="utf-8")
        with patch.object(Path, "write_bytes", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                move_to_trash(self.root, target, "테스트", "2026-12-28-test")
        self.assertTrue(target.exists())
        self.assertEqual(target.read_text(encoding="utf-8"), "keep me\n")

    def test_backup_to_trash_preserves_source_and_cleans_on_log_failure(self) -> None:
        """백업 시 원본 유지·본문 동일·기록 추가 및 기록 실패 시 백업본 정리"""
        target = self.root / "AGENTS.md"
        backup_to_trash(self.root, target, "백업 테스트", "2026-12-28-bak")
        backup = self.root / ".local/trash/2026-12-28-bak/AGENTS.md"
        self.assertTrue(target.exists() and backup.exists())
        self.assertEqual(backup.read_bytes(), target.read_bytes())
        log = (self.root / ".local/trash/README.md").read_text(encoding="utf-8")
        self.assertIn("| AGENTS.md |", log)

        with patch.object(Path, "write_bytes", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                backup_to_trash(self.root, target, "실패 테스트", "2026-12-28-fail")
        self.assertTrue(target.exists())
        self.assertFalse((self.root / ".local/trash/2026-12-28-fail/AGENTS.md").exists())


if __name__ == "__main__":
    unittest.main()
