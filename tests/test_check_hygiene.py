"""check_forbidden_and_hygiene 책임용 시험"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from helpers import copy_repo

from harness_verify.check_hygiene import check_forbidden_and_hygiene


class CheckHygieneTest(unittest.TestCase):
    """금지 표현·모델명·개인 경로·인코딩·언어·CR 위생 검증 시험"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        copy_repo(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_detects_model_name_with_korean_particle_and_in_code(self) -> None:
        """한글 조사가 붙은 모델명과 .py·adapters 내 모델명 검출"""
        harness = self.root / "harness/HARNESS.md"
        harness.write_text(harness.read_text(encoding="utf-8") + "\n예시: " + "son" + "net을 사용\n", encoding="utf-8")
        script = self.root / "scripts/verify_harness.py"
        script.write_text(script.read_text(encoding="utf-8") + "\n# " + "ter" + "ra\n", encoding="utf-8")
        adapter = self.root / "adapters/cursor/permissions.example.json"
        adapter.write_text(adapter.read_text(encoding="utf-8") + "\n" + "ne" + "on\n", encoding="utf-8")
        errs = check_forbidden_and_hygiene(self.root)
        self.assertTrue(any("[forbidden-model] harness/HARNESS.md" in e for e in errs))
        self.assertTrue(any("[forbidden-model] scripts/verify_harness.py" in e for e in errs))
        self.assertTrue(any("[forbidden-model] adapters/cursor/permissions.example.json" in e for e in errs))

    def test_detects_personal_paths_across_platforms(self) -> None:
        """Windows·macOS·WSL 개인 경로 대소문자 무관 검출"""
        for idx, sample in enumerate((
            "c:/" + "users/test/file",
            "/Users" + "/alice/work",
            "/mnt/c/" + "Users/alice",
        )):
            target = self.root / f"harness/tmp_{idx}.md"
            target.write_text(f"경로: {sample}\n", encoding="utf-8")
        errs = check_forbidden_and_hygiene(self.root)
        self.assertEqual(sum(1 for e in errs if "[forbidden-path]" in e), 3)

    def test_detects_cr_ufffd_hanja_and_forbidden_literal(self) -> None:
        """CR 개행·U+FFFD·한자·금지 표현 검출"""
        target = self.root / "harness/HARNESS.md"
        bad = target.read_text(encoding="utf-8") + "\r\n" + "\ufffd" + "\u6f22\u5b57" + "GLOBAL_" + "HARNESS"
        target.write_bytes(bad.encode("utf-8"))
        errs = check_forbidden_and_hygiene(self.root)
        self.assertTrue(any("[cr]" in e for e in errs))
        self.assertTrue(any("[encoding] U+FFFD" in e for e in errs))
        self.assertTrue(any("[language]" in e for e in errs))
        self.assertTrue(any("[forbidden]" in e for e in errs))

    def test_detects_hygiene_violations_inside_tests_and_scripts(self) -> None:
        """tests/ 및 scripts/ 내 CR·U+FFFD·한자 검출"""
        test_file = self.root / "tests/helpers.py"
        raw = test_file.read_bytes() + b"\r\n# " + ("\ufffd\u6f22").encode("utf-8")
        test_file.write_bytes(raw)
        errs = check_forbidden_and_hygiene(self.root)
        self.assertTrue(any("[cr]" in e and "tests/helpers.py" in e for e in errs))
        self.assertTrue(any("[encoding] U+FFFD" in e and "tests/helpers.py" in e for e in errs))
        self.assertTrue(any("[language]" in e and "tests/helpers.py" in e for e in errs))

    def test_detects_model_name_outside_section_5_of_cloud_profile(self) -> None:
        """cloud.md 5절 바깥 및 중복 5절 제목에 모델명 삽입 시 검출"""
        cloud = self.root / "harness/profiles/cloud.md"
        cloud.write_text(cloud.read_text(encoding="utf-8") + "\n## 5. 중복\n예시: " + "op" + "us 사용\n", encoding="utf-8")
        errs = check_forbidden_and_hygiene(self.root)
        self.assertTrue(any("[forbidden-model] harness/profiles/cloud.md" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
