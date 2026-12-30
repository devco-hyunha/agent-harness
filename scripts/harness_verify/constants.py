"""하네스 검증 상수 및 정규식 모음"""

from __future__ import annotations

import re

MARKER_BEGIN = "<!-- agent-harness:begin -->"
MARKER_END = "<!-- agent-harness:end -->"

MAX_SKILL_LINES = 80
MAX_SKILL_CHARS = 3500
MAX_DESC_CHARS = 1024
MAX_ALWAYS_ON_CHARS = 5089
EXPECTED_SKILL_COUNT = 12

REQUIRED_PROFILES = (
    "harness/profiles/local.md",
    "harness/profiles/cloud.md",
)

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
HANJA_KANA_RE = re.compile(r"[\u4E00-\u9FFF\u3400-\u4DBF\u3040-\u309F\u30A0-\u30FF]")
TOOL_ROW_RE = re.compile(r"^\| (Claude Code|Cursor|Codex|OpenCode) \|.*\|$", re.MULTILINE)

# 금지 표현 (문자열 결합으로 이 파일 자체 오탐 방지)
FORBIDDEN_LITERALS = [
    "GLOBAL_" + "HARNESS",
    "전역 " + "하네스",
    "Agent " + "도구",
    "Send" + "Message",
]

# Windows·Linux·macOS·WSL 개인 경로 탐지 정규식
PERSONAL_PATH_RE = re.compile(
    r"(?i)(?:[a-z]:[/\\]users[/\\]|/mnt/[a-z]/users/|/(?:home|users)/[a-z0-9._-]+)"
)

# 모델명 9종 탐지 정규식 (한글 조사가 붙어도 잡도록 ASCII 영숫자 경계 사용)
MODEL_NAMES_RE = re.compile(
    r"(?<![A-Za-z0-9_])("
    + r"hai" + r"ku|son" + r"net|op" + r"us|"
    + r"lu" + r"na|ter" + r"ra|so" + r"l|"
    + r"hydro" + r"gen|ne" + r"on|car" + r"bon"
    + r")(?![A-Za-z0-9_])",
    re.IGNORECASE,
)

MODEL_TABLE_ALLOWED = {"harness/profiles/cloud.md"}
