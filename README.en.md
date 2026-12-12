# Synopsis to Screenplay Workflow Engine

[한국어](README.md) | **English**

A multi-agent workflow for turning a synopsis into a feature-length screenplay.

Starting with a 1–3-page synopsis, the workflow takes you through critique, act structure, a beat sheet, a treatment (15–25 pages), and a first draft (55–70 pages). It is designed for Korean feature films of approximately 90 minutes and 70–85 scenes. It is optimized for Claude Code, but you can also use the prompts in AI coding tools such as Cursor and Windsurf, or in ChatGPT and Claude conversations.

Created through vibe coding by a non-developer filmmaker with 20 years of film industry experience, including two commercial film productions and 10 years in film investment.

This is an English guide to the project. The workflow prompts and screenplay output remain primarily in Korean; this translation does not change the output language.

## Architecture

```text
[Input] Synopsis + references
                │
                ▼
       Orchestrator Agent
   Workflow control · Checkpoints
                │
        ┌───────┼───────┐
        ▼       ▼       ▼
     Analyst  Writer  Critic
```

| Agent | Role | Steps |
|-------|------|-------|
| **Orchestrator** | Workflow control, context handoff, checkpoints, and feedback routing | All |
| **Analyst** | Story architecture: synopsis analysis, act structure, and beat sheet | 0, 1, 2 |
| **Writer** | Image systems, characters, treatment, scene list, and first draft | 3, 4, 5, 6, 7 |
| **Critic** | Structural diagnosis, subtext, image consistency, and visual revision | Checkpoints, 8 |

**Design principle:** The Writer does not evaluate its own deliverables. The Critic reviews them first, and a human makes the final decision. This separation is intended to reduce self-confirmation bias. Critic reviews run in a separate session (a fresh sub-agent that has not seen the writing process).

## Workflow Pipeline

```text
STEP 0  [Analyst]  Synopsis analysis and critique
STEP 1  [Analyst]  Act structure and runtime planning
STEP 2  [Analyst]  Beat sheet (15 beats, based on Snyder)
        ──── Checkpoint A: Approve the structure ────
STEP 3  [Writer]   Image system design
STEP 4  [Writer]   Character redesign
        ──── Checkpoint B: Automatic check of visual strategy and characters ────
STEP 5  [Writer]   Treatment (15–20 pages)
STEP 6  [Writer]   Scene list (70–85 scenes)
        ──── Checkpoint C: Final review before drafting ────
STEP 7  [Writer]   First draft (55–70 pages, written by act)
STEP 8  [Critic]   Visual revision (Linda Seger's process)
```

At Checkpoints A and C, the Critic reviews the work and a human decides whether to approve it or request revisions. Checkpoint B is an automatic check: if the review is `pass` and the Critic agrees with the recommended options, the workflow notifies you and continues; otherwise it waits for your decision.

## Project Structure

```text
prompts/
├── orchestrator.md                  # Overall workflow
├── config_schema.yaml               # Project configuration template
├── state_schema.json                # Progress state template
├── analyst/
│   ├── system.md                    # Analyst persona
│   ├── step_00_critique.md
│   ├── step_01_act_structure.md
│   └── step_02_beat_sheet.md
├── writer/
│   ├── system.md                    # Writer persona
│   ├── step_03_image_system.md
│   ├── step_04_characters.md
│   ├── step_05_treatment.md
│   ├── step_06_scene_list.md
│   ├── step_07_first_draft.md
│   └── step_07_examples.md          # Optional; not included
└── critic/
    ├── system.md                    # Critic persona
    ├── checkpoint_a.md
    ├── checkpoint_b.md
    ├── checkpoint_c.md
    └── step_08_visual_revision.md
scripts/
├── init_project.py                  # Initialize a project
├── md_to_docx.py                    # Convert Markdown to .docx
└── research.py                      # Optional external research
projects/                            # Project workspaces (Git-ignored)
└── {name}/
    ├── config.yaml
    ├── state.json
    ├── input/                       # Source synopsis and references
    └── output/                      # Deliverables for each step
```

## Optional: Add Reference Materials

The following materials are not included for copyright reasons. Adding suitable references can help improve the output.

| Path | Purpose |
|------|---------|
| `prompts/writer/step_07_examples.md` | Few-shot screenplay examples to establish style and density |
| `projects/{name}/input/references/` | Screenwriting references for the Analyst and Critic |

The workflow can run without these files; the prompts contain standalone instructions.

## Quick Start

