"""금지 표현, 모델명 제한, 인코딩·언어·개행 위생 검사"""

from __future__ import annotations

import re
from pathlib import Path

from .constants import (
    FORBIDDEN_LITERALS,
    HANJA_KANA_RE,
    MODEL_NAMES_RE,
    MODEL_TABLE_ALLOWED,
    PERSONAL_PATH_RE,
)
from .io_utils import collect_canonical_files

_CLOUD_SECTION_5_RE = re.compile(r"(?ms)^## 5\.[^\n]*\n.*?(?=^## |\Z)")


def check_forbidden_and_hygiene(root: Path) -> list[str]:
    """모든 정본 파일의 금지 표현·모델명·인코딩·언어·CR 개행 검사"""
    errors: list[str] = []
    for path in collect_canonical_files(root):
        rel = path.relative_to(root).as_posix()
        try:
            raw = path.read_bytes()
        except OSError as exc:
            errors.append(f"[io] {rel}: {exc}")
            continue
        if b"\r" in raw:
            errors.append(f"[cr] CR 개행 포함: {rel}")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"[encoding] UTF-8 디코드 실패: {rel} ({exc})")
            continue
        if "\ufffd" in text:
            errors.append(f"[encoding] U+FFFD 포함: {rel}")
        hanja_hit = HANJA_KANA_RE.search(text)
        if hanja_hit:
            errors.append(f"[language] 한자/일본어 포함: {rel} ({hanja_hit.group(0)})")
        for token in FORBIDDEN_LITERALS:
            if token in text:
                errors.append(f"[forbidden] {rel}: '{token}'")
        path_hit = PERSONAL_PATH_RE.search(text)
        if path_hit:
            errors.append(f"[forbidden-path] {rel}: '{path_hit.group(0)}'")
        model_scope = _CLOUD_SECTION_5_RE.sub("", text, count=1) if rel in MODEL_TABLE_ALLOWED else text
        model_hit = MODEL_NAMES_RE.search(model_scope)
        if model_hit:
            errors.append(f"[forbidden-model] {rel}: '{model_hit.group(0)}' (모델 표 외부 사용)")
    return errors
