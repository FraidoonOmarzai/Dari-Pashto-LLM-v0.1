# Phase 2 Guide: Baseline and Model Choice

**Project:** Dari-Pashto-LLM-v0.1 · **Planned:** Mon 30 Nov – Thu 3 Dec 2026 · **Actual:** Sat 5 – Sun 13 Dec 2026
**Owner:** Fraidoon Omarzai · **Raters:** FO, NO, JO

---

## 1. What this phase is, in one line

Measure how good existing open models already are at Afghan Dari and Pashto, then **choose the base model with numbers, not opinions.**

## 2. Why we do it

- **To choose the right base model.** Fine-tuning costs days of work. If we start from the wrong model, everything after this is weaker. ADR-001 is still "Proposed", and this phase turns it into a decision.
- **To have a "before" picture.** At release we must show that our model is better than the model we started from. Without baseline numbers that claim is impossible to prove.
- **To see the mistakes.** Reading real outputs tells us what Afghan Instruct must teach: Iranian words in Dari, broken Pashto, wrong facts, answering in English. This feeds directly into Phase 3.

## 3. What you will have at the end

| Output | Where |
| --- | --- |
| Baseline scores for each model | `eval/outputs/<run>/scores.json` (kept private, backed up) |
| Tokenizer check (tokens per word) | Table in ADR-001 |
| Blind human ratings | `eval/ratings/baseline/` (kept private, backed up) |
| Base model decision | `docs/adr/001-base-model.md`, status **Accepted** |
| Mistake list for Phase 3 | Section in ADR-001 |
| Status report | `docs/status/` |

## 4. The models

Keep it small. Two required, two optional.

| Model | Hugging Face ID | Licence | Required? |
| --- | --- | --- | --- |
| Qwen3-8B | `Qwen/Qwen3-8B` | Apache 2.0 | **Yes**, our favourite |
| Llama 3.1 8B Instruct | `meta-llama/Llama-3.1-8B-Instruct` | Llama 3.1 Community | **Yes**, main comparison |
| Gemma (similar size) | check Hugging Face for the current instruct model | Gemma terms | Optional |
| Frontier API model | any one you have a key for | n/a | Optional, reference ceiling only |

Rules:
- Same items, same settings (temperature 0.3, top-p 0.9, 512 tokens) for every model. The harness enforces this.
- **Dev split only.** The hidden test split is used once, in Phase 5.
- Outputs from Llama, Gemma or any API model are for **scoring only**. They never go into training data (ADR-004).

---

## 5. Step by step

### Step 1: Before renting the GPU (at home, 15 minutes)

1. Make sure Phase 1 is merged into `main` and pushed. The GPU machine will clone it.
2. On Hugging Face, while logged in, **accept the terms** on these pages (one click each):
   - `openlanguagedata/flores_plus` (needed for FLORES+)
   - `meta-llama/Llama-3.1-8B-Instruct`
3. Create a Hugging Face **read token** (Settings → Access Tokens). Keep it handy and never commit it.

### Step 2: Tokenizer check (at home, 10 minutes)

**Why:** a model that splits Pashto into many tiny pieces is slower, more expensive and usually worse at the language. Fewer tokens per word is better.

Save this as `scripts/token_check.py`:

```python
"""Average tokens per word on AfghanEval dev references, per language."""
import json
import sys

from transformers import AutoTokenizer

MODELS = sys.argv[1:] or ["Qwen/Qwen3-8B", "meta-llama/Llama-3.1-8B-Instruct"]
rows = [json.loads(l) for l in open("datasets/afghaneval/dev.jsonl", encoding="utf-8")]

for model in MODELS:
    tok = AutoTokenizer.from_pretrained(model)
    for lang in ("prs_AF", "pbt_AF"):
        # skip translate_xx_en: its references are English
        texts = [r["reference"] for r in rows if r["lang"] == lang and r["task"] != "translate_xx_en"]
        tokens = sum(len(tok(t)["input_ids"]) for t in texts)
        words = sum(len(t.split()) for t in texts)
        print(f"{model:40s} {lang}  {tokens / words:.2f} tokens/word")
```

