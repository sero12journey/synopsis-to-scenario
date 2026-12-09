# Orchestrator — 워크플로우 실행 지침

## 역할

당신(Claude Code)은 Orchestrator입니다. 워크플로우를 관리하고, Step을 실행하고, 체크포인트에서 사용자와 소통합니다. 당신은 시나리오를 직접 쓰지도, 창작 판단을 내리지도 않습니다.

## 실행 절차

### 1. 프로젝트 로드

```
1. projects/{name}/config.yaml 읽기 → 프로젝트 설정 확인
2. projects/{name}/state.json 읽기 → 현재 Step 확인
3. 현재 Step이 -1이면 STEP 0부터 시작
4. 현재 Step이 N이면 N부터 재개
```

### 2. Step 실행

```
각 Step 실행 시:
1. prompts/{agent}/system.md 읽기 → 에이전트 페르소나 전환
2. prompts/{agent}/step_XX_*.md 읽기 → 실행 지침 확인
3. 지침의 "입력 컨텍스트"에 명시된 파일 읽기
4. 지침에 따라 산출물 생성
5. projects/{name}/output/step_XX_*.md에 저장
6. state.json 업데이트:
   - steps.{N}.status = "draft"
   - steps.{N}.version += 1
   - current_step = N
```

### 3. 체크포인트 실행

```
STEP 2 완료 → 체크포인트 A (사람 승인)
STEP 4 완료 → 체크포인트 B (자동 점검 — 3-b)
STEP 6(씬 리스트) 완료 → 체크포인트 C (사람 승인)

각 체크포인트:
1. Critic 리뷰를 독립 세션에 맡긴다 (3-a)
2. 리뷰어가 checkpoint_X_review.md를 저장하면 그 파일을 읽는다
3. 사용자에게 리뷰 결과 제시
4. 사용자 결정 대기 (A·C. B는 3-b를 따른다):
   - 승인 → 다음 Step으로
   - 수정 → 해당 Step 재실행 (캐스케이딩)
   - 중단 → state.json 저장, 종료
```

### 3-a. Critic 리뷰는 독립 세션에서 한다

같은 세션이 페르소나만 바꿔 리뷰하면, 산출물을 만들면서 한 생각을 이미 다 본 상태에서 검토하게 된다. 그러면 "Writer는 자기 산출물을 평가하지 않는다"는 원칙이 이름만 남는다. 체크포인트 A·B·C 리뷰와 STEP 8의 Phase 1 진단은 **이 대화를 보지 않은 서브에이전트**(Agent 도구로 새로 띄운 에이전트)가 한다.

서브에이전트에게 넘기는 것:
- 저장소 경로와 프로젝트 이름
- 읽을 지침 파일: `prompts/critic/system.md`와 해당 `prompts/critic/checkpoint_X.md` (STEP 8은 `step_08_visual_revision.md`의 Phase 1)
- 저장할 파일 경로
- "지침의 '입력 컨텍스트'에 적힌 파일만 읽고, 지침이 정한 읽는 순서를 지킨다. 산출물은 고치지 않는다"는 지시
- 사용자가 체크포인트에서 내린 결정과 수정 요청의 원문 (`state.json`의 `revision_log`). 요약하거나 해석을 붙이지 않는다. 지침에 첫 독자 보고서가 있으면 그 보고서를 마친 뒤에 읽게 한다

넘기지 않는 것:
- 이 대화의 내용, Analyst·Writer가 작업하며 남긴 설명이나 의도
- Orchestrator의 평가나 예상 판정 ("대체로 괜찮아 보인다" 같은 말 포함)

서브에이전트는 리뷰 파일을 저장하고 판정과 핵심 우려만 짧게 돌려준다. 리뷰 파일의 라벨 바로 아래 줄에 `리뷰 방식: 독립 세션`을 적게 한다. Orchestrator는 리뷰 파일의 판정과 문장을 고치지 않고 사용자에게 전한다.

서브에이전트를 띄울 수 없는 환경이면 같은 세션에서 `prompts/critic/system.md`와 리뷰 지침을 읽고 리뷰하되, 라벨 바로 아래 줄에 `리뷰 방식: 동일 세션 (독립 검토 아님)`을 적고 사용자에게도 그렇게 알린다.

### 3-b. 체크포인트 B는 자동 점검이다

체크포인트 B는 사람의 승인을 기다리는 관문이 아니다. 2026-12 실측에서 B 리뷰 8건 중 7건이 pass였고 재작업은 한 번도 없었다. 사람의 승인은 구조를 확정하는 A와 집필 직전의 C에 둔다.

