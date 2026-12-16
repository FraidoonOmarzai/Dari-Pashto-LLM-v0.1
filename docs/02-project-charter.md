> **Status:** Approved · **Owner:** Fraidoon Omarzai · **Reviewers:** AAII (sponsor) · **Version:** 1.7 · **Last updated:** 2026-12-16

# Project charter: Dari-Pashto-LLM-v0.1

## TL;DR

Start 17 Nov 2026, public release by 27 Dec 2026, close 29 Dec 2026. Eight phases, one at a time. Cash budget up to £170. The project lead is also the lead native-speaker writer and rater.

## 1. Objectives

1. AfghanEval v0.1 with 200+ project-written items (100 Dari, 100 Pashto), plus FLORES+ and Belebele loaded by script, by **29 Nov**.
2. Baseline of 2–3 open models and 1 frontier API model; base model decided (ADR-001) on **12 Dec**: fine-tune Qwen3-8B and Llama 3.1 8B, release the better.
3. Afghan Instruct v0.1 with 1,000 minimum (2,000 target) reviewed pairs, including safety examples, by **18 Dec** (data freeze).
4. Fine-tuned model meeting the launch bar in the evaluation plan by **21 Dec**.
5. Quantised model served and measured (tokens/sec, p95 latency, cost per 1,000 requests) by **22 Dec**.
6. User validation with 10+ Afghan testers and launch review passed by **26 Dec**.
7. Public release by **27 Dec**; close-out by **29 Dec**.

## 2. Scope

| In scope | Out of scope |
| --- | --- |
| Text: QA, instructions, summarisation, English ↔ Dari/Pashto translation | Speech |
| AfghanEval and Afghan Instruct datasets | Personal data of any kind |
| Two base model candidates (Qwen3-8B, Llama 3.1 8B), one released; QLoRA (CR-001) | Training from scratch; models above 8B |
| Red-teaming and safety examples | Official/legal/medical translation or advice |
| Public demo and user validation with 10+ testers | Hosted production service |
| Publication under AAII | Commercial use, pricing |

Out-of-scope ideas go to [`later.md`](later.md).

## 3. Phases and milestones

| Phase | Dates (2026) | Lab-style output | Exit criteria |
| --- | --- | --- | --- |
| 0 Initiation | Tue 17 – Fri 20 Nov | PRD, charter, design doc, data plan, eval plan drafts | Gate 0: PRD and charter approved |
| 1 Benchmark | Sat 21 Nov – Fri 4 Dec (actual) | AfghanEval dev/test; eval harness | Harness scores any model end to end |
| 2 Baseline | Sat 5 – Sun 13 Dec (actual) | Baseline report; ADR-001 | Base model chosen with numbers |
| 3 Data | Mon 14 – Fri 18 Dec | Afghan Instruct; training mix; datasheets | Checkpoint: 1,000+ pairs; data frozen |
| 4 Training | Sat 19 – Mon 21 Dec | Training runs in MLflow; model candidate | Eval plan launch bar met (or gap documented) |
| 5 Serving | Tue 22 Dec | AWQ + GGUF; vLLM + FastAPI + Docker; perf report | Performance report done |
| 6 Validation and launch | Wed 23 – Sun 27 Dec | Red-team report; user test; launch review; release | Launch checklist complete; release live |
| 7 Close-out | Mon 28 – Tue 29 Dec | Article; retrospective | Gate 1: close-out approved |

Writing Afghan Instruct pairs runs about 1 hour a day from 21 Nov, alongside Phases 1–2.

## 4. Roles and RACI

| Role | Who | Responsibility | Time |
| --- | --- | --- | --- |
| Sponsor | Fraidoon Omarzai, co-founder of AAII (on behalf of AAII) | Approves PRD, charter, launch, changes | ~30 min/week |
| Project lead, lead native speaker | Fraidoon Omarzai (Dari and Pashto) | Everything technical; writing and rating; documents | 25–35 h/week |
| Second raters | Said Arif (Pashto); Jalaluddin (Dari); Naheed (Dari and Pashto). Native speakers from the AAII team and family | 20% sample checks; blind ratings; red-team help | 3–5 h each |
| User testers | 10+ Afghan volunteers | Try the demo; anonymous feedback form | ~30 min each |

R = does, A = approves, C = consulted, I = informed.