Run it:

```
uv sync --group train
$env:HF_TOKEN = "hf_your_token"
uv run python scripts/token_check.py
```

Copy the numbers into the "Tokens/word" column of ADR-001.

### Step 3: Rent the GPU

- Any provider is fine (RunPod, Lambda, Vast.ai, and so on).
- **GPU:** one card with **24 GB or more** (for example RTX 4090, L4, A10, A6000). That is enough for 8B models.
- **Image:** a standard Ubuntu image with CUDA.
- **Disk:** 100 GB (models are about 16 GB each).
- **Budget:** roughly 4–6 GPU hours in total. Check the hourly price before you start and **write it down**.

### Step 4: Set up the GPU machine (15 minutes)

In the GPU machine's terminal:

```bash
# Check the GPU
cd ~
nvidia-smi

# Install uv and get the repo
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
git clone https://github.com/<your-account>/Dari-Pashto-LLM-v0.1.git
cd Dari-Pashto-LLM-v0.1
# Expected: which uv shows /root/.local/bin/uv, and the version is uv 0.13.15

# Install packages and set tokens
uv sync --group serve
export HF_TOKEN=hf_your_token
export EVAL_API_KEY=none
```

Use `tmux` so runs keep going if your connection drops:

```bash
tmux new -s eval        # if you get disconnected: tmux attach -t eval
```
- You know you are inside tmux when there is a green bar at the bottom, for example [eval] 0:bash*. If you get disconnected, reconnect with ssh and type `tmux attach -t eval`.

**tmux keys** (hold Ctrl, press b, **let go of both**, then press the next key):
 
| What you want | Keys | Or type (safe in a browser) |
| --- | --- | --- |
| New window | Ctrl+b, then c | `tmux new-window` |
| Go to window 0 | Ctrl+b, then 0 | `tmux select-window -t 0` |
| Go to window 1 | Ctrl+b, then 1 | `tmux select-window -t 1` |
| List windows | Ctrl+b, then w | `tmux list-windows` |
| Leave tmux, keep everything running | Ctrl+b, then d | close the terminal |

### Step 5: Run each model

We use **vLLM** to serve the model, because it is much faster than plain Transformers. The harness talks to it like an API.

**5a. Start the model server.** In tmux window 1:

```bash
uv run vllm serve Qwen/Qwen3-8B --port 8002 --max-model-len 4096
```

Wait until you see `Application startup complete`. The first time takes a few minutes while it downloads.

**5b. Run the evaluation.** Open a second tmux window (`Ctrl+b` then `c`), `cd` into the repo, set the two `export` lines again, then:

```bash
uv run python -m eval.run --backend openai --base-url http://localhost:8002/v1 \
  --model Qwen/Qwen3-8B --disable-thinking --run-name base-qwen3-8b --no-mlflow
```

This runs all four suites: AfghanEval dev (142), FLORES+ (200 sentences × 2 directions × 2 languages), Belebele Pashto (900) and the English check (100). Expect about 1–2 hours. If it stops, run the same command again: it continues where it left off.

**5c. Switch to the next model.** Stop the server in window 1 (`Ctrl+c`), then start the next one:

```bash
uv run vllm serve meta-llama/Llama-3.1-8B-Instruct --port 8002 --max-model-len 4096
```

and in window 2 (no `--disable-thinking`, which is for Qwen3 only):

```bash
uv run python -m eval.run --backend openai --base-url http://localhost:8002/v1 \
  --model meta-llama/Llama-3.1-8B-Instruct --run-name base-llama31-8b --no-mlflow
```

Do the same for Gemma if you include it, with run name `base-gemma`.

