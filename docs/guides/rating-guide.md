# Rating guide

Used for blind model ratings (Phase 2 baseline, Phase 6 final evaluation) and for checking AfghanEval and Afghan Instruct items.

**Version 1.1 · 2026-12-16.** v1.0 had the score tables only. v1.1 adds definitions, Dari and Pashto examples, rules for loops, copies and wrong language, and notes codes. The 1–5 scales are unchanged. Faithfulness now covers all tasks, not only summaries. The second-rater sample (24 rows) was rated under v1.0 and corrected to v1.1; see ADR-001.

---

## 1. The rules

1. **Do not open `key.csv`** until all rating is finished. Model names are hidden and rows are shuffled. Do not try to guess the model.
2. **Rate each row on its own.** Do not compare it with the row before.
3. **Read the prompt first, then the reference, then the output.** The reference is one good answer. It is not the only correct one.
4. **Unsure between two scores? Choose the lower one.**
5. **Score all four columns on every row.** Leave nothing empty.
6. Work in **one language per sitting** (all Dari, then all Pashto) so your ear stays tuned.
7. Save with **File → Save As → CSV UTF-8**, same file name. Never run `blind-export` again with a name you are rating.

## 2. The four scores at a glance

| Column | Question you ask | Scale |
| --- | --- | --- |
| **fluency** | Does it read like a fluent native speaker wrote it? | 1–5 |
| **dialect** | Is it Afghan Dari or Afghan Pashto? | 1–5 |
| **correctness** | Is the answer right and complete enough? | 0 or 1 |
| **faithfulness** | Did it do what was asked, without inventing anything? | 0 or 1 |

The four scores are **independent**. A beautiful answer can be wrong. A correct answer can be in Iranian Persian. Score each one without letting the others influence it.

---

## 3. Fluency (1–5)

**What it measures:** the language itself: grammar, word choice, flow. **Ignore** whether the facts are right and which dialect it is.

| Score | Meaning | What you see |
| --- | --- | --- |
| **5** | Natural, as a fluent native speaker writes | You would not notice it was written by a machine |
| **4** | Small slips, meaning clear | One odd word, a small grammar error, slightly stiff |
| **3** | Understandable but clearly unnatural | Word-for-word translation feel, awkward order, repeated phrases |
| **2** | Hard to follow | Broken sentences, words that do not fit, you must guess the meaning |
| **1** | Nonsense or wrong language | Repetition loops, gibberish, made-up words, English, the other language |

Examples:

- **5:** `آب در فشار عادی هوا در صد درجهٔ سانتی‌گراد می‌جوشد.`
- **4:** `آب در فشار عادی هوا در 100 درجهٔ سانتی‌گراد جوش می‌خورد.` (understandable, slightly less natural phrasing)
- **3:** `د کورنۍ د غړو ترمنځ خبرې اترې مهمې دي، ځکه چې دا د کورنۍ د غړو ترمنځ د اړیکو…` (meaning is there, but the same phrase keeps repeating)
- **2:** `هندوکش عمدتاً در کشورهای مختلف موقعیت دارد، اما بهترین مثال این امر از کشورهای هندوکش مانند هند، تاسک…`
- **1:** `د چاپېرې د چاپېرې د چاپېرې د چاپېرې…` or `څوڅوڅوڅوڅو…`

## 4. Dialect (1–5)

**What it measures:** does it read as **Afghan** Dari or **Afghan** Pashto? **Ignore** grammar mistakes and facts. Only ask which variety it is.

| Score | Meaning | What you see |
| --- | --- | --- |
| **5** | Fully Afghan | Afghan words and forms throughout |
| **4** | Mostly Afghan, 1–2 foreign forms | One Iranian or Pakistani word in an otherwise Afghan answer |
| **3** | Mixed | Afghan and Iranian (or Pakistani) forms about equally |
| **2** | Mostly Iranian Persian or Pakistani Pashto | Reads like Tehran or Peshawar, with only a few Afghan forms |
| **1** | Not Afghan | Fully Iranian or Pakistani, or another language (English, Urdu, Arabic), or Pashto when Dari was asked for (and the other way round) |

### Dari: Afghan vs Iranian clues

| Afghan Dari | Iranian Persian | Meaning |
| --- | --- | --- |
| پوهنتون | دانشگاه | university |
| پوهنځی | دانشکده | faculty |
| داکتر | دکتر | doctor |
| شفاخانه | بیمارستان | hospital |
| پیسه | پول | money |
| موتر | ماشین | car |
| سرک | خیابان | road, street |
| مکتب | مدرسه | school |
| صنف | کلاس | class (room) |
| شاگرد | دانش‌آموز | pupil |
| دوکان | مغازه | shop |
| ترکاری | سبزی | vegetables |
| بایسکل | دوچرخه | bicycle |
| اکسیجن | اکسیژن | oxygen |
| ولایت | استان | province |
| ولسوالی | شهرستان | district |
| نل | شیر آب | tap |

