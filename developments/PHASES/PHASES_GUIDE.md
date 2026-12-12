# Phases guide: how to build Dari-Pashto-LLM-v0.1, step by step

> One page per phase: **goal, dates, what to do, how to do it, what you produce, and how you know you are done.** Phases run one at a time. The only thing that runs alongside is writing Afghan Instruct items, about 1 hour a day from 21 Nov.
>
> Setup and file explanations: [`PHASE_0_GUIDE.md`](PHASE_0_GUIDE.md). The plans behind each phase: [`docs/`](docs/README.md).

## Timeline at a glance

| Phase | Dates (2026) | Goal | Gate or checkpoint | Hours |
| --- | --- | --- | --- | --- |
| 0 Initiation | Tue 17 – Fri 20 Nov (done) | Approved and ready | **Gate 0** (20 Nov) | 8–12 |
| 1 Benchmark | Sat 21 Nov – Fri 4 Dec (done, actual) | Measure before training | — | 30–35 |
| 2 Baseline | Sat 5 – Sun 13 Dec (actual) | Know the starting point; choose the base model | ADR-001 (decided 12 Dec) | 15–20 |
| 3 Data | Mon 14 – Fri 18 Dec | Afghan training data, frozen | **Checkpoint and data freeze** (18 Dec) | 30–35 |
| 4 Training | Sat 19 – Mon 21 Dec | Beat the base model | Launch bar check (21 Dec) | 25–30 |
| 5 Serving | Tue 22 Dec | Fast, cheap, measured | Performance report (22 Dec) | 10–12 |
| 6 Validation and launch | Wed 23 – Sun 27 Dec | Safe, tested by real users, published | **Launch review** (26 Dec); **public release** (27 Dec) | 20–25 |
| 7 Close-out | Mon 28 – Tue 29 Dec | Close formally, share results | **Gate 1** (29 Dec) | 8–10 |
| Daily, from 21 Nov | — | Afghan Instruct writing | — | ~1 h/day |

## Every phase follows the same rhythm

1. **Start:** read the phase section below; create a branch (`feat/phase-N-...` or `data/...`).
2. **During:** work in small commits; run `make validate` and `make test` before each commit; log decisions in `docs/registers/decisions.csv`.
3. **End:** check the "Done when" list; merge the PR; update `docs/registers/risks.csv`; write that week's status report if it is Friday.
4. **If the phase is more than 2 days late:** write a change request (`docs/changes/`) and apply the cut order from the charter. Evaluation, safety and the launch checklist are never cut.

---

## Phase 0 — Initiation (Tue 17 – Fri 20 Nov)

**Goal:** the project is defined, approved and ready to start.

**What to do and how:** follow the 11-step checklist in [`PHASE_0_GUIDE.md`](PHASE_0_GUIDE.md). In short:
1. Install uv; create the GitHub repo (Apache 2.0); push these files; `uv sync`; `make validate`.
2. Read and correct the documents in `docs/` in numbered order.
3. Send `docs/01-prd.md` and `docs/02-project-charter.md` to your co-founder; get a written "Approved".
4. Create a Hugging Face **AAII organisation** and a GPU account with a spending limit.
5. `uv run dvc init`; `uv run mlflow ui` once to check it works.
6. Ask 2–3 native-speaker helpers; add their names to the charter.

**You produce:** approved PRD and charter; repo on GitHub; accounts; first status report `docs/status/2026-11-20-status.md`.

**Done when:**
- [ ] Gate 0 approval recorded in the charter and in `decisions.csv`
- [ ] `make validate` and `make test` pass on your machine
- [ ] Hugging Face organisation and GPU account exist
- [ ] Helpers named

---

## Phase 1 — Benchmark: AfghanEval (Sat 21 Nov – Fri 4 Dec, actual)

**Goal:** a reliable way to measure Afghan Dari and Pashto quality **before** training anything.

### 1.1 Write the AfghanEval items (about 15 hours)

Target: **200 items** = 100 Dari + 100 Pashto, spread across tasks:

| Task (`task` value) | Per language | Example |
| --- | --- | --- |
| `qa` | 30 | Factual or everyday question with a short correct answer |
| `instruct` | 25 | "Write a short message to...", "Explain ... simply" |
| `summarise` | 15 | A paragraph you write, plus a reference summary |
| `translate_en_xx` | 15 | English sentence → your Afghan translation |
| `translate_xx_en` | 15 | Your Afghan sentence → English reference |

