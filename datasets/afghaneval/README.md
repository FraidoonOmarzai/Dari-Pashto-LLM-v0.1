---
license: cc-by-4.0
language: [prs, pbt]
pretty_name: AfghanEval
---

# AfghanEval v0.1 (datasheet)

## Motivation
No open benchmark measures Afghan Dari and Afghan Pashto specifically, including dialect.

## Composition
- Own items: [n] Dari, [n] Pashto across QA, instructions, summarisation and translation.
- Splits: `dev` (public), `test` (hidden, held by AAII to prevent contamination).
- Optional fields: `dimension` (understanding, generation, translation, authenticity, culture, safety) and `difficulty` (easy, medium, hard). Present only on items where they are filled in; optional in v0.1.
- FLORES+ (Dari, Pashto) and Belebele (Pashto) are loaded by script from their sources (CC BY-SA 4.0); not included here.

## Collection
Written by native speakers; 20% checked by a second rater; agreement: [x]%.

## Uses
Evaluating models for Afghan Dari and Pashto. Not for training.

## Limitations
_Fill in at release._
