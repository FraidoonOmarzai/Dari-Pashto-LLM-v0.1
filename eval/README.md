# eval/

Evaluation harness for AfghanEval, FLORES+ (Dari, Pashto), Belebele (Pashto) and the English check.
How to use it step by step: `developments/PHASES/PHASE_1_GUIDE.md`.

| File | Purpose |
| --- | --- |
| `run.py` | Score one model: `uv run python -m eval.run --help` |
| `backends.py` | `hf` (local Transformers), `openai` (any OpenAI-compatible endpoint, incl. vLLM), `echo` (testing) |
| `loaders.py` | AfghanEval, English check, FLORES+ and Belebele (downloaded at run time, never committed) |
| `prompts.py` | System prompt and prompt wrappers (same for every model) |
| `metrics.py` | chrF++, accuracy, option parsing, English answer matching, dialect-marker rate |
| `blind.py` | Export shuffled blind-rating sheets and score them |
| `glotlid_check.py` | See which GlotLID labels Dari and Pashto text gets |
| `english_check.jsonl` | 100 short English questions with accepted answers |
| `dialect_markers.csv` | Afghan vs other-variety word pairs; add to it while writing |
| `outputs/`, `ratings/` | Run outputs and rating sheets (git-ignored; back up with DVC) |

## Decoding (identical for every model)
System prompt "Answer in the language of the question.", temperature 0.3, top-p 0.9, max 512 new tokens, the model's own chat template, reasoning ("thinking") switched off where the model supports it.

## GlotLID labels observed
Fill in after running `uv run python -m eval.glotlid_check` in Phase 1:

| Text | Top label(s) seen | Notes |
| --- | --- | --- |
| Afghan Dari | | |
| Afghan Pashto | | |
| Iranian Persian (if tested) | | |