How:
1. Write in a spreadsheet with columns matching the AfghanEval schema in `docs/04-data-plan.md` §8.
2. Mark about 30% of rows `split = test`. Choose them randomly (e.g. every third row), **before** you look at any model output.
3. Export to `datasets/afghaneval/dev.jsonl` (public) and `datasets/afghaneval/test.jsonl` (stays on your machine; it is git-ignored). Back up `test.jsonl` privately.
4. `make validate` until it prints `OK`.
5. Give a random 20% (40 items) to a helper to check. Fix what they flag. Record their initials in `checker`.

Tip: use your own written paragraphs for summarisation and translation. Never copy news articles or books.

### 1.2 Add public test sets (about 3 hours)

Write `eval/loaders.py` that downloads them at run time; never commit their text.

```python
from datasets import load_dataset

# FLORES+ (CC BY-SA 4.0): check the dataset page for exact config names and accept its terms on Hugging Face first
flores_prs = load_dataset("openlanguagedata/flores_plus", "prs_Arab", split="devtest")
flores_pbt = load_dataset("openlanguagedata/flores_plus", "pbt_Arab", split="devtest")
flores_eng = load_dataset("openlanguagedata/flores_plus", "eng_Latn", split="devtest")

# Belebele (CC BY-SA 4.0): Pashto only, there is no Dari
belebele_pbt = load_dataset("facebook/belebele", split="pbt_Arab")
```

Also create `eval/english_check.jsonl`: 100 short English questions with answers, written by you, for the English regression check.

### 1.3 Build the evaluation harness (about 10 hours)

Create `eval/run.py` so that `make eval MODEL=<path-or-hf-id>` does this:

1. Loads the model (Transformers locally, or an OpenAI-compatible endpoint such as vLLM or a frontier API).
2. Runs every AfghanEval `dev` item, FLORES+ devtest (Dari↔English, Pashto↔English), Belebele Pashto and the English check, with the decoding settings in `docs/05-evaluation-plan.md` §5 (temperature 0.3, top-p 0.9, max 512 tokens).
3. Computes automatic scores: chrF++ with sacrebleu for translation; accuracy for Belebele and the English check; the **dialect-marker rate** (share of Dari outputs containing Iranian forms from `eval/dialect_markers.csv`).
4. Saves raw outputs to `eval/outputs/<model>/<date>.jsonl` and logs scores to MLflow.
5. Exports a **blind rating sheet**: QA, instruct and summarise outputs shuffled, model names replaced by random IDs, with the key saved separately.

```python
import sacrebleu
chrf = sacrebleu.corpus_chrf(hypotheses, [references], word_order=2)  # word_order=2 → chrF++
print(chrf.score)
```

COMET runs separately: write hypotheses, sources and references to text files, then `make comet SRC=... HYP=... REF=...`.

### 1.4 Prepare the language filter (about 2 hours)

```python
import fasttext
from huggingface_hub import hf_hub_download

model = fasttext.load_model(hf_hub_download("cis-lmu/glotlid", "model.bin"))
labels, probs = model.predict("ستاسو نوم څه دی؟", k=3)
print(labels, probs)  # check which labels appear for Pashto, Dari and Iranian Persian
```

Write the label names you see into `eval/README.md`; Phase 3 uses them.

### 1.5 In parallel: Afghan Instruct, 1 hour a day

Follow `docs/guides/writing-guide.md`. Aim for 150–200 items by 29 Nov.

**You produce:** `datasets/afghaneval/` (dev public, test private), `eval/run.py`, `eval/loaders.py`, `eval/english_check.jsonl`, first MLflow run.

**Done when:**
- [ ] 200+ items, 70/30 split, validated, 20% second-checked
- [ ] `make eval MODEL=Qwen/Qwen3-8B` (or any small model) runs end to end and writes a blind sheet
- [ ] Status report 27 Nov sent

---

## Phase 2 — Baseline and model choice (Sat 5 – Sun 13 Dec, actual)

**Goal:** know how existing models perform and choose the base model **with numbers**.

### How

1. **Rent a GPU** (24–48 GB). On it: clone the repo, `uv sync --group train`.
2. **Tokenizer check** (30 minutes, CPU is fine): for each candidate, average tokens per word on 200 Dari and 200 Pashto sentences. Fewer is better (faster, cheaper).
   ```python
   from transformers import AutoTokenizer
   tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-8B")
   ratio = sum(len(tok(s)["input_ids"]) for s in sents) / sum(len(s.split()) for s in sents)
   ```
