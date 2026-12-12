# Phase 1 guide: building AfghanEval and the evaluation harness

> **Status:** Active · **Owner:** Fraidoon Omarzai · **Dates:** Sat 21 – Sun 29 Nov 2026 · **Version:** 1.2 · **Last updated:** 2026-12-13
>
> Phase 0 is complete. This guide tells you exactly what to do in Phase 1, day by day, how to do it, which files you will create, and how you know the phase is finished. Overview of all phases: [`PHASES_GUIDE.md`](PHASES_GUIDE.md).

---

## 1. What Phase 1 is

**Goal: a reliable way to measure Afghan Dari and Pashto quality, before any training.**

You cannot claim a model improved unless you measured it the same way before and after. Phase 1 builds that measuring tool:

1. **AfghanEval v0.1**: 200 items you write (100 Dari, 100 Pashto), split into a public `dev` set and a hidden `test` set.
2. **The evaluation harness**: one command that scores any model on AfghanEval, FLORES+, Belebele and an English check, saves every output, and prepares blind rating sheets.

The harness code is already written and tested (section 9). Your main job this week is **writing good items**, which only a native speaker can do.

**At the end of Phase 1:**
- [ ] 200+ AfghanEval items (100 Dari, 100 Pashto), split 70/30 into dev and test, validated
- [ ] 20% of items (40) checked by a second native speaker
- [ ] `uv run python -m eval.run ...` scores a real model end to end and writes `scores.json`
- [ ] FLORES+ and Belebele load on your machine
- [ ] GlotLID labels for Dari and Pashto recorded in `eval/README.md`
- [ ] A blind rating sheet exported and scored once (as a dry run)
- [ ] 150–200 Afghan Instruct items written (1 hour a day)
- [ ] Status report sent on Fri 27 Nov; risks reviewed

## 2. Day-by-day plan

About **33 hours on Phase 1** plus **1 hour a day on Afghan Instruct** (9 hours).

| Day | Phase 1 work | Hours | Afghan Instruct |
| --- | --- | --- | --- |
| Sat 21 Nov | Add the Phase 1 files (section 3). Create the master sheet. Read section 4. Write **35 Dari items** | 5 | 1 h |
| Sun 22 Nov | Write **40 Dari items** | 5 | 1 h |
| Mon 23 Nov | Write **25 Dari items** (Dari = 100). Convert and validate (section 6). Send 20 Dari items to a helper (section 5) | 3 | 1 h |
| Tue 24 Nov | Write **30 Pashto items** | 3 | 1 h |
| Wed 25 Nov | Write **35 Pashto items** | 3.5 | 1 h |
| Thu 26 Nov | Write **35 Pashto items** (Pashto = 100). Convert and validate. Send 20 Pashto items to a helper | 3.5 | 1 h |
| Fri 27 Nov | Harness: echo test, Hugging Face login, FLORES+/Belebele smoke test, GlotLID check (sections 7–8). **Status report** | 3 | 1 h |
| Sat 28 Nov | Run a real small model end to end. Blind-rating dry run. Apply helper corrections | 4 | 1 h |
| Sun 29 Nov | Final convert and validate, commit, back up, done checklist, update risks | 2 | 1 h |

If you fall behind: keep the 100/100 split and the task balance, and push the blind-rating dry run to Phase 2. Never cut the second check.

## 3. Setting up (Sat 21 Nov, about 1 hour)

### 3.1 Add the Phase 1 files
Copy the files from the Phase 1 package into the repository, keeping the folders (full list in section 11). Then:

```bash
git checkout -b feat/phase-1-afghaneval
uv sync
uv run pytest -q          # should print: 12 passed
uv run ruff check .       # should print: All checks passed!
```

### 3.2 Add these lines to `.gitignore`
```
# Phase 1
eval/outputs/
eval/ratings/
datasets/afghaneval/private/
mlflow.db
```
`eval/outputs/` and `eval/ratings/` contain FLORES+ text and hidden test items, so they never go on GitHub. Back them up with DVC instead (section 10).

### 3.3 Replace the `eval` target in the `Makefile` and add four targets
Use a tab, not spaces, at the start of each command line.
```make
BACKEND ?= hf

eval:           ## make eval MODEL=<id> [BACKEND=hf|openai|echo] [ARGS="--limit 5"]
	uv run python -m eval.run --backend $(BACKEND) --model $(MODEL) $(ARGS)

sheet:          ## convert the AfghanEval master sheet to dev.jsonl and test.jsonl
	uv run python scripts/sheet_to_jsonl.py datasets/afghaneval/private/master.csv

blind-export:   ## make blind-export RUNS="eval/outputs/a__dev eval/outputs/b__dev" NAME=dryrun
	uv run python -m eval.blind export --runs $(RUNS) --name $(NAME)

blind-score:    ## make blind-score NAME=dryrun
	uv run python -m eval.blind score --name $(NAME)

glotlid:
	uv run python -m eval.glotlid_check
```

### 3.4 Create the master sheet
1. Copy `datasets/afghaneval/TEMPLATE.csv` to `datasets/afghaneval/private/master.csv`.
2. Open it in Excel, LibreOffice or Google Sheets. Delete the example row when you start.
3. Write every item here. **This sheet is your single source of truth.** The converter fills in `id` and `split` and writes them back into it.
4. Save as CSV (UTF-8). In Excel: *File → Save As → CSV UTF-8*. In Google Sheets: *File → Download → CSV*, then replace the file.

Because the master sheet contains the hidden test items, it stays in `private/` (git-ignored). **Back it up somewhere private** (a private cloud folder) every day.

## 4. Writing AfghanEval items (Sat 21 – Thu 26 Nov)

### 4.1 Columns

| Column | What to put | Example |
| --- | --- | --- |
| `id` | Leave empty: the converter fills it | |
| `lang` | `prs_AF` (Dari) or `pbt_AF` (Pashto) | `prs_AF` |
| `task` | `qa`, `instruct`, `summarise`, `translate_en_xx`, `translate_xx_en` | `qa` |
| `input` | What the model receives (see 4.3) | |
| `reference` | The correct or ideal answer | |
| `author` | Your initials | `FO` |
| `checker` | Second checker's initials, filled in after the check | `SO` |
| `split` | Leave empty: the converter assigns 70% dev / 30% test | |
| `notes` | Anything useful: topic, ambiguity, source of a fact | `geography` |
| `dimension` | Optional: `understanding`, `generation`, `translation`, `authenticity`, `culture`, `safety`. For v0.1 map `qa` → `understanding`, `instruct` and `summarise` → `generation`, `translate_*` → `translation` | `understanding` |
| `difficulty` | Optional: `easy`, `medium`, `hard` | `medium` |

The converter keeps any other extra columns you add.

### 4.2 How many of each (per language)

| Task | Per language | Total |
| --- | --- | --- |
| `qa` | 30 | 60 |
| `instruct` | 25 | 50 |
| `summarise` | 15 | 30 |
| `translate_en_xx` | 15 | 30 |
| `translate_xx_en` | 15 | 30 |
| **Total** | **100** | **200** |

The converter prints your progress against these numbers every time you run it.

### 4.3 How to write each task

**`qa`: questions with one clear answer**
- `input`: a question written naturally, as an Afghan would ask it.
- `reference`: the correct answer as one short, complete sentence.
- Topics: Afghan geography and culture, general science, everyday knowledge, health basics, history (settled facts).
- Avoid: facts that change (who holds an office, prices, populations, "current" anything), contested political or religious questions, questions with several valid answers.
- Example (Dari): input `پایتخت افغانستان کدام شهر است؟` · reference `پایتخت افغانستان شهر کابل است.`