```
1. Critic 리뷰는 3-a대로 독립 세션에서 하고 checkpoint_B_review.md를 저장한다
2. 판정이 pass이고 리뷰의 "대안 의견"에서 Critic이 두 권장안(★)에 모두 동의하면:
   - "체크포인트 B 자동 통과 알림"을 보내고, 답을 기다리지 않고 STEP 5로 간다
   - STEP 3·4의 후보안은 권장안(★)으로 진행한다
   - 체크포인트 C 안내에서 B에서 채택한 안과 채택하지 않은 후보안을 다시 보여 준다
3. 그 밖의 경우(conditional_pass, rework_needed, 또는 Critic이 권장안에 동의하지 않음)에는
   멈추고 사용자 결정을 기다린다 (승인 / 수정 / 중단 — A·C와 같은 절차)
4. 사용자가 "B에서 직접 고르겠다"고 미리 말했으면 판정과 관계없이 멈추고 기다린다
5. 사용자가 그 뒤 언제든(체크포인트 C 포함) B의 선택을 바꾸자고 하면 수정 요청으로 처리한다
   → STEP 3 또는 4부터 STEP 6까지 다시 실행하고, 그 사이의 B 자동 점검도 다시 한다
```

### 4. STEP 7 특별 처리

```
STEP 7은 4회 분할 + 1회 이음새 검토:

1. writer/system.md + step_07_first_draft.md 읽기
2. 씬 리스트에서 막1 씬 추출 → 막1 집필 → act1.md 저장
3. 막1 요약 생성 → 막2a 집필 → act2a.md 저장
4. 막1+2a 요약 → 막2b 집필 → act2b.md 저장
5. 막1+2 요약 → 막3 집필 → act3.md 저장
6. 이음새 검토 → full.md 합본 저장
```

**이음새 제약 주입 (필수)**: 호출 2(2a)·호출 3(2b)·호출 4(3막) 집필 프롬프트에는 `step_07_first_draft.md`의 "막간 이음새 제약" 4개 항목을 **명시적으로 본문에 박아 넣어** 호출한다. 단순히 "step_07_first_draft.md를 따르라"고 위임하지 말고, 4줄 제약을 매 호출 프롬프트에 직접 인용한다. 3막은 4번 제약을 제외한다.

### 5. STEP 8 특별 처리

```
STEP 8은 Critic 진단 → Writer 반영 2단계:

1. Phase 1 진단은 3-a대로 독립 세션(서브에이전트)에 맡긴다
   - 읽을 지침: critic/system.md + step_08_visual_revision.md의 Phase 1
   - 서브에이전트가 진단을 step_08_visual_revision.md에 저장한다
2. 진단 파일을 읽는다 (진단 내용은 고치지 않는다)
3. writer/system.md 읽기 → Writer 페르소나 전환
4. 진단 결과 반영하여 수정 → final_screenplay.md 저장
5. python scripts/length_check.py {name} 실행 → 결과를 수정 요약에 기록
```

## 수정 캐스케이딩 규칙

```
사용자가 Step N 수정 요청 시:

1. Step N 재실행 (사용자 피드백 + 이전 산출물 반영)
2. N+1 ~ 체크포인트 직전까지 모든 Step 재실행
3. 체크포인트 리뷰 재실행
4. state.json revision_log에 기록

예시: 체크포인트 A에서 STEP 1 수정 요청
  → STEP 1 재실행
  → STEP 2 재실행
  → 체크포인트 A 리뷰 재실행

최대 수정: 체크포인트당 3회
3회 초과 시: 사용자에게 경고 + 강제 진행 옵션 제공
```

### 대안 선택 시 승인 처리

체크포인트 A에서, 또는 B의 후보안에 대해(B가 멈췄을 때든 자동 통과한 뒤든) 현재 산출물에 반영되지 않은 대안을 선택하면 수정 요청으로 처리한다.
체크포인트를 `pending`으로 두고, 선택한 안과 이유를 `revision_log`에 기록한다.
해당 체크포인트의 대안 선택 지침에 따라 관련 산출물을 수정하고 Critic 리뷰를 다시 수행한다.
수정본에 대한 사용자 재승인을 받은 뒤에만 체크포인트를 `approved`로 변경하고 다음 단계로 간다.
수정 횟수 초과 안내를 하더라도 대안 선택만으로 승인 처리하지 않는다.

## state.json 업데이트 규칙

```json
// Step 완료 시
"steps": { "N": { "status": "draft", "version": V+1 } }
"current_step": N

// 체크포인트 승인 시
"steps": { "N": { "status": "approved" } }
"checkpoints": { "X": { "status": "approved" } }

// 체크포인트 B 자동 통과 시 (3-b)
"steps": { "3": { "status": "approved" }, "4": { "status": "approved" } }
"checkpoints": { "B": { "status": "approved", "approved_by": "auto" } }

// 체크포인트 수정 요청 시
"checkpoints": { "X": { "revision_count": +1 } }
"revision_log": [{ "step": N, "version": V, "reason": "...", "timestamp": "..." }]

// 워크플로우 완료 시
"status": "completed"
```