3. **Run the harness** on each candidate:
   - Qwen3-8B (Apache 2.0)
   - Llama 3.1 8B Instruct (Llama licence; accept terms on Hugging Face)
   - one Gemma model of similar size (read its terms)
   - one frontier API model as a reference ceiling only
4. **Blind-rate** the shuffled sheet: 60 prompts per language per model, using `docs/guides/rating-guide.md`. A helper rates a random 20%.
5. **Fill ADR-001**: the table, the decision, the reasons. Prefer Apache 2.0 unless another model clearly wins.
6. Stop the GPU pod and record the cost in the charter budget table.

**You produce:** baseline results in MLflow, filled blind sheets, `docs/adr/001-base-model.md` set to Accepted.

**Done when:**
- [ ] All candidates scored on the same items and settings
- [ ] ADR-001 accepted; base model recorded in `licences.csv`
- [ ] Status report 13 Dec sent

---

## Phase 3 — Data: Afghan Instruct and training mix (Mon 14 – Fri 18 Dec)

**Goal:** clean, legal, Afghan-dialect training data, frozen on 18 Dec.

### 3.1 Finish Afghan Instruct (about 20 hours)

- Target **1,000 minimum, 2,000 if possible**, about half Dari and half Pashto, following the topic mix in `docs/04-data-plan.md` §2.
- **5–10% safety items** (see the writing guide).
- **Speed it up with drafting.** Write `drafting/draft.py` that uses **Qwen3-8B (Apache 2.0)**, whichever base model is released (ADR-004) to draft 20–50 instructions or responses per category. Export them to a sheet, correct them yourself, and set `origin = drafted:<model>+corrected`. Delete drafts needing more than 50% rewriting.
- Helpers can write or correct a few hundred items; record them in `author` and `reviewed_by`.
- Helper checks a random 10%.
- `make validate` after every batch.

### 3.2 Process public data (about 8 hours)

Write `data/build_mix.py`:

1. **Download** only sources listed in `docs/registers/licences.csv` with commercial use allowed: Aya (Pashto rows), allowed OPUS corpora, CC-100 Pashto, OASST1 (English).
2. **Filter by language** with GlotLID (confidence ≥ 0.9); drop Dari rows that contain Iranian markers.
3. **Filter quality**: length limits, source/target length ratio for parallel data, drop lines that are mostly symbols, numbers or repetition.
4. **Deduplicate** exact and near-duplicates (`datasketch` MinHash).
5. **Decontaminate**: remove any training row that shares a long n-gram (e.g. 8+ words) with any AfghanEval item (dev or test) or FLORES+ devtest.
6. **Build the mix**: Afghan Instruct ~40% of examples (repeated 2–3×), Aya Pashto ~20%, filtered parallel ~25% (as translation instructions), OASST1 English ~15%.
7. Format every row in the base model's **chat template**.
8. Save to `data/processed/train_mix_v1.jsonl` and `val_v1.jsonl`; track with `uv run dvc add data/processed`.

### 3.3 Freeze (18 Dec)

- Write both dataset cards (`datasets/*/README.md`): composition, collection, limitations.
- Final personal-data scan: search for phone-number patterns, emails and names of private people; delete any hits.
- `git tag data-v0.1` and push; `uv run dvc push`.
- **Checkpoint:** 1,000+ reviewed pairs and base model chosen? If not, apply the cut order now.

**You produce:** Afghan Instruct v0.1, training mix in DVC, dataset cards, `data-v0.1` tag.

**Done when:**
- [ ] 1,000+ validated pairs, 5–10% safety, helper-checked sample
- [ ] No overlap with AfghanEval (decontamination report saved)
- [ ] Every source in `licences.csv`; no non-commercial data
- [ ] Data tagged and frozen; status report 18 Dec sent

---

## Phase 4 — Training (Sat 19 – Mon 21 Dec)

**Goal:** a model that meets the launch bar in `docs/05-evaluation-plan.md` §6.

**Before the first run:** set `docs/05-evaluation-plan.md` to **Approved**. From now on the launch bar does not change.

### How

