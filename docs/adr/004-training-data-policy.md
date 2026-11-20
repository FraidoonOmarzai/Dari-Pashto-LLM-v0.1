# ADR-004: Training-data drafting policy

**Date:** 2026-11-17 · **Status:** Accepted · **Deciders:** Fraidoon Omarzai

## Context
Writing 1,000–2,000 pairs by hand is slow; drafting with a model then correcting is 3–4× faster. Some providers' terms forbid training other models on their outputs.

## Options
1. Write everything by hand: cleanest, slowest.
2. Draft with frontier APIs: fast, but breaks their terms and drifts toward Iranian Persian.
3. Draft with Apache 2.0 open models, then native-speaker correction.

## Decision
Option 3, plus hand-written pairs. Every item records its origin.

## Consequences
Legal to release; quality depends on correction, so drafts needing more than 50% rewriting are discarded.
