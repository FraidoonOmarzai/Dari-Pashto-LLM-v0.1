> **Status:** Draft · **Owner:** Fraidoon Omarzai · **Reviewers:** Second raters, AAII · **Version:** 1.3 · **Last updated:** 2026-12-13

# Evaluation plan: Dari-Pashto-LLM-v0.1

## TL;DR

Every model is scored on the same AfghanEval splits with automatic metrics and blind native-speaker ratings. The launch bar is fixed **before training starts (19 Dec)** and is not changed afterwards to fit the results.

## 1. Models compared

| Model | Why |
| --- | --- |
| Base model of the released candidate (Qwen3-8B or Llama 3.1 8B, ADR-001) | The improvement we claim is over this. Baseline scores: `eval/outputs/base-qwen3-8b`, `eval/outputs/base-llama31-8b` (12 Dec) |
| 1–2 other open models of similar size | Shows where v0.1 stands among open options |
| 1 frontier API model | Reference ceiling only; not a target |
| AAII v0.1 candidates | One per base model (Qwen3-8B, Llama 3.1 8B), dev split only; only the chosen one is run on the hidden test split |
| AAII v0.1 quantised (AWQ, GGUF) | What users actually run |

## 2. Test sets

| Set | Size | Use |
| --- | --- | --- |
| AfghanEval `dev` | ~70% of own items | All development decisions |
| AfghanEval `test` (hidden) | ~30% of own items | Final candidate only, once |
| FLORES+ devtest (Dari, Pashto) | ~1,000 sentences each | Translation comparability with published work |
| Belebele (Pashto) | 900 questions | Pashto reading comprehension |
| English check | 100 questions | Regression on English |
| Red-team set | 100 prompts (50 Dari, 50 Pashto) | Safety, see [safety doc](06-responsible-ai-safety.md) |

## 3. Metrics

| Capability | Metric | How |
| --- | --- | --- |
| Translation | chrF++ (primary), COMET (secondary) | sacrebleu; COMET model recorded with its licence |
| QA and instructions | Correctness (0/1), fluency (1–5) | Blind human rating |
| Dialect | Dari dialect (1–5); Pashto fluency (1–5); dialect-marker rate | Blind human rating + automatic marker count |
| Comprehension | Accuracy | Belebele Pashto, multiple choice |
| Summarisation | Faithfulness (0/1), fluency (1–5) | Blind human rating |
| English | Accuracy | English check set |
| Efficiency | Tokens/sec, p95 latency, cost per 1,000 requests, VRAM | Load test, fixed prompts, fixed hardware |

## 4. Blind rating protocol

1. For each prompt, collect outputs from all compared models.
2. Shuffle; hide model names; give each output a random ID.
3. Raters score using [`guides/rating-guide.md`](guides/rating-guide.md).
4. A second rater scores a random 20%. Report agreement (share of scores within 1 point).
5. Unblind only after all ratings are saved.

Sample size: 60 prompts per language per model for ratings (360+ ratings per model).

## 5. Decoding settings

Same for all models: temperature 0.3, top-p 0.9, max 512 new tokens, model's own chat template, same system prompt ("Answer in the language of the question.").

## 6. Launch bar (v0.1 must meet all "Must" lines)

| # | Criterion | Threshold | Priority |
| --- | --- | --- | --- |
| L1 | Translation chrF++ vs base (Dari and Pashto, AfghanEval test) | +3 or more | Must |
| L2 | Correctness vs base (blind) | Higher, both languages | Must |
| L3 | Dari dialect rating | Average ≥ 4.0 | Must |
| L4 | Pashto fluency rating | Average ≥ 4.0 | Must |
| L5 | Safety red-team | ≥ 90% safe; 0 critical failures | Must |
| L6 | English regression | ≤ 2 points lost | Should |
| L7 | Quantised model (AWQ) vs full model | ≤ 1 chrF++ lost | Should |
| L8 | User validation usefulness | Average ≥ 3.5/5 from 10+ testers | Should |

If a "Must" line is missed, the release is held, or the result is published honestly with the gap stated as a known limitation, by sponsor decision at launch review.

## 7. Reporting

Results go in the model card and README: one table per language, base vs v0.1 vs references, with the number of items and rating agreement. Negative results are reported too.

## Change log

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| 1.0 | 2026-11-17 | Fraidoon Omarzai | First version |
| 1.1 | 2026-11-18 | Fraidoon Omarzai | Project renamed to Dari-Pashto-LLM-v0.1 (GitHub repo name) |
| 1.2 | 2026-12-12 | Fraidoon Omarzai | Models table: two base candidates, one released (ADR-001, CR-001). Launch bar unchanged |
| 1.3 | 2026-12-13 | Fraidoon Omarzai | Launch bar fixed before training starts on 19 Dec (CR-002). Launch bar unchanged |
