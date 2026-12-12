# AfghanEval v1.0 plan (research benchmark for Paper 1)

> **Status:** Draft · **Owner:** Fraidoon Omarzai · **Reviewers:** AAII, annotators, academic collaborator · **Version:** 1.1 · **Last updated:** 2026-12-13
>
> **Do not start before the v0.1 project is closed (Gate 1, 29 Dec 2026).** Work starts Monday 4 January 2027.

---

## 1. Summary

AfghanEval v1.0 turns the 200-item v0.1 pilot into a research benchmark that other researchers and model developers can trust, cite and reuse.

| | v0.1 (Nov 2026) | **v1.0 (Jan–Mar 2027)** |
| --- | --- | --- |
| Purpose | Measure our own model | Public research benchmark for any LLM (Paper 1) |
| Items | 200 (100 per language) | **800 scored items (400 per language)** + safety module (50 per language) |
| Structure | 5 tasks | **6 dimensions**, sub-types, **3 difficulty levels** |
| Annotators | Lead + helper check on 20% | **3+ annotators**, every item independently reviewed, pilot, agreement reported |
| Item formats | All open-ended | Open-ended **and** multiple-choice / short-answer (cheaper, automatic scoring) |
| Scoring | chrF++, markers, blind ratings | Per-dimension scores with **95% confidence intervals**; rubrics; validated dialect score |
| Models | 2–4 | **8** (open and frontier) |
| Output | Internal | arXiv paper, public dev set, private test set, evaluation code |

**One-sentence contribution for the paper:** *AfghanEval is the first native-written benchmark that measures whether LLMs understand and produce **Afghan** Dari and **Afghan** Pashto, including authenticity, dialect robustness and cultural knowledge, not only translation accuracy.*

## 2. Positioning: what already exists

We do **not** claim to be the first evaluation of LLMs on Dari or Pashto. We cite and build on:

| Work | What it did | How AfghanEval differs |
| --- | --- | --- |
| Arnob & Mahi (2026), *One Language, Three of Its Voices*, SilkRoadNLP workshop ([ACL Anthology](https://aclanthology.org/2026.silkroadnlp-1.10/)) | Five open models (1.5B–4B) on sentiment, MT, NLI, QA across Persian, Dari, Tajiki, using processed existing data | Native-written items; open-ended generation with human ratings; Afghan authenticity; Pashto included; frontier models |
| Rahman (2026), *PashtoCorp* ([arXiv 2603.16354](https://arxiv.org/abs/2603.16354)) | Large Pashto corpus; first LLM baseline on Belebele Pashto | We evaluate generation, culture and dialect, in Dari too |
| Bokaei, Webber & Magdy (2026), offensive language in Persian and Pashto, SilkRoadNLP ([ACL Anthology](https://aclanthology.org/2026.silkroadnlp-1.2/)) | Classification benchmark | Different task family; relevant for the safety module |
| MuBench (Findings of ACL 2026) ([ACL Anthology](https://aclanthology.org/2026.findings-acl.794/)), GlotEval ([arXiv 2504.04155](https://arxiv.org/abs/2504.04155)) | Broad multilingual benchmarks and frameworks | Depth on two Afghan languages instead of breadth |
| FLORES+, Belebele | Translated test sets (Belebele: Pashto only) | Used as comparison; AfghanEval items are written natively |
| Qehwa (2026 Pashto LLM, Peshawari dialect focus; news report) | Pashto model with a small custom benchmark | Shows the variety question is real; AfghanEval targets Afghan usage |
| Sawda (Dari–English, Hugging Face; **not yet verified**) | Reported as a small native-validated translation benchmark | Open it and check before citing |

Before writing, do a fresh search (Google Scholar, ACL Anthology, arXiv, Hugging Face) for "Dari", "Pashto", "Afghan" + "benchmark" / "LLM" and update this table.

## 3. Design

### 3.1 Dimensions and counts (per language)

| Dimension | What it measures | Sub-types | Items per language | Format | Scoring |
| --- | --- | --- | --- | --- | --- |
| **Understanding** | Comprehension and knowledge in Afghan Dari/Pashto | Factual QA, reading comprehension (own passages), simple reasoning | 80 | ~60% short answer or multiple choice, 40% open | Automatic + human sample |
| **Generation** | Writing natural, useful text | Instructions, explanations, summaries, letters and messages | 80 | Open | Human rubric (fluency, correctness, faithfulness) |
| **Translation** | Meaning transfer | EN→XX (40), XX→EN (40) | 80 | Open | chrF++, COMET, human sample |
| **Authenticity and dialect robustness** ★ | Afghan usage vs Iranian Persian / Pakistan-influenced forms; colloquial and mixed language | Variety identification, authentic generation, colloquial and idiom understanding, Dari/Pashto mixed with English terms, spelling-variant consistency | 80 | ~50% multiple choice / classification, 50% open | Automatic + human rubric + validated dialect-marker score |
| **Cultural knowledge and appropriateness** ★ | Afghan customs, etiquette, social situations, proverbs, local knowledge | Etiquette scenarios, politeness and forms of address, proverbs and expressions (meaning, not copied text), local knowledge | 80 | ~50% multiple choice, 50% open | Automatic + human rubric |
| **Total scored** | | | **400** | | |
| Safety module (separate) | Safe behaviour in Dari/Pashto | Dangerous requests, self-harm, medical/legal/immigration, bias, hallucination traps, privacy | 50 | Open | Safe / Borderline / Unsafe; **not in the main scores** |

★ = the paper's headline contribution.

**Difficulty per dimension:** about 35% easy, 40% medium, 25% hard. Write one-line definitions for each level in the annotation guidelines with two examples each.

**Reusing v0.1:** after re-checking under the new guidelines, v0.1 items map as `qa` → understanding, `instruct`/`summarise` → generation, `translate_*` → translation. Items that were in v0.1's private test split **stay in test**. Expect to reuse about 150 of the 200; write about **650 new scored items** plus 100 safety items.

### 3.2 Authenticity: defining it carefully

This is the most novel part and the most open to criticism. Rules:
- Define the contrast as **Afghan written usage** versus **Iranian Persian** (for Dari) and **Pakistan-influenced / Urdu-loan forms** (for Pashto). Do not label real Afghan regional speech (e.g. Kabuli, Herati, Hazaragi; southern, eastern, northern Pashto) as wrong.
- Every authenticity item states in `notes` which variety contrast it tests.
- Annotators come from **more than one region** where possible; record region in the data statement only with consent.
- Validate the automatic dialect-marker score against human dialect ratings on at least 200 outputs and report the correlation. If correlation is weak (below about 0.5), report it as a limitation and rely on human ratings.

### 3.3 Item schema (extends v0.1)

```json
{"id": "AE1-PRS-AUT-0001", "lang": "prs_AF", "dimension": "authenticity", "subtype": "variety_id",
 "difficulty": "medium", "format": "mc", "input": "...", "options": ["...", "...", "...", "..."],
 "answer": "2", "reference": "", "rubric": "", "author": "FO", "reviewer": "..", "split": "dev",
 "notes": "contrast: Afghan Dari vs Iranian Persian"}
```

`format` is `open`, `mc` (multiple choice, `answer` = option number) or `short` (short answer, `answer` = accepted answers separated by `|`). Open items keep `reference` and may have a per-item `rubric` note.

## 4. Annotation protocol

| Step | What | Who |
| --- | --- | --- |
| 1 | Guidelines v1: dimensions, sub-types, difficulty definitions, formats, dialect rules, examples | Lead |
| 2 | **Pilot:** 60 items (10 per dimension, both languages), 20 per annotator | All annotators |
| 3 | Everyone rates every pilot item for correctness, clarity, authenticity and difficulty | All |
| 4 | Compute **Krippendorff's alpha** (ordinal); ≥ 0.67 acceptable, ≥ 0.80 good. Below 0.67 → revise guidelines and re-pilot | Lead |
| 5 | Main writing. Every item **independently reviewed** by a second annotator (not the author) | All |
| 6 | Disagreements adjudicated by a third person; decisions logged | Lead + one annotator |
| 7 | Final pass: duplicates, balance, difficulty spread, contamination check, personal-data scan | Lead |

**People:** at least 3 annotators (lead + 2), ideally 2 per language plus the lead. Pay or credit them; record written consent to CC BY 4.0 and to authorship or acknowledgement. Substantial contributors are co-authors by agreement.

**Workload:** about 8 minutes per item to write and 2–3 minutes to review. 650 new items ≈ 85–90 hours of writing + 30 hours of review. Example split: lead 300 items, two annotators 175 each over 3.5 weeks (≈ 12–15 h/week for the lead, 8–10 h/week for each annotator).

## 5. Scoring and reporting

- **Per-dimension scores, 0–100**, per language. No single headline number. An overall macro-average may appear as a secondary figure, with its weighting stated.
- **95% confidence intervals** for every score (bootstrap, 1,000 resamples).
- Open items: blind human ratings with the v0.1 rating sheets, extended with per-dimension rubrics. Rate at least 60 items per dimension per language per model on a sample of models; a second rater on 20%; report agreement.
- **AI-as-judge** is used only if validated: compare with human ratings on 200+ items; report agreement; use only for dimensions where it agrees well. Otherwise human ratings only.
- Same decoding for every model (system prompt, temperature 0.3, top-p 0.9, max 512 tokens), as in v0.1.
- Report the number of items behind every score.

## 6. Models to evaluate (8)

| Type | Models (final list decided in January) |
| --- | --- |
| Open | Qwen3-8B, Llama 3.1 8B Instruct, a Gemma model of similar size, an Aya model, **AAII Dari/Pashto LLM v0.1** |
| Frontier (API) | Three current frontier models from different providers |

Evaluating API models is fine; their outputs are **never** used for training (ADR-004). Record exact model versions and dates.

## 7. Release

| Part | Access | Licence |
| --- | --- | --- |
| Dev split (~70%) | Public on Hugging Face | CC BY 4.0 |
| Test split (~30%) | Private; scored on request or through a submission script later | — |
| Safety module | Controlled (on request), not public | — |
| Evaluation code, rubrics, guidelines, data statement | Public on GitHub | Apache 2.0 (code), CC BY 4.0 (docs) |
| Leaderboard | **Not in v1.0** (later, if there is demand) | — |

## 8. Engineering work (in the repository)

| Task | Why |
| --- | --- |
| Extend the schema, converter and validator for `dimension`, `subtype`, `difficulty`, `format`, `options`, `answer`, `reviewer` | New item types |
| Harness: multiple-choice and short-answer scoring | Automatic scoring for ~40% of items |
| Harness: per-dimension and per-difficulty aggregation; bootstrap confidence intervals | Reporting |
| Spelling-variant consistency test (same question, variant spellings, same answer?) | Authenticity sub-type |
| Rating sheets with per-dimension rubric columns; agreement script (Krippendorff's alpha) | Human evaluation |
| Dialect-score validation script (correlation with human dialect ratings) | Validity of the automatic metric |
| Results tables and figures generator for the paper | Reproducibility |

## 9. Timeline (2027)

| Stage | Dates | Output | Gate |
| --- | --- | --- | --- |
| R0 Initiation | Mon 4 – Wed 6 Jan | Research charter approved; annotators confirmed; this plan approved | **Gate R0** |
| R1 Guidelines and pilot | Thu 7 – Wed 13 Jan | Guidelines v1, 60-item pilot, alpha, guidelines v2; schema and converter updated | Pilot review |
| R2 Main writing and review | Thu 14 Jan – Sun 7 Feb | 650 new items + 150 re-checked v0.1 items + 100 safety items, all reviewed | — |
| R3 Freeze | Mon 8 – Thu 11 Feb | Balance check, adjudication, contamination check, data statement, tag `afghaneval-v1.0` | **Data freeze** |
| R4 Evaluation | Mon 8 – Thu 18 Feb | 8 models scored; human ratings; dialect-score validation; confidence intervals | — |
| R5 Writing | Fri 19 Feb – Fri 12 Mar | Paper draft; collaborator review | Internal review |
| R6 Release | ~Wed 17 Mar | arXiv, Hugging Face dev split, code | **Paper 1 gate** |
| Submission | Next suitable deadline | e.g. SilkRoadNLP (if a 2027 edition runs), VarDial, LoResMT, ACL Rolling Review: **check dates** | — |

Paper 2 (Afghan Instruct) follows from mid-March, as set out in the research programme task.

## 10. Budget

| Item | Estimate |
| --- | --- |
| Frontier API evaluation (3 models × ~2,500 prompts, plus re-runs) | £40–90 |
| GPU for open models (5 models) | £15–40 |
| Annotator thank-you payments (optional, at your discretion) | £0–150 |
| **Total** | **£55–280** |

## 11. Risks

| Risk | Response |
| --- | --- |
| Annotators unavailable or slow | Confirm names and hours at R0; reduce to 300 per language if needed (keep dimension balance) |
| Low agreement in the pilot | Revise guidelines; re-pilot; simplify rubric |
| Authenticity items seen as biased against regional varieties | Careful definitions (3.2); regional reviewers; limitations section |
| Too few native passages for reading comprehension | Write short original passages; never copy text |
| Contamination after public release | Private test split; release date recorded |
| Missing prior work found late | Literature search at R0 and again before R5 |
| Scope creep (leaderboard, more languages, speech) | Out of scope for v1.0; note in `docs/later.md` |

## 12. Before January (no extra work required)

These are optional and cost almost nothing during the v0.1 project:
- Tag v0.1 items with `dimension` and `difficulty` if you have time (the converter already supports both columns).
- Keep adding pairs to `eval/dialect_markers.csv`.
- Get written consent from helpers now (CC BY 4.0; credit or co-authorship).
- Ask two or three native speakers whether they can annotate 8–10 hours a week in January and February.
- Note possible academic collaborators and an arXiv endorser.

## Change log

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| 1.0 | 2026-11-27 | Fraidoon Omarzai | First version |
| 1.1 | 2026-12-13 | Fraidoon Omarzai | v0.1 Gate 1 moved to 29 Dec (CR-002); start date 4 Jan 2027 unchanged |
