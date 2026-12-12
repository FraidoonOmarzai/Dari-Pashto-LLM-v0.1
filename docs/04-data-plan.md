> **Status:** Draft · **Owner:** Fraidoon Omarzai · **Reviewers:** Second raters, AAII · **Version:** 1.3 · **Last updated:** 2026-12-13

# Data plan: AfghanEval and Afghan Instruct v0.1

## TL;DR

Two datasets written or corrected by native speakers, plus licence-checked public data. AfghanEval measures Afghan Dari and Pashto quality; Afghan Instruct teaches it. Data freezes on 18 Dec 2026. Both are released under CC BY 4.0 with datasheets.

## 1. Datasets

| | AfghanEval v0.1 | Afghan Instruct v0.1 |
| --- | --- | --- |
| Purpose | Measure | Train |
| Size | 200+ own items (100 Dari, 100 Pashto) + FLORES+ and Belebele by script | 1,000 minimum, 2,000 target; ~50% Dari, ~50% Pashto |
| Tasks | QA, instructions, summarisation, EN→Dari/Pashto, Dari/Pashto→EN | Instructions and answers across the topic mix below; 5–10% safety examples |
| Splits | `dev` (~70%, public), `test` (~30%, hidden, never committed) | `train`, `validation` (5%) |
| Authors | Project lead; 20% checked by a second rater | Project lead, team mates, family |
| Licence | CC BY 4.0 | CC BY 4.0 |
| Format | JSONL (schemas below) | JSONL |

## 2. Topic mix (Afghan Instruct)

| Category | Share | Examples of tasks |
| --- | --- | --- |
| Everyday life | 15% | Shopping, travel, cooking, family logistics |
| Education and study | 15% | Explain a concept, study tips, maths word problems |
| Technology and AI | 10% | Phones, internet, basic computing, AI concepts |
| Health information (general) | 10% | General wellbeing info, when to see a doctor; never diagnosis |
| Work and money basics | 10% | Writing a CV, budgeting, workplace messages |
| Culture, history, geography | 10% | Afghan provinces, festivals, poetry topics (no copyrighted text) |
| Writing help | 10% | Letters, messages, summaries, rewriting |
| Translation requests | 10% | EN ↔ Dari/Pashto everyday and public-information text |
| Safety examples | 5–10% | Harmful requests refused politely in Dari/Pashto; medical/legal → general info + referral |

## 3. Sources and licences

The licence register is [`registers/licences.csv`](registers/licences.csv). Rules:

1. Record a source **before** using it.
2. No non-commercial or unclear licences in training.
3. FLORES+ and Belebele (CC BY-SA 4.0) are loaded by script, never re-uploaded.
4. **No outputs from OpenAI, Google Gemini, Anthropic Claude or Meta Llama models in training data** (their terms forbid using outputs to train other models). Drafting uses Apache 2.0 models only.
5. Every Afghan Instruct item records its `origin`.

## 4. Creation process

| Step | What | Tool |
| --- | --- | --- |
| 1 | Write or draft 20–50 instructions per batch, by category | Spreadsheet or `drafting/draft.py` (Apache 2.0 model) |
| 2 | Write or correct responses in Afghan Dari/Pashto | Spreadsheet |
| 3 | Self-check against the writing guide checklist | [`guides/writing-guide.md`](guides/writing-guide.md) |
| 4 | Export to JSONL; validate schema | `datasets/validate.py` |
| 5 | Second rater checks a random 20% (AfghanEval) and 10% (Afghan Instruct) | Rating sheet |
| 6 | Commit; DVC-track; update counts in weekly status | Git + DVC |

**Pace target:** 20–25 corrected pairs per hour; ~1 hour a day from 21 Nov, more in Phase 3.

**AfghanEval master sheet.** All AfghanEval items are written in one private master sheet, `datasets/afghaneval/private/master.csv` (git-ignored, because it holds the hidden test items). `make sheet` runs `scripts/sheet_to_jsonl.py`, which:
- assigns each item an `id` and a `split`, and writes both back into the sheet;
- splits 70% `dev` / 30% `test`, stratified per language and task, with a fixed seed;
- never reassigns an `id` or `split` once given;
- writes `datasets/afghaneval/dev.jsonl` (public) and `datasets/afghaneval/test.jsonl` (git-ignored).

## 5. Quality controls

- Schema validation on every commit.
- Language check: GlotLID on every item; dialect markers flag Iranian forms in Dari items.
- Deduplication: exact and near-duplicate (MinHash) across both datasets.
- Decontamination: no AfghanEval input appears in any training source (n-gram overlap check).
- Agreement: second-rater scores within 1 point on 80%+ of sampled items; disagreements reviewed and the guide updated.

## 6. Public data processing

| Source | Processing |
| --- | --- |
| Aya Dataset (Pashto) | Keep `pus`; GlotLID check; dedup |
| OPUS (allowed corpora only) | Length and ratio filters; GlotLID both sides; dedup; cap per corpus |
| CC-100 Pashto | GlotLID ≥ 0.9 confidence; quality heuristics (length, symbols, repetition) |
| OASST1 (English) | Keep high-rated English replies for the English mix; selected prompts as translation sources |

## 7. Privacy

No real private people's names, phone numbers, addresses or personal stories. Public figures only in neutral factual context. Items found with personal data are deleted, not edited.

## 8. Schemas

**AfghanEval**
```json
{"id": "AE-PRS-QA-0001", "lang": "prs_AF", "task": "qa | instruct | summarise | translate_en_xx | translate_xx_en", "input": "...", "reference": "...", "source": "project", "author": "FO", "checker": "", "split": "dev | test", "notes": ""}
```

Optional AfghanEval fields (optional in v0.1; copied into the JSONL only when filled in):

| Field | Allowed values |
| --- | --- |
| `dimension` | `understanding`, `generation`, `translation`, `authenticity`, `culture`, `safety` |
| `difficulty` | `easy`, `medium`, `hard` |

**Afghan Instruct**
```json
{"id": "AI-PBT-00001", "lang": "pbt_AF", "category": "education", "instruction": "...", "input": "", "response": "...", "origin": "written | translated:oasst1:<id> | drafted:<apache-model>+corrected", "author": "FO", "reviewed_by": "", "license": "CC-BY-4.0"}
```

## 9. Data freeze

On **18 Dec 2026**, datasets are tagged `data-v0.1` in Git and DVC. After the freeze, changes need a decision log entry.

## 10. Datasheets

Each dataset ships with a card (`datasets/*/README.md`) covering: motivation, composition, collection process, preprocessing, uses and non-uses, distribution, maintenance, and known limitations.

## Change log

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| 1.0 | 2026-11-17 | Fraidoon Omarzai | First version |
| 1.1 | 2026-11-18 | Fraidoon Omarzai | Project renamed to Dari-Pashto-LLM-v0.1 (GitHub repo name) |
| 1.2 | 2026-11-27 | Fraidoon Omarzai | §4: AfghanEval master sheet and `make sheet` conversion; §8: optional `dimension` and `difficulty` fields |
| 1.3 | 2026-12-13 | Fraidoon Omarzai | Data freeze moved to 18 Dec (CR-002) |