If you want to try the 9-step workflow in your browser before setting up Python and a local LLM coding environment, you can [run the Synopsis to Screenplay workflow online](https://socialistic.ai/en/skill/synopsis-to-scenario-2cdb91?utm_source=github&utm_medium=readme&utm_campaign=20261206-non-english-novel-writing&utm_content=hyperlink) (CC BY-NC-SA 4.0, attribution / non-commercial).

### 0. Set up Python

Run these commands from the repository root (Cloud, Linux, or macOS):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install python-docx==1.2.0
```

On Windows, run `py -m venv .venv`, then activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell.

Project initialization uses only the Python standard library. Word export and the full test suite require `python-docx`.

This repository does not include a web server or an automated LLM generation runner. The local utilities can run without an API key. Screenplay generation and evaluation require a separate LLM conversation environment.

### 1. Initialize a project

```bash
python scripts/init_project.py my-project
```

### 2. Configure the project

Edit `projects/my-project/config.yaml` to set the title, genre, tone, and other details. Place the synopsis in `projects/my-project/input/`.

For your first project, use a UTF-8 text file such as `synopsis.md`. Set `synopsis_file: "synopsis.md"` to match the actual filename, and fill in `title`, `source_format` (for example, `original`), `genre`, `tone`, and `theme_direction`.

Use a single folder name for the project, not a path containing `/`, `\`, or `..`. Existing projects are not overwritten.

### 3. Start the workflow

In a Claude Code session, ask:

```text
Read projects/my-project/config.yaml and state.json.
Follow prompts/orchestrator.md and start my-project at STEP 0.
At each checkpoint, show me the Critic's review and wait for my approval.
```

To resume in a later session:

```text
Resume the workflow for my-project from its saved state.
```

### Choose alternatives and provide a style sample

STEP 2 proposes midpoint alternatives, STEP 3 proposes motif combinations, and STEP 4
proposes antagonist motivations. At Checkpoint A/B, choosing an option that is not yet
reflected in the deliverables triggers revisions, a new Critic review, and renewed human
approval before proceeding. If Checkpoint B passes automatically, the recommended
options are used; you can switch to another option at any time up to Checkpoint C, or ask
at the start to stop at Checkpoint B.

Optionally place a style sample at `projects/my-project/input/style.md` and add this to the configuration:

```yaml
style_reference: "style.md"
```

STEP 7 uses it as a reference for sentence length, rhythm, and action-line density.
Korean screenplay formatting takes precedence. Leave the field empty to use the default
workflow. Auxiliary quality assessments inform recommendations; they are not added to
the core checklist's pass/rework decision.

### Run and review an evaluation

Once the STEP 0–2 deliverables are ready, ask:

```text
Read prompts/critic/system.md and prompts/critic/checkpoint_a.md.
Evaluate the STEP 0–2 deliverables in projects/my-project/output/.
Include a filename and supporting evidence for each judgment, and save
the review to projects/my-project/output/checkpoint_A_review.md.
If a required input is missing, stop the evaluation and tell me which file is missing.
```

Use the same approach for Checkpoint B after STEP 3–4, and Checkpoint C after STEP 5–6.

Reviews use `pass`, `conditional_pass`, or `rework_needed`, not a numerical total score. A Critic's assessment is separate from human approval; at Checkpoints A and C it does not automatically authorize the next step (only Checkpoint B proceeds automatically, under the condition above).

See the [quality review report (Korean)](docs/quality-review.md) for limitations and improvement proposals.

### Optional: Fact research for STEP 5

For research into professions, historical settings, legal procedures, and similar details, see the [external research guide (Korean)](docs/research.md).

You.com integration is optional and requires no additional Python packages. If the key is missing or a request fails, the result is marked as unverified and the Writer can continue using its existing LLM knowledge.

To use it, prepare a JSON array of 1–5 questions in `projects/my-project/input/research_questions.json`:

```json
[
  {
    "question": "What must a detective tell a suspect when making an arrest?",
    "country": "South Korea",
    "period": "1995"
  }
]
```

Register `YOUCOM_API_KEY` through your environment's secure settings, then run:

```bash
python scripts/research.py projects/my-project/input/research_questions.json --provider youcom --output projects/my-project/output/research_01.json
```

Omit `--provider youcom` to run without an external request. Existing output files are never overwritten; use a new filename for each run. External calls may incur provider charges. Send only the factual questions needed, rather than the full screenplay or private source material.

Ask the Writer to read the resulting JSON file when following STEP 5. `researched` means a report with sources was obtained, not that its claims have been verified. Review each claim's evidence and its relevance to the requested country and period. The API returns a research report; the script does not generate the screenplay or a fallback LLM answer itself.

### 4. Export the final screenplay

```bash
python scripts/md_to_docx.py projects/my-project/output/final_screenplay.md
```

### Development checks

```bash
python -m unittest discover -s tests -v
```

Tests cover project initialization, path validation, preservation of existing files, Word page size and dialogue formatting, and research success/failure handling with simulated API responses. They do not establish creative quality, consistency of LLM evaluations, or live API availability.

## Theoretical Foundations

| Theorist | Key Concept | Applied In |
|----------|-------------|------------|
| Syd Field | Three-act structure | STEP 1 |
| Blake Snyder | Beat sheets and visual bookends | STEP 2, 3 |
| Robert McKee | Image systems and symbolic escalation | STEP 3, 8 |
| David Trottier | Write only what can appear on screen | STEP 7, 8 |
| Michael Hauge | Introducing characters through visual details | STEP 4 |
| Linda Seger | Visual revision process | STEP 8 |
| Tony Tost | Virtual shot lists: each sentence is a shot | STEP 7 |
| Bong Joon-ho | Architectural space as metaphor and narrative turns | STEP 3, 4, 5 |
| David Mamet | The silent-film test | STEP 8 |

## Korean Screenplay Conventions

- **Primary measure:** Scene count. Korean screenplays do not have a single standardized font and layout, so page count is a secondary guide.
- **90-minute film:** Approximately 70–85 scenes and 55–70 pages in this workflow.
- **Runtime estimate:** Approximately 1.3–1.5 minutes per page, rather than the Hollywood Courier 12-point convention of one minute per page.
- **Terminology:** 대지문 (scene-level action), 소지문 (action within dialogue), scene headings, and dialogue.
- **Aesthetic:** Leave room for the director's interpretation.

## Requirements

- An LLM environment: an AI coding tool such as [Claude Code](https://docs.anthropic.com/en/docs/claude-code), [Cursor](https://cursor.com), or [Windsurf](https://windsurf.com), or a Claude/ChatGPT conversation environment
- Python 3.8+ for the utility scripts
- `python-docx` for Word export

## License

This work is licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

- **BY — Attribution:** Credit is required.
- **NC — NonCommercial:** Commercial use requires a separate agreement.
- **SA — ShareAlike:** Adaptations must use the same license.

The license applies to the workflow engine: prompts, scripts, and design documents. Copyright in screenplays generated using this tool belongs to the user.