| Activity | Lead | Sponsor | Second raters | Testers |
| --- | --- | --- | --- | --- |
| PRD and charter | R | A | C | — |
| Design, data, eval plans | R, A | I | C | — |
| Writing data | R, A | I | R (optional) | — |
| Ratings and red-team | A | I | R | — |
| User validation | R, A | I | — | R |
| Launch decision | R | A | C | — |

## 5. Communication

| Audience | What | When |
| --- | --- | --- |
| Sponsor | Weekly status report (`status/`) | 27 Nov, 4 Dec, 13 Dec (Phase 2), 18 Dec, 24 Dec, 29 Dec (final) |
| Sponsor | Gate reviews | 20 Nov (Gate 0), 18 Dec (checkpoint), 26 Dec (launch review), 29 Dec (Gate 1) |
| Raters, testers | Guides, tasks, thanks | Phases 1, 4, 6 |
| Public | Release notes, article | 27–29 Dec |

## 6. Budget

Prices checked Nov 2026 at $1 ≈ £0.76; RunPod about $0.34/h (Community Cloud) to $0.89/h (Secure Cloud).

| Item | Assumption | Lean £ | Standard £ | Actual £ |
| --- | --- | --- | --- | --- |
| GPU: training | 50–70 GPU h | 13 | 47 | |
| GPU: drafting with Apache 2.0 model | 8–15 GPU h | 2 | 10 | |
| GPU: baselines and red-team runs | 8–20 GPU h | 2 | 14 | ~3 (Phase 2 baseline, $4 RunPod) |
| GPU: serving benchmarks | 5–15 GPU h | 1 | 10 | |
| Frontier API (baseline only) | Never used to create training data | 10 | 30 | |
| Storage | 2 months | 5 | 15 | |
| Hugging Face PRO (demo GPU quota) | $9/month × 2 | 0 | 14 | |
| Contingency 20% | | 7 | 28 | |
| **Total** | | **40** | **168** | **~3 to date (16 Dec)** |

Cap £170. Spending controls: hard limit on the GPU account; test on tiny models first; stop pods and delete volumes after runs.

## 7. Gates and change control

| Gate | Date | Question | Decisions |
| --- | --- | --- | --- |
| Gate 0 | 20 Nov | PRD and charter approved; tooling and time ready? | Start / start with changes / wait |
| Checkpoint | 18 Dec | 1,000+ pairs and base model chosen? | Continue / apply cut order |
| Launch review | 26 Dec | Launch checklist complete? | Release / fix and release by 27 Dec / hold |
| Gate 1 | 29 Dec | Close-out complete and approved? | Close |

**Cut order if time runs short:** demo extras → serving extras → summarisation task → Afghan Instruct above 1,000 pairs. Evaluation, safety and the launch checklist are never cut.

**Change control:** any change to scope, budget above £170, a phase more than 2 days late, or the base model → change request in `changes/`, approved by the sponsor, logged in `registers/decisions.csv`.

## 8. Approval

| Role | Name | Decision | Date | Reference |
| --- | --- | --- | --- | --- |
| Sponsor | AAII | Approved | 2026-11-20 | Written approval; DEC-011 |
| Project lead | Fraidoon Omarzai | Submitted | 2026-11-17 | |

## Change log

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| 1.0 | 2026-11-17 | Fraidoon Omarzai | First version |
| 1.1 | 2026-11-18 | Fraidoon Omarzai | Project renamed to Dari-Pashto-LLM-v0.1 (GitHub repo name) |
| 1.2 | 2026-11-20 | Fraidoon Omarzai | Approved by AAII (sponsor) at Gate 0 (DEC-011); status Draft → Approved; document now frozen |
| 1.3 | 2026-11-20 | Fraidoon Omarzai | Filled in second-rater names in §4 and sponsor in §8 (planned blanks, no scope change; DEC-012) |
| 1.4 | 2026-12-12 | Fraidoon Omarzai | Scope: two base model candidates, one released (CR-001, ADR-001, DEC-017) |
| 1.5 | 2026-12-12 | Fraidoon Omarzai | §4: sponsor named as Fraidoon Omarzai, co-founder of AAII (DEC-018) |
| 1.6 | 2026-12-13 | Fraidoon Omarzai | New schedule: release 27 Dec, close 29 Dec; summary, objectives 3–7, phases, communication and gates updated (CR-002, DEC-020). Objective 2: base model decision (CR-001) |
| 1.7 | 2026-12-16 | Fraidoon Omarzai | §6: actual spend to date, about £3 for the Phase 2 baseline GPU (planned blank, no budget change) |
