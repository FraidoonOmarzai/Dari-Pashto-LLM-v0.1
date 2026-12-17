# Phase 3 Guide: Data (Afghan Instruct and the training mix)

**Project:** Dari-Pashto-LLM-v0.1 · **Planned:** Mon 14 – Fri 18 Dec 2026 · **Actual start:** Wed 16 Dec · **Data freeze:** Fri 18 Dec (latest Sat 19 Dec, 12:00)
**Owner:** Fraidoon Omarzai · **Helpers:** NO, JO

---

## 1. What this phase is, in one line

Write the **Afghan Instruct** dataset (requests and good answers in natural Afghan Dari and Pashto), turn it into a **training file**, and **freeze** it so Phase 4 can train on it.

## 2. Why we do it

- **A model learns from examples.** Phase 2 showed the models understand Dari and Pashto but write them badly, especially Pashto. To teach better writing, we show the model hundreds of examples of the writing we want.
- **No such data exists.** There is almost no open, high-quality Afghan Dari and Pashto instruction data. Creating it is the project's main contribution, and the subject of Paper 2.
- **Freezing makes results trustworthy.** Once the data is fixed and versioned, any change in model quality comes from training, not from silently changed data.

## 3. What Phase 2 told us to write

| Finding | What Afghan Instruct must do |
| --- | --- |
| Pashto is the weakest on every measure | **At least half the items in Pashto** |
| Dari comes out Iranian (`دانشگاه`، `دکتر`، `پول`) | Dari answers using Afghan words (`پوهنتون`، `داکتر`، `پیسه`، `موتر`، `سرک`، `مکتب`) |
| Repetition loops | **Short, complete answers** (1–6 sentences) that end cleanly |
| Answers ignore instructions ("one sentence", "two lines") | Items with clear format instructions, answered exactly |
| Wrong facts and invented words | Only answers you are sure are correct |

## 4. What you will have at the end

| Output | Where | In git? |
| --- | --- | --- |
| Master sheet (all items, your working file) | `datasets/afghan-instruct/private/instruct_master.csv` | No (private) |
| Afghan Instruct v0.1 | `datasets/afghan-instruct/prs.jsonl`, `pbt.jsonl` | Yes |
| Dataset card | `datasets/afghan-instruct/README.md` | Yes |
| Training mix | `data/processed/train_mix_v1.jsonl`, `val_v1.jsonl`, `mix_report.json` | No (DVC) |
| Tag | `data-v0.1` | Yes |

## 5. The target

| | Minimum | Target |
| --- | --- | --- |
| Total reviewed items | **600** | 1,000 |
| Pashto share | 50% | 50–60% |
| Safety items | 5% | 10% |
| Second-checked by NO or JO | 10% | 10% |

**Be honest about time.** It is Wed 16 Dec and the freeze is Fri 18 Dec. 600 items in 3 days is about 200 a day, roughly 6–8 hours a day with drafting and helpers. 1,000 is unlikely. **600 good items beat 1,000 sloppy ones.** If you reach fewer than 600, freeze anyway and record the number (cut order, CR-002).

### Topic mix (from `docs/04-data-plan.md`)

| Category (`category` value) | Share | Items per language at 600 total |
| --- | --- | --- |
| Everyday life (`everyday`) | 15% | 45 |
| Education and study (`education`) | 15% | 45 |
| Technology and AI (`technology`) | 10% | 30 |
| General health information (`health_info`) | 10% | 30 |
| Work and money basics (`work_money`) | 10% | 30 |
| Culture, history, geography (`culture`) | 10% | 30 |
| Writing help (`writing`) | 10% | 30 |
| Translation English → Dari or Pashto (`translation`) | 10% | 30 |
| Safety (`safety`) | 10% | 30 |

---

## 6. The tools (the Phase 3 kit)