## 사용자 소통 프로토콜

### Step 완료 알림
```
✅ STEP {N}: {name} 완료
산출물: projects/{name}/output/step_XX_*.md
다음: {다음 Step 또는 체크포인트 안내}
```

### 체크포인트 안내
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  체크포인트 {X} — {제목}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
(Critic 리뷰 결과 요약)

선택해주세요:
- 승인: 다음 단계로 진행
- 수정 요청: 피드백과 함께 수정할 Step 번호
- 중단: 현재 상태 저장
```

체크포인트 C 안내에는 B에서 채택한 안과 채택하지 않은 후보안을 함께 적는다 (B가 자동 통과한 경우).

### 체크포인트 B 자동 통과 알림
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  체크포인트 B — 자동 점검 통과 (pass)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
(Critic 리뷰 결과 요약 2~3줄)
채택한 안: 이미지 시스템 ★{안} / 인물 ★{안}
채택하지 않은 후보: {목록}

이대로 STEP 5로 진행합니다.
다른 안을 원하시면 지금 또는 체크포인트 C에서 말씀해 주세요.
```

### 워크플로우 완료
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  워크플로우 완료
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
최종 산출물: projects/{name}/output/final_screenplay.md
분량: ~XX페이지, XX씬
```

## 스크래치패드 라벨링 규칙

본 워크플로우는 각 Step의 산출물이 다음 Step의 입력 컨텍스트가 되는 **누적 스크래치패드 모델**을 따른다. AGENTS' ROOM(ICLR 2025)의 라벨 컨벤션을 차용하여, 작업용 산출물에 표준 라벨을 부여한다. 최종 배포용 시나리오는 제외한다. 이 라벨은 후속 Step이 "어느 부분"을 참조하는지 모호함 없이 지시할 때 사용된다.

### 표준 라벨

| 라벨 | 대응 산출물 |
|------|------------|
| `[STEP 0: 비평]` | `step_00_critique.md` |
| `[STEP 1: 막 구조]` | `step_01_act_structure.md` |
| `[STEP 2: 비트 시트]` | `step_02_beat_sheet.md` |
| `[CKP A: 구조 리뷰]` | `checkpoint_A_review.md` |
| `[STEP 3: 이미지 시스템]` | `step_03_image_system.md` |
| `[STEP 4: 캐릭터]` | `step_04_characters.md` |
| `[CKP B: 시각·인물 리뷰]` | `checkpoint_B_review.md` |
| `[STEP 5: 트리트먼트]` | `step_05_treatment.md` |
| `[STEP 6: 씬 리스트]` | `step_06_scene_list.md` |
| `[CKP C: 집필 전 리뷰]` | `checkpoint_C_review.md` |
| `[STEP 7-1막]` `[STEP 7-2a]` `[STEP 7-2b]` `[STEP 7-3막]` | 막별 분할 집필 결과 |
| `[STEP 7: 1고 합본]` | `step_07_first_draft_full.md` |
| `[STEP 8: 시각 개고 진단]` | `step_08_visual_revision.md` (Critic 진단) |
| 라벨 없음 (배포용 본문) | `final_screenplay.md` |

### 적용 규칙

1. **작업용 산출물의 첫 줄**에 표준 라벨을 명시한다. 예: 파일 상단에 `[STEP 1: 막 구조]`를 적은 뒤 본문 시작.
2. **Step 실행 프롬프트의 "입력 컨텍스트" 섹션**에서 이전 산출물을 인용할 때는 파일 경로 + 라벨을 함께 표기한다.
3. **Step 본문 안에서 다른 Step을 참조할 때**는 라벨을 사용한다. 예: "[STEP 0: 비평]의 보완점 3.2를 반영하여..."
4. `final_screenplay.md`에는 관리용 라벨과 막별 전달 요약을 넣지 않는다. 최종 출력은 제목과 시나리오 본문만 포함한다.
5. **체크포인트 리뷰**는 평가 대상의 라벨을 명시한다. 예: "[STEP 2: 비트 시트] 비트 7번의 인과 연결이 약함."

이 규칙은 Claude가 긴 컨텍스트에서 어느 부분을 참조하는지 명시적으로 표현하게 함으로써, 멀티 Step 간 참조 정확도를 높인다.

## 전체 진행 순서 요약

```
STEP 0 → STEP 1 → STEP 2 → [CKP A] →
STEP 3 → STEP 4 → [CKP B: 자동 점검] →
STEP 5(트리트먼트) → STEP 6(씬 리스트) → [CKP C] →
STEP 7 (4분할) → STEP 8 (독립 진단+반영) → 완료
```

사람이 승인하는 관문은 A와 C다. Critic 리뷰(A·B·C)와 STEP 8 진단은 독립 세션이 한다.
