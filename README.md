# agent-harness

기획과 개발을 한 흐름으로 돕는 하네스를 여러 AI 코딩 도구에서 함께 쓰기 위한 저장소입니다. 요구 수렴, 작업 문서, 서브에이전트 위임, 독립 리뷰, 상태 갱신, 커밋을 같은 절차로 진행하도록 규칙과 스킬을 제공합니다. 설계 정본은 `harness/HARNESS.md`입니다.

## 구성

| 폴더·파일 | 설명 |
|---|---|
| `harness/` | 하네스 설계 정본(`HARNESS.md`)입니다. |
| `skills/` | 스킬 14개의 정본입니다. 종류와 역할은 아래 "스킬 구성"입니다. `.agents/skills/`·`.claude/skills/`에 바이트가 같은 사본을 둡니다. |
| `templates/` | 상시 핵심 규칙 블록(`AGENTS.harness.md`)과 `CLAUDE.md` 연결 파일입니다. |
| `adapters/` | 도구별 보조 파일입니다. `cursor/`에는 규칙 파일 2개(`agent-harness.mdc`, `tool-call.mdc`)와 참고용 도구 승인 설정 예시(`permissions.example.json`)가 있습니다. 어댑터 원칙은 `harness/HARNESS.md` 10절입니다. |
| `docs/` | 빈 골격(`.gitkeep`만)입니다. 로컬 작업 색인 `docs/INDEX.md`는 원격에 올리지 않습니다. |
| `VERSION` | 하네스 버전입니다. 적용받는 프로젝트에는 `harness/VERSION`으로 복사합니다. |
| `.gitattributes` | `* text=auto eol=lf`입니다. 줄바꿈 차이로 생기는 가짜 변경을 막습니다. |

## 스킬 구성

요약: 스킬은 14개이고 종류는 다섯입니다. 길잡이가 플레이북 하나를 고르면, 그 플레이북이 읽을 스킬을 정합니다. 스킬마다 역할 정본은 `harness/HARNESS.md` 2절 표입니다.

종류:

1. 길잡이
2. 기획
3. 구현·리뷰
4. 글
5. 운영

### 1. 길잡이

어느 절차로 갈지 정합니다.

- `harness-router`: 작업을 시작하거나 단계를 바꿀 때 플레이북 하나를 고릅니다.
  - 하위 `playbooks/` 8개: `plan`, `build`, `review`, `docs`, `research`, `fast-track`, `install-sync`, `overnight`

### 2. 기획

무엇을 만들지 정합니다.

- `plan-harness`: 개발 기획과 작업 문서를 만듭니다.
- `project-plan-harness`: 제품·흐름·UI 기획을 합니다. `plan-harness`와 따로 씁니다.
  - 하위 `adapters/`: Figma·FigCraft 도구 안내
- `research-harness`: 인터넷·논문을 조사하고 열어 본 링크만 적습니다.

### 3. 구현·리뷰

승인된 작업을 만들고 검증합니다.

- `build-harness`: 승인된 작업 문서를 구현·보정합니다.
- `review-harness`: 독립 세션이 검증을 다시 돌리고 판정합니다.
  - 하위 `leaves/review-scope.md`: 리뷰 범위
- `structure-check-harness`: 계획 마지막의 구조 점검을 실행합니다. 구조·기획-구현 정합성·파일-문서 일치를 확인합니다.
- `delegation-brief`: 서브에게 맡길 위임 파일과 프롬프트를 씁니다.
  - 하위 `leaves/brief-template.md`: 위임 파일 양식
  - 하위 `leaves/no-subagent.md`: 서브가 없는 도구의 처리
- `dev-principles`: 코드 개발 원칙의 색인입니다.
  - 하위 `leaves/` 11개: 원칙별 잎

### 4. 글

사용자가 읽는 글을 다듬습니다.

- `eli5-clarity`: 글을 쓸 때 늘 지키는 규칙입니다. 설명·보고·코드 주석을 쉽고 짧게 씁니다.
- `proofread-harness`: 이미 쓴 글을 요청받아 교정합니다. 맞춤법·어투·용어·외국어 혼입을 보고, 쉬운 설명 기준은 `eli5-clarity`입니다.

### 5. 운영

일하는 환경과 기록을 다룹니다.

