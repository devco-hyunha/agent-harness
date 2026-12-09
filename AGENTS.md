# AGENTS.md

agent-harness 규칙입니다. 정본은 harness/HARNESS.md, 핵심은 아래 마커입니다.

## 정본·동기화

- 정본: harness/HARNESS.md, skills/, templates/, adapters/cursor/, .gitattributes(LF), docs/ 빈 골격(docs/INDEX.md 로컬 전용).
- 동기화: skills→.agents/.claude(3벌), templates/AGENTS.harness.md↔마커, adapters/cursor mdc 2개↔.cursor/rules(permissions.example.json 참고), README 지원 표↔HARNESS 2절. VERSION은 커밋 시.

## 스킬·언어·검증

- frontmatter: name·description만(name=폴더명·^[a-z0-9]+(-[a-z0-9]+)*$, description 1~1024자), 스킬 ≤80줄·≤3,500자, 잎·플레이북 자동 스킬 아님.
- 언어: 사용자 언어·존댓말·eli5-clarity·주석 쉬운 명사형 한 줄(HARNESS 1절), 코드·경로·명령·식별자 원문. harness/·skills/·templates/에 도구 표현·개인 경로·특정 프로젝트 이름 금지(adapters/ 예외, 모델명은 HARNESS 8절만).
- 검증: 기본 인라인 명령(한 번에 실행·종료 코드·파일 쓰기 없음), 임시 스크립트는 .local/tmp/만(작업 후 휴지통). (1)frontmatter (2)금지 0건(이 파일 포함: C:+\Users, GLOBAL_+HARNESS, 전역 +하네스, Agent +도구, Send+Message, 특정 프로젝트 이름; hai+ku/son+et/op+us는 8절만) (3)줄·글자·상시합≤5089(마커 블록+CLAUDE.md+.cursor/rules/*.mdc 2개+14스킬 description) (4)해시 3벌·마커·mdc 2개 (5)U+FFFD·허용 외 한자·일본어·CR 0.
- 안전: 커밋·푸시·병합 허락(밤샘 HARNESS 5절 3번)·비밀/.env 금지·리뷰 없이 PASS 금지.

## 프로젝트 오버레이

- 원본 저장소 예외: 승인 작업 문서에 한해 마커·harness/HARNESS.md·스킬 정본을 구현 서브가 수정하고 독립 리뷰를 받습니다. 원본 저장소 루트 VERSION(원본엔 harness/VERSION 없음)→소비 프로젝트 harness/VERSION으로 복사합니다.
- 질문: 필요할 때까지 배치로 묻습니다(선택지 무제한·답 후 즉시 구현 금지·"가정"=잡무·비결정만).
- 문서: 정본·연결 문서 전체 읽기→연쇄 반영(즉시 후속=같은 번호·다음 턴 전)·반영 목록 필수·한쪽만 PASS 금지(workspace-ops).
- 주석만: 동작/API 불변 시 주석 전용 체크(review-harness/leaves/review-scope.md). .md만은 문서 연쇄+리뷰.

<!-- agent-harness:begin -->
## 기획·개발 하네스 핵심 규칙

정본은 harness/HARNESS.md입니다. 스킬(14): harness-router, plan-harness, project-plan-harness, build-harness, dev-principles, review-harness, structure-check-harness, delegation-brief, eli5-clarity, proofread-harness, overnight-harness, research-harness, git-harness, workspace-ops. 분기: harness-router→playbooks/. 위임은 위임 파일·자기점검 하네스 칸이 필수입니다(delegation-brief).

### 공통 핵심 (전원 필수, HARNESS.md 1절)
- 요청·전환 시 harness-router로 플레이북 하나만 읽습니다. 동시 둘 이상 서브 금지·순차 허용.
- 판단 정본(하네스·오버레이·작업 문서·플레이북/스킬)은 메인이 직접 읽고, 잡음 절약은 대량 검색·긴 로그·리서치에만 둡니다.
- 사용자 언어·eli5-clarity를 씁니다(존댓말=응답·지시·보고·문서·커밋, 코드 주석=쉬운 명사형 한 줄). 한자·외국어 서술·U+FFFD 금지. 코드·경로·명령·식별자·인용은 원문 유지.
- 마커와 harness/HARNESS.md는 읽기 전용이며, 고유 규칙은 마커 바깥 `## 프로젝트 오버레이`(또는 docs/PROJECT_RULES.md)에 둡니다. 더 엄격한 오버레이 우선, 완화는 `[안전 예외 승인: N번]` 명시 때만 허용합니다. harness/VERSION·.gitattributes(`eol=lf`)를 함께 둡니다.

### 승인·안전 6원칙 (전원 필수, HARNESS.md 5절)
1. 기획 승인 전 코드를 쓰지 않습니다.
2. 구현 중 멈춤은 새 권한·비가역(파일 삭제 포함, .local/trash/ 이동 제외)·보안·제품 결과 변경·동일 지적 2회 보정 후 미달뿐입니다. 파일 삭제 요청·수행·보고 시 대상·이유·근거를 설명하며, 휴지통은 승인 없이 이동·기록하고 영구 삭제만 사용자 요청으로 합니다(workspace-ops).
3. 커밋·푸시·병합은 사용자 허락이 필요합니다. 허락은 작업 문서 전체 PASS 뒤 한 번만 묻고, 작업마다 묻지 않습니다. 밤샘 요청 시 overnight/<날짜> 임시 로컬 브랜치의 작업별 독립 리뷰 PASS 뒤 로컬 커밋(작업 문서가 허용한 시작 전 변경분 첫 커밋 1회 포함)만 예외이며, 푸시·병합·기존 브랜치 커밋은 항상 허락이 필요합니다. 그 밖 완화는 `[안전 예외 승인: 3번]`만 허용합니다(skills/git-harness/SKILL.md).
4. 비밀 값·.env를 커밋·로그에 남기지 않습니다.
5. 리뷰 없이 PASS하지 않으며(표준=독립 리뷰, Fast-track=메인 셀프), 리뷰 지적을 임의로 기각하지 않습니다.
6. 미지시 코드·파일을 만들지 않습니다. 임시 스크립트는 `.local/tmp/`에만 만들고, 작업 문서 전체가 done이 될 때까지 남기고 재사용하며, 같은 목적은 새로 만들지 않고 고쳐서 씁니다. 완료 때 한꺼번에 휴지통으로 옮깁니다. 짧은 검증은 -c 인라인을 씁니다. 같은 파일 동시 편집을 금지합니다.
<!-- agent-harness:end -->
