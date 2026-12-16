# Phase 2 baseline findings: what we found, in simple terms

**Project:** Dari-Pashto-LLM-v0.1 (AAII) · **Phase:** 2, Baseline and model choice · **Runs:** 12 Dec 2026 · **Ratings:** 16 Dec 2026 · **Owner:** Fraidoon Omarzai
**Related:** [ADR-001](../adr/001-base-model.md) (decision), [status report 16 Dec](../status/2026-12-16.md), [rating guide v1.1](../guides/rating-guide.md)

> **In one sentence:** today's open AI models **understand** Dari and Pashto quite well, but they **cannot write** them well, especially Pashto. Llama 3.1 does better than Qwen3, but both have the gap this project exists to fix.

---

## 1. What we tested

Two free, open AI models of the same size:

| Model | Hugging Face ID | Licence |
| --- | --- | --- |
| Qwen3-8B | `Qwen/Qwen3-8B` | Apache 2.0 |
| Llama 3.1 8B Instruct | `meta-llama/Llama-3.1-8B-Instruct` | Llama 3.1 Community |

Both got exactly the same **1,942 tasks**:

| Test | Items | What it checks |
| --- | --- | --- |
| **AfghanEval** (our benchmark, dev split) | 142 | Our own Dari and Pashto questions, instructions, summaries and translations |
| **FLORES+** | 800 | Translating news sentences English ↔ Dari and English ↔ Pashto (200 per direction) |
| **Belebele** | 900 | Pashto reading comprehension, multiple choice (4 options) |
| **English check** | 100 | Simple English questions, to confirm the models and set-up work |

Then two native speakers read **120 answers** (30 per language per model), without knowing which model wrote them, and scored them by hand.

**Settings (same for both):** temperature 0.3, top-p 0.9, up to 512 new tokens, system prompt "Answer in the language of the question", served with vLLM on one rented GPU (RunPod, about $4 / £3 in total). Git commit `c77f8c0`.

---

## 2. The numbers, explained

### 2.1 chrF++: how close is the model's text to a correct human one? (0 to 100)

It compares the model's output with a correct human answer, letter by letter and word by word. **Higher is better.**

- **Under 20:** mostly wrong or broken
- **20–40:** some meaning, many mistakes
- **Over 50:** good

| Task (FLORES+) | Qwen | Llama | What it means |
| --- | --- | --- | --- |
| Dari → English | 55 | 54 | Both **understand** Dari well |
| Pashto → English | 42 | 50 | Both understand Pashto fairly well; Llama a bit more |
| English → Dari | **10** | **39** | Qwen **cannot write** Dari; Llama writes it moderately |
| English → Pashto | **8.5** | **22** | **Neither** writes Pashto well |

**Key point:** reading is fine, writing is hard, and Pashto is the hardest.

### 2.2 Belebele: does it understand Pashto? (accuracy %)

Each question has 4 answers, so random guessing scores **25%**.

| Qwen | Llama |
| --- | --- |
| 50% | 52% |

Both understand some Pashto, but far from fully.

### 2.3 English check (accuracy %)

| Qwen | Llama |
| --- | --- |
| 99% | 99% |

The models and the set-up work. The weak Dari and Pashto scores come from the **languages**, not from a broken system.

### 2.4 Repetition loops

A loop is when the model gets stuck repeating words, for example `د چاپېرې د چاپېرې د چاپېرې…`.

| Share of Dari and Pashto writing answers that loop | Qwen | Llama |
| --- | --- | --- |
| | **56%** (289 of 520) | 7% (37 of 520) |

This is the main reason Qwen's scores are so low. Even on sentences where Qwen did not loop, its Dari translation (21.5) was still far behind Llama's (39.6).

### 2.5 Human ratings: what native speakers think

Each answer was scored four ways (full rules in the [rating guide](../guides/rating-guide.md)):

- **Fluency (1–5):** does it read like a native speaker wrote it?
- **Dialect (1–5):** is it Afghan Dari or Afghan Pashto (not Iranian Persian, Pakistani Pashto or a mix)?
- **Correct (%):** is the answer right?
- **Did what was asked (%):** did it follow the instruction, without inventing things?

| | Fluency | Afghan dialect | Correct | Did what was asked |
| --- | --- | --- | --- | --- |
| Qwen, Dari | 4.33 | 4.17 | 80% | 80% |
| **Llama, Dari** | **4.50** | **4.47** | **90%** | **93%** |
| Qwen, Pashto | 2.13 | 2.03 | 27% | 23% |
| **Llama, Pashto** | **2.70** | **2.97** | **40%** | **30%** |

In simple terms:

- **Dari:** when asked a question in native Dari, both models give mostly good, fairly Afghan answers. Llama is right 9 times out of 10.
- **Pashto:** poor. The answers are hard to read, often not Afghan Pashto, and **wrong more than half the time**.

### 2.6 Rater agreement: can we trust the ratings?

A second native speaker independently rated 24 of the 120 rows (20%).

| | Agreement |
| --- | --- |
| Fluency, within 1 point | 91.7% |
| Dialect, within 1 point | 91.7% |
| Correctness, exact | 95.8% |

Above **80%** means two native speakers see the same thing, so **the ratings are reliable**. (The first rater used rating guide v1.1, the second rater v1.0.)

---

## 3. What we found

1. **Models understand more than they can write.** Reading Dari and Pashto is okay; writing them, especially when translating, is weak.
2. **Pashto is the biggest problem.** It is the weakest on every measure, for both models.
3. **Dari often comes out Iranian.** Llama writes fluent Persian, but often with Iranian words:

   | Model wrote (Iranian) | Afghan Dari | Meaning |
   | --- | --- | --- |
   | دانشگاه | پوهنتون | university |
   | دکتر | داکتر | doctor |
   | پول | پیسه | money |
   | پزشکی | طب | medicine |
   | دیابت | شکر | diabetes |
   | اطلاعات | معلومات | information |

   Some answers used Tehrani spoken style (`رو`، `می‌تونی`، `دارن`).
4. **Qwen mixes languages.** When asked for Dari, it put Pashto words into 140 of 260 Dari answers, and Cyrillic letters into 20.
5. **Llama is the stronger starting point.** Qwen has the simpler licence but loops badly. Decision (ADR-001): fine-tune **both** in Phase 4 and release the better one, using a rule fixed in advance.
6. **AfghanEval works.** Our benchmark and human ratings caught problems that ordinary scores miss: Iranian dialect, language mixing and loops. This is evidence for Paper 1.

## 4. What this means for the next phases

- **Afghan Instruct (Phase 3)** must teach the model to write **natural Afghan Pashto and Afghan Dari**:
  - at least **half the items in Pashto**;
  - Dari items that use Afghan words (`پوهنتون`، `داکتر`، `شفاخانه`، `پیسه`، `موتر`، `سرک`، `مکتب`);
  - short, complete answers, so the model learns to stop instead of looping.
- **Success at release (Phase 6):** the fine-tuned model should clearly beat these baseline numbers on the same tests, especially English → Pashto chrF++, Pashto fluency and correctness, and the Dari dialect rating.

## 5. Where the data is

| What | Where | In git? |
| --- | --- | --- |
| Model answers and automatic scores | `eval/outputs/base-qwen3-8b/`, `eval/outputs/base-llama31-8b/` | No (private backup) |
| Rating sheets, key and human scores | `eval/ratings/baseline/` | No (private backup) |
| Decision and full tables | `docs/adr/001-base-model.md` | Yes |
| This summary | `docs/reports/phase2-baseline-findings.md` | Yes |