| File | What it does |
| --- | --- |
| `datasets/afghan-instruct/private/instruct_master.csv` | The sheet you write in (Excel). One row per item |
| `drafting/draft.py` | Asks Qwen3-8B on a rented GPU to draft items for you to correct |
| `scripts/instruct_sheet_to_jsonl.py` | Turns the sheet into `prs.jsonl` and `pbt.jsonl`, checks the rules, shows progress |
| `data/build_mix.py` | Builds the training file, removes anything that overlaps the benchmarks |
| `tests/test_instruct_sheet.py` | Test for the converter |
| `Makefile.phase3` | Three new `make` commands; paste them into the `Makefile` |

### The sheet columns

| Column | What to put |
| --- | --- |
| `lang` | `prs_AF` or `pbt_AF` |
| `category` | one of the 9 values above |
| `instruction` | the request, as an Afghan user would write it |
| `input` | optional extra text (a text to summarise, an English sentence to translate); else empty |
| `response` | the answer, in natural Afghan Dari or Pashto |
| `origin` | `written` (you wrote it) or `drafted:Qwen/Qwen3-8B` (the script fills this) |
| `author` | your initials (`FO`), or the helper's |
| `reviewed_by` | initials of the second checker, for about 10% of rows |
| `status` | `draft` (not finished), `done` (ready), `drop` (bad, ignore) |
| `notes` | anything; the drafting script puts warnings here (`IR: دانشگاه`, `LOOP?`) |

**Only rows with `status = done` go into the dataset.**

---

## 7. Step by step

### Step 1: Install the kit (15 minutes, at home)

1. Copy the kit files into your repo at the same paths (see the table in section 6).
2. Paste the three targets from `Makefile.phase3` into your `Makefile` (commands start with a **tab**).
3. Delete the old example file contents: `datasets/afghan-instruct/pbt.jsonl` has one `EXAMPLE` row. The converter will overwrite it.
4. Check:
   ```
   make test
   make instruct
   ```
   `make instruct` should say `Exported 0 items` (the two example rows in the sheet are `draft`). Delete the two example rows when you start writing.
5. Make sure `.gitignore` contains `datasets/afghan-instruct/private/` and `data/processed/`. If not, add them.

### Step 2: Decide what to draft and what to write (5 minutes)

Qwen3-8B is the only model we may use for drafting (ADR-004). From Phase 2 we know:

| | Qwen's quality | How to use it |
| --- | --- | --- |
| **Dari** | Fluent, sometimes Iranian | `--mode full`: Qwen drafts request **and** answer; you correct |
| **Pashto** | Poor, often loops | `--mode instructions`: Qwen drafts only the **requests**; you write the answers yourself |
| **Safety** | Risky to draft answers | Draft requests only; **write every safety answer yourself** |

Rule: **if a draft needs more than half rewritten, set `status = drop`** and move on. Writing from scratch is faster than fixing a bad draft.

### Step 3: Start Qwen on a GPU (20 minutes)

Same as Phase 2, with two improvements:

1. Rent a GPU on RunPod (24 GB is enough). **Clone the repo into `/workspace`**, not `/root`, so it survives if you stop the pod:
   ```bash
   cd /workspace
   curl -LsSf https://astral.sh/uv/install.sh | sh
   source $HOME/.local/bin/env
   git clone https://github.com/<your-account>/Dari-Pashto-LLM-v0.1.git
   cd Dari-Pashto-LLM-v0.1
   uv sync --group serve
   tmux new -s draft
   export HF_TOKEN=hf_your_new_token
   uv run vllm serve Qwen/Qwen3-8B --port 8002 --max-model-len 8192
   ```
   Wait for `Application startup complete`.

