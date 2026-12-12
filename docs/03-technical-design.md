> **Status:** Draft · **Owner:** Fraidoon Omarzai · **Reviewers:** Technical reviewer (optional), AAII · **Version:** 1.3 · **Last updated:** 2026-12-13

# Technical design: Dari-Pashto-LLM-v0.1

## TL;DR

QLoRA fine-tune of a 7–8B Apache 2.0 open model on Afghan Instruct plus filtered public data, evaluated on AfghanEval with blind human ratings, quantised to AWQ and GGUF, served with vLLM behind FastAPI in Docker, and demoed with Gradio on Hugging Face Spaces. Everything reproducible from versioned data (DVC), tracked runs (MLflow) and pinned code.

## 1. Context and constraints

- Problem and requirements: see [PRD](01-prd.md).
- Constraints: one rented 24–48 GB GPU; £170 cash; 5.5 weeks; one main engineer; open licences only; no personal data.

## 2. Architecture

```
                 ┌────────────────────────── DATA ──────────────────────────┐
 Public data ──► GlotLID filter ─► dedup ─► decontaminate ─┐
 (Aya pus, OPUS*, CC-100 ps, OASST1)                       ├─► training mix (DVC) ─┐
 Afghan Instruct (written / drafted+corrected) ────────────┘                      │
 AfghanEval (own items) + FLORES+/Belebele loaders ─► eval harness ◄──────────────┤
                 └──────────────────────────────────────────────────────────┘     │
                                                                                   ▼
            ┌──────── TRAINING ────────┐        ┌──────── SERVING ────────┐
            │ base model (4-bit NF4)   │        │ merge LoRA → AWQ (GPU)  │
            │ + LoRA adapters (PEFT)   │ ─────► │            → GGUF (CPU) │
            │ SFT with TRL             │        │ vLLM ─► FastAPI ─► Docker│
            │ runs logged in MLflow    │        │ Gradio demo (HF Spaces) │
            └──────────────────────────┘        └─────────────────────────┘
* OPUS corpora only where the licence allows commercial use and redistribution
```

## 3. Components

| Component | Choice | Notes |
| --- | --- | --- |
| Base model | Two candidates, both fine-tuned: Qwen3-8B (Apache 2.0) and Llama 3.1 8B Instruct (Llama 3.1 Community Licence). Release the better on dev (ADR-001) | Baseline 12 Dec: Llama much stronger at writing Dari and Pashto; Qwen understands well but loops and mixes languages |
| Fine-tuning | QLoRA: PEFT + TRL SFT, bitsandbytes 4-bit NF4 | ADR-002 |
| Language ID | GlotLID | Separates Pashto and Persian; Dari vs Iranian Persian also checked with `eval/dialect_markers.csv` |
| Data versioning | DVC (remote: cloud bucket or local drive) | Every dataset version hashed |
| Experiment tracking | MLflow (local server) | Config, data hash, git commit, metrics, artefacts per run |
| Evaluation | Own harness: sacrebleu chrF++, COMET, exact-match/accuracy, human rating sheets | See [eval plan](05-evaluation-plan.md) |
| Quantisation | AWQ 4-bit (vLLM), GGUF Q4_K_M (llama.cpp) | Both evaluated, not only the full-precision model |
| Serving | vLLM OpenAI-compatible server behind FastAPI; Docker | ADR-003 |
| Demo | Gradio on Hugging Face Spaces (ZeroGPU) | Free within daily quota; PRO raises it |
| Compute | RunPod (or similar) single GPU, per-second billing | Spending cap set |

## 4. Training setup (starting point; final values logged in MLflow)

| Setting | Starting value | Range to try |
| --- | --- | --- |
| LoRA rank / alpha | 32 / 64 | 16–64 |
| Target modules | all attention and MLP projections | — |
| Learning rate | 1e-4, cosine, 3% warm-up | 5e-5 – 2e-4 |
| Epochs | 2 | 1–3 |
| Max sequence length | 2,048 tokens | — |
| Effective batch size | 32 (gradient accumulation) | 16–64 |
| Chat template | Each base model's own template (Qwen3 with thinking disabled; Llama 3.1) | — |
| Data mix | Afghan Instruct ~40% (seen 2–3×), Aya Pashto ~20%, filtered parallel ~25%, English OASST1 ~15% | Run 2 and 3 vary the mix |

**Planned runs:** run 1 default; run 2 heavier Afghan Instruct weighting; run 3 best of runs 1–2 with tuned rank or learning rate. Each run is evaluated on the AfghanEval **dev** split only. The hidden test split is used once, on the final candidate.

## 5. Tokeniser check

Before training, measure tokens per word for Dari and Pashto with each candidate tokenizer. A tokenizer that splits Pashto into far more tokens is slower and more expensive to serve; this feeds ADR-001.

## 6. Reproducibility

- Environment: uv, Python 3.12, every direct dependency pinned exactly in `pyproject.toml` and every transitive dependency locked in `uv.lock` (see ADR-005). `uv sync --frozen` recreates the same environment on any supported machine.
- COMET runs in its own pinned tool environment (`uvx --from unbabel-comet==2.2.7`) because it needs older numpy, transformers and huggingface-hub than the rest of the stack.
- `make data` rebuilds the training mix from DVC.
- `make train CONFIG=train/configs/run3.yaml` reproduces a run.
- `make eval MODEL=<path>` scores any model on AfghanEval dev.
- Seeds fixed; every run records the git commit and the `uv.lock` hash.

## 7. Alternatives considered

| Alternative | Why not in v0.1 |
| --- | --- |
| Full fine-tuning | Needs several large GPUs; QLoRA reaches most of the gain at a fraction of the cost |
| Larger base model (14B+) | Slower and dearer to serve; harder for NGOs to self-host |
| Translate-only model (e.g. NLLB) | Translation only; users also need QA and instructions |
| Frontier API + prompting | Not open, not self-hostable, per-message cost |
| Synthetic data from frontier models | Their terms forbid training other models on outputs; also drifts toward Iranian Persian |

## 8. Security and privacy

- No personal data in training or evaluation data.
- Demo collects no identities; feedback form is anonymous.
- API keys in `.env`, never committed; hidden test split never committed.

## 9. Open questions

| Question | Resolved by |
| --- | --- |
| Final base model | Both fine-tuned; release model chosen on dev results by the ADR-001 rule (21 Dec) |
| Final data mix | Run results (21 Dec) |

## Change log

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| 1.0 | 2026-11-17 | Fraidoon Omarzai | First version |
| 1.1 | 2026-11-18 | Fraidoon Omarzai | Project renamed to Dari-Pashto-LLM-v0.1 (GitHub repo name) |
| 1.2 | 2026-12-12 | Fraidoon Omarzai | Base model section updated after the Phase 2 baseline (ADR-001, CR-001) |
| 1.3 | 2026-12-13 | Fraidoon Omarzai | Open-question dates moved to 21 Dec (CR-002) |
