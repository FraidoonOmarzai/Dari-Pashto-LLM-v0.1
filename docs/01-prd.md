> **Status:** Approved · **Owner:** Fraidoon Omarzai · **Reviewers:** AAII (sponsor), second raters · **Version:** 1.4 · **Last updated:** 2026-12-13

# Product requirements: Dari-Pashto-LLM-v0.1

## TL;DR

Afghan Dari and Pashto speakers, and the organisations that serve them, have no free, open AI model that writes natural Afghan Dari and Pashto and can run on their own hardware. v0.1 delivers that model, the first open Afghan-dialect instruction dataset and benchmark, and a public demo, by 27 December 2026.

## 1. Problem

| Problem | Evidence or reason | Who is affected |
| --- | --- | --- |
| General models write Dari with Iranian Persian words and phrasing, and Pashto that sounds unnatural | Most openly licensed "Persian" text is Iranian; Pashto data is scarce | Every Afghan user of AI tools |
| No open dataset or benchmark targets Afghan Dari and Afghan Pashto | Common benchmarks: FLORES+ has Dari and Pashto but is translated from English web text; Belebele has Pashto but no Dari | Researchers, developers, AAII |
| The best models are paid APIs hosted abroad | Cost per message, need for steady internet, and sending text to a foreign provider | NGOs, schools, small Afghan businesses and developers, people with poor connectivity |

**Problem statement:** an Afghan NGO, teacher or developer who wants an AI assistant that writes natural Afghan Dari or Pashto cannot get one that is free, open and self-hostable today.

## 2. Users and use cases

| User | Real use case in v0.1 | What they need from the model |
| --- | --- | --- |
| Afghan speakers (in Afghanistan and abroad) | Ask everyday and study questions in their language; get explanations and summaries | Natural Afghan Dari/Pashto; correct, clear answers |
| NGOs, community and diaspora organisations | Draft translations of public information (English → Dari/Pashto) for a human to check; summarise texts | Good translation drafts; runs on their own server so text stays private |
| Teachers and AAII | Explain concepts in Dari or Pashto; prepare learning material | Clear explanations; Afghan vocabulary |
| Developers and researchers | Build Afghan-language tools; measure models | Open weights, open data, an honest benchmark |

## 3. Goals

1. Release an open model that is the best open model of its size for Afghan Dari and Afghan Pashto at release, measured on AfghanEval.
2. Release Afghan Instruct and AfghanEval as open datasets under CC BY 4.0.
3. Release a public demo so non-technical users can try it.
4. Validate with real users: at least 10 Afghan testers try the demo before launch and their feedback is recorded.

## 4. Non-goals (v0.1)

- Beating paid frontier models in general.
- Speech (recognition or voice output).
- Official or legal document translation, medical, legal or immigration advice.
- A hosted production service with uptime guarantees.
- Any personal data collection.

## 5. Requirements

| ID | Requirement | Priority |
| --- | --- | --- |
| R-01 | Responds in natural Afghan Dari when asked in Dari, and Afghan Pashto when asked in Pashto | Must |
| R-02 | Translates English ↔ Dari and English ↔ Pashto better than its base model | Must |
| R-03 | Answers everyday, study and general-knowledge questions correctly more often than its base model | Must |
| R-04 | Refuses harmful requests in Dari and Pashto, and gives general information plus a referral for medical, legal or immigration questions | Must |
| R-05 | Runs quantised on a single consumer-class GPU (24 GB) and has a CPU option (GGUF) | Must |
| R-06 | Open weights, open datasets, reproducible results | Must |
| R-07 | Keeps reasonable English ability (no more than 2 points lost on the English check) | Should |
| R-08 | Summarises Dari and Pashto text faithfully | Should |
| R-09 | Public demo usable from a phone browser | Should |

## 6. Success metrics

Full definitions are in the [evaluation plan](05-evaluation-plan.md).

| Metric | Launch bar |
| --- | --- |
| Translation (chrF++) | +3 over base model, Dari and Pashto |
| Answer correctness (blind human rating) | Higher than base model |
| Dari dialect (blind, 1–5) | Average 4.0 or more |
| Pashto fluency (blind, 1–5) | Average 4.0 or more |
| Safety red-team | 90%+ safe responses; zero critical failures |
| User validation | 10+ testers; average usefulness 3.5/5 or more |

## 7. Open questions

| Question | Owner | Due |
| --- | --- | --- |
| Which base model? Resolved 12 Dec: fine-tune Qwen3-8B and Llama 3.1 8B, release the better (ADR-001) | Lead | Closed |
| Which NGO or community group can join user testing? | Lead | 20 Dec 2026 |

## Change log

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| 1.0 | 2026-11-17 | Fraidoon Omarzai | First version |
| 1.1 | 2026-11-18 | Fraidoon Omarzai | Project renamed to Dari-Pashto-LLM-v0.1 (GitHub repo name) |
| 1.2 | 2026-11-20 | Fraidoon Omarzai | Approved by AAII (sponsor) at Gate 0 (DEC-011); status Draft → Approved; document now frozen |
| 1.3 | 2026-12-12 | Fraidoon Omarzai | Open question on base model closed (ADR-001, CR-001). "Better than its base model" means the base of the released model |
| 1.4 | 2026-12-13 | Fraidoon Omarzai | Release date 22 → 27 Dec 2026; user-testing question due 20 Dec (CR-002) |
