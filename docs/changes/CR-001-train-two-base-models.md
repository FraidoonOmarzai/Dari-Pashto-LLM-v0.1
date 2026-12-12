# CR-001: Fine-tune two base models in Phase 4

**Date:** 2026-12-12 · **Requested by:** Fraidoon Omarzai · **Status:** Approved

## Change
Base model and scope: fine-tune both Qwen3-8B (Apache 2.0) and Llama 3.1 8B Instruct (Llama 3.1 Community Licence) on the same data in Phase 4, and release the better one on the AfghanEval dev split, using the rule fixed in ADR-001. Previously: one base model family.

## Reason
The Phase 2 baseline showed Llama 3.1 8B writes Dari (+29 chrF++) and Pashto (+13 chrF++) far better than Qwen3-8B, but Qwen3-8B has the simpler Apache 2.0 licence and some of its weakness (repetition loops) may be fixed by fine-tuning. Afghan Instruct is model-agnostic, so the second run costs only GPU time.

## Impact
| Area | Impact |
| --- | --- |
| Scope | Two QLoRA training runs instead of one; one release model |
| Cost | About £5–10 extra GPU time; within the £170 budget |
| Dates | Fits Phase 4 (19–21 Dec, CR-002); if time runs short, train Llama first |
| Risks | Released model may carry the Llama licence (name must start with "Llama", "Built with Llama", Meta Acceptable Use Policy). See R16, R17 |

## Decision
Approved by Fraidoon Omarzai (sponsor, co-founder of AAII) on 2026-12-12. Logged as DEC-017.
