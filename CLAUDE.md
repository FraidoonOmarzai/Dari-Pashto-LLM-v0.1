# Dari-Pashto-LLM-v0.1

Open Afghan Dari and Pashto language model, instruction dataset (Afghan Instruct) and benchmark (AfghanEval), published by AAII. Real users: Afghan speakers, NGOs, teachers, developers who need a free, self-hostable model that writes natural Afghan Dari and Pashto.

## Current phase
**Phase 2 — Baseline and model choice (30 Nov – 3 Dec 2026; baseline run 12 Dec, human ratings pending).** Update this line at the start of every phase.
Follow `developments/PHASES/PHASES_GUIDE.md` for the current phase only. Do not start work from a later phase.

## Where things are
- Step-by-step work: `developments/PHASES/PHASES_GUIDE.md` · setup and file map: `developments/PHASES/PHASE_0_GUIDE.md`
- Plans: `docs/01-prd.md` … `docs/09-close-out.md` · decisions: `docs/registers/decisions.csv` · ADRs: `docs/adr/`

## Commands
- Install: `uv sync` (+ `--group train` | `serve` | `quant` | `demo`). `quant` and `serve` cannot be installed together.
- Check before every commit: `make validate && make test && make lint`
- Evaluate: `make eval MODEL=<path-or-hf-id>` · COMET: `make comet SRC= HYP= REF=`
- Always `uv run ...`; never pip install.

## Hard rules
- Python 3.12. Never change versions in pyproject.toml or uv.lock unless explicitly asked; if an upgrade is needed, stop and propose it.
- Never commit or print: `datasets/afghaneval/test.jsonl`, `eval/redteam/`, `.env`, model weights.
- Never use outputs from GPT, Gemini, Claude or Llama models as training data. Drafting uses Apache 2.0 models only, and every item records `origin`.
- No personal data in any dataset or log.
- Every new data source goes in `docs/registers/licences.csv` before it is used; no non-commercial licences.
- The evaluation plan's launch bar is fixed once training starts; never change thresholds to fit results.
- Decisions go in `docs/registers/decisions.csv`; technical decisions also get an ADR.
- Frozen docs (PRD, charter, design, evaluation plan) are not rewritten after approval; changes go through an ADR or change request.

## Working style
- Small, focused commits with clear messages; one branch per task (`feat/`, `data/`, `docs/`).
- Prefer simple, readable scripts over frameworks. Configs in YAML; no hard-coded paths or secrets.
- When unsure about Dari or Pashto language quality, ask the project lead (native speaker) instead of guessing.

## Rules by folder and phase

### docs/ — all phases (mainly 0 and 7)
- Every document keeps its header line (Status, Owner, Reviewers, Version, Last updated) and a Change log table at the bottom. Update both on every change.
- Status values: Draft → In review → Approved → Superseded / Final.
- Frozen after approval: 01-prd, 02-project-charter, 03-technical-design, 05-evaluation-plan. Do not rewrite them; add an ADR (`adr/`) or change request (`changes/`) and a change-log line.
- Living: 04-data-plan (until 10 Dec), 06-responsible-ai-safety, 08-operations-runbook, registers/.
- Append-only: adr/, status/, changes/, registers/decisions.csv (newest first). Never edit old entries except their status.
- Status reports: copy `status/TEMPLATE.md` to `status/YYYY-MM-DD-status.md` every Friday.
- Plain, short sentences. Numbers with units. No invented facts: leave a clearly marked blank if unknown.

### datasets/ — Phases 1 and 3
- AfghanEval: `afghaneval/dev.jsonl` (public), `afghaneval/test.jsonl` (hidden; git-ignored; never print, commit or use for development decisions).
- Afghan Instruct: `afghan-instruct/prs.jsonl` (Dari), `afghan-instruct/pbt.jsonl` (Pashto).
- Schemas are in `docs/04-data-plan.md` §8 and enforced by `validate.py`. Run `make validate` after every change.
- Allowed `lang`: prs_AF, pbt_AF. Allowed categories: everyday, education, technology, health_info, work_money, culture, writing, translation, safety.
- Language content is written or corrected by native speakers. Do not write Dari or Pashto content yourself unless asked, and mark anything you draft for review.
- Follow `docs/guides/writing-guide.md`: Afghan forms, not Iranian Persian or Pakistani Pashto; no personal data; no copied text.
- Dataset cards (`*/README.md`) must stay accurate: update counts and limitations when data changes.
- After data freeze (tag `data-v0.1`, 10 Dec), changes need a decision log entry.

