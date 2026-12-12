# Phase 0 guide: setting up the Dari-Pashto-LLM-v0.1 project

> **Read this first.** It explains every file in this repository, how to set up the environment with uv, and exactly what to do to finish Phase 0 (Initiation) by **Friday 20 November 2026**.

---

## 1. What Phase 0 is

Phase 0 is where a project is defined and approved before any real work starts. In a company, nobody trains a model or spends money until the problem, plan, budget and risks are written down and someone with authority says "go". AI labs add a technical layer on top: a design doc, a data plan, an evaluation plan and a safety plan, all reviewed before training.

This repository already contains drafts of all of those documents. Phase 0 is finished when:

1. You have read and corrected the drafts.
2. The repository is on GitHub and the environment installs.
3. Your AAII co-founder has approved the PRD and charter in writing (**Gate 0**).
4. Tooling and accounts are ready for Phase 1.

## 2. Phase 0 checklist

Tick these off in order. Expected time: 8–12 hours over 17–20 Nov.

| # | Task | How | Done when |
| --- | --- | --- | --- |
| 1 | Install uv | See section 4.1 | `uv --version` works |
| 2 | Create the GitHub repo | Repo `Dari-Pashto-LLM-v0.1` (https://github.com/FraidoonOmarzai/Dari-Pashto-LLM-v0.1); choose **Apache License 2.0**; then push these files (section 5) | Files visible on GitHub |
| 3 | Install the core environment | `uv sync` | `make validate` prints `OK` |
| 4 | Read the documents in order | Section 3.2 | Your corrections committed |
| 5 | Fill in names | Second raters in `docs/02-project-charter.md` §4; sponsor name in §8 | No "names to add" left |
| 6 | Send for approval | Send `docs/01-prd.md` and `docs/02-project-charter.md` to your co-founder; ask for "Approved / Approved with changes / Not approved" | Written reply received |
| 7 | Record Gate 0 | Fill the approval table in the charter; change PRD and charter status to `Approved`; add a row to `docs/registers/decisions.csv` | Committed |
| 8 | Accounts | Hugging Face account and an **AAII organisation**; GPU provider account (e.g. RunPod) with a **spending limit** | Both work |
| 9 | Tracking | Run `uv run mlflow ui` once; run `uv run dvc init` in the repo | MLflow opens; `.dvc/` exists |
| 10 | Helpers | Message team mates or family who speak Dari or Pashto; explain 3–5 hours of rating in Phases 1 and 4 | Names in the charter |
| 11 | First status report | Copy `docs/status/TEMPLATE.md` to `docs/status/2026-11-20-status.md` | Committed |

When all 11 are done, Phase 0 is complete and Phase 1 (Benchmark) starts on Saturday 21 Nov.

## 3. Every file explained

### 3.1 Root files

| File | What it is | Do you edit it? |
| --- | --- | --- |
| `README.md` | Public front page: what the project is, why it exists, outputs, results table, how to reproduce | Yes, fill the results at release |
| `PHASE0_GUIDE.md` | This guide | Rarely |
| `MODEL_CARD.md` | Template for the model card published on Hugging Face: intended use, training, evaluation, safety, limitations | Fill in Phases 4–6 |
| `CHANGELOG.md` | Release history in "Keep a Changelog" format | Add an entry at release |
| `LICENSE` | Placeholder; GitHub adds the full Apache 2.0 text when you create the repo | No |
| `pyproject.toml` | Project definition: Python version, every package with an exact version, dependency groups, tool settings | Only when deliberately upgrading (section 4.5) |
| `uv.lock` | The full locked list of every package (including sub-dependencies) for Linux, macOS and Windows | **Never by hand**; uv writes it |
| `.python-version` | Tells uv to use Python 3.12 | No |
| `Makefile` | Short commands: `make setup`, `make validate`, `make eval`, `make train`, `make comet` | Add commands as the code grows |
| `.gitignore` | Files Git must never commit: virtual environment, secrets (`.env`), raw data, model weights, the **hidden test split**, red-team prompts | Add patterns if needed |

### 3.2 Project documents (`docs/`), in reading order

| File | World | What it answers | Rule |
| --- | --- | --- | --- |
| `docs/README.md` | Both | Map of all documents; how documents are changed and reviewed; status values | Rarely changes |
| `docs/01-prd.md` | AI lab | **Product requirements:** the real problem, users and use cases, goals, non-goals, requirements, success metrics | Frozen after approval |
| `docs/02-project-charter.md` | Project management | **Charter:** objectives with dates, scope, 8 phases, roles and RACI, communication, budget, gates, cut order, change control, approval table | Frozen after approval |
| `docs/03-technical-design.md` | AI lab | **Design doc:** architecture, components, training settings, tokenizer check, reproducibility, alternatives rejected | Frozen after review; changes via ADRs |
| `docs/04-data-plan.md` | AI lab | Both datasets, topic mix, sources and licence rules, creation process, quality controls, privacy, JSON schemas, data freeze on 18 Dec | Living until 18 Dec, then frozen |
| `docs/05-evaluation-plan.md` | AI lab | Models compared, test sets, metrics, blind rating protocol, decoding settings, **launch bar** | Frozen before training starts (19 Dec) |
| `docs/06-responsible-ai-safety.md` | AI lab | Intended use, harm assessment, 100-prompt red-team plan, mitigations, takedown | Living until launch |
| `docs/07-launch-checklist.md` | Both | Every box that must be ticked before release on 27 Dec | Completed at launch review (26 Dec) |
| `docs/08-operations-runbook.md` | AI lab | What runs in public, routine checks, incident levels, self-hosting quick start | Living |
| `docs/09-close-out.md` | Project management | Results vs plan, impact, time and cost, retrospective, Gate 1 sign-off | Written 28–29 Dec |
| `docs/later.md` | Project management | Ideas that are out of scope. Write them down here instead of doing them | Append only |

**Frozen** means: once approved, you do not rewrite it. If reality changes, you write an ADR (technical) or a change request (scope, budget, dates), and add a line to the document's change log. That is how labs keep an honest record of plan versus reality.

### 3.3 Registers (`docs/registers/`), project management

Spreadsheet-style CSV files. Open them in Excel or Google Sheets, edit, save as CSV, commit.

| File | What it tracks | When to update |
| --- | --- | --- |
| `risks.csv` | 14 risks with likelihood, impact, response, owner, status | Every Friday with the status report |
| `licences.csv` | Every dataset, model and tool used, with its licence and whether you may redistribute or use it commercially | **Before** downloading any new source |
| `decisions.csv` | Every decision: ID, date, decision, reason, who decided. Newest first | Whenever a decision is made |

### 3.4 Architecture decision records (`docs/adr/`), AI lab

One short file per important technical decision. Never deleted; replaced decisions are marked "Superseded".

| File | Decision | Status |
| --- | --- | --- |
| `000-template.md` | Template for new ADRs | — |
| `001-base-model.md` | Which base model (Qwen3-8B vs Llama 3.1 8B vs Gemma), with a table to fill from the baseline | **Accepted** (12 Dec): fine-tune Qwen3-8B and Llama 3.1 8B, release the better |
| `002-fine-tuning-method.md` | QLoRA instead of full fine-tuning | Accepted |
| `003-serving-stack.md` | vLLM + FastAPI + Docker for GPUs, GGUF for CPUs | Accepted |
| `004-training-data-policy.md` | Draft only with Apache 2.0 models; never GPT, Gemini, Claude or Llama outputs | Accepted |
| `005-environment-management.md` | uv, Python 3.12, exact pins, lock file, groups | Accepted |

### 3.5 Other `docs/` folders

| Folder or file | What it is |
| --- | --- |
| `docs/status/TEMPLATE.md` | Weekly status report. Copy to `docs/status/YYYY-MM-DD-status.md` every Friday |
| `docs/changes/TEMPLATE.md` | Change request. Copy to `docs/changes/CR-001.md` when scope, budget or dates must change |
| `docs/guides/writing-guide.md` | How to write Afghan Instruct items: language rules, Afghan vs Iranian words, safety examples, category and origin values, checklist |
| `docs/guides/rating-guide.md` | How to score fluency, dialect, correctness and faithfulness, blindly; how second ratings work |
| `docs/guides/red-team-guide.md` | How to write and score the 100 safety test prompts |

### 3.6 Datasets (`datasets/`)

| File | What it is |
| --- | --- |
| `datasets/afghaneval/README.md` | Dataset card (datasheet) for AfghanEval; becomes the Hugging Face dataset page |
| `datasets/afghaneval/dev.jsonl` | Public development split. Contains **one example row**; replace it with real items |
| `datasets/afghaneval/test.jsonl` | Hidden test split. **Not in the repo** (git-ignored). Create it locally; back it up privately |
| `datasets/afghan-instruct/README.md` | Dataset card for Afghan Instruct |
| `datasets/afghan-instruct/prs.jsonl` | Afghan Dari items (empty to start) |
| `datasets/afghan-instruct/pbt.jsonl` | Afghan Pashto items. Contains **one example row**; replace it |
| `datasets/validate.py` | Checks every JSONL file: required fields, valid language and category codes, no duplicate IDs, no empty answers, correct licence, and **rejects items drafted with GPT, Gemini, Claude or Llama**. Run with `make validate` |

### 3.7 Code folders (empty until their phase)

| Folder | Filled in | Contents |
| --- | --- | --- |
| `eval/` | Phase 1 | Evaluation harness, FLORES+/Belebele loaders, `dialect_markers.csv` (Afghan vs Iranian words; add to it as you write) |
| `eval/redteam/` | Phase 6 | Red-team prompts. **Git-ignored**: kept private |
| `data/raw`, `data/interim`, `data/processed` | Phase 3 | Public data, tracked by DVC (not Git) |
| `drafting/` | Phase 1 | Script that drafts items with an Apache 2.0 model for you to correct |
| `train/configs/` | Phase 4 | QLoRA run configurations |
| `serve/` | Phase 5 | vLLM + FastAPI app and Dockerfile |
| `demo/` | Phase 6 | Gradio app for Hugging Face Spaces |
| `notebooks/` | Any | Exploration only; the real pipeline lives in scripts |
| `tests/test_validate.py` | Now | Runs the dataset validator as a test (`make test`) |

### 3.8 GitHub files (`.github/`)

| File | What it does |
| --- | --- |
| `ISSUE_TEMPLATE/harmful-or-wrong-output.md` | Form for anyone to report a harmful, biased or false answer |
| `ISSUE_TEMPLATE/data-contribution.md` | Form for native speakers who want to help, including licence and credit consent |
| `pull_request_template.md` | Checklist on every PR: no personal data, no hidden test items, licences and decisions updated |

## 4. Environment with uv

### 4.1 Install uv (once per machine)

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

uv downloads Python 3.12 itself if your machine does not have it.

### 4.2 Which group goes on which machine

| Group | Install with | Contains (exact versions in `pyproject.toml`) | Where |
| --- | --- | --- | --- |
| core (default) | `uv sync` | datasets 5.2.0, huggingface-hub 2.4.0, pandas 3.1.1, numpy 2.3.5, sacrebleu 2.6.0, datasketch 2.0.0, fasttext-numpy2 0.10.4 (for GlotLID), mlflow 3.18.0, dvc 3.67.1, pydantic, python-dotenv, openpyxl | Any laptop (Windows, macOS, Linux) |
| `dev` (default) | included in `uv sync` | pytest 9.2.0, ruff 0.17.5 | Any laptop |
| `train` | `uv sync --group train` | torch 2.14.0, transformers 5.21.0, peft 0.21.3, trl 1.18.1, accelerate 1.16.0, bitsandbytes 0.50.2 | Rented Linux GPU |
| `serve` | `uv sync --group serve` | vllm 0.34.0, fastapi 0.136.3, uvicorn 0.54.0 (+ torch/transformers as above) | Linux + NVIDIA GPU |
| `quant` | `uv sync --group quant` | llmcompressor 0.15.0 for AWQ (+ torch/transformers as above) | Linux + NVIDIA GPU; **cannot be installed together with `serve`** |
| `demo` | `uv sync --group demo` | gradio 6.32.0 | Laptop or Hugging Face Space |

Combine groups when needed, e.g. `uv sync --group train --group demo`. Running `uv sync --group quant` after `serve` swaps the environment; that is expected.

**COMET** (translation metric) needs older numpy, transformers and huggingface-hub than everything else, so it runs in its own isolated, pinned environment:

```bash
make comet SRC=src.txt HYP=hyp.txt REF=ref.txt
# = uvx --python 3.12 --from "unbabel-comet==2.2.7" comet-score -s src.txt -t hyp.txt -r ref.txt
```

### 4.3 Daily commands

```bash
uv sync                         # install / update the environment to match uv.lock
uv run python datasets/validate.py
uv run pytest
uv run ruff check .
uv run mlflow ui                # open experiment tracking at http://127.0.0.1:5000
```

Always use `uv run ...`. You never need to activate the virtual environment.

### 4.4 Why it will keep working in future

- **Exact pins** (`==`) in `pyproject.toml` for every package you use directly.
- **`uv.lock`** records the exact version and file hash of every sub-dependency (331 packages) for Linux x86_64, macOS Apple Silicon and Windows x86_64. Commit it.
- **Python 3.12** is fixed in `.python-version` and `requires-python`.
- To recreate exactly the same environment later, on any machine: `uv sync --frozen` (it refuses to change anything).
- PyPI does not delete released versions, so the locked files stay installable. The GPU driver on a future machine is the only outside factor: torch 2.14.0 wheels need a reasonably recent NVIDIA driver, which rented GPU machines provide.

These versions were resolved and test-installed on 18 Nov 2026. The core group was installed and run, and the train, serve, quant and demo groups were checked with a dry-run install on Linux.

### 4.5 Upgrading a package later (on purpose, never by accident)

```bash
uv lock --upgrade-package transformers   # or edit the pin in pyproject.toml, then: uv lock
uv sync
uv run pytest && make eval MODEL=...     # check nothing broke and scores did not change
git commit -am "Upgrade transformers to X.Y.Z"
```

Then add a row to `docs/registers/decisions.csv`. Note: vLLM fixes the exact torch version and a transformers range, so upgrading torch or transformers usually means upgrading vLLM at the same time.

## 5. Putting it on GitHub

```bash
# after creating an empty repo on GitHub with the Apache 2.0 licence
git clone https://github.com/FraidoonOmarzai/Dari-Pashto-LLM-v0.1.git
cd Dari-Pashto-LLM-v0.1
# copy all files from this folder in, keeping GitHub's LICENSE file
uv sync
make validate && make test
git add .
git commit -m "Phase 0: project documents, environment and dataset scaffolding"
git push
```

Branch names: `docs/<name>` for documents, `data/<name>` for datasets, `feat/<name>` for code. Every change goes through a pull request, even when you review your own: the PR checklist catches personal data and hidden test items.

## 6. What happens next

| Phase | Dates | First task |
| --- | --- | --- |
| 1 Benchmark | 21–29 Nov | Write 200 AfghanEval items (100 Dari, 100 Pashto) and build `eval/` |
| Throughout | from 21 Nov | About 1 hour a day writing Afghan Instruct items; run `make validate` before each commit |
| 2 Baseline | 30 Nov – 3 Dec | Score candidate models; write ADR-001 |

## Change log

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| 1.0 | 2026-11-18 | Fraidoon Omarzai | First version |
| 1.1 | 2026-12-13 | Fraidoon Omarzai | Forward dates moved to the new schedule (CR-002); ADR-001 accepted (CR-001) |
