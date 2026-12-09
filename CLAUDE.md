# Synopsis to Screenplay Workflow Engine

## Project Overview

A multi-agent workflow engine that converts various source materials (short-form, web drama, novel, webtoon, real stories) into Korean feature-length film screenplays. Final output: completed Korean screenplay (.docx / .pdf).

## Architecture

Four agents, strict separation of concerns:

| Agent | Role | Steps |
|-------|------|-------|
| **Orchestrator** | Workflow control, data passing between steps, checkpoint management, human feedback routing. Never writes creatively. | All |
| **Analyst** | Story architect — synopsis analysis, act structure, beat sheet design | 0, 1, 2 |
| **Writer** | Screenwriter — image system, character design, treatment, scene list, first draft | 3, 4, 5, 6, 7 |
| **Critic** | Script doctor — structural diagnosis, subtext detection, image system consistency, visual revision | Checkpoints A/B/C pre-review, Step 8 |

**Design principle**: Writer never evaluates its own output (self-confirmation bias). Critic reviews first, then Human decides. Critic reviews (checkpoints A/B/C, STEP 8 diagnosis) run in a **separate session** — a fresh sub-agent that has not seen the conversation — not as a persona switch in the same session (`prompts/orchestrator.md` 3-a).

## Workflow Pipeline

```
STEP 0  [Analyst]  Synopsis pre-analysis (Critique)
STEP 1  [Analyst]  Act structure & duration design
STEP 2  [Analyst]  Beat sheet (15 beats, Snyder-based)
        [Critic → Human]  Checkpoint A — Structure locked
STEP 3  [Writer]   Image system design
STEP 4  [Writer]   Character redesign
        [Critic]          Checkpoint B — Visual strategy & characters: automatic check (waits for Human only if not a clean pass)
STEP 5  [Writer]   Treatment (15-20 pages)
STEP 6  [Writer]   Scene list (70-85 scenes for 90min, derived from treatment)
        [Critic → Human]  Checkpoint C — Pre-draft final review
STEP 7  [Writer]   First draft (55-70 pages)
STEP 8  [Critic → Writer]  Visual revision (Linda Seger process)
```

## Data Flow Rules

- STEP 0 critique feeds into ALL subsequent steps
- Steps are sequential except STEP 3 & 4 (can run in parallel, cross-reference)
- Each checkpoint gates the next phase — no skipping
- Human feedback at checkpoints can route back to any prior step for rework

## Korean Screenplay Conventions

- **Primary metric**: Scene count (NOT page count) — Korean scripts have no standardized font/layout
- **90min film**: 70-85 scenes, 55-70 pages
- **Page-to-minute ratio**: 1.3-1.5 (NOT 1:1 like Hollywood Courier 12pt)
- **Format terms**: 대지문 (master action), 소지문 (sub-action), scene heading, dialogue
- **Aesthetic**: 여백의 미학 (beauty of white space) — leave room for director's interpretation

## Writing Principles

- Tony Tost: "Every sentence is one shot, every period is a cut"
- Trottier: "Write only what can appear on screen"
- McKee: Image systems must be subliminal — if the audience notices the symbol consciously, it's preaching
- Action lines: max 3-4 lines
- Present tense, active voice, strong verbs
- 보여주고 설명하지 않는다: 감정 이름 대신 인물의 관계와 처지가 드러나는 관찰 가능한 행동을 쓴다.

## Core Analysis Framework (STEP 0)

Six universal improvement areas to check against any source material:

1. **Psychological journey depth** — inner transformation, not just external conflict
2. **Midpoint genre subversion** — tone/genre flip at the exact middle
3. **Invisible plants** — foreshadowing that only becomes visible in retrospect
4. **Dimensional antagonists** — no monolithic evil, use implication over exposition
5. **No lazy exposition** — replace dialogue dumps with visual discovery
6. **Source format → feature pacing** — add breathing room, earn emotional investment

## Theoretical References

| Theorist | Key Concept | Applied In |
|----------|-------------|------------|
| Syd Field | 3-act structure | STEP 1 |
| Blake Snyder | Beat sheet, visual bookends | STEP 2, 3 |
| Robert McKee | Image system, symbolic ascension | STEP 3, 8 |
| David Trottier | Screen-writable content only | STEP 7, 8 |
| Michael Hauge | Visual detail character intros | STEP 4 |
| Linda Seger | Visual revision process | STEP 8 |
| Tony Tost | Virtual shot list (sentence=shot) | STEP 7 |
| Bong Joon-ho | Architectural space metaphor, 전(轉) | STEP 3, 4, 5 |
| David Mamet | "Write a silent film" test | STEP 8 |

## Reference Documents

프롬프트에서 상세 사례/이론이 필요할 때 참조하는 레퍼런스:

| File | Key Content | Used By |
|------|-------------|---------|
| `영화시나리오연구_영화적묘사_markdown.md` | 영상적 묘사 7가지 기법, Tony Tost virtual shot list, McKee 이미지 시스템 사례, 서브텍스트 번역, 한국 시나리오 특성, 숏폼 적용 | Writer (STEP 3,4,7), Critic (STEP 8) |
| `영화 시나리오 작법 연구 개요.docx` | 구조 이론 (Campbell/McKee/Field/Snyder/Truby), Unity Arc, 복선-회수 기법, 피해야 할 클리셰, 명작 사례 (기생충/EEAAO/헤어질 결심), AI 시나리오 생태계 | Analyst (STEP 0), Writer (STEP 4,5) |

