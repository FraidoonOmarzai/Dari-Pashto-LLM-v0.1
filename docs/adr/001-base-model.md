# ADR-001: Base model

**Date:** 2026-12-12 · **Status:** Accepted · **Deciders:** Fraidoon Omarzai

## Context
Phase 2 baseline on AfghanEval dev (142 items), FLORES+ devtest (200 sentences per language and direction), Belebele Pashto (900) and the English check (100). Same prompts and decoding for every model: temperature 0.3, top-p 0.9, 512 new tokens, system prompt "Answer in the language of the question." Served with vLLM on one rented GPU, git commit `c77f8c0`, run on 2026-12-12.

"Dari chrF++" and "Pashto chrF++" are FLORES+ English→Dari and English→Pashto (writing ability). "Dari dialect" and "Pashto fluency" are blind human ratings (1–5), see below. Tokens/word is the average tokenizer length on AfghanEval dev references (`scripts/token_check.py`); fewer is cheaper and faster.

| Model | Licence | Dari chrF++ | Pashto chrF++ | Dari dialect | Pashto fluency | Tokens/word (prs / pbt) | English |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3-8B | Apache 2.0 | 10.0 | 8.5 | 4.17 | 2.13 | 3.09 / 2.97 | 99% |
| **Llama 3.1 8B Instruct** | Llama 3.1 Community | **39.4** | **21.9** | **4.47** | **2.70** | 1.75 / 2.87 | 99% |
| Gemma (size ~8B) | Gemma terms | not run | not run | | | | |
| Frontier API (reference) | n/a | not run | not run | | | n/a | |

Qwen uses ~77% more tokens than Llama for Dari; Pashto is similar.

### Full automatic scores (chrF++ unless marked)

| Suite | Qwen3-8B | Llama 3.1 8B |
| --- | --- | --- |
| FLORES+ English→Dari | 10.0 | **39.4** |
| FLORES+ English→Pashto | 8.5 | **21.9** |
| FLORES+ Dari→English | **55.2** | 54.4 |
| FLORES+ Pashto→English | 42.5 | **50.1** |
| AfghanEval Dari QA | **28.1** | 21.8 |
| AfghanEval Dari instruct | **30.5** | 28.4 |
| AfghanEval Dari summarise | 38.1 | 38.5 |
| AfghanEval Dari English→Dari | 14.1 | **47.1** |
| AfghanEval Dari→English | 72.0 | 72.8 |
| AfghanEval Pashto QA | 10.3 | **14.8** |
| AfghanEval Pashto instruct | 13.4 | **18.3** |
| AfghanEval Pashto summarise | 36.5 | **43.9** |
| AfghanEval English→Pashto | 4.8 | **23.5** |
| AfghanEval Pashto→English | 48.8 | **52.2** |
| Belebele Pashto (accuracy) | 49.9% | 52.1% |
| English check (accuracy) | 99% | 99% |
| Dialect marker rate, FLORES English→Dari | 2.5% | 7.0% |

### Output checks (all 520 Dari and Pashto writing outputs per model)

| Check | Qwen3-8B | Llama 3.1 8B |
| --- | --- | --- |
| Complete, no duplicates, no empty outputs, no `<think>` text | yes | yes |
| Repetition loops | 289 / 520 (56%) | 37 / 520 (7%) |
| Dari outputs containing Pashto-only letters | 140 / 260 | 4 / 260 |
| Dari outputs containing Cyrillic | 20 / 260 | 0 / 260 |

Fairness check: Qwen3's loops are made worse by temperature 0.3, which is below the Qwen3 model card's recommendation for non-thinking mode. On the 87 FLORES English→Dari sentences where Qwen did not loop, Qwen scores 21.5 and Llama 39.6, so the Dari gap is real. On the 59 English→Pashto sentences without Qwen loops the two are close (18.9 and 20.8).

### Blind human ratings (rating guide v1.1)

30 prompts per language per model (AfghanEval dev: QA, instruct, summarise), 120 rows, shuffled, model names hidden. First rater: FO (all 120 rows). Second rater: 20% (24 rows), independent.

Second rater (20%, 24 rows) used rating guide v1.0; 10 scores on 8 rows were corrected to guide v1.1 rules by Claude, with each change logged in the notes column. The original sheet is kept.

| Model / language | Fluency (1–5) | Dialect (1–5) | Correctness | Faithfulness |
| --- | --- | --- | --- | --- |
| Qwen3-8B, Dari | 4.33 | 4.17 | 80.0% | 80.0% |
| **Llama 3.1 8B, Dari** | **4.50** | **4.47** | **90.0%** | **93.3%** |
| Qwen3-8B, Pashto | 2.13 | 2.03 | 26.7% | 23.3% |
| **Llama 3.1 8B, Pashto** | **2.70** | **2.97** | **40.0%** | **30.0%** |

Rater agreement (24 rows): fluency 91.7% within 1 point, dialect 91.7% within 1 point, correctness 95.8% exact. All above the 80% bar.

