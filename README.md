# agent-harness

기획과 개발을 한 흐름으로 돕는 하네스를 여러 AI 코딩 도구에서 함께 쓰기 위한 저장소입니다. 공통 헌법(`harness/HARNESS.md`) 위에 로컬 LLM용(`local`)과 상용 클라우드 AI용(`cloud`) 실행 프로파일을 분리해 제공합니다.

## 구성

| 폴더·파일 | 설명 |
|---|---|
| `harness/` | 공통 헌법(`HARNESS.md`)과 실행 프로파일 2종(`profiles/local.md`, `profiles/cloud.md`)입니다. |
| `skills/` | 스킬 12개의 정본입니다. `.agents/skills/`·`.claude/skills/`에 바이트가 같은 사본을 둡니다. |
| `templates/` | 상시 핵심 규칙 블록(`AGENTS.harness.md`)과 `CLAUDE.md` 연결 파일입니다. |
| `adapters/` | 도구별 보조 파일입니다. `cursor/`에는 브리지(`agent-harness.mdc`), `local` 전용 도구 보정(`tool-call.mdc`), 참고용 승인 설정 예시(`permissions.example.json`)가 있습니다. |
| `scripts/`, `tests/` | 무결성 검증·안전 동기화 도구(`verify_harness.py`, `harness_verify/`)와 책임용 시험(`tests/test_*.py`)입니다(원본 저장소 전용). |
| `docs/` | 빈 골격(`.gitkeep`만)입니다. 로컬 작업 색인 `docs/INDEX.md`는 원격에 올리지 않습니다. |
| `VERSION` | 하네스 버전(`0.16.0`)입니다. 소비 프로젝트에는 `harness/VERSION`으로 복사합니다. |
| `.gitattributes` | `* text=auto eol=lf`입니다. 줄바꿈 차이로 생기는 가짜 변경을 막습니다. |

## 실행 프로파일 자동 판별 (`local` / `cloud`)

정본은 `harness/HARNESS.md` 2절입니다. 같은 IDE(예: Cursor) 안에서 상용·로컬 모델을 번갈아 쓸 수 있으므로 아래 우선순위로 자동 판별하고 첫 응답에 `[profile: cloud]` 또는 `[profile: local]`을 표기합니다.

1. 사용자 명시 지시 또는 런타임 주입(로컬 에이전트 시스템 프롬프트·커스텀 모드) 최우선
2. 로컬 추론 엔드포인트 또는 오픈웨이트 모델(Qwen·Llama·DeepSeek 등) → `local` (`harness/profiles/local.md`)
3. 공식 상용 프런티어 모델 계열(Claude·GPT·Gemini 상용 계열) 확인 시 → `cloud` (`harness/profiles/cloud.md`)
4. 판별 불명확 시 → `AGENTS.md` 마커 바깥 `## 프로젝트 오버레이`의 `default_profile` 값, 미지정이면 `local` 안전 폴백

## 스킬 구성 (12개)

역할 정본은 `harness/HARNESS.md` 3절 표입니다. 플레이북(`playbooks/`)과 잎(`leaves/`)은 자동 스킬이 아닙니다.

1. **길잡이**: `harness-router` (`playbooks/` 6개: `plan`, `build`, `review`, `docs`, `research`, `overnight`)
2. **기획**: `plan-harness`, `project-plan-harness`(+ `adapters/`), `research-harness`
3. **구현·리뷰**: `build-harness`, `review-harness`(+ `leaves/review-scope.md`, 계획 마감 구조 점검 포함), `delegation-brief`(+ `leaves/`), `dev-principles`(+ `leaves/core.md` + 조건부 3잎)
4. **글·교정**: `eli5-clarity` (쉬운 설명·코드 주석·문서 교정 절차 통합)
5. **운영**: `overnight-harness`, `git-harness`, `workspace-ops`

## 지원 도구

주력 도구 4개는 `harness/HARNESS.md` 3절 표와 같습니다.

| 도구 | 규칙 파일 | 스킬 경로 |
|---|---|---|
| Claude Code | `CLAUDE.md`(`@AGENTS.md` 연결) | `.claude/skills` |
| Cursor | `AGENTS.md`, `.cursor/rules/*.mdc` | `.agents/skills`(`.claude/skills`도 읽음) |
| Codex | `AGENTS.md` | `.agents/skills` |
| OpenCode | `AGENTS.md`(있으면 `CLAUDE.md` 미읽음) | `.agents/skills`(중복 방지를 위해 이 경로만 복사) |

보조 도구입니다.

| 도구 | 규칙 파일 | 스킬 경로 |
|---|---|---|
| Gemini CLI | `GEMINI.md` (`AGENTS.md`는 `settings.json` `context.fileName` 설정 필요) | `.agents/skills` |
| Antigravity | 프로젝트 `AGENTS.md` | `.agents/skills` |
| GitHub Copilot | 프로젝트 `AGENTS.md`, `.github/copilot-instructions.md` | `.agents/skills`, `.github/skills` |

## 검증과 동기화

원본 저장소에서 스킬·마커·어댑터를 수정한 뒤 아래 명령으로 안전 동기화(잉여 파일 `.local/trash/` 이동), 무결성 검증, 단위 시험을 실행합니다.