### eval/ — Phases 1, 2, 4, 6
- `run.py` scores a model on AfghanEval dev (default), FLORES+ devtest, Belebele Pashto and the English check, using `docs/05-evaluation-plan.md`.
- Decoding is identical for every model: temperature 0.3, top-p 0.9, max 512 new tokens, model's own chat template, same system prompt.
- FLORES+ and Belebele are downloaded at run time (`loaders.py`); never save their text into the repo.
- chrF++ = `sacrebleu.corpus_chrf(..., word_order=2)`. COMET runs only through `make comet` (isolated env).
- Dialect-marker rate uses `dialect_markers.csv`.
- Save raw outputs to `eval/outputs/<model>/<date>.jsonl`; log scores to MLflow with model id, git commit and uv.lock hash.
- Blind rating sheets: shuffle, replace model names with random IDs, store the key in a separate file.
- The hidden test split is used once, on the final candidate (Phase 4). Never tune anything on it.
- `redteam/` is private and git-ignored (Phase 6).

### drafting/ — Phases 1 and 3
- Drafting uses only Qwen3 (Apache 2.0), even though Llama 3.1 8B is a base candidate (ADR-001, ADR-004). Never call OpenAI, Gemini, Anthropic or Llama models here.
- Output goes to a spreadsheet/CSV for the native speaker to correct; nothing is written straight into datasets/.
- Every drafted item carries `origin = drafted:<model-id>+corrected` once corrected.
- Draft by category and language in batches of 20–50, following the topic mix in `docs/04-data-plan.md` §2.

### data/ — Phase 3
- Public data lives here and is tracked with DVC, not Git (`uv run dvc add`, `dvc push`).
- Only sources listed in `docs/registers/licences.csv` with commercial use allowed.
- `build_mix.py` steps, in order: download → GlotLID language filter (confidence ≥ 0.9) → drop Dari rows with Iranian markers → quality filters → MinHash dedup → decontamination against AfghanEval (dev and test) and FLORES+ devtest (8+ word n-gram overlap) → mix → chat template → `processed/train_mix_v1.jsonl`, `val_v1.jsonl`.
- Mix targets: Afghan Instruct ~40% (repeated 2–3×), Aya Pashto ~20%, filtered parallel ~25%, OASST1 English ~15%.
- Save a decontamination report with counts removed. Make the build deterministic (fixed seed).

### train/ — Phase 4
- Install with `uv sync --group train` on the Linux GPU machine.
- `sft.py`: TRL SFTTrainer + PEFT LoRA on a 4-bit (NF4) base, driven by a YAML file in `configs/`. No hard-coded hyperparameters.
- Log to MLflow: full config, data DVC hash, git commit, uv.lock hash, losses, and eval scores.
- Always run a 50-step smoke test on 200 rows before a full run.
- Planned runs: run1 defaults, run2 heavier Afghan Instruct weighting, run3 tuned rank/learning rate. Select on AfghanEval dev only.
- Merge the best adapter into the base before quantisation. Keep the model private on Hugging Face until launch.
- Never change the launch bar in `docs/05-evaluation-plan.md`. Report results honestly, including misses.
- Stop GPU pods after runs; record cost in the charter budget table.

### serve/ — Phase 5
- AWQ: `uv sync --group quant`, `quantize_awq.py` with llmcompressor 0.15 (check its docs for the exact recipe); calibrate on ~256 training rows.
- Serving: `uv sync --group serve` (replaces the quant environment). `vllm serve <awq-model>` behind `app.py` (FastAPI).
- `app.py`: one `/chat` endpoint, system prompt from `docs/06-responsible-ai-safety.md`, request size limit, per-client rate limit, no logging of user text.
- Dockerfile installs with `uv sync --frozen --group serve`.
- GGUF is built with llama.cpp outside this environment.
- Evaluate AWQ and GGUF with `make eval`; launch bar L7 is at most 1 chrF++ lost for AWQ.
- Load test at 1, 4, 16 concurrent users; report tokens/sec, p95 latency, GPU memory, cost per 1,000 requests in `docs/status/perf-report.md`.

### demo/ — Phase 6
- `app.py`: Gradio chat for a Hugging Face Space (ZeroGPU), install with `uv sync --group demo`.
- Must show a disclaimer in Dari, Pashto and English, and a link to report problems (GitHub issue template).
- Use the system prompt from `docs/06-responsible-ai-safety.md`. Stateless; no tools; no storing of user messages.
- Must work on a phone browser. Keep the Space private until launch review (21 Dec).