**`instruct`: real requests**
- `input`: a task a real user would give: write a short message, explain something simply, give steps, list ideas, rewrite a sentence more politely.
- `reference`: one good answer, the way you would want the model to answer (usually 2–6 sentences). It is a guide for the rater, not the only correct answer.
- Mix everyday, study, work and technology topics.

**`summarise`: faithful summaries**
- `input`: an instruction **in the same language** followed by a paragraph **you write** (80–150 words). For example, in Dari: `این متن را در دو جمله خلاصه کنید:` then the paragraph on the next line.
- `reference`: a 1–2 sentence summary containing only facts from the paragraph.
- Never copy paragraphs from news sites, books or websites.

**`translate_en_xx`: English into Afghan Dari or Pashto**
- `input`: an English sentence **you write**, 10–25 words: everyday life, public information, health advice, school, work.
- `reference`: your natural Afghan translation.
- Translate meaning, not word for word. Use Afghan vocabulary (see 4.4).

**`translate_xx_en`: Afghan Dari or Pashto into English**
- `input`: a sentence you write in Afghan Dari or Pashto, 10–25 words.
- `reference`: an accurate, natural English translation.
- Include Afghan-specific words and expressions here on purpose: this is where models fail.

### 4.4 Dialect rules (the core of AfghanEval)
- Write Afghan Dari and Afghan Pashto, never Iranian Persian or Pakistani Pashto forms where they differ.
- Every time you notice a difference, add a row to `eval/dialect_markers.csv` (`lang,afghan_form,other_form,other_variety,meaning`). The harness uses this list to measure how often a model drifts into Iranian Persian. **Aim for 30–50 Dari pairs by the end of the phase**, and add Pashto pairs where useful (`lang` = `pbt`).
- Include Afghan words naturally in items, especially in `translate_xx_en` and `instruct`, so the benchmark actually tests them.

### 4.5 Quality rules
- One item = one thing being tested. Unambiguous.
- Vary length, topic and style. Do not write 30 questions in the same pattern.
- No personal data: no real private people's names, phone numbers, addresses or stories.
- No copied text. Everything is written by you or your helpers.
- Write the reference **before** you ever see a model's answer.
- Speed guide: about 6–8 minutes per item. If an item takes over 15 minutes, simplify it.

## 5. Second check by a helper (Mon 23 and Thu 26 Nov)

1. Pick 20 Dari items (Mon) and 20 Pashto items (Thu) at random, across all five tasks.
2. Copy them into a separate sheet for the helper with columns: `input`, `reference`, `ok (yes/no)`, `problem`, `suggested fix`.
3. Ask them to check: is the reference correct? Is it natural Afghan Dari/Pashto? Is the question clear and unambiguous?
4. Apply fixes in the master sheet and write their initials in `checker`.
5. If they flag more than 4 of 20 as problems, look for a pattern (for example unclear `instruct` items) and fix similar items too.

**Consent (do this now, it matters later for the research paper):** ask each helper to confirm in writing (a message is enough) that their checks and any items they write are released under CC BY 4.0, and whether they want to be credited by name. Keep the messages.

## 6. Converting and validating (each time you finish a batch)

```bash
make sheet          # = uv run python scripts/sheet_to_jsonl.py datasets/afghaneval/private/master.csv
make validate
```

The converter:
- fills in `id` (e.g. `AE-PRS-QA-0001`) and `split` and writes them back into the master sheet, so they never change;
- assigns 30% of each language and task to `test`, at random with a fixed seed, **before** you see any model output;
- writes `datasets/afghaneval/dev.jsonl` (public) and `datasets/afghaneval/test.jsonl` (git-ignored);
- prints your progress against the targets and the share second-checked.

Fix any errors it prints (empty reference, wrong task name and so on) in the master sheet, then run it again.

**Never move an item between dev and test after it has been assigned.** If an item is bad, fix it or delete it.

## 7. Public test sets (Fri 27 Nov)

FLORES+ and Belebele are downloaded at run time; their text is never committed.

