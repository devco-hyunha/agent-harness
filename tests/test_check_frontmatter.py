"""check_frontmatter_and_limits 책임용 시험"""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from helpers import copy_repo

from harness_verify.check_frontmatter import check_frontmatter_and_limits


class CheckFrontmatterTest(unittest.TestCase):
    """스킬 개수·줄/글자 상한·frontmatter 검증 시험"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        copy_repo(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_passes_on_valid_repo(self) -> None:
        """정상 정본에서 오류 0건과 스킬 12개 반환"""
        errs, desc_total, count = check_frontmatter_and_limits(self.root)
        self.assertEqual(errs, [])
        self.assertEqual(count, 12)
        self.assertGreater(desc_total, 0)

    def test_detects_skill_count_mismatch(self) -> None:
        """스킬 폴더 삭제 시 스킬 개수 불일치 검출"""
        shutil.rmtree(self.root / "skills/eli5-clarity")
        errs, _, count = check_frontmatter_and_limits(self.root)
        self.assertEqual(count, 11)
        self.assertTrue(any("[skills]" in e for e in errs))

    def test_detects_line_and_char_limits(self) -> None:
        """80줄 및 3,500자 상한 초과 시 검출"""
        target = self.root / "skills/eli5-clarity/SKILL.md"
        base = target.read_text(encoding="utf-8")
        target.write_text(base + ("\n" + "a" * 50) * 85, encoding="utf-8")
        errs, _, _ = check_frontmatter_and_limits(self.root)
        self.assertTrue(any("줄 >" in e for e in errs))
        self.assertTrue(any("자 >" in e for e in errs))

    def test_detects_frontmatter_key_name_and_desc_errors(self) -> None:
        """허용 외 키·name 불일치·빈 description 검출"""
        target = self.root / "skills/eli5-clarity/SKILL.md"
        target.write_text("---\nname: wrong-name\ndescription:\nextra: yes\n---\n본문\n", encoding="utf-8")
        errs, _, _ = check_frontmatter_and_limits(self.root)
        self.assertTrue(any("허용 키 위반" in e for e in errs))
        self.assertTrue(any("name 불일치" in e for e in errs))
        self.assertTrue(any("description 길이 위반" in e for e in errs))

    def test_detects_invalid_utf8_without_traceback(self) -> None:
        """잘못된 UTF-8 바이트 파일에서 예외 없이 FAIL 보고"""
        target = self.root / "skills/eli5-clarity/SKILL.md"
        target.write_bytes(b"\xff\xfeinvalid")
        errs, _, _ = check_frontmatter_and_limits(self.root)
        self.assertTrue(any("[encoding]" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
