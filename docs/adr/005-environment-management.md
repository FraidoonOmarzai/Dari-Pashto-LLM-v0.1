# ADR-005: Environment management with uv and exact pins

**Date:** 2026-11-18 · **Status:** Accepted · **Deciders:** Fraidoon Omarzai

## Context
The project must install the same way on a laptop, a rented Linux GPU and in a year's time. AI libraries change fast and break each other: vLLM 0.34.0 requires exactly torch 2.14.0 and transformers below 5.23; llmcompressor 0.15.0 needs a different compressed-tensors version than vLLM; COMET 2.2.7 needs numpy below 2, transformers below 5 and huggingface-hub below 1.0.

## Options
1. `requirements.txt` with loose versions: installs differently every month.
2. pip with a fully pinned requirements file per machine: works, but hand-maintained and per-platform.
3. uv with exact pins in `pyproject.toml`, a cross-platform `uv.lock`, and dependency groups.

## Decision
Option 3.
- Python 3.12 (`.python-version`).
- Every direct dependency pinned with `==`; every transitive dependency locked in `uv.lock` for Linux x86_64, macOS arm64 and Windows x86_64.
- Groups: core (default), `train`, `serve`, `quant`, `demo`, `dev`. `quant` and `serve` are declared as conflicting and are installed one at a time.
- COMET runs outside the project environment with `uvx --from unbabel-comet==2.2.7`.

## Consequences
- `uv sync --frozen` gives the same environment anywhere, now and later, as long as PyPI keeps the files (it does not delete releases).
- Upgrades are deliberate: `uv lock --upgrade-package <name>`, re-run tests and evaluation, commit both files, log a decision.
- vLLM and bitsandbytes need Linux with an NVIDIA GPU; macOS and Windows machines use the core, demo and dev groups.
