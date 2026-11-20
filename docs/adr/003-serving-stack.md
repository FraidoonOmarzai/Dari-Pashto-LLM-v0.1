# ADR-003: Serving stack: vLLM + FastAPI + Docker, plus GGUF

**Date:** 2026-11-17 · **Status:** Accepted · **Deciders:** Fraidoon Omarzai

## Context
Users include NGOs and developers who want to self-host, some without GPUs.

## Options
1. Hugging Face Transformers server: simple, slow.
2. vLLM: high throughput, OpenAI-compatible API, AWQ support.
3. llama.cpp / GGUF: runs on CPU and small machines.

## Decision
vLLM (AWQ) behind FastAPI in Docker for GPU users; GGUF for CPU users. Both evaluated.

## Consequences
Two artefacts to test, but covers both real hosting situations.