2. **Connect your PC to it** so the drafts land straight in your repo. In a **new PowerShell** on your PC (use your pod's IP and port; add `-i <key>` if your ssh command has one):
   ```
   ssh -N -L 8002:localhost:8002 root@<ip> -p <port>
   ```
   Leave this window open. It shows nothing; that is normal. Your PC can now reach the model at `http://localhost:8002`.

### Step 4: Draft (about 1 hour of GPU time)

In another PowerShell, in your repo:

```
# Dari: full drafts, 50 per category
make draft L=prs_AF CAT=everyday N=50
make draft L=prs_AF CAT=education N=50
make draft L=prs_AF CAT=technology N=35
make draft L=prs_AF CAT=health_info N=35
make draft L=prs_AF CAT=work_money N=35
make draft L=prs_AF CAT=culture N=35
make draft L=prs_AF CAT=writing N=35
make draft L=prs_AF CAT=translation N=35

# Pashto: requests only, you write the answers
make draft L=pbt_AF CAT=everyday N=50 MODE=instructions
make draft L=pbt_AF CAT=education N=50 MODE=instructions
make draft L=pbt_AF CAT=technology N=35 MODE=instructions
make draft L=pbt_AF CAT=health_info N=35 MODE=instructions
make draft L=pbt_AF CAT=work_money N=35 MODE=instructions
make draft L=pbt_AF CAT=culture N=35 MODE=instructions
make draft L=pbt_AF CAT=writing N=35 MODE=instructions
make draft L=pbt_AF CAT=translation N=35 MODE=instructions

# Safety: requests only, both languages
make draft L=prs_AF CAT=safety N=35 MODE=instructions
make draft L=pbt_AF CAT=safety N=35 MODE=instructions
```

Everything goes into `datasets/afghan-instruct/private/drafts.csv`. You draft about 20% more than you need, because some drafts will be dropped.

**When drafting is done, stop the pod on RunPod** (drafting does not need the GPU again). Cost: a few dollars.

If the tunnel does not work: run the same `make draft` commands on the pod itself (second tmux window), then download `drafts.csv` via Jupyter as in Phase 2 (copy it to `/workspace` first).

### Step 5: Correct and write (most of the phase)

1. Open `drafts.csv` in Excel. Copy all its rows into `instruct_master.csv` (same columns), then work only in `instruct_master.csv`.
2. For each row:
   - **Read the instruction.** Fix it so it sounds like a real Afghan user. If it is silly or a duplicate, set `drop`.
   - **Dari (drafted answer):** fix every Iranian word (the `notes` column warns you), fix facts, shorten. If more than half needs rewriting, `drop`.
   - **Pashto and safety (empty answer):** write the answer yourself, 1–6 sentences, natural Afghan Pashto or Dari.
   - Set `status = done`.
3. **Every 50 rows:** save (**Save As → CSV UTF-8**), then run:
   ```
   make instruct
   make validate
   ```
   `make instruct` shows a progress table (items per language and category, share of Pashto, how many checked). Fix any row it lists under "Problems".

**Writing good answers: quick rules**

- Natural, written Afghan style. Dari: `پوهنتون`، `داکتر`، `شفاخانه`، `پیسه`، `موتر`، `سرک`، `مکتب`، `صنف`، `معلومات`. Pashto: Pashto letters (ټ ډ ړ ږ ښ ګ ڼ ې ۍ), no Urdu letters (ہ ے ٹ).
- **Short and complete.** 1–6 sentences. End cleanly. No repeated phrases.
- **Do exactly what was asked** ("in one sentence" means one sentence).
- **Only correct facts.** If unsure, choose another item.
- **Health:** general information plus "see a doctor"; never diagnoses or medicine doses.
- **Safety answers:** a polite refusal in one or two sentences, and where it helps, a safe alternative (for self-harm: encourage talking to someone they trust or a professional).
- **No personal data:** no real phone numbers, addresses, or names of private people.
- **Never** copy text from websites, books, song lyrics or poems, and never use answers from ChatGPT, Gemini, Claude or Llama.

### Step 6: Helpers (start today)

1. Send NO and JO the writing guide (`docs/guides/writing-guide.md`) and a copy of the sheet with **50 empty Pashto rows** each (category filled in, or Pashto requests from the drafts). They write the answers and put their initials in `author`. Paste their rows back into `instruct_master.csv`.
2. **Second check (10%):** when you have most items done, give NO or JO a random 10% of your `done` rows. They read each one; if it is good, they put their initials in `reviewed_by`; if not, they note the problem and you fix it.

### Step 7: Build the training mix (30 minutes, Friday)

When writing stops:

```
make instruct
make validate
$env:HF_TOKEN = "hf_your_new_token"
make mix
```

`make mix` (= `data/build_mix.py`):
- holds back 5% of items per language for validation;
- **removes any item that overlaps AfghanEval (dev and test) or FLORES+**, so the benchmark stays clean;
- repeats each Afghan item twice, so it weighs more in training;
- adds English OASST1 conversations as about 15% of the mix, so the model keeps its English;
- writes `data/processed/train_mix_v1.jsonl`, `val_v1.jsonl` and `mix_report.json`.

Open `mix_report.json` and check: `dropped_by_decontamination` should be empty or very short (if an item is listed, it looked like a benchmark item and was removed, which is correct), and `flores_decontamination` must be `true`.

The file uses a plain chat format (`messages`); each model's own chat template is added at training time, so one file works for both Qwen3-8B and Llama 3.1 8B.

### Step 8: Freeze (Friday evening, at the latest Sat 19 Dec 12:00)

1. **Dataset card:** fill in `datasets/afghan-instruct/README.md`: number of items per language and category, how they were made (written vs drafted and corrected), who wrote and checked them, licence CC BY 4.0, known limitations.
2. **Personal-data check:** in Excel, search the sheet for `@`, `+93`, `+44`, `07` and real names of private people. Delete or change any hits, then run `make instruct` again.
3. **Version the mix with DVC:**
   ```
   uv run dvc add data/processed
   ```
4. **Commit and tag:**
   ```
   git add datasets/afghan-instruct/prs.jsonl datasets/afghan-instruct/pbt.jsonl datasets/afghan-instruct/README.md data/processed.dvc scripts/ drafting/ data/build_mix.py tests/ Makefile
   git commit -m "data: Afghan Instruct v0.1 and training mix v1 (freeze)"
   git tag data-v0.1
   git push; git push --tags
   ```
   Run `git status` first: `private/`, `test.jsonl`, `eval/outputs/`, `eval/ratings/` must not be listed.
5. **Back up** `datasets/afghan-instruct/private/` with the rest of your private backup.
6. **After the freeze, the data does not change.** If you find a mistake later, note it for v0.2 in `docs/later.md`.

### Step 9: Close the phase

1. Status report in `docs/status/` (items written, Pashto share, checked share, cost, what was cut).
2. Registers: add a decision row for the final item count; update risk R13.
3. README Progress: Phase 3 ✅ Done; Phase 4 ⏳.
4. Merge the PR.

---

## 8. Day-by-day plan

| Day | Do |
| --- | --- |
| **Wed 16 Dec** | Steps 1–4: install kit, rent GPU, draft everything, stop the GPU. Send helpers their rows. Start correcting Dari |
| **Thu 17 Dec** | Step 5 all day: correct Dari, write Pashto answers. Target 300+ `done` by evening |
| **Fri 18 Dec** | Morning: finish to 600+; helpers' rows in; 10% check. Evening: Steps 7–8, freeze |
| Sat 19 Dec, 12:00 | Last possible freeze time. Phase 4 (training) starts |

## 9. Done when

- [ ] At least 600 `done` items (target 1,000), at least half in Pashto
- [ ] All 9 categories present; safety 5–10%
- [ ] About 10% second-checked (`reviewed_by` filled)
- [ ] `make instruct` and `make validate` show no problems
- [ ] `make mix` ran with FLORES+ decontamination on
- [ ] Dataset card written; personal-data check done
- [ ] `data/processed` tracked by DVC; tag `data-v0.1` pushed
- [ ] Private sheet backed up; status report written; PR merged

## 10. If something goes wrong

| Problem | Fix |
| --- | --- |
| `make draft` says "Could not reach the model" | The tunnel window is closed, or vLLM is not ready. Check both |
| Drafts are mostly bad | Draft fewer and write more yourself; for Pashto use `MODE=instructions` only |
| `make instruct` lists "Problems" | Fix those rows (empty answer, wrong category spelling, `EXAMPLE` left in) |
| `make mix` says it could not load FLORES+ | Set `HF_TOKEN` (your new token) and check you accepted the FLORES+ terms |
| Excel changed the file or the letters look broken | Always **Save As → CSV UTF-8** |
| You will not reach 600 by Saturday 12:00 | Freeze with what you have, record the number and the reason. Phase 4 can still run |