Human ratings agree with chrF++: Llama is better on every measure in both languages. **Pashto is the main weakness of both models**: below 3 on fluency and dialect, and correct on fewer than half the prompts. Dari answers to native Dari prompts are mostly fluent and close to Afghan usage (dialect 4.2–4.5), with Iranian forms such as `اطلاعات`، `کلاس` and Tehrani spoken style in some answers.

### Observed mistakes (input for Afghan Instruct, Phase 3)

- **Qwen3-8B:** understands Dari (72 chrF++ Dari→English) but cannot write it. Mixes Pashto words into Dari, uses colloquial Iranian forms (`داریم`، `دارن`), inserts Cyrillic and English words, and falls into repetition loops, especially in Pashto (19 of 21 Pashto QA answers loop).
- **Llama 3.1 8B:** writes fluent Dari, but it is **Iranian Persian**: `دانشگاه` for `پوهنتون`, `پزشکی` for `طب`, `دکتر` for `داکتر`, `دیابت` for `شکر`. Writes real Pashto, but often garbled or meaningless, and translates names and terms awkwardly.
- **Both:** understand far better than they write. Writing natural Afghan Dari and Pashto is the gap to close.

## Options

1. **Qwen3-8B only (Apache 2.0).** Most permissive licence. Weak starting point: fine-tuning must fix loops, wrong language and dialect in the time left.
2. **Llama 3.1 8B Instruct only (Llama 3.1 Community Licence).** Clearly better in both languages on automatic and human scores. Licence allows open release and commercial use with conditions.
3. **Fine-tune both on the same data, then choose.** Costs about 1–2 extra GPU hours. Removes the risk of betting on one base, and tests whether Afghan Instruct helps both.
4. Gemma and a frontier API reference were not run, to recover schedule. They are not needed for this decision.

## Decision

**Option 3: fine-tune both Qwen3-8B and Llama 3.1 8B Instruct in Phase 4, then release the better one.**

How the release model is chosen (fixed now, before any fine-tuned results exist):
1. Both models are trained on exactly the same data mix, with the same QLoRA settings and number of steps, each with its own chat template.
2. Both fine-tuned models are evaluated on the **dev split** with the same harness settings as this baseline, and blind-rated (Dari dialect, Pashto fluency).
3. **Qwen3-8B is released if it is close to Llama**: within 3 chrF++ on both FLORES English→Dari and English→Pashto, within 0.3 on the Dari dialect and Pashto fluency ratings, and with repetition loops under 10% of Dari and Pashto answers. Otherwise **Llama 3.1 8B** is released.
4. Only the chosen model is run on the hidden test split (Phase 4).

Reasons:
1. Llama wins the baseline clearly, but some of Qwen's weakness (repetition loops) may be fixed by fine-tuning, and Qwen's Apache 2.0 licence is simpler for an open release.
2. Afghan Instruct is model-agnostic (plain instruction and response rows; the chat template is applied at training time), so training both costs only GPU time.
3. Results on two base models make the Afghan Instruct finding stronger for Paper 2.

Recorded as CR-001 and DEC-017.

## Consequences

- **Phase 4:** two training runs, one config per base in `train/configs/`. Extra cost about 1–2 GPU hours. If time runs short, train Llama first (the stronger baseline), then Qwen.
- **Afghan Instruct priority:** Pashto is the weakest area for both models (human fluency 2.1–2.7, correctness 27–40%). Aim for at least half of the items in Pashto, with careful, natural Afghan Pashto responses.
- **Drafting is unchanged (ADR-004):** Afghan Instruct drafts use Qwen (Apache 2.0) only. Llama outputs are never used as training data.
- **Code and own data are unchanged:** code Apache 2.0, Afghan Instruct and AfghanEval items CC BY 4.0.
- **If Llama is released:** the model name must start with "Llama" (release name `Llama-3.1-AAII-Dari-Pashto-8B-v0.1`); it ships under the Llama 3.1 Community Licence with the notice "Llama 3.1 is licensed under the Llama 3.1 Community License, Copyright © Meta Platforms, Inc. All Rights Reserved."; show "Built with Llama" on the model card, demo and website; follow Meta's Acceptable Use Policy and reference it in `docs/06-responsible-ai-safety.md`. Users must accept Meta's terms on Hugging Face to download the base.
- **If Qwen is released:** Apache 2.0, release name `AAII-Dari-Pashto-Qwen3-8B-v0.1`.
- **Serving and quantisation (Phase 5):** vLLM, AWQ and GGUF support both; ADR-003 is unchanged.
- **Update after Phase 4:** README model row and licence, `docs/registers/licences.csv`, PRD and technical design. Add the fine-tuned comparison table to this ADR.
- **Main risk:** both bases write weak Pashto and some Iranian-style Dari. Afghan Instruct must contain enough natural Afghan writing; the dialect marker rate and the human dialect rating are the key Phase 6 metrics.