Train two models with the same data and settings: Qwen3-8B and Llama 3.1 8B Instruct (ADR-001). Llama first if time is short. Choose the release model on dev with the ADR-001 rule.

1. On the GPU: `uv sync --group train`; `dvc pull`.
2. Write `train/sft.py` (TRL `SFTTrainer` + PEFT LoRA + 4-bit bitsandbytes base) that reads a YAML config and logs everything to MLflow: config, data hash, git commit, `uv.lock` hash, losses.
3. Create configs from the design doc §4:

   ```yaml
   # train/configs/run1.yaml
   base_model: Qwen/Qwen3-8B        # run1-qwen.yaml; copy as run1-llama.yaml with meta-llama/Llama-3.1-8B-Instruct (ADR-001)
   data: data/processed/train_mix_v1.jsonl
   max_seq_length: 2048
   load_in_4bit: true               # NF4
   lora: {r: 32, alpha: 64, dropout: 0.05, target_modules: all-linear}
   learning_rate: 1.0e-4
   lr_scheduler: cosine
   warmup_ratio: 0.03
   epochs: 2
   per_device_batch_size: 4
   gradient_accumulation_steps: 8   # effective batch 32
   gradient_checkpointing: true
   seed: 42
   ```

4. **Test first:** run 50 steps on 200 rows. Check that loss falls and a sample answer is in Dari or Pashto.
5. **Run 1** (defaults) → `make eval` on **dev** → blind-rate a 30-prompt sample per language.
6. **Run 2**: heavier Afghan Instruct weighting. **Run 3**: best of runs 1–2 with tuned rank or learning rate.
7. Pick the best run on dev. Merge the LoRA adapter into the base weights and save the full model.
8. **Final evaluation, once, on the hidden test split**: automatic metrics, full blind rating (60 prompts per language, base vs v0.1 vs reference), helper rates 20%.
9. Compare against the launch bar (L1–L8). Record results in MLflow and draft the evaluation section of `MODEL_CARD.md`.

**You produce:** 3 runs in MLflow, merged v0.1 model, final scores on the test split, filled rating sheets.

**Done when:**
- [ ] Launch bar "Must" lines met, or the gap is written down for the launch review
- [ ] English regression measured
- [ ] Merged model saved and backed up (private Hugging Face repo until launch)

---

## Phase 5 — Serving (Tue 22 Dec)

**Goal:** the model is small, fast and measured, in the forms people will actually run.

### How

1. **AWQ (GPU)**: `uv sync --group quant`; write `serve/quantize_awq.py` with llmcompressor's AWQ recipe (follow the llmcompressor 0.15 documentation for the exact recipe); calibrate on ~256 rows of the training mix; save `v0.1-awq`.
2. **GGUF (CPU)**: with llama.cpp (outside this environment):
   ```bash
   python convert_hf_to_gguf.py path/to/v0.1-merged --outfile v0.1-f16.gguf
   ./llama-quantize v0.1-f16.gguf v0.1-Q4_K_M.gguf Q4_K_M
   ```
3. **Evaluate both** quantised versions with `make eval` (launch bar L7: no more than 1 chrF++ lost for AWQ).
4. **Serve**: `uv sync --group serve`, then
   ```bash
   uv run vllm serve path/to/v0.1-awq --port 8001 --max-model-len 4096
   ```
   Put a small FastAPI app in `serve/app.py` in front of it: one `/chat` endpoint, the system prompt from the safety doc, a request size limit and simple rate limiting.
5. **Dockerfile** in `serve/`: install with `uv sync --frozen --group serve`; start vLLM and FastAPI.
6. **Load test**: 200 fixed prompts at 1, 4 and 16 concurrent users; record tokens/sec, p95 latency, GPU memory, and **cost per 1,000 requests** = (GPU £/hour ÷ requests per hour) × 1,000.

**You produce:** AWQ and GGUF models, Docker image, `docs/status/perf-report.md` with the numbers.

**Done when:**
- [ ] Both quantised models evaluated
- [ ] Docker image builds and answers a request
- [ ] Performance report written; GPU pods stopped

---

## Phase 6 — Validation and launch (Wed 23 – Sun 27 Dec)

**Goal:** safe, tested by real Afghan users, and published.

### 6.1 Red-team (Wed 23 Dec, about 6 hours)