- `overnight-harness`: 밤샘 자율 진행의 원칙과 아침 절차입니다.
- `git-harness`: 브랜치·커밋·PR 규칙입니다.
- `workspace-ops`: 휴지통·`.local/` 정리·문서 연쇄입니다.

### 예외

- 플레이북(`playbooks/`)과 잎(`leaves/`)은 자동 스킬이 아닙니다. 도구가 스스로 불러오지 않고, 스킬이나 플레이북이 가리킬 때만 읽습니다.
- `overnight` 플레이북은 `overnight-harness`가 아니라 `harness-router/playbooks/`에 있습니다.
- `dev-principles`는 색인이라 호출 표가 고른 잎만 읽습니다.
- 카피만 고칠 때는 `project-plan-harness`를 쓰지 않습니다.

## 지원 도구

주력 도구 4개는 `harness/HARNESS.md` 2절 표와 같습니다.

| 도구 | 규칙 파일 | 스킬 경로 | 서브에이전트 |
|---|---|---|---|
| Claude Code | `CLAUDE.md`(`@AGENTS.md` 연결) | `.claude/skills` | 서브에이전트를 열 수 있고 모델 단계를 지정합니다. |
| Cursor | `AGENTS.md`, `.cursor/rules/*.mdc` | `.agents/skills`(`.claude/skills`도 읽음) | 서브 작업 도구로 서브에이전트를 열 수 있고 모델을 지정합니다. |
| Codex | `AGENTS.md` | `.agents/skills` | 도구가 지원하는 방식을 쓰며, 없으면 `skills/delegation-brief/leaves/no-subagent.md`를 따릅니다. |
| OpenCode | `AGENTS.md`(있으면 `CLAUDE.md` 미읽음) | `.agents/skills`(중복 방지를 위해 이 경로만 복사) | 도구가 지원하는 방식을 쓰며, 없으면 `skills/delegation-brief/leaves/no-subagent.md`를 따릅니다. |

- OpenCode는 `.agents/skills`와 `.claude/skills`를 모두 찾습니다. 이름 충돌 경고를 피하려고 `.agents/skills`에만 복사합니다.
- 서브에이전트 지원과 모델 지정 방법은 도구와 버전마다 다릅니다. 호출 전 점검은 `skills/delegation-brief/SKILL.md` "호출 직전 점검"입니다.

보조 도구입니다.

| 도구 | 규칙 파일 | 스킬 경로 |
|---|---|---|
| Gemini CLI | `GEMINI.md`. `AGENTS.md`는 `settings.json`의 `context.fileName` 설정이 필요합니다. | `.agents/skills` |
| Antigravity | 프로젝트 `AGENTS.md`(전역 규칙 경로는 미확인이라 안내하지 않습니다) | `.agents/skills` |
| GitHub Copilot | 프로젝트 `AGENTS.md`, `.github/copilot-instructions.md` | `.agents/skills`, `.github/skills` |

## 라우터·플레이북·동시 서브

결론: 작업을 시작하거나 단계를 바꿀 때 `harness-router`가 플레이북 하나를 고르고, 읽을 목록을 처음부터 끝까지 읽은 뒤 시작합니다. 규칙 정본은 `skills/harness-router/SKILL.md`입니다.

- 상시 규칙: 늘 읽히는 것은 규칙 파일과 스킬 `description`입니다. 스킬 본문·플레이북·잎은 필요할 때 읽습니다. 글자 상한과 계산식은 `harness/HARNESS.md` 2절입니다.
- 동시 서브: 동시에 둘 이상 서브를 열지 않고, 순차는 허용합니다(`harness/HARNESS.md` 2절).
- Fast-track: 조건·금지 경계는 `skills/harness-router/playbooks/fast-track.md`입니다.
- 서브가 없는 도구: `skills/delegation-brief/leaves/no-subagent.md`를 따릅니다.
- 밤샘: `skills/overnight-harness/SKILL.md`를 따릅니다.

## 베이스 + 프로젝트 오버레이

결론: 하네스는 읽기 전용 베이스이고, 프로젝트 고유 규칙은 `AGENTS.md` 마커 바깥 `## 프로젝트 오버레이` 한 곳에만 둡니다. 업데이트해도 고유 규칙이 남습니다. 규칙 정본은 `harness/HARNESS.md` 1절 "베이스·오버레이"입니다.