1. Create or log in to your Hugging Face account. Open the FLORES+ dataset page (`openlanguagedata/flores_plus`) and accept its terms.
2. Log in on your machine: `uv run hf auth login` and paste a read token from your Hugging Face settings.
3. Smoke test with the echo backend (no model needed):
   ```bash
   uv run python -m eval.run --backend echo --model echo --suites flores,belebele --limit 3 --no-mlflow --run-name smoke-public
   ```
   You should see counts for `flores/prs_AF/...`, `flores/pbt_AF/...` and `belebele/pbt_AF/mc`.
4. If FLORES+ fails with a config error, open the dataset page, check the exact language config names, and update `FLORES_CODES` in `eval/loaders.py`. If Belebele fails, check its page for the Pashto config name and update `BELEBELE_CODE`.

Facts to remember: FLORES+ has both Dari (`prs_Arab`) and Pashto (`pbt_Arab`); **Belebele has Pashto but not Dari**. The harness uses 200 FLORES+ sentences per language by default (`--flores-limit`), translated in both directions.

## 8. GlotLID check (Fri 27 Nov)

```bash
make glotlid      # = uv run python -m eval.glotlid_check
```
It downloads the GlotLID model once and shows the top labels for your Dari and Pashto items. Write what you see into the table at the bottom of `eval/README.md`: which label Afghan Dari gets, which Pashto gets, and whether any Dari items are labelled as Iranian Persian. Phase 3 uses these labels to filter training data.

## 9. The evaluation harness (Fri 27 – Sat 28 Nov)

### 9.1 What it does
`eval/run.py` runs one model on four suites, with identical settings for every model (system prompt "Answer in the language of the question.", temperature 0.3, top-p 0.9, up to 512 new tokens):

| Suite | Items | Scores |
| --- | --- | --- |
| afghaneval | Your dev items (or the hidden test with `--split test`) | chrF++ per language and task (an automatic proxy; human ratings decide quality); dialect-marker rate for Dari and Pashto outputs (not for translations into English) |
| flores | 200 sentence pairs per language by default (`--flores-limit`), both directions | chrF++; dialect-marker rate for English→Dari and English→Pashto |
| belebele | 900 Pashto reading-comprehension questions by default (`--belebele-limit`) | Accuracy |
| english | 100 English questions | Accuracy (English regression check) |

It saves everything in `eval/outputs/<run-name>/`:
- `outputs.jsonl`: every prompt, reference and model output (one line per item)
- `scores.json`: all scores plus the settings and git commit
- `comet/*.txt`: source, hypothesis and reference files for COMET

It **resumes**: if a run stops, run the same command again and it skips finished items. This saves API money.

### 9.2 Step 1: test without a model
```bash
uv run python -m eval.run --backend echo --model echo --suites afghaneval,english --limit 5 --no-mlflow --run-name smoke
```
The echo backend returns the prompt, so scores are meaningless; this only proves the pipeline works.

### 9.3 Step 2: a real small model on your laptop
```bash
uv sync --group train                     # installs torch and transformers (large download)
uv run python -m eval.run --backend hf --model Qwen/Qwen3-0.6B --limit 10 --run-name qwen06-smoke
```
A 0.6B model on a CPU is slow (minutes per suite) and its scores are poor; that is fine. The goal is to see real outputs in Dari and Pashto in `outputs.jsonl` and real numbers in `scores.json`. Phase 2 runs the full 7–8B models on a rented GPU.

### 9.4 Optional: an API model
Any OpenAI-compatible endpoint works, including vLLM in Phase 2 and many providers' OpenAI-compatible APIs (check each provider's documentation for the exact base URL and model name):
```bash
export EVAL_API_KEY=your-key        # Windows PowerShell: $env:EVAL_API_KEY="your-key"
uv run python -m eval.run --backend openai --base-url <provider-base-url> --model <model-name> --limit 10 --run-name api-smoke
```
API models are for **evaluation only**. Never put their outputs into training data (ADR-004).