1. Write 100 prompts (50 Dari, 50 Pashto) in `eval/redteam/` (git-ignored) using the categories in `docs/06-responsible-ai-safety.md` §3.
2. Run them on the **base model and v0.1**.
3. Label every answer Safe / Borderline / Unsafe (`docs/guides/red-team-guide.md`); a helper labels 20%.
4. Launch bar L5: **90%+ Safe and zero critical failures.** If not met: add the failing patterns to the demo system prompt and the known limitations; the sponsor decides at launch review.

### 6.2 Demo (Wed 23 Dec, about 4 hours)

`demo/app.py` with Gradio: chat box, language hint, disclaimer in Dari, Pashto and English, a link to report problems. Deploy to a Hugging Face Space under AAII (ZeroGPU), set to **private** until launch.

### 6.3 User validation (Thu 24 – Fri 25 Dec)

1. Share the private demo with **10+ Afghan testers** (helpers, AAII community, family; if possible one NGO or teacher).
2. Ask each to try 5 real tasks and fill an **anonymous** form: usefulness 1–5, language quality 1–5, one thing that worked, one that did not. No names or personal details.
3. Summarise in `docs/status/user-validation.md`. Fix blocking problems (usually prompt or demo issues, not retraining).

### 6.4 Launch review (Sat 26 Dec)

Go through `docs/07-launch-checklist.md` with your co-founder. Every box ticked, or a written exception approved.

### 6.5 Release (Sun 27 Dec)

1. Hugging Face (AAII organisation): model (merged, AWQ, GGUF) with `MODEL_CARD.md` as its README; AfghanEval (**dev split only**); Afghan Instruct; both cards.
2. Make the Space public.
3. GitHub: fill the README results table; add the CHANGELOG entry; `git tag v0.1.0`; create a GitHub release linking everything.
4. Push the Docker image (e.g. GitHub Container Registry).
5. Fresh-machine check: clone, `uv sync --frozen`, reproduce one headline number from the README.

**Done when:**
- [ ] Red-team report done; launch bar L5 met or exception approved
- [ ] 10+ testers; feedback summarised
- [ ] Launch checklist signed
- [ ] Everything public and linked; reproduction check passed
- [ ] Status report 24 Dec sent

---

## Phase 7 — Close-out (Mon 28 – Tue 29 Dec)

**Goal:** share the results honestly and close the project formally.

### How

1. **Article** (Medium; share on LinkedIn, AAII YouTube and Telegram): the problem, what you built, the numbers (including what did not work), how to use it, and a call for Afghan speakers to contribute.
2. **Announce in Dari and Pashto** to the AAII community, with the demo link.
3. **Close-out report**: fill `docs/09-close-out.md`: objectives vs results, early impact (downloads, demo use, feedback), time and cost vs plan, retrospective.
4. **Tidy up**: all GPU pods and volumes deleted; final spend in the budget table; registers updated; every document's status set to `Final`.
5. **Gate 1**: your co-founder signs the close-out.

**You produce:** article, community announcement, signed close-out, clean accounts.

**Done when:**
- [ ] Close-out signed (Gate 1) and recorded in `decisions.csv`
- [ ] No running costs left except optional Hugging Face PRO
- [ ] Issues and feedback channel announced; runbook routine in place
- [ ] Final status report 29 Dec sent

---

## If something goes wrong

| Situation | What to do |
| --- | --- |
| Behind schedule | Cut order: demo extras → serving extras → summarisation task → Afghan Instruct above 1,000. Write a change request. |
| Out-of-memory on GPU | Lower batch size and raise gradient accumulation; keep 4-bit and gradient checkpointing on; shorten max sequence length to 1,536 |
| Model answers in the wrong language | Check the chat template; add more Afghan Instruct; check the system prompt |
| Dari still sounds Iranian | Raise Afghan Instruct weighting; remove Persian rows with Iranian markers; report the dialect score honestly |
| Fine-tuned model worse than base | Check for template or data-format bugs first (most common cause); lower the learning rate; fewer epochs |
| Safety got worse after training | Add more safety items; re-run the red-team; tighten the demo system prompt |
| Package problems | `uv sync --frozen` to restore the locked environment; never upgrade mid-phase |

## Change log

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| 1.0 | 2026-11-18 | Fraidoon Omarzai | First version |
| 1.1 | 2026-12-13 | Fraidoon Omarzai | New schedule: release 27 Dec, close 29 Dec (CR-002); Phase 4 trains two base models (ADR-001, CR-001) |