## ProjectConfig Schema

```yaml
title: string              # Working title
source_format: enum        # shortform | webdrama | novel | webtoon | real_story | original
target_format: feature_film
target_duration: 90        # Target runtime in minutes (default 90)
genre: string[]            # Genre tags
tone: string               # Tone description
theme_direction: string    # Thematic direction
reference_docs: file[]     # Screenwriting reference documents
synopsis_doc: file         # Source synopsis
style_reference: file      # (Optional) preferred prose style sample, matched in STEP 7
```

## Step Output Schema

Every step produces:

```yaml
step_number: number
step_name: string
agent: string
analysis: string           # Analysis/work result
deliverable: file          # Output document
critique_points: string[]  # Self-identified issues
questions_for_human: string[]
status: draft | reviewed | approved
```

## Checkpoint Schema

```yaml
checkpoint_id: A | B | C
critic_review:
  overall_assessment: pass | conditional_pass | rework_needed
  structural_check: object
  concerns: string[]
  recommendations: string[]
  questions_for_human: string[]
human_feedback: string
revision_needed: boolean
revision_targets: number[]  # Step numbers to revise
```

## Language

- All screenplay output and workflow communication in **Korean**
- Code, configs, and technical documentation may use English

---

## Workflow Execution Guide (Claude Code)

이 프로젝트는 Claude Code 세션에서 직접 워크플로우를 실행합니다.

### 프로젝트 시작

1. `projects/{name}/config.yaml` 확인 → 프로젝트 설정 로드
2. `projects/{name}/state.json` 확인 → 현재 진행 상태 로드
3. `projects/{name}/input/` 에서 시놉시스 + 레퍼런스 읽기

### Step 실행 방법

각 Step 실행 시:
1. `prompts/{agent}/system.md` 읽기 → 에이전트 페르소나 로드
2. `prompts/{agent}/step_XX_*.md` 읽기 → Step 실행 지침 로드
3. 지침의 "입력 컨텍스트"에 명시된 이전 산출물 파일 읽기
4. 프롬프트 지침에 따라 산출물 생성
5. `projects/{name}/output/step_XX_*.md` 에 저장
6. `projects/{name}/state.json` 업데이트

### 체크포인트 실행 방법

체크포인트(A/B/C) 진입 시:
1. Critic 리뷰를 **독립 세션(서브에이전트)**에 맡긴다 — 넘길 것과 넘기지 않을 것은 `prompts/orchestrator.md` 3-a
2. 서브에이전트가 `prompts/critic/system.md` + `prompts/critic/checkpoint_X.md`를 읽고 리뷰를 생성해 `projects/{name}/output/checkpoint_X_review.md`에 저장
3. A·C: 사용자에게 리뷰 결과 제시 + 승인/수정/중단 선택 요청
4. B: 자동 점검 (`prompts/orchestrator.md` 3-b). `pass`이고 Critic이 권장안에 동의하면 알림만 보내고 STEP 5로 진행, 아니면 A·C처럼 사용자 결정을 기다린다
5. 수정 시: 피드백 반영하여 해당 Step 재실행 → 후속 Step 캐스케이딩

STEP 8의 Critic 진단(Phase 1)도 독립 세션이 한다. Writer 반영(Phase 2)은 본 세션에서 한다.

### STEP 7 특별 규칙 (막별 분할 집필)

STEP 7은 한 번에 쓰지 않고 4회로 분할:
- 막 1 → 막 2a → 막 2b → 막 3 순서
- 각 막 집필 후 파일 저장
- 이전 막의 요약을 다음 막 컨텍스트로 전달
- 마지막에 이음새 검토 후 합본

### 세션 간 재개

새 세션에서 "워크플로우 이어서 진행" 요청 시:
1. 이 CLAUDE.md 읽기
2. `projects/{name}/state.json` → current_step 확인
3. 해당 Step부터 실행 재개

### 파일 경로 규칙

```
prompts/orchestrator.md              → 전체 실행 흐름
prompts/{agent}/system.md            → 에이전트 페르소나
prompts/{agent}/step_XX_*.md         → Step 실행 프롬프트
prompts/critic/checkpoint_X.md       → 체크포인트 리뷰 프롬프트
scripts/length_check.py             → STEP 8 전후 씬 수·공백 제외 글자 수·씬당 글자 수 비교
projects/{name}/config.yaml          → 프로젝트 설정
projects/{name}/state.json           → 진행 상태
projects/{name}/input/               → 입력 파일
projects/{name}/output/              → 산출물
```


### STEP 5 선택적 사실 조사

`prompts/writer/step_05_treatment.md`의 외부 조사 절차와 `docs/research.md`를 따른다.
사용자가 선택했을 때만 `scripts/research.py --provider youcom`으로 실행한다.
API 키는 `YOUCOM_API_KEY` 환경변수로만 사용한다. 키 없음/실패 시 Writer는
내장 지식으로 계속 진행하되 미검증으로 표시한다. API 응답 자체를 사실 확정으로
취급하지 않는다. 국가·시대·주장별 근거를 검토하고 체크포인트 C에서 미확인 사항을
사용자에게 제시한다. 조사 때문에 승인 단계를 건너뛰지 않는다.
