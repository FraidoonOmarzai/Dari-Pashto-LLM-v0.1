# Dari-Pashto-LLM-v0.1

**An open language model, instruction dataset and benchmark for Afghan Dari and Afghan Pashto, from the Afghanistan Artificial Intelligence Institute (AAII).**

> > Status: in development · Phase 1 of 7 complete (4 Dec 2026) · Release planned 22 December 2026 as a v0.1 research preview

## Why this exists

General AI models write Dari with Iranian Persian words and produce unnatural Pashto, and the best ones are paid services hosted abroad. Afghan speakers, NGOs, teachers and developers need a model that writes natural Afghan Dari and Pashto, is free, and can run on their own hardware so their text stays private. This project builds it, and publishes the data so anyone can build on it.

## Progress

| Phase | What                                                      | Status               |
| ----- | --------------------------------------------------------- | -------------------- |
| 0     | Project set-up, documents, repo                           | ✅ Done              |
| 1     | AfghanEval v0.1 (200 native items) and evaluation harness | ✅ Done (4 Dec 2026) |
| 2     | Baseline evaluation of existing models                    | ⏳ Base model decided (ADR-001); human ratings pending |
| 3     | Afghan Instruct dataset                                   | ⏳ Started           |
| 4     | QLoRA fine-tuning                                         | Not started          |
| 5     | Final evaluation and safety                               | Not started          |
| 6     | Packaging and serving                                     | Not started          |
| 7     | Release and close-out                                     | Not started          |

## What you get

| Output                   | What it is                                                                                     | Licence                                      |
| ------------------------ | ---------------------------------------------------------------------------------------------- | -------------------------------------------- |
| **Dari-Pashto-LLM-v0.1** | 7–8B open model fine-tuned for Afghan Dari and Pashto; full, AWQ (GPU) and GGUF (CPU) versions | Apache 2.0 if built on Qwen3-8B; Llama 3.1 Community Licence ("Built with Llama") if built on Llama 3.1 8B. Decided after training (ADR-001) |
| **Afghan Instruct v0.1** | 1,000–2,000 instruction–response pairs written or corrected by native speakers                 | CC BY 4.0                                    |
| **AfghanEval v0.1**      | Benchmark for Afghan Dari and Pashto: QA, instructions, summarisation, translation, dialect    | CC BY 4.0 (own items)                        |
| **Code**                 | Evaluation harness, training, serving (vLLM + FastAPI + Docker), demo                          | Apache 2.0                                   |

## Results

_Filled in at release from the hidden test split._

| Model                    | Dari chrF++ | Pashto chrF++ | Correctness | Dari dialect (1–5) | Pashto fluency (1–5) | Safety | English |
| ------------------------ | ----------- | ------------- | ----------- | ------------------ | -------------------- | ------ | ------- |
| Base model               |             |               |             |                    |                      |        |         |
| **AAII v0.1**            |             |               |             |                    |                      |        |         |
| Frontier API (reference) |             |               |             |                    |                      |        |         |

## Intended use

General questions, study help, explanations, summaries and translation **drafts** in Afghan Dari and Pashto. Not for medical, legal, immigration or financial decisions, or official translation. See [Responsible AI and safety](docs/06-responsible-ai-safety.md).

## Repository

```
docs/        project documents (start at docs/README.md)
datasets/    AfghanEval and Afghan Instruct (JSONL + cards)
eval/        harness, loaders, dialect markers, red-team (private prompts not committed)
data/        DVC-tracked public data
drafting/    drafting scripts (Apache 2.0 models only)
train/       QLoRA configs and scripts
serve/       vLLM + FastAPI + Dockerfile
demo/        Gradio app
```

## Reproduce

Requires [uv](https://docs.astral.sh/uv/). Every package version is pinned in `pyproject.toml` and locked in `uv.lock`.

```bash
uv sync                      # core + dev tools, Python 3.12
uv sync --group train        # + training stack (Linux GPU)
make validate                # check dataset files
make eval MODEL=<path-or-hf-id>
make train CONFIG=train/configs/run3.yaml
```

New here? Read [`PHASE0_GUIDE.md`](PHASE0_GUIDE.md) first, then [`PHASES_GUIDE.md`](PHASES_GUIDE.md) for what to do in every phase.

## Contributing

Native Dari or Pashto speaker? You can help write or check data. Read [`docs/guides/writing-guide.md`](docs/guides/writing-guide.md) and open an issue.

## Citation

_Added at release._
