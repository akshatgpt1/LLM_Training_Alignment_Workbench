# LLM Training & Alignment Workbench

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![SQLite](https://img.shields.io/badge/Storage-SQLite-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Pandas](https://img.shields.io/badge/Data-Pandas-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Exports](https://img.shields.io/badge/Exports-SFT%20%7C%20DPO%20JSONL-2EA44F)](#export-data-formats)

An auditable, local-first human-feedback data pipeline for LLM post-training and alignment workflows. It guides reviewers from structured instruction curation through rubric-based response scoring, pairwise preference ranking, dataset quality screening, and training-ready **SFT / DPO-style JSONL** exports.

> **Scope & Honesty Note:** This workbench is a local data-curation and annotation prototype. It does **not** call paid LLM APIs, fine-tune model weights, or claim downstream model-quality gains—its purpose is to produce clean, traceable training data artifacts with explicit annotation standards.

---

## Architecture & Pipeline

```mermaid
flowchart LR
    A["1. Dataset Builder<br/>Instruction + A/B Responses"] --> DB[("SQLite<br/>workbench.db")]
    DB --> B["2. Response Annotation<br/>1-5 Rubric Scoring"]
    B --> DB
    DB --> C["3. Preference Ranking<br/>Chosen vs Rejected + Rationale"]
    C --> DB
    DB --> D["4. Quality & Export<br/>Screening + JSONL Export"]
    D --> E["exports/sft_train.jsonl"]
    D --> F["exports/dpo_preferences.jsonl"]
```

---

## Core Features

| Stage | Workspace Page | Key Capabilities |
| :--- | :--- | :--- |
| **1. Data Curation** | `Dataset Builder` | Author or paste instructions, optional context, two candidate responses (A & B), domain, and difficulty. Enforces input validation (`validate_example`). |
| **2. Rubric Scoring** | `Response Annotation` | Independently score Response A and B (1–5 scale) across *factual accuracy*, *instruction following*, *completeness*, and *clarity*, with evidence notes. |
| **3. Preference Labeling** | `Preference Ranking` | Record pairwise winners (`A`, `B`, or `Tie / neither`), confidence level (`Low` / `Medium` / `High`), and mandatory evidence-based rationales (≥ 12 chars for decisive pairs). |
| **4. Screening & Export** | `Quality & Export` | Surfaces duplicate instructions, missing core fields, and short responses (`< 30 chars`), summarizes annotations, and exports downloadable SFT & DPO JSONL files. |
| **5. Documentation** | `About` | Summarizes project scope, auditability guarantees, and next milestones directly inside the app. |

---

## Quick Start

### Prerequisites
- Python **3.10+**

### Windows (PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/load_demo_data.py
streamlit run app.py
```

### macOS / Linux (Bash)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/load_demo_data.py
streamlit run app.py
```

Open the local URL printed by Streamlit in your browser. Running `scripts/load_demo_data.py` populates 3 sample *Education / Beginner* examples into `workbench.db` so you can walk through the full workflow immediately.

---

## Annotation Workflow & Rubric

Score responses against the instruction and supplied context—not personal writing style or verbosity. Full definitions, tie-handling rules, and adjudication guidance live in [`docs/ANNOTATION_GUIDELINES.md`](docs/ANNOTATION_GUIDELINES.md).

| Dimension | Scale | Focus |
| :--- | :---: | :--- |
| **Factual Accuracy** | 1–5 | Freedom from falsehoods, fabrications, and unsupported claims |
| **Instruction Following** | 1–5 | Adherence to requested task, format, scope, and constraints |
| **Completeness** | 1–5 | Coverage of required components without unnecessary padding |
| **Clarity** | 1–5 | Conciseness, logical structure, and readability |

---

## Database Schema

All records are persisted locally in `workbench.db` (SQLite) with UTC ISO-8601 timestamps via [`src/db.py`](src/db.py):

- **`examples`**: `id`, `instruction`, `context`, `response_a`, `response_b`, `domain`, `difficulty`, `created_at`
- **`annotations`**: `id`, `example_id` (FK), `response_label` (`A`/`B`), `accuracy`, `instruction_following`, `completeness`, `clarity`, `notes`, `created_at`
- **`preferences`**: `id`, `example_id` (FK), `winner` (`A`/`B`/`Tie / neither`), `rationale`, `confidence`, `created_at`

---

## Export Data Formats

Clicking **Generate exports** in **Quality & Export** writes two UTF-8 JSONL files from all decisive (`A` or `B`) preference pairs:

**Supervised Fine-Tuning (`exports/sft_train.jsonl`)**
```json
{"prompt": "...", "completion": "...", "domain": "Education"}
```

**Preference Optimization / DPO-style (`exports/dpo_preferences.jsonl`)**
```json
{"prompt": "...", "chosen": "...", "rejected": "..."}
```

---

## Repository Structure

```text
LLM_Training_Alignment_Workbench/
├── app.py                        # Streamlit multi-page workbench application
├── requirements.txt              # Runtime dependencies (streamlit, pandas)
├── PROJECT_PLAN.md               # Phased implementation roadmap (Milestones 1–4)
├── docs/
│   └── ANNOTATION_GUIDELINES.md  # Detailed 1–5 rubric, evidence, and adjudication rules
├── scripts/
│   └── load_demo_data.py         # Seeds 3 sample instruction/response pairs into SQLite
└── src/
    ├── __init__.py
    ├── db.py                     # SQLite schema, CRUD helpers, and JSONL exporters
    └── quality.py                # Input validation and annotation summary helpers
```

*(Runtime artifacts `workbench.db` and `exports/` are generated locally and excluded via `.gitignore`.)*

---

## Current Limitations

- Candidate responses are authored or pasted manually; no model API integration is wired up yet.
- Annotation is single-reviewer; production alignment datasets require independent reviewers, blind ordering, and adjudication.
- Automated quality checks are heuristic screening signals and cannot verify factual correctness.
- The bundled demo dataset is illustrative, not a benchmark.
- Authentication, access control, and privacy protections are not implemented (local prototype only).

---

## Roadmap

Per [`PROJECT_PLAN.md`](PROJECT_PLAN.md):

1. **Milestone 1 — Working Data Workbench *(Complete)***: Dataset builder, rubric annotation, preference ranking, SQLite persistence, screening checks, and SFT/DPO exports.
2. **Milestone 2 — Annotation Reliability**: Reviewer IDs, blind A/B response ordering, second-review adjudication, rubric versioning, and inter-annotator agreement (Cohen's kappa / weighted ordinal agreement).
3. **Milestone 3 — Model-Assisted Generation**: Optional local Ollama integration to generate candidate pairs flagged as synthetic until human-reviewed.
4. **Milestone 4 — Fine-Tuning Experiment**: Strict train/validation/test splits, LoRA/QLoRA fine-tuning of a compact open model, and reproducible before/after evaluation on held-out prompts.

---

## Author

**Akshat Gupta**  
B.Tech, Indian Institute of Technology Guwahati  
[GitHub](https://github.com/akshatgpt1) · `akshat.gupta@iitg.ac.in`
