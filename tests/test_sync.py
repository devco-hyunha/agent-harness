"""run_sync 안전 동기화 책임용 시험"""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from helpers import copy_repo

from harness_verify.sync import run_sync


class RunSyncTest(unittest.TestCase):
    """사전 검증·무파괴 중단·변경 사본 및 AGENTS.md 백업 시험"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        copy_repo(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_sync_backs_up_extra_and_modified_copies_to_trash(self) -> None:
        """정본에 없는 파일과 수정된 사본을 휴지통으로 옮기고 기록"""
        custom_mdc = self.root / ".cursor/rules/custom-user.mdc"
        custom_mdc.write_text("user rule\n", encoding="utf-8")
        edited = self.root / ".claude/skills/eli5-clarity/SKILL.md"
        edited.write_text("local edit\n", encoding="utf-8")

        self.assertEqual(run_sync(self.root), [])
        self.assertFalse(custom_mdc.exists())
        log = (self.root / ".local/trash/README.md").read_text(encoding="utf-8")
        self.assertIn(".cursor/rules/custom-user.mdc", log)
        self.assertIn(".claude/skills/eli5-clarity/SKILL.md", log)

    def test_sync_agents_md_byte_compare_skip_and_crlf_backup(self) -> None:
        """AGENTS.md 동일 바이트면 백업·재쓰기 생략, CRLF·내용 변경 시 백업 후 갱신"""
        agents, trash_dir = self.root / "AGENTS.md", self.root / ".local/trash"
        orig_bytes = agents.read_bytes()
        with patch.object(Path, "write_bytes", side_effect=AssertionError("unexpected write")):
            self.assertEqual(run_sync(self.root), [])
        self.assertFalse(trash_dir.exists())

        agents.write_bytes(orig_bytes.replace(b"\n", b"\r\n"))
        self.assertEqual(run_sync(self.root), [])
        self.assertEqual(agents.read_bytes(), orig_bytes)
        before_lines = (trash_dir / "README.md").read_text(encoding="utf-8").splitlines()
        self.assertTrue(any("| AGENTS.md |" in line for line in before_lines))

        agents.write_bytes(orig_bytes.replace("공통 핵심".encode("utf-8"), "변경된 핵심".encode("utf-8"), 1))
        self.assertNotIn(b"\r", agents.read_bytes())
        self.assertEqual(run_sync(self.root), [])
        self.assertEqual(agents.read_bytes(), orig_bytes)
        after_lines = (trash_dir / "README.md").read_text(encoding="utf-8").splitlines()
        self.assertTrue(any("| AGENTS.md |" in line for line in after_lines[len(before_lines) :]))

    def test_sync_aborts_on_empty_skills_and_empty_template(self) -> None:
        """빈 skills/ 또는 빈 템플릿이면 무파괴 중단 및 명확한 오류 반환"""
        shutil.rmtree(self.root / "skills")
        (self.root / "skills").mkdir()
        self.assertTrue(len(run_sync(self.root)) > 0)
        self.assertTrue((self.root / ".claude/skills/harness-router/SKILL.md").exists())

        shutil.copytree(self.root / ".claude/skills", self.root / "skills", dirs_exist_ok=True)
        (self.root / "templates/AGENTS.harness.md").write_text("", encoding="utf-8")
        before = (self.root / "AGENTS.md").read_text(encoding="utf-8")
        errs = run_sync(self.root)
        self.assertTrue(len(errs) > 0 and "None" not in errs[0])
        self.assertEqual((self.root / "AGENTS.md").read_text(encoding="utf-8"), before)

    def test_sync_aborts_on_marker_errors_and_empty_adapters(self) -> None:
        """마커 없는 템플릿·AGENTS.md 마커 중복·빈 adapters/cursor 시 무파괴 중단"""
        tmpl, agents = self.root / "templates/AGENTS.harness.md", self.root / "AGENTS.md"
        mdc, trash_dir = self.root / ".cursor/rules/agent-harness.mdc", self.root / ".local/trash"
        orig_tmpl, orig_agents, orig_mdc = tmpl.read_text(encoding="utf-8"), agents.read_text(encoding="utf-8"), mdc.read_bytes()
        tmpl.write_text("마커 없음\n", encoding="utf-8")
        self.assertTrue(any("마커 오류" in e and "None" not in e for e in run_sync(self.root)))
        self.assertEqual(agents.read_text(encoding="utf-8"), orig_agents)
        self.assertFalse(trash_dir.exists())
        tmpl.write_text(orig_tmpl, encoding="utf-8")
        dup_agents = orig_agents + "\n" + orig_tmpl
        agents.write_text(dup_agents, encoding="utf-8")
        self.assertTrue(any("AGENTS.md 마커 오류" in e and "None" not in e for e in run_sync(self.root)))
        self.assertEqual(agents.read_text(encoding="utf-8"), dup_agents)
        self.assertFalse(trash_dir.exists())
        agents.write_text(orig_agents, encoding="utf-8")
        for p in (self.root / "adapters/cursor").glob("*.mdc"):
            p.unlink()
        self.assertTrue(any("adapters/cursor/*.mdc" in e and "None" not in e for e in run_sync(self.root)))
        self.assertEqual(mdc.read_bytes(), orig_mdc)
        self.assertFalse(trash_dir.exists())


if __name__ == "__main__":
    unittest.main()
