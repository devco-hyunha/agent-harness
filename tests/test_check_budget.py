"""check_budget 책임용 시험"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from helpers import copy_repo

from harness_verify.check_budget import check_budget
from harness_verify.constants import MAX_ALWAYS_ON_CHARS


class CheckBudgetTest(unittest.TestCase):
    """상시 컨텍스트 글자 합계 상한 검증 시험"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        copy_repo(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_passes_within_budget(self) -> None:
        """상한 이내일 때 오류 0건 반환"""
        errs, total = check_budget(self.root, desc_total=100)
        self.assertEqual(errs, [])
        self.assertLessEqual(total, MAX_ALWAYS_ON_CHARS)

    def test_detects_budget_exceeded(self) -> None:
        """상시 글자 합계가 상한을 넘으면 FAIL 검출"""
        errs, total = check_budget(self.root, desc_total=MAX_ALWAYS_ON_CHARS + 1)
        self.assertGreater(total, MAX_ALWAYS_ON_CHARS)
        self.assertTrue(any("[budget]" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
