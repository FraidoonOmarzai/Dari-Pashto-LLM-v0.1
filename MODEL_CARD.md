---
license: apache-2.0   # confirm against the base model (ADR-001)
language: [prs, pbt, en]
base_model: TBD (ADR-001)
tags: [dari, pashto, afghanistan, low-resource, qlora]
---

# Dari-Pashto-LLM-v0.1

## Model summary
_What it is, in two sentences._

## Intended use
- **For:** general questions, study help, explanations, summaries, translation drafts in Afghan Dari and Pashto; research and Afghan-language tools.
- **Not for:** medical, legal, immigration or financial decisions; official translation; content about real private people.

## Training
- Base model and licence:
- Method: QLoRA (PEFT + TRL), 4-bit NF4
- Data: Afghan Instruct v0.1 ([n] pairs), Aya (Pashto), filtered public parallel data, OASST1 (English). See dataset cards.
- Compute: [GPU], [hours], [cost]

## Evaluation
_Tables from the evaluation plan: per language, base vs v0.1 vs references, item counts, rater agreement._

## Safety
_Red-team results by category, base vs v0.1._

## Limitations
- Can state false facts confidently.
- [Dialect, domain and length limitations found in evaluation]

## Quantised versions
| Version | Size | chrF++ vs full | Runs on |
| --- | --- | --- | --- |
| AWQ 4-bit | | | GPU (vLLM) |
| GGUF Q4_K_M | | | CPU / llama.cpp |

## Citation and contact
