# Synopsis to Screenplay Workflow Engine

**한국어** | [English](README.en.md)

시놉시스를 장편 영화 시나리오로 전환하는 멀티 에이전트 워크플로우 엔진.

1\~3페이지 분량의 시놉시스를 입력받아, 사전 분석(비평) → 막 구조 → 비트시트 → 트리트먼트(15\~25페이지) → 초고(55\~70페이지)까지, 한국어 장편 영화 시나리오(90분, 70\~85씬)를 단계적으로 산출합니다. Claude Code에 최적화되어 있으나, Cursor, Windsurf 등 AI 코딩 도구나 ChatGPT, Claude 웹/앱에서 프롬프트를 직접 실행해도 사용할 수 있습니다.

2편의 상업 영화를 제작했고, 10년간 영화 투자 업계에 종사했던 20년차 영화인(비개발자)이 바이브 코딩으로 만든 프로그램입니다.

> **이미 쓴 시나리오를 점검하고 싶다면** — 이 엔진을 만든 영화인이 시나리오 평가 도구도 만들었습니다. 무료 자가진단은 14문항이고, 가입이나 원고 업로드 없이 3분이면 끝납니다. → [cinemasero.com/diagnosis](https://cinemasero.com/diagnosis?utm_source=github&utm_medium=referral&utm_content=readme)

## Architecture

```
[입력] 시놉시스 + 레퍼런스
         │
         ▼
┌─────────────────────────────┐
│     Orchestrator Agent      │
│  워크플로우 제어 · 체크포인트 │
└──────────┬──────────────────┘
    ┌──────┼──────────┐
    ▼      ▼          ▼
 Analyst  Writer    Critic
```

| Agent | Role | Steps |
|-------|------|-------|
| **Orchestrator** | 워크플로우 제어, 데이터 전달, 체크포인트 관리, 피드백 라우팅 | All |
| **Analyst** | 스토리 아키텍트 — 시놉시스 분석, 막 구조, 비트시트 | 0, 1, 2 |
| **Writer** | 시나리오 작가 — 이미지 시스템, 인물, 트리트먼트, 씬 리스트, 초고 | 3, 4, 5, 6, 7 |
| **Critic** | 스크립트 닥터 — 구조 진단, 서브텍스트, 이미지 일관성, 비주얼 리비전 | Checkpoints, 8 |

**설계 원칙**: Writer는 자기 산출물을 스스로 평가하지 않습니다 (자기확인 편향 방지). Critic이 먼저 리뷰하고, 사람이 최종 판단합니다. Critic 리뷰는 집필 과정을 보지 않은 별도 세션(서브에이전트)이 합니다.

## Workflow Pipeline

```
STEP 0  [Analyst]  시놉시스 사전분석 (비평)
STEP 1  [Analyst]  막 구조 & 러닝타임 설계
STEP 2  [Analyst]  비트시트 (15비트, Snyder 기반)
        ──── Checkpoint A: 구조 확정 ────
STEP 3  [Writer]   이미지 시스템 설계
STEP 4  [Writer]   인물 재설계
        ──── Checkpoint B: 비주얼 전략 & 인물 자동 점검 ────
STEP 5  [Writer]   트리트먼트 (15\~20페이지)
STEP 6  [Writer]   씬 리스트 (70\~85씬)
        ──── Checkpoint C: 초고 전 최종 리뷰 ────
STEP 7  [Writer]   초고 (55\~70페이지, 막별 분할 집필)
STEP 8  [Critic]   비주얼 리비전 (Linda Seger 프로세스)
```

체크포인트 A·C에서 Critic 리뷰 → 사람 승인/수정/재작업 결정. 체크포인트 B는 자동 점검입니다 — 리뷰가 `pass`이고 Critic이 권장안에 동의하면 알림만 하고 진행하며, 그렇지 않으면 사람의 결정을 기다립니다.

## Project Structure

```
prompts/
├── orchestrator.md                  # 전체 실행 흐름
├── config_schema.yaml               # 프로젝트 설정 스키마
├── state_schema.json                # 진행 상태 스키마
├── analyst/
│   ├── system.md                    # Analyst 페르소나
│   ├── step_00_critique.md
│   ├── step_01_act_structure.md
│   └── step_02_beat_sheet.md
├── writer/
│   ├── system.md                    # Writer 페르소나
│   ├── step_03_image_system.md
│   ├── step_04_characters.md
│   ├── step_05_treatment.md
│   ├── step_06_scene_list.md
│   ├── step_07_first_draft.md
│   └── step_07_examples.md
└── critic/
    ├── system.md                    # Critic 페르소나
    ├── checkpoint_a.md
    ├── checkpoint_b.md
    ├── checkpoint_c.md
    └── step_08_visual_revision.md
scripts/
├── init_project.py                  # 프로젝트 초기화
└── md_to_docx.py                    # Markdown → .docx 변환
projects/                            # 프로젝트별 작업 디렉토리 (.gitignore)
└── {name}/
    ├── config.yaml
    ├── state.json
    ├── input/                       # 시놉시스 원본
    └── output/                      # 단계별 산출물
```

## Optional: 레퍼런스 파일 추가

다음 파일들은 저작권 문제로 저장소에 포함되어 있지 않지만, 배치하면 산출물 품질이 향상됩니다.

| 파일 경로 | 용도 |
|-----------|------|
| `prompts/writer/step_07_examples.md` | 시나리오 장면 예시 (few-shot) — 초고의 문체와 밀도 기준점 |
| `projects/{name}/input/references/` | 시나리오 작법 이론 레퍼런스 — Analyst/Critic의 분석 근거 |

이 파일들이 없어도 워크플로우는 정상 작동하며, 프롬프트 자체에 충분한 지침이 포함되어 있습니다.

## Quick Start

로컬에 Python·Claude Code 환경을 세팅하기 전에 웹에서 9단계 워크플로우를 먼저 돌려보려면 [브라우저에서 시놉시스 → 시나리오 워크플로우 바로 실행하기](https://socialistic.ai/ko/skill/synopsis-to-scenario-2cdb91?utm_source=github&utm_medium=readme&utm_campaign=20261206-non-english-novel-writing&utm_content=hyperlink)를 이용할 수 있습니다 (CC BY-NC-SA 4.0 출처 표시·비상업적 용도).

### 0. Python 환경 준비

저장소 루트에서 실행합니다 (클라우드/Linux/macOS 기준).

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install python-docx==1.2.0
```

Windows에서는 `py -m venv .venv` 후 `.venv\Scripts\Activate.ps1`로 활성화합니다.
초기화는 표준 라이브러리만 사용하며, `python-docx`는 Word 변환 및 테스트에 필요합니다.
이 저장소에는 웹 서버나 자동 LLM API 실행기가 없습니다. API 키 없이 유틸리티를
실행할 수 있고, 작품 생성·평가에는 별도의 LLM 대화 환경이 필요합니다.

### 1. 프로젝트 초기화

```bash
python scripts/init_project.py my-project
```

### 2. 설정

`projects/my-project/config.yaml`을 편집하여 제목, 장르, 톤 등을 설정하고, `projects/my-project/input/`에 시놉시스 파일을 배치합니다.

처음에는 `synopsis.md` 같은 UTF-8 텍스트 파일을 권장합니다.
`config.yaml`의 `synopsis_file: "synopsis.md"`와 실제 파일명을 맞추고,
`title`, `source_format`(예: `original`), `genre`, `tone`, `theme_direction`을 입력합니다.
프로젝트 이름에는 경로(`/`, `\`, `..`)를 쓰지 않습니다. 기존 프로젝트는 덮어쓰지 않습니다.

### 3. 워크플로우 실행

Claude Code 세션에서:

```
projects/my-project/config.yaml과 state.json을 읽고,
prompts/orchestrator.md에 따라 my-project의 STEP 0부터 시작해 주세요.
체크포인트에서는 Critic 리뷰를 제시하고 제 승인을 기다려 주세요.
```

이전 세션에서 이어서 작업하려면:

```
워크플로우 이어서 진행해 주세요.
```

### 대안 선택과 문체 샘플

STEP 2는 미드포인트, STEP 3은 모티프 조합, STEP 4는 악역 동기의 대안을 제시합니다.
체크포인트 A/B에서 현재 본문과 다른 안을 고르면 관련 산출물을 수정하고,
Critic 재검토와 사용자 재승인을 거친 뒤 다음 단계로 진행합니다.
체크포인트 B가 자동 통과하면 권장안으로 진행하며, 체크포인트 C까지 언제든 다른 안으로 바꿀 수 있습니다.
B에서 직접 고르고 싶으면 시작할 때 "체크포인트 B에서 멈춰 주세요"라고 말하면 됩니다.

선호하는 문체 샘플을 `projects/my-project/input/style.md`에 넣고 설정에 추가할 수 있습니다.

```yaml
style_reference: "style.md"
```

STEP 7에서 문장 길이·리듬·지문 밀도를 참고합니다. 한국 시나리오 형식이 우선하며,
이 설정을 비워두어도 작업할 수 있습니다. 보조 품질 평가는 개선 제안용으로,
기본 체크리스트의 통과 판정에 합산하지 않습니다.

### 평가 실행 및 확인

STEP 0~2 산출물이 준비되면 다음과 같이 요청합니다.

```text
prompts/critic/system.md와 prompts/critic/checkpoint_a.md를 읽고,
projects/my-project/output/의 STEP 0~2 산출물을 평가해 주세요.
각 판정에 파일명과 근거를 붙이고 checkpoint_A_review.md에 저장해 주세요.
필수 입력이 없으면 평가를 멈추고 누락된 파일을 알려 주세요.
```

B는 STEP 3~4, C는 STEP 5~6 완료 후 같은 방식으로 실행합니다.
평가는 숫자 총점이 아닌 `pass`, `conditional_pass`, `rework_needed`입니다.
Critic 결과와 사람의 승인은 별개이며, A·C에서는 자동으로 다음 단계로 진행하지 않습니다 (B만 위 조건에서 자동 진행).
평가 기준의 한계와 개선 제안은 [품질 점검 보고서](docs/quality-review.md)를 참고하세요.

### 선택 기능: STEP 5 사실 조사

직업·시대·법률 등의 사실 근거가 필요하면 [외부 조사 사용법](docs/research.md)을 참고하세요.
You.com 연동은 선택 사항이며 별도 Python 패키지는 필요하지 않습니다.
API 키가 없거나 요청이 실패해도 미검증 상태를 표시하고 기존 LLM 작업을 계속합니다.

### 4. 최종 산출물 변환

```bash
python scripts/md_to_docx.py projects/my-project/output/final_screenplay.md
```

### 개발 검증

```bash
python -m unittest discover -s tests -v
```

임시 디렉터리에서 초기화, 경로 검증, 기존 파일 보호, Word 문서 규격과 대사 서식을 검사합니다.
실제 LLM 평가의 일관성이나 창작 품질을 검증하는 테스트는 아닙니다.

## Theoretical Foundations

| Theorist | Key Concept | Applied In |
|----------|-------------|------------|
| Syd Field | 3막 구조 | STEP 1 |
| Blake Snyder | 비트시트, 비주얼 북엔드 | STEP 2, 3 |
| Robert McKee | 이미지 시스템, 상징적 상승 | STEP 3, 8 |
| David Trottier | 화면에 보이는 것만 쓴다 | STEP 7, 8 |
| Michael Hauge | 비주얼 디테일 인물 소개 | STEP 4 |
| Linda Seger | 비주얼 리비전 프로세스 | STEP 8 |
| Tony Tost | 가상 샷 리스트 (문장=샷) | STEP 7 |
| Bong Joon-ho | 건축적 공간 메타포, 전(轉) | STEP 3, 4, 5 |
| David Mamet | "무성영화 테스트" | STEP 8 |

## Korean Screenplay Conventions

- **기본 단위**: 씬 수 (페이지 수가 아님 — 한국 시나리오는 표준화된 폰트/레이아웃이 없음)
- **90분 영화**: 70\~85씬, 55\~70페이지
- **페이지:분 비율**: 1.3\~1.5 (할리우드 Courier 12pt의 1:1이 아님)
- **용어**: 대지문, 소지문, 씬 헤딩, 대사
- **미학**: 여백의 미학 — 감독의 해석 여지를 남긴다

## Requirements

- LLM 환경 — [Claude Code](https://docs.anthropic.com/en/docs/claude-code), [Cursor](https://cursor.com), [Windsurf](https://windsurf.com) 등 AI 코딩 도구 또는 Claude/ChatGPT 등 LLM 대화 환경
- Python 3.8+ (유틸리티 스크립트)
- `python-docx` (최종 .docx 변환 시)

## License

This work is licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

- **BY** — 출처 표시 필수
- **NC** — 상업적 사용 금지 (상업적 이용은 별도 협의)
- **SA** — 동일 조건 변경 허락 (파생물도 같은 라이선스 적용)

본 라이선스는 워크플로우 엔진(프롬프트, 스크립트, 설계 문서)에 적용됩니다. 이 도구를 사용하여 생성된 시나리오의 저작권은 사용자에게 귀속됩니다.
