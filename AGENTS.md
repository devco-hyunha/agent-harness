# AGENTS.md

agent-harness 규칙입니다. 정본은 `harness/HARNESS.md`, 프로파일 정본은 `harness/profiles/local.md`·`cloud.md`, 핵심은 아래 마커입니다.

## 정본·동기화

- 정본: `harness/HARNESS.md`, `harness/profiles/`, `skills/`(12개), `templates/`, `adapters/cursor/`, `scripts/`(`verify_harness.py`·`harness_verify/`), `tests/`, `.gitattributes`(LF), `docs/` 빈 골격(`docs/INDEX.md` 로컬 전용).
- 동기화·검증: `python scripts/verify_harness.py --sync`로 `skills/`→`.agents/`·`.claude/`(3벌), `templates/AGENTS.harness.md`↔마커, `adapters/cursor/*.mdc`↔`.cursor/rules/`를 안전 동기화(잉여 파일 `.local/trash/` 이동)하고 `--check` 및 `python -m unittest discover -s tests -v`로 검증합니다. `README.md` 지원 표↔`HARNESS.md` 3절. `VERSION`은 커밋 시.

## 스킬·언어·검증

- frontmatter: `name`·`description`만(`name`=폴더명·`^[a-z0-9]+(-[a-z0-9]+)*$`, `description` 1~1,024자), 스킬 ≤80줄·≤3,500자, 잎·플레이북 자동 스킬 아님.
- 언어: 사용자 언어·존댓말·`eli5-clarity`·주석 쉬운 명사형 한 줄(`HARNESS.md` 1절), 코드·경로·명령·식별자 원문. `harness/`·`skills/`·`templates/`에 도구 표현·개인 경로·특정 프로젝트 이름 금지(`adapters/` 예외, 모델명은 `harness/profiles/cloud.md` 5절만).
- 검증: `python scripts/verify_harness.py --check`가 (1)frontmatter (2)금지 0건 (3)줄·글자·상시합≤5,089 (4)3벌·마커·mdc 해시 (5)`U+FFFD`·허용 외 한자·일본어·CR 0건을 자동 검증합니다.
- 안전: 커밋·푸시·병합 허락(밤샘 예외 `HARNESS.md` 5절 3번)·비밀/`.env` 금지·리뷰 없이 PASS 금지.

## 프로젝트 오버레이

- 원본 저장소 예외: 승인 작업 문서에 한해 마커·`harness/`·스킬 정본을 수정하며 `cloud` Tier 3(또는 `local` 표준)으로 독립 리뷰를 받습니다. 원본 루트 `VERSION`→소비 프로젝트 `harness/VERSION`으로 복사합니다.
- 질문·문서·주석: 질문은 필요할 때까지 배치로 묻습니다(`HARNESS.md` 1절). 문서 수정은 연쇄 반영(`workspace-ops`), 주석만 변경은 `review-harness/leaves/review-scope.md`를 따릅니다.

<!-- agent-harness:begin -->
## 기획·개발 하네스 핵심 규칙

정본은 `harness/HARNESS.md`입니다. 작업 시작 시 프로파일을 자동 판별하고 첫 응답에 `[profile: cloud]` 또는 `[profile: local]`을 표기합니다(명시 지시·런타임 주입 최우선, 로컬·오픈웨이트는 `local`→`harness/profiles/local.md`, 공식 상용 모델 확인 시 `cloud`→`harness/profiles/cloud.md`, 불명확 시 오버레이 `default_profile` 또는 `local` 폴백).

### 공통 핵심 (전원 필수, HARNESS.md 1·2절)
- 요청·전환 시 `harness-router`로 플레이북·스킬 하나를 고릅니다. 세부 실행 규칙(읽기·병렬·분기·리뷰)은 선택된 프로파일 정본을 따릅니다. 구현 전 `dev-principles/leaves/core.md`·`eli5-clarity`, 커밋·브랜치·PR 전 `git-harness`(`.local/` 메시지 파일 검증·문서 정합 검사) 진입은 필수입니다.
- 사용자 언어·존댓말·쉬운 설명(`eli5-clarity`), 코드 주석은 쉬운 명사형 한 줄(`~다` 서술 금지·제약/수명만 최대 2줄)을 씁니다. 한자·외국어 서술·`U+FFFD` 금지, 코드·경로·명령·식별자·인용은 원문 유지.
- 마커와 `harness/` 정본은 읽기 전용이며, 프로젝트 고유 규칙은 마커 바깥 `## 프로젝트 오버레이`(또는 `harness/PROJECT_RULES.md`)에 둡니다. 더 엄격한 오버레이 자동 우선, 완화는 `[안전 예외 승인: N번]`과 승인 기록(누가·언제·대상·범위·만료) 필수.

### 승인·안전 6원칙 (전원 필수, HARNESS.md 5절)
1. 기획 승인 전 코드를 쓰지 않습니다(작업 문서 생략 기준은 각 프로파일 정본: `harness/profiles/cloud.md` Tier 1·`local.md` Fast-track).
2. 구현 중 멈춤은 새 권한·비가역(파일 삭제 포함, `.local/trash/` 이동 제외)·보안·제품 결과 변경·동일 지적 2회 보정 후 미달뿐입니다. 파일 삭제 시 대상·이유·근거를 설명합니다(`workspace-ops`).
3. 커밋·푸시·병합은 사용자 허락이 필요합니다(작업 문서 전체 PASS 뒤 1회. 밤샘 임시 로컬 브랜치 예외는 `overnight-harness`·`git-harness`, 푸시·병합·기존 브랜치 커밋은 항상 허락).
4. 비밀 값·`.env`를 커밋·로그·보고에 남기지 않습니다.
5. 프로파일이 정한 검증·리뷰 없이 PASS하지 않으며, 리뷰 지적을 근거 없이 임의로 기각하지 않습니다.
6. 미지시 코드·파일과 같은 파일 동시 편집을 금지합니다. 임시 스크립트는 `.local/tmp/`에만 두고 완료 시 휴지통으로 옮깁니다(`workspace-ops`).
<!-- agent-harness:end -->