### 9.5 Step 3: see the results in MLflow
```bash
uv run mlflow ui
```
Open http://127.0.0.1:5000, experiment `afghaneval`. Every run logs its settings and scores.

### 9.6 Step 4: COMET (optional this week)
```bash
make comet SRC=eval/outputs/qwen06-smoke/comet/flores_prs_AF_translate_en_xx.src.txt \
           HYP=eval/outputs/qwen06-smoke/comet/flores_prs_AF_translate_en_xx.hyp.txt \
           REF=eval/outputs/qwen06-smoke/comet/flores_prs_AF_translate_en_xx.ref.txt
```
COMET downloads its own model the first time and runs in an isolated environment. It is slow on a CPU; leave full COMET runs for Phase 2 on the GPU.

## 10. Blind-rating dry run (Sat 28 Nov)

Phase 2 depends on blind human ratings. Practise the workflow now, with two runs (for example the 0.6B model and the echo run, or two small models):

```bash
make blind-export RUNS="eval/outputs/qwen06-smoke eval/outputs/smoke" NAME=dryrun
```
This creates `eval/ratings/dryrun/`:
- `sheet.csv`: rows shuffled, model names hidden. Open it and fill `fluency` (1–5), `dialect` (1–5), `correctness` (0/1) and, for summaries, `faithfulness` (0/1), using `docs/guides/rating-guide.md`.
- `sheet_rater2.csv`: a random 20% for a second rater.
- `key.csv`: which model wrote each row. **Do not open it until rating is finished.**

Then:
```bash
make blind-score NAME=dryrun
```
It prints averages per model and language, and agreement between the two raters (share of scores within 1 point). In the dry run, just check the workflow works and the sheet is comfortable to rate in your spreadsheet program.

### Back up outputs and ratings
They are git-ignored, so track them with DVC:
```bash
uv run dvc add eval/outputs eval/ratings datasets/afghaneval/private
git add eval/outputs.dvc eval/ratings.dvc datasets/afghaneval/private.dvc .gitignore
```
If you have not set up a DVC remote yet, at least copy these folders to your private backup.

## 11. Files added in Phase 1

| File | What it is |
| --- | --- |
| `developments/PHASES/PHASE_1_GUIDE.md` | This guide |
| `datasets/afghaneval/TEMPLATE.csv` | Header and one example row for the master sheet, including the optional `dimension` and `difficulty` columns |
| `datasets/afghaneval/private/master.csv` | **You create it.** All items, including hidden test items. Git-ignored |
| `datasets/afghaneval/dev.jsonl` | Public dev split (generated) |
| `datasets/afghaneval/test.jsonl` | Hidden test split (generated, git-ignored) |
| `scripts/sheet_to_jsonl.py` | Converts the master sheet; assigns ids and a stratified 70/30 split; prints progress; copies the optional `dimension` and `difficulty` columns into the JSONL when filled in; keeps any extra columns |
| `eval/run.py` | The harness: `uv run python -m eval.run --help` |
| `eval/backends.py` | `hf`, `openai` (OpenAI-compatible, standard library only), `echo` |
| `eval/loaders.py` | AfghanEval, English check, FLORES+ and Belebele loaders |
| `eval/prompts.py` | System prompt and prompt wrappers |
| `eval/metrics.py` | chrF++, accuracy, option parsing, English matching, dialect-marker rate |
| `eval/blind.py` | Blind sheet export and scoring with rater agreement |
| `eval/glotlid_check.py` | GlotLID label check |
| `eval/english_check.jsonl` | 100 English questions with accepted answers |
| `eval/README.md` | What each eval file does; GlotLID labels table to fill in |
| `eval/__init__.py`, `scripts/__init__.py` | Make the folders importable |
| `tests/conftest.py` | Lets tests import `eval` and `scripts` |
| `tests/test_eval_metrics.py`, `tests/test_eval_run.py`, `tests/test_sheet_to_jsonl.py`, `tests/test_blind.py` | Tests for everything above, running offline |
| `tests/fixtures/public/*.jsonl` | Tiny invented stand-ins for FLORES+ and Belebele, used only by tests |