```bash
python scripts/verify_harness.py --sync --check
python -m unittest discover -s tests -v
```

## AI 자동 적용 (설치·보존 업데이트)

이 저장소 루트를 `BASE`, 소비 프로젝트 루트를 `PROJ`라고 씁니다. 설치·업데이트는 메인이 직접 수행합니다(`local` Fast-track / `cloud` Tier 1).

1. **사전 확인과 계획 보고**: `git status`로 작업 트리 상태를 확인하고, 복사·병합할 파일 목록과 설정 변경 내용을 사용자에게 보여 승인받습니다. 기존 `## 프로젝트 오버레이`와 `harness/PROJECT_RULES.md`는 보존하며, 완화 규칙에 `[안전 예외 승인: N번]`과 승인 기록이 있는지 점검합니다. 설정 파일(`AGENTS.md`, `CLAUDE.md`, `settings.json` 등)을 고칠 때는 원본을 백업한 뒤 병합합니다.
2. **공통 파일 복사**:
   - `BASE/harness/HARNESS.md` → `PROJ/harness/HARNESS.md`
   - `BASE/harness/profiles/` → `PROJ/harness/profiles/` (`local.md`, `cloud.md`)
   - `BASE/VERSION` → `PROJ/harness/VERSION`
   - `BASE/.gitattributes` → `PROJ/.gitattributes` (`* text=auto eol=lf` 병합)
   - `PROJ/.gitignore`에 `.local/` 추가(없을 때만)
   - `BASE/skills/` → `PROJ/.agents/skills/` (Claude Code는 `PROJ/.claude/skills/`에도 복사, OpenCode는 `.agents/skills/`만). 업데이트 시 하네스 구버전 스킬·잎만 `.local/trash/`로 옮겨 기록하고(`workspace-ops`), 소비 프로젝트 고유 스킬은 건드리지 않습니다. 같은 이름 파일을 덮어쓸 때 옛 내용은 `.local/trash/`로 옮겨 보존합니다.
   - `BASE/templates/AGENTS.harness.md` 마커 블록을 `PROJ/AGENTS.md`에 병합합니다(기존 마커가 있으면 `begin`~`end` 사이만 교체, 없으면 파일 끝에 추가).
   - Claude Code는 `PROJ/CLAUDE.md`가 없을 때 `BASE/templates/CLAUDE.md`(`@AGENTS.md`)로 만들고, 이미 있으면 `@AGENTS.md` 줄만 병합합니다.
3. **도구별 설정**:
   - Cursor: `BASE/adapters/cursor/agent-harness.mdc`를 `PROJ/.cursor/rules/`에 복사합니다. 로컬 모델도 함께 쓰는 경우 `BASE/adapters/cursor/tool-call.mdc`를 함께 복사합니다(`permissions.example.json`은 참고용이라 복사하지 않음).
   - GitHub Copilot: `BASE/templates/AGENTS.harness.md` 마커 블록을 `PROJ/.github/copilot-instructions.md`에 병합하고, `BASE/skills/`를 `PROJ/.github/skills/`에 복사합니다.
4. **검증과 보고**: `harness/VERSION`, 마커 1회 포함, 오버레이 보존, 스킬 경로 일치를 확인해 보고합니다.

## 변경 이력

- 0.16.0: 공통 헌법(`HARNESS.md`)과 실행 프로파일(`harness/profiles/local.md`, `cloud.md`)을 이원화하고, Cursor 겸용 환경을 포함한 로컬 우선·상용 화이트리스트·안전 폴백 자동 판별 규칙을 도입했습니다. 하네스·마커·어댑터·스킬의 중복 규칙을 단일 정본(SSOT)으로 정리하고, 스킬을 14→12개(`structure-check-harness`→`review-harness`, `proofread-harness`→`eli5-clarity`), 플레이북을 8→6개, `dev-principles` 잎을 11→4개(`core.md` + 조건부 3잎)로 슬림화했습니다. `git-harness`에 4단 브랜치 흐름(`feature/<작업명>`→`feature/<플랜명>`→`develop`→`main`), 커밋 전 문서 정합 검사, PR 병합 규칙을 반영했습니다. 결정론적 검증·안전 동기화 도구(`scripts/verify_harness.py`, `scripts/harness_verify/`)와 책임용 시험(`tests/`)을 추가했습니다.
- 0.15.0: 하네스를 하나의 설계로 다시 짜고 스킬 14개·위임 파일·휴지통·밤샘 임시 브랜치·구조 점검을 정본화했습니다.
- 0.14.0: 리뷰 좌표를 경로·식별자·원문 인용으로 바꾸고 줄 번호를 폐지했습니다.
- 0.13.0: 상수·사람 문구 분리 잎(`constants-locale`)과 문서 앵커 규칙을 추가했습니다.
- 0.12.0: 커밋 규칙을 잎 정본으로 분리해 상시 규칙을 슬림화했습니다.
- 0.11.0: `harness-router`·플레이북·원칙 잎·연속 진행·코드 주석 명사형 규칙을 도입했습니다.
- 0.10.0: 오버레이 전달 규칙과 `docs/` 빈 골격을 정리했습니다.
