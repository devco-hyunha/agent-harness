"""verify_harness CLI 진입점(run_check·main) 책임용 시험"""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from helpers import copy_repo

import verify_harness


class VerifyHarnessCliTest(unittest.TestCase):
    """run_check 및 main CLI 종료 코드 검증 시험"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        copy_repo(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_run_check_returns_zero_on_valid_repo(self) -> None:
        """정상 저장소에서 run_check 종료 코드 0 반환"""
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = verify_harness.run_check(self.root)
        self.assertEqual(code, 0)
        self.assertIn("errors=0", buf.getvalue())

    def test_main_check_returns_nonzero_on_failure(self) -> None:
        """오류 발생 시 main --check 종료 코드 1 반환"""
        (self.root / ".cursor/rules/extra.mdc").write_text("extra\n", encoding="utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = verify_harness.main(["--check"], root=self.root)
        self.assertEqual(code, 1)
        self.assertIn("FAIL:", buf.getvalue())

    def test_main_sync_and_check_recovers_extra_file(self) -> None:
        """main --sync --check로 잉여 파일 정리 후 종료 코드 0 반환"""
        (self.root / ".cursor/rules/extra.mdc").write_text("extra\n", encoding="utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = verify_harness.main(["--sync", "--check"], root=self.root)
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
