# ADR-002: Fine-tuning method: QLoRA

**Date:** 2026-11-17 · **Status:** Accepted · **Deciders:** Fraidoon Omarzai

## Context
One rented 24–48 GB GPU, £170 budget, 5.5 weeks.

## Options
1. Full fine-tune: best ceiling; needs multiple large GPUs; too costly.
2. LoRA in 16-bit: good; needs more memory than a 24 GB card for 8B.
3. QLoRA (4-bit base + LoRA adapters): fits one 24 GB GPU; small quality cost.

## Decision
QLoRA with PEFT + TRL, 4-bit NF4 base, LoRA on attention and MLP projections.

## Consequences
Cheap and reproducible on one GPU. Adapters are merged before quantising for serving.