## 도구 승인 설정 예시

`adapters/cursor/permissions.example.json`은 밤샘 중 승인 창을 줄이는 Cursor 설정 예시입니다. 참고용이라 설치 때 복사하지 않습니다. 쓰려면 파일 주석의 한계와 위험을 읽고, 필요한 줄만 사용자가 직접 `.cursor/permissions.json`에 옮깁니다.

## AI 자동 적용

사용자가 "readme.md를 읽고 하네스를 적용해줘."라고 요청하면, 메인이 서브 없이 직접 아래 순서를 따릅니다(Fast-track, `skills/harness-router/playbooks/install-sync.md`). 이 README가 있는 저장소 루트를 BASE, 적용받는 프로젝트 루트를 PROJ라고 씁니다.

1. 자기 인식: 지금 도구가 지원 도구 표의 어느 도구인지 확인합니다. 표에 없는 도구에서는 공통 파일(3단계)만 적용하고, 그 밖의 설정은 안내만 합니다.
2. 계획 보고: 적용할 파일과 설정 파일 편집 여부를 사용자에게 보고하고 승인을 받습니다. 설정 파일(`settings.json`, `AGENTS.md` 병합 포함)을 고칠 때는 원본을 백업한 뒤 병합하고, 병합할 내용을 사용자에게 보여 확인받습니다.
3. 공통 파일 복사:
   - `BASE/harness/HARNESS.md`를 `PROJ/harness/HARNESS.md`에, `BASE/VERSION`을 `PROJ/harness/VERSION`에 복사합니다.
   - `BASE/.gitattributes`를 `PROJ/.gitattributes`에 적용합니다. PROJ에 이미 있으면 `* text=auto eol=lf` 줄만 병합합니다.
   - `PROJ/.gitignore`에 `.local/` 줄이 없으면 더합니다. 위임 파일·휴지통·로그가 커밋에 섞이지 않게 합니다.
   - `BASE/skills/<스킬>`을 `PROJ/.agents/skills/<스킬>`에 복사합니다. Claude Code는 `PROJ/.claude/skills/<스킬>`에도 둡니다. OpenCode는 `.agents/skills`에만 둡니다.
   - `templates/AGENTS.harness.md`의 블록(`agent-harness:begin`~`agent-harness:end`)을 `PROJ/AGENTS.md`에 병합합니다. `AGENTS.md`가 없으면 블록만으로 새로 만듭니다.
   - Claude Code는 `templates/CLAUDE.md` 내용(`@AGENTS.md`)으로 `PROJ/CLAUDE.md`를 만듭니다.
4. 도구별 설정(2단계에서 승인받은 것만 실행합니다):
   - Cursor: `adapters/cursor/agent-harness.mdc`와 `adapters/cursor/tool-call.mdc`를 `PROJ/.cursor/rules/`에 복사합니다. 핵심 규칙은 `PROJ/AGENTS.md` 마커 블록에 두고, 전역 `user_rules`에 블록 전체를 넣지 않습니다. `permissions.example.json`은 복사하지 않습니다("도구 승인 설정 예시").
   - Codex·OpenCode: `PROJ/AGENTS.md`에 핵심 규칙 블록이 있는지 확인하고, 없으면 병합합니다.
   - Gemini CLI: `settings.json`의 `context.fileName`에 `AGENTS.md`가 들어 있는지 확인합니다.
   - GitHub Copilot: `PROJ/.github/copilot-instructions.md`에 핵심 규칙을 병합하고, `PROJ/.github/skills`에 스킬을 복사합니다.
   - Antigravity: `PROJ/AGENTS.md`와 `PROJ/.agents/skills`만 적용합니다. 전역 규칙 경로는 미확인이라 안내하지 않습니다.
5. 검증과 보고: 복사·병합한 파일이 실제로 있는지, `AGENTS.md` 블록이 한 번만 들어 있는지 확인합니다. 적용한 위치 목록을 사용자에게 보고합니다.

한계: Antigravity 전역 규칙 경로와 Copilot CLI 경로는 공식 문서로 확인하지 못해 안내에서 뺍니다(`harness/HARNESS.md` 10절).

## 업데이트 (보존 방식)

이미 하네스를 쓰는 프로젝트를 갱신할 때는 메인이 서브나 별도 리뷰 세션 없이 직접 아래만 바꿉니다(Fast-track). 프로젝트 고유 규칙은 건드리지 않습니다.