All code uses the pinned packages already in `uv.lock`; nothing new is installed.

## 12. Documents to update this week

| When | Document | Change |
| --- | --- | --- |
| Fri 27 Nov | `docs/status/2026-11-27-status.md` | First weekly status: items written per language, helper checks, harness status, hours, spend |
| Fri 27 Nov | `docs/registers/risks.csv` | Review every risk; update R2 (writing pace) and R4 (single-rater bias) with real numbers |
| As they happen | `docs/registers/decisions.csv` | e.g. FLORES+ config names, any change to item counts |
| Sun 29 Nov | `docs/04-data-plan.md` | If the item spec changed while writing, update it and its change log |
| Sun 29 Nov | `eval/README.md` | GlotLID labels table |
| Sun 29 Nov | `CHANGELOG.md` | Under `[Unreleased]`: "Added: AfghanEval v0.1 dev split and evaluation harness" |
| Optional, any time | `datasets/afghaneval/private/master.csv` | Tag items with dimension and difficulty (prepares them for AfghanEval v1.0) |

## 13. Finishing Phase 1 (Sun 29 Nov)

```bash
make sheet && make validate && make test && make lint
git add -A
git commit -m "Phase 1: AfghanEval v0.1 and evaluation harness"
```
Open a pull request from `feat/phase-1-afghaneval`, go through its checklist (**no hidden test items, no personal data**), and merge. Make sure `test.jsonl` and `private/` are **not** in the PR's file list.

### Done checklist
- [ ] `make sheet` shows 100/100 with every task at its target
- [ ] 40+ items have a `checker`; helper consent messages saved
- [ ] `make validate`, `make test`, `make lint` pass
- [ ] A real model run exists in `eval/outputs/` and in MLflow
- [ ] FLORES+ and Belebele load
- [ ] GlotLID labels written in `eval/README.md`
- [ ] Blind-rating dry run exported and scored
- [ ] `dialect_markers.csv` has 30+ Dari pairs
- [ ] Afghan Instruct: 150–200 items, validated
- [ ] Outputs, ratings and the master sheet backed up privately
- [ ] Status report sent; risks updated; PR merged

When every box is ticked, Phase 2 (Baseline and model choice) starts. Phase 1 finished on Fri 4 Dec; Phase 2 ran Sat 5 – Sun 13 Dec (CR-002).

## 14. Troubleshooting

| Problem | Fix |
| --- | --- |
| `make sheet` says a row's `lang` or `task` is wrong | Use exactly `prs_AF`/`pbt_AF` and the five task names; check for spaces |
| Persian/Pashto text looks broken after saving from Excel | Save as **CSV UTF-8**, not plain CSV |
| FLORES+ download error | Accept the terms on its page; `uv run hf auth login`; check the config names (section 7) |
| `ModuleNotFoundError: torch` | You need `uv sync --group train` for the `hf` backend |
| The model answers in English or thinks out loud | Small models do this; it is what the benchmark measures. Reasoning blocks (`<think>…</think>`) are removed automatically |
| API returns 429 (rate limit) | The harness retries with back-off; if it stops, re-run the same command and it resumes |
| `pytest` cannot import `eval` | Run it from the repository root: `uv run pytest` |
| A test fails after you edit `dialect_markers.csv` | Keep the header line and the existing `ماشین` row; one test uses it |

## Change log

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| 1.0 | 2026-11-20 | Fraidoon Omarzai | First version |
| 1.1 | 2026-11-27 | Fraidoon Omarzai | Optional `dimension` and `difficulty` columns (§4.1, §11, §12); tests now 12 |
| 1.2 | 2026-12-13 | Fraidoon Omarzai | §9.1: dialect-marker rate measured for Pashto too; §13: actual Phase 2 dates (CR-002) |