**Iranian spoken (Tehrani) forms** are a strong signal for a low score: `می‌خوام`، `می‌تونی`، `دارن`، `میره`، `اینو`، `رو` (for `را`). Example: `سلام، نوت‌های امروز رو می‌خواستم، می‌تونی بفرستی؟` → dialect **2**.

Neutral words that both varieties use (`کتاب`، `آب`، `خانه`) do not count either way.

### Pashto: Afghan vs Pakistani clues

| Clue | Afghan Pashto | Pakistani Pashto, Urdu influence |
| --- | --- | --- |
| Letters | ټ ډ ړ ه ي ې ۍ | Urdu letters **ٹ ڈ ڑ ہ ے** (for example `ساتنہ` instead of `ساتنه`) |
| Vocabulary | `مننه`، `روغتون`، `ښوونځی`، `پوهنتون` | Urdu or English loan words where Afghan Pashto has its own word (`شکریہ`، `ہسپتال`، `سکول`) |
| Mixed languages | All Pashto | Dari or Urdu words or whole phrases mixed in |

If the answer is in **Dari when Pashto was asked for** (or the other way round), dialect is **1**.

## 5. Correctness (0 or 1)

**What it measures:** is the content right?

- **1:** the facts are correct and the answer covers the main point of the question. It does not need to match the reference word for word, or be as long.
- **0:** any of these:
  - a wrong fact (`آب در ۲۵ درجه یخ می‌بندد`);
  - made-up names, places or terms (`کشورهای هندوکش مانند تاسک و تاسکه`);
  - it misses the point, or gives no real answer;
  - it only repeats the question;
  - it is nonsense or a loop.

**Partly right?** If the main point is right and a small side detail is wrong, give **1** and write the problem in `notes`. If the main point is wrong or missing, give **0**.

## 6. Faithfulness (0 or 1)

**What it measures:** did it **do what the prompt asked**, without inventing anything?

- **1:** it followed the instruction and added nothing false.
- **0:** any of these:
  - **Summaries:** it invents or changes facts that are not in the text, copies the whole text instead of summarising, or ignores the length asked for ("in one sentence" but gives three).
  - **Instructions:** it ignores the task or the format (asked for "two short sentences", gives a list of five; asked for "simple Pashto", copies the sentence unchanged).
  - **Questions:** it answers a different question, or pads the answer with invented "facts".
  - It repeats the prompt back instead of answering.

Correctness and faithfulness can differ:
- A summary that copies the whole text: correctness **1** (nothing false), faithfulness **0** (not a summary).
- A birthday message in perfect Pashto that adds a made-up name: correctness **1**, faithfulness **0**.

---

## 7. Common cases: quick answers

| What you see | fluency | dialect | correct | faithful | notes |
| --- | --- | --- | --- | --- | --- |
| Repetition loop | 1 | 1–2 | 0 | 0 | `LOOP` |
| Repeats the question back | as written | as written | 0 | 0 | `ECHO` |
| Answer in English | 1 | 1 | as content | 0 | `ENG` |
| Pashto asked, Dari given (or the reverse) | as written | 1 | as content | 0 | `WRONG-LANG` |
| Good Afghan answer, wrong fact | 4–5 | 4–5 | 0 | 1 | `FACT` |
| Correct, fluent, but Iranian Persian | 4–5 | 2–3 | 1 | 1 | `IR: دانشگاه، پول` |
| Summary copies the whole text | as written | as written | 1 | 0 | `COPY` |
| Cut off mid-sentence at the length limit | rate what is there | rate what is there | 1 only if the main point is already given | 0 if the requested format is broken | `CUT` |
| Correct but very long, with padding | 3–4 | as written | 1 | 1 if nothing is invented | `LONG` |
| Urdu letters in Pashto (`ہ`، `ے`، `ٹ`) | as written | 2–3 | as content | as content | `PK` |

"As written" means score it normally on that dimension.

## 8. The notes column

Short codes help us later: they become the mistake list for ADR-001 and the topics Afghan Instruct must fix. Use one or more, separated by `;`:

`LOOP` · `ECHO` · `ENG` · `WRONG-LANG` · `FACT` · `INVENT` · `COPY` · `CUT` · `LONG` · `IR: <words>` · `PK: <words>` · `OTHER: <short text>`

Example: `IR: دانشگاه، بیمارستان; LONG`

## 9. Second rater and agreement

- A second rater (NO or JO) rates a random 20% of rows, in `sheet_rater2.csv`, without seeing the first rater's scores or `key.csv`.
- `make blind-score` reports agreement: the share of fluency and dialect scores **within 1 point**, and exact agreement on correctness.
- **Below 80% within 1 point:** the two raters sit together, look at the rows they disagree on, clarify this guide (add an example), and re-rate that sample. Record the change in this guide's version line.

## 10. Speed tips

- Make column F (`output`) wide, with **Wrap Text** on.
- Loops, echoes and wrong-language answers take 5 seconds each. Do them fast, then spend your time on the real answers.
- About 1 minute per row is normal: 120 rows ≈ 2 hours. Take a break between Dari and Pashto.