1. 갱신 대상: `AGENTS.md`의 마커 블록, `harness/HARNESS.md`, 스킬 폴더, `harness/VERSION`, `.cursor/rules`의 어댑터 2개, `.gitignore`의 `.local/` 줄(없을 때만 더함)입니다.
2. 보존 대상: 마커 바깥 `## 프로젝트 오버레이` 절과 `docs/PROJECT_RULES.md`입니다. 읽기만 하고 고치거나 지우지 않습니다.
3. 시작 전 확인: 대상 파일 목록과 덮어쓸 내용을 사용자에게 보여 주고, 작업 트리가 깨끗한지(`git status`) 확인합니다. `.gitattributes`·`.gitignore` 줄 추가도 확인 대상에 넣습니다.
4. 블록은 begin~end 사이만 통째로 바꿉니다. 마커가 없으면 파일 끝에 새 블록을 더합니다.
5. 스킬 폴더는 BASE와 같게 맞춥니다. BASE에 없는 옛 파일은 지우지 않고 `.local/trash/`로 옮겨 기록합니다(`skills/workspace-ops/SKILL.md`). 같은 이름 파일을 덮어쓸 때 옛 내용은 `.local/trash/`로 옮겨 보존합니다.
6. 갱신 전에 오버레이 안의 완화 규칙에 `[안전 예외 승인: N번]`이 있는지 확인하고, 없으면 사용자에게 보고합니다.
7. 갱신 뒤 `harness/VERSION`이 `BASE/VERSION`과 같은지, 오버레이 절이 그대로인지 확인해 보고합니다.

## 수동 설치

AI 자동 적용이 막힐 때 쓰는 대안입니다. 저장소를 내려받아 "AI 자동 적용" 3·4단계의 파일을 직접 복사합니다. 업데이트는 "업데이트 (보존 방식)"를 따르고, 제거는 복사한 파일을 직접 지웁니다. 설치·갱신 뒤 스킬 폴더가 도구별 스킬 경로에 있는지, `adapters/cursor`와 `.cursor/rules`의 mdc 해시가 같은지 확인합니다.

## 변경 이력

- 0.15.0: 하네스를 하나의 설계로 다시 짰습니다. 스킬을 14개로 늘리고(`overnight-harness`, `research-harness`, `git-harness`, `workspace-ops`, `structure-check-harness`), 규칙마다 정본 한 곳과 포인터로 정리했습니다. 위임 파일, 작업 시작 읽기, 휴지통, 밤샘 임시 브랜치 커밋, 커밋·PR 메시지 파일, 도구 승인 설정 예시를 넣었습니다. 커밋 잎(`commit.md`)은 `git-harness`로 옮겼고, 스킬·플레이북·잎은 존댓말로 바꿨습니다. 모델 선택에 추론 강도를 낮은 단계부터 올리는 순서와 GPT·Gemini 예시를 넣었고, 커밋 허락은 작업 문서 전체 PASS 뒤 한 번만 묻게 했습니다. 계획의 마지막 작업은 구조 점검으로 고정하고 `structure-check-harness`로 실행 방법을 정본화했습니다.
- 0.14.0: 리뷰 좌표를 `파일:라인` 스냅샷에서 경로·식별자·원문 인용으로 바꿉니다. 줄 번호는 쓰지 않습니다. HARNESS 7절·review·delegation·플레이북·3벌을 맞춥니다.
- 0.13.0: 상수·사람 문구 분리 잎(`constants-locale`)과 리뷰 `파일:라인` 스냅샷·문서 앵커 규칙을 넣고, build·review·proofread·HARNESS·3벌을 맞춥니다.
- 0.12.0: 커밋 메시지·절차를 `dev-principles/leaves/commit.md` 잎 정본으로 두고, HARNESS·스킬·마커는 포인터만 둡니다(상시 중복 슬림).
- 0.11.0: harness-router·플레이북·원칙 잎, 자기점검 하네스 칸·한곳=폴더·연속 N→N+1, 코드 주석 쉬운 명사형 한 줄, 판단 정본은 메인에서 확인(잡음만 서브).
- 0.10.0: 23·24(오버레이 전달), docs 원격 빈 폴더, HARNESS 변경 이력을 이곳으로 이전.
