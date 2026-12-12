"""Score one model on AfghanEval, FLORES+, Belebele (Pashto) and the English check.

Examples
--------
Smoke test without a model:
    uv run python -m eval.run --backend echo --model echo --suites afghaneval,english --limit 5

Local Hugging Face model (needs `uv sync --group train`):
    uv run python -m eval.run --backend hf --model Qwen/Qwen3-0.6B --limit 20

OpenAI-compatible endpoint (vLLM or a provider):
    export EVAL_API_KEY=...
    uv run python -m eval.run --backend openai --base-url http://localhost:8001/v1 --model my-model

Outputs go to eval/outputs/<run-name>/ (git-ignored): outputs.jsonl, scores.json,
comet/*.txt (for `make comet`). Re-running with the same run name resumes where it stopped.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from eval import loaders, metrics, prompts
from eval.backends import MAX_NEW_TOKENS, TEMPERATURE, TOP_P, make_backend

OUT_ROOT = Path(__file__).resolve().parent / "outputs"
ALL_SUITES = ("afghaneval", "flores", "belebele", "english")


# ---------------------------------------------------------------- jobs
def build_jobs(suites, split, flores_limit, belebele_limit, limit):
    jobs = []
    if "afghaneval" in suites:
        items = loaders.load_afghaneval(split)
        for it in items[:limit] if limit else items:
            job = {
                "suite": "afghaneval", "id": it["id"], "lang": it["lang"], "task": it["task"],
                "prompt": prompts.afghaneval_prompt(it), "reference": it["reference"],
            }
            if it["task"] in prompts.TRANSLATION_TASKS:
                job["source"] = it["input"]
            jobs.append(job)
    if "flores" in suites:
        for lang in ("prs_AF", "pbt_AF"):
            pairs = loaders.load_flores_pairs(lang, flores_limit)
            pairs = pairs[:limit] if limit else pairs
            name = prompts.LANG_NAMES[lang]
            for p in pairs:
                jobs.append({
                    "suite": "flores", "id": p["id"] + "-en-xx", "lang": lang, "task": "translate_en_xx",
                    "prompt": prompts.translation_prompt(p["eng"], "English", name),
                    "reference": p["xx"], "source": p["eng"],
                })
                jobs.append({
                    "suite": "flores", "id": p["id"] + "-xx-en", "lang": lang, "task": "translate_xx_en",
                    "prompt": prompts.translation_prompt(p["xx"], name, "English"),
                    "reference": p["eng"], "source": p["xx"],
                })
    if "belebele" in suites:
        rows = loaders.load_belebele(belebele_limit)
        for r in rows[:limit] if limit else rows:
            jobs.append({
                "suite": "belebele", "id": r["id"], "lang": "pbt_AF", "task": "mc",
                "prompt": prompts.belebele_prompt(r), "reference": r["answer"],
            })
    if "english" in suites:
        items = loaders.load_english_check()
        for it in items[:limit] if limit else items:
            jobs.append({
                "suite": "english", "id": it["id"], "lang": "eng", "task": "qa",
                "prompt": prompts.english_check_prompt(it), "reference": it["answers"],
            })
    return jobs


# ---------------------------------------------------------------- scoring
def _nan_to_none(x):
    return None if isinstance(x, float) and math.isnan(x) else round(x, 2) if isinstance(x, float) else x


def score(records: list[dict]) -> dict:
    markers = {"prs_AF": metrics.load_markers(lang="prs"), "pbt_AF": metrics.load_markers(lang="pbt")}
    out: dict = {}
    groups = defaultdict(list)
    for r in records:
        groups[(r["suite"], r["lang"], r["task"])].append(r)

    for (suite, lang, task), rows in sorted(groups.items()):
        key = f"{suite}/{lang}/{task}"
        hyps = [r["output"] for r in rows]
        entry = {"n": len(rows)}
        if suite in ("afghaneval", "flores"):
            refs = [r["reference"] for r in rows]
            entry["chrf_pp"] = metrics.chrf_pp(hyps, refs)
            writes_target = lang in markers and task != "translate_xx_en"
            if writes_target and markers[lang]:
                entry["dialect_marker_rate"] = metrics.marker_rate(hyps, markers[lang])
        elif suite == "belebele":
            preds = [metrics.parse_choice(h) for h in hyps]
            entry["accuracy"] = metrics.accuracy(preds, [r["reference"] for r in rows])
        elif suite == "english":
            hits = [metrics.english_match(h, r["reference"]) for h, r in zip(hyps, rows, strict=True)]
            entry["accuracy"] = 100.0 * sum(hits) / len(hits)
        out[key] = {k: _nan_to_none(v) for k, v in entry.items()}
    return out


def write_comet_files(records: list[dict], folder: Path) -> None:
    """src/hyp/ref text files per translation direction, for `make comet`."""
    folder.mkdir(parents=True, exist_ok=True)
    by_dir = defaultdict(list)
    for r in records:
        if r["task"].startswith("translate") and "source" in r:
            by_dir[f"{r['suite']}_{r['lang']}_{r['task']}"].append(r)
    for name, rows in by_dir.items():
        for part, field in (("src", "source"), ("hyp", "output"), ("ref", "reference")):
            lines = [re.sub(r"\s+", " ", str(r[field])) for r in rows]
            (folder / f"{name}.{part}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- run
def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                              text=True, check=False).stdout.strip() or "unknown"
    except OSError:
        return "unknown"


def safe_name(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", text).strip("_")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--backend", choices=("hf", "openai", "echo"), default="hf")
    ap.add_argument("--base-url", help="OpenAI-compatible base URL, e.g. http://localhost:8001/v1")
    ap.add_argument("--api-key-env", default="EVAL_API_KEY", help="env var holding the API key")
    ap.add_argument("--disable-thinking", action="store_true", help="send enable_thinking=false (vLLM, Qwen3)")
    ap.add_argument("--no-sampling-params", action="store_true",
                    help="openai backend: do not send temperature/top_p (required by Claude 4.7+ and Claude 5)")
    ap.add_argument("--max-tokens", type=int, default=MAX_NEW_TOKENS,
                    help="openai backend: max output tokens (raise for APIs that think by default)")
    ap.add_argument("--split", choices=("dev", "test"), default="dev")
    ap.add_argument("--suites", default=",".join(ALL_SUITES))
    ap.add_argument("--flores-limit", type=int, default=200, help="sentence pairs per language (0 = all)")
    ap.add_argument("--belebele-limit", type=int, default=0, help="questions (0 = all 900)")
    ap.add_argument("--limit", type=int, default=0, help="max items per suite, for smoke tests")
    ap.add_argument("--run-name", help="default: <model>__<split>")
    ap.add_argument("--no-mlflow", action="store_true")
    args = ap.parse_args(argv)

    suites = [s.strip() for s in args.suites.split(",") if s.strip()]
    bad = set(suites) - set(ALL_SUITES)
    if bad:
        ap.error(f"unknown suites: {sorted(bad)}")
    if args.split == "test":
        print("WARNING: hidden test split. Use it once, on final candidates only.", file=sys.stderr)

    run_name = args.run_name or f"{safe_name(args.model)}__{args.split}"
    run_dir = OUT_ROOT / run_name
    run_dir.mkdir(parents=True, exist_ok=True)
    out_file = run_dir / "outputs.jsonl"

    jobs = build_jobs(suites, args.split, args.flores_limit or None, args.belebele_limit or None,
                      args.limit or None)
    done = {r["id"]: r for r in loaders.read_jsonl(out_file)}
    todo = [j for j in jobs if j["id"] not in done]
    print(f"{len(jobs)} items, {len(done)} already done, {len(todo)} to run -> {run_dir}")

    if todo:
        backend = make_backend(args.backend, args.model, args.base_url, args.api_key_env,
                               args.disable_thinking, send_sampling=not args.no_sampling_params,
                               max_tokens=args.max_tokens)
        with out_file.open("a", encoding="utf-8") as f:
            for n, job in enumerate(todo, 1):
                output = backend.generate(prompts.messages(job["prompt"]))
                record = {**job, "output": output, "model": args.model}
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
                f.flush()
                done[job["id"]] = record
                if n % 25 == 0 or n == len(todo):
                    print(f"  {n}/{len(todo)}")

    wanted = {j["id"] for j in jobs}
    records = [r for r in done.values() if r["id"] in wanted]
    scores = score(records)
    meta = {
        "model": args.model, "backend": args.backend, "split": args.split, "suites": suites,
        "temperature": None if args.no_sampling_params else TEMPERATURE,
        "top_p": None if args.no_sampling_params else TOP_P,
        "max_new_tokens": args.max_tokens if args.backend == "openai" else MAX_NEW_TOKENS,
        "system_prompt": prompts.SYSTEM_PROMPT, "git_commit": git_commit(),
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    (run_dir / "scores.json").write_text(json.dumps({"meta": meta, "scores": scores}, indent=2,
                                                    ensure_ascii=False), encoding="utf-8")
    write_comet_files(records, run_dir / "comet")

    print(json.dumps(scores, indent=2, ensure_ascii=False))

    if not args.no_mlflow:
        import mlflow

        mlflow.set_experiment("afghaneval")
        with mlflow.start_run(run_name=run_name):
            mlflow.log_params({k: str(v) for k, v in meta.items()})
            for key, entry in scores.items():
                for metric, value in entry.items():
                    if isinstance(value, (int, float)) and value is not None:
                        mlflow.log_metric(f"{key}/{metric}", float(value))
            mlflow.log_artifact(str(run_dir / "scores.json"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())