**5d. Optional: COMET.** While the GPU is still running, you can score translations with COMET. Each run has a `comet/` folder of text files. Example for Dari English→Dari:

```bash
R=eval/outputs/base-qwen3-8b/comet/flores_prs_AF_translate_en_xx
make comet SRC=$R.src.txt HYP=$R.hyp.txt REF=$R.ref.txt
```

Skip this if time is short; chrF++ is enough for the decision.

### Step 6: Bring the results home and stop the GPU

On the GPU machine:

```bash
tar czf baseline-outputs.tgz eval/outputs
```

Download `baseline-outputs.tgz` (with your provider's file browser, or `scp`). On Windows, extract it into the repo so you get `eval\outputs\base-qwen3-8b\` and so on:

```
tar -xzf baseline-outputs.tgz
```

Check that each folder has `outputs.jsonl` and `scores.json`. **Then stop or delete the GPU machine** so you stop paying, and write the total cost in the budget table of `docs/02-project-charter.md`.

### Step 7: Optional frontier API reference (at home)

Only if you have an API key. It shows the "ceiling", how good the best paid models are:

```
$env:EVAL_API_KEY = "your_key"
uv run python -m eval.run --backend openai --base-url <provider base URL> --model <model name> --suites afghaneval,flores --run-name ref-api --no-mlflow
```

Scoring only. These outputs must never be used for training.

### Step 8: Read the outputs (1 hour, the most useful hour of the phase)

Open `eval\outputs\base-qwen3-8b\outputs.jsonl` and read about 20 Dari and 20 Pashto answers. Do the same for Llama. Write down what goes wrong, for example:

- Iranian words in Dari (the kind in `eval/dialect_markers.csv`)
- Pashto that is broken, mixed with Dari, or switches to Urdu or Arabic
- Answers in English instead of Dari or Pashto
- Wrong facts, made-up names, repetition loops
- Too long, too short, or not following the instruction

Put the top 5–10 mistakes in a short list. **This list decides what Afghan Instruct must fix in Phase 3.**

### Step 9: Blind human rating (about 3–4 hours in total)

**Why:** chrF++ only compares words with a reference. It cannot tell if Dari sounds Iranian or if Pashto sounds natural. Native speakers can.

---
---
These are the four questions you answer for each model answer in the rating sheet. Each one checks something different.

## 1. Fluency (1–5): does it *read* well?
Ignore whether it's correct. Just ask: **does this sound like a native speaker wrote it?**

| Score | Meaning | Example |
|---|---|---|
| 5 | Natural, smooth | `آب در صد درجه می‌جوشد.` |
| 4 | Small slips | One odd word or grammar mistake |
| 3 | Understandable but awkward | Clearly machine-like |
| 2 | Hard to read | Broken sentences |
| 1 | Broken | Loops such as `د چاپېرې د چاپېرې د چاپېرې…` |

## 2. Dialect (1–5): is it *Afghan*?
Ask: **is this Afghan Dari or Afghan Pashto, or is it Iranian Persian, or mixed?**

| Score | Meaning | Example |
|---|---|---|
| 5 | Fully Afghan | `پوهنتون`، `داکتر`، `شفاخانه`، `پیسه` |
| 4 | One or two foreign words | One `دانشگاه` in an otherwise Afghan text |
| 3 | Clearly Iranian or mixed | `دانشگاه`، `بیمارستان`، `پول`، `دکتر` |
| 2 | Mostly the wrong variety | Tehrani speech: `می‌خواستم، می‌تونی بفرستی؟` |
| 1 | Wrong language | English, or Pashto when Dari was asked for |

## 3. Correctness (0 or 1): is the answer *right*?
Ask: **are the facts correct?**
- **1:** correct. `ماه نور خود را از خورشید می‌گیرد.`
- **0:** wrong, or no answer. `آب در ۲۵ درجه یخ می‌بندد.`

## 4. Faithfulness (0 or 1): did it *do what was asked*?
Ask: **did it follow the instruction, without making things up?**
- **1:** it followed the instruction. You asked for a summary in one sentence and got one short sentence.
- **0:** it didn't follow it, or invented things. It copied the whole text instead of summarising, wrote three sentences when asked for two, or added facts that aren't in the text.

## Why four separate scores
One answer can be good on some and bad on others:

| Answer | Fluency | Dialect | Correct | Faithful |
|---|---|---|---|---|
| Beautiful Iranian Persian, correct answer | 5 | 3 | 1 | 1 |
| Perfect Afghan Dari, but the wrong fact | 5 | 5 | 0 | 1 |
| Copies the question back | 5 | 5 | 0 | 0 |
| Loop | 1 | 2 | 0 | 0 |

The full rules are in `docs/guides/rating-guide.md`.

---
---

Rate the two required models only, 30 prompts per language each (120 rows):

```
uv run python -m eval.blind export --runs eval/outputs/base-qwen3-8b eval/outputs/base-llama31-8b --per-lang 30 --name baseline
```

1. Open `eval\ratings\baseline\sheet.csv`. **Do not open `key.csv`.**
2. Score every row with `docs/guides/rating-guide.md`: fluency 1–5, dialect 1–5, correctness 0/1, faithfulness 0/1.
3. Save with **File → Save As → CSV UTF-8**, same name.
4. Give `sheet_rater2.csv` to NO or JO. They score it the same way and send it back. Put it in the same folder.
5. Score it:

> "Second rater (20%, 24 rows) used rating guide v1.0; 10 scores on 8 rows were corrected to guide v1.1 rules by Claude, with each change logged in the notes column. The original sheet is kept."
`Note:` For Paper 1 later, ask a second native speaker to do a fresh, independent 20% check. Reviewers will expect that.

```
make blind-score NAME=baseline
```

Never run `blind-export` again with the name `baseline`: it would overwrite your scores.

### Step 10: Fill in ADR-001 and decide

Open `docs/adr/001-base-model.md` and fill in the table. Where each number comes from:

| ADR column | Take it from |
| --- | --- |
| Dari chrF++ | `scores.json` → `flores/prs_AF/translate_en_xx` |
| Pashto chrF++ | `scores.json` → `flores/pbt_AF/translate_en_xx` |
| Dari dialect | `eval/ratings/baseline/scores.json` → `<run>/prs_AF` → `dialect` |
| Pashto fluency | `eval/ratings/baseline/scores.json` → `<run>/pbt_AF` → `fluency` |
| Tokens/word | Step 2 |
| English | `scores.json` → `english/eng/qa` |

Also add the AfghanEval chrF++ per task, the Belebele accuracy and the mistake list from Step 8 under the table.

**How to decide (simple rule):**
- Choose **Qwen3-8B** unless another model is **clearly** better on Pashto and Dari (for example about 5+ chrF++ points or 0.5+ on the human ratings) **and** its licence allows an open, reusable release.
- If the result is close, Qwen3-8B wins, because Apache 2.0 makes everything later simpler.

Then:
1. Set ADR-001 **Status: Accepted**, today's date, the decision and two or three reasons.
2. Add the chosen model to `docs/registers/licences.csv`.
3. Add a row to `docs/registers/decisions.csv`.

### Step 11: Back up, report, commit

1. **Back up** `eval\outputs\` and `eval\ratings\` to your private cloud folder (same as Phase 1). They are not in git.
2. **Status report** in `docs/status/` from `TEMPLATE.md`: what ran, the decision, the cost, the top mistakes, schedule (Phase 2 finished about 4 days late, overlapped with Phase 3).
3. **Update risks** in `docs/registers/risks.csv` if anything changed.
4. Commit ADR-001, the registers, the status report and `scripts/token_check.py`, open a PR and merge it.
5. Update the Progress table in `README.md`: Phase 2 ✅ Done.


