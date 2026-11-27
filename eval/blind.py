"""Blind human rating: export shuffled sheets, then score them.

Export (same items for every model, model names hidden, rows shuffled):
    uv run python -m eval.blind export --runs eval/outputs/modelA__dev eval/outputs/modelB__dev \
        --per-lang 60 --name baseline

Creates eval/ratings/<name>/: sheet.csv (rater 1, all rows), sheet_rater2.csv (random 20%),
key.csv (which run (model) wrote which row; do not open until rating is finished).

Score after rating:
    uv run python -m eval.blind score --name baseline

Rating scale: docs/guides/rating-guide.md. fluency 1-5, dialect 1-5, correctness 0/1,
faithfulness 0/1 (summaries only).
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

from eval.loaders import read_jsonl
from eval.prompts import HUMAN_RATED_TASKS

RATINGS_ROOT = Path(__file__).resolve().parent / "ratings"
SCORE_FIELDS = ("fluency", "dialect", "correctness", "faithfulness")
SHEET_FIELDS = ("rating_id", "lang", "task", "prompt", "reference", "output", *SCORE_FIELDS, "notes")


def _write_csv(path: Path, fields, rows) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:  # utf-8-sig opens cleanly in Excel
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def _read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def export(run_dirs: list[Path], per_lang: int, name: str, seed: int, second_share: float) -> Path:
    rng = random.Random(seed)
    runs = {}
    for d in run_dirs:
        recs = [r for r in read_jsonl(d / "outputs.jsonl")
                if r["suite"] == "afghaneval" and r["task"] in HUMAN_RATED_TASKS]
        if not recs:
            raise SystemExit(f"No AfghanEval qa/instruct/summarise outputs in {d}")
        runs[d.name] = {r["id"]: r for r in recs}  # keyed by run folder, so the same model can appear twice

    common = set.intersection(*(set(v) for v in runs.values()))
    any_run = next(iter(runs.values()))
    chosen = []
    for lang in sorted({any_run[i]["lang"] for i in common}):
        ids = sorted(i for i in common if any_run[i]["lang"] == lang)
        rng.shuffle(ids)
        chosen += ids[:per_lang]

    rows, key = [], []
    for item_id in chosen:
        for model, recs in runs.items():
            r = recs[item_id]
            rows.append({"lang": r["lang"], "task": r["task"], "prompt": r["prompt"],
                         "reference": r["reference"], "output": r["output"],
                         **{f: "" for f in SCORE_FIELDS}, "notes": "", "_model": model, "_item": item_id})
    rng.shuffle(rows)
    for n, row in enumerate(rows, 1):
        row["rating_id"] = f"R{n:05d}"
        key.append({"rating_id": row["rating_id"], "model": row.pop("_model"), "item_id": row.pop("_item")})

    out = RATINGS_ROOT / name
    out.mkdir(parents=True, exist_ok=True)
    _write_csv(out / "sheet.csv", SHEET_FIELDS, rows)
    second = rng.sample(rows, max(1, round(len(rows) * second_share)))
    second.sort(key=lambda r: r["rating_id"])
    _write_csv(out / "sheet_rater2.csv", SHEET_FIELDS, second)
    _write_csv(out / "key.csv", ("rating_id", "model", "item_id"), key)
    print(f"{len(chosen)} items x {len(runs)} models = {len(rows)} rows -> {out}")
    print(f"Second rater: {len(second)} rows in sheet_rater2.csv")
    return out


def _num(value: str) -> float | None:
    value = (value or "").strip()
    try:
        return float(value)
    except ValueError:
        return None


def score(name: str) -> dict:
    folder = RATINGS_ROOT / name
    key = {r["rating_id"]: r for r in _read_csv(folder / "key.csv")}
    sheet = _read_csv(folder / "sheet.csv")
    agg = defaultdict(lambda: defaultdict(list))
    missing = 0
    for row in sheet:
        model = key[row["rating_id"]]["model"]
        group = (model, row["lang"])
        rated = False
        for field in SCORE_FIELDS:
            v = _num(row[field])
            if v is not None:
                agg[group][field].append(v)
                rated = True
        missing += not rated

    results = {}
    for (model, lang), fields in sorted(agg.items()):
        entry = {}
        for f, values in fields.items():
            mean = statistics.mean(values)
            entry[f] = round(mean * 100, 1) if f in ("correctness", "faithfulness") else round(mean, 2)
            entry[f"{f}_n"] = len(values)
        results[f"{model}/{lang}"] = entry

    agreement = {}
    second_path = folder / "sheet_rater2.csv"
    if second_path.exists():
        first = {r["rating_id"]: r for r in sheet}
        for field in ("fluency", "dialect", "correctness"):
            pairs = []
            for r2 in _read_csv(second_path):
                a, b = _num(first[r2["rating_id"]][field]), _num(r2[field])
                if a is not None and b is not None:
                    pairs.append((a, b))
            if pairs:
                tol = 0 if field == "correctness" else 1
                agreement[field] = {
                    "pairs": len(pairs),
                    "within_1" if tol else "exact": round(100 * sum(abs(a - b) <= tol for a, b in pairs) / len(pairs), 1),
                }

    report = {"results": results, "agreement": agreement, "unrated_rows": missing}
    (folder / "scores.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print("\nCorrectness and faithfulness are percentages; fluency and dialect are 1-5 averages.")
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export")
    e.add_argument("--runs", nargs="+", required=True, type=Path)
    e.add_argument("--per-lang", type=int, default=60)
    e.add_argument("--name", required=True)
    e.add_argument("--seed", type=int, default=42)
    e.add_argument("--second-share", type=float, default=0.2)
    s = sub.add_parser("score")
    s.add_argument("--name", required=True)
    args = ap.parse_args(argv)
    if args.cmd == "export":
        export(args.runs, args.per_lang, args.name, args.seed, args.second_share)
    else:
        score(args.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
