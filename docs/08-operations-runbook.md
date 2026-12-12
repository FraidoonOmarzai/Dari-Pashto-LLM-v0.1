> **Status:** Draft · **Owner:** Fraidoon Omarzai · **Reviewers:** — · **Version:** 1.2 · **Last updated:** 2026-12-13

# Operations runbook: Dari-Pashto-LLM-v0.1

## What runs in public

| Service | Where | Cost | Owner |
| --- | --- | --- | --- |
| Model weights (full, AWQ, GGUF) | Hugging Face (AAII organisation) | Free | Lead |
| Datasets | Hugging Face | Free | Lead |
| Demo | Hugging Face Space (Gradio, ZeroGPU) | Free within quota; PRO $9/month | Lead |
| Code and docs | GitHub | Free | Lead |

There is no public paid API in v0.1. The vLLM + FastAPI Docker image is published so others can self-host.

## Routine

| When | Task |
| --- | --- |
| Weekly (until 29 Dec) | Check GitHub issues and demo feedback; reply within 7 days |
| Weekly | Check GPU account: no running pods, spend vs budget |
| At every release | Update CHANGELOG, model card, README results |

## Incidents

| Severity | Example | Action | Time |
| --- | --- | --- | --- |
| Critical | Demo gives dangerous instructions; personal data found in a dataset | Pause the Space (Settings → Pause); hide affected dataset rows; post a notice | Within 24 h |
| High | Systematic wrong or biased outputs in a category | Add to known limitations; label the issue | Within 7 days |
| Low | Typos, small bugs | Label and batch | Next update |

Every critical incident gets a short post-mortem in `docs/status/` (what happened, impact, fix, prevention).

## Self-hosting quick start (for others)

```bash
docker run --gpus all -p 8000:8000 ghcr.io/fraidoonomarzai/dari-pashto-llm-v0.1:v0.1.0
curl http://localhost:8000/v1/chat/completions -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"سلام، چطور هستی؟"}]}'
```

## Change log

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| 1.0 | 2026-11-17 | Fraidoon Omarzai | First version |
| 1.1 | 2026-11-18 | Fraidoon Omarzai | Project and image renamed to match GitHub repo Dari-Pashto-LLM-v0.1 |
| 1.2 | 2026-12-13 | Fraidoon Omarzai | Weekly routine runs until close-out on 29 Dec (CR-002) |
