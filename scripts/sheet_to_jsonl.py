"""Convert the AfghanEval master sheet into dev.jsonl and test.jsonl.

Write items in a spreadsheet (Excel, Google Sheets or LibreOffice) with these columns:
    id, lang, task, input, reference, author, checker, split, notes
`id` and `split` may be left empty: this script fills them and writes them back into the
master sheet, so they never change afterwards.

    uv run python scripts/sheet_to_jsonl.py datasets/afghaneval/private/master.csv

- lang: prs_AF / pbt_AF (also accepts prs, pbt, dari, pashto)
- task: qa / instruct / summarise / translate_en_xx / translate_xx_en
- split: dev or test. Empty rows get a stratified 70/30 split (per language and task, fixed seed).
- optional: dimension (understanding, generation, translation, authenticity, culture, safety)
  and difficulty (easy, medium, hard). Any other extra columns are kept untouched.

The master sheet holds the hidden test items, so keep it in datasets/afghaneval/private/
(git-ignored) and back it up privately. Only dev.jsonl is public.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "datasets" / "afghaneval"
FIELDS = ("id", "lang", "task", "input", "reference", "author", "checker", "split", "notes")
# Optional columns, ready for AfghanEval v1.0. Leave empty in v0.1 if you like.
OPTIONAL = ("dimension", "difficulty")
DIMENSIONS = {"understanding", "generation", "translation", "authenticity", "culture", "safety"}
DIFFICULTIES = {"easy", "medium", "hard"}
LANG_ALIASES = {"prs_af": "prs_AF", "prs": "prs_AF", "dari": "prs_AF",
                "pbt_af": "pbt_AF", "pbt": "pbt_AF", "pashto": "pbt_AF"}
TASK_CODES = {"qa": "QA", "instruct": "INS", "summarise": "SUM",
              "translate_en_xx": "TEX", "translate_xx_en": "TXE"}
TARGETS = {"qa": 30, "instruct": 25, "summarise": 15, "translate_en_xx": 15, "translate_xx_en": 15}
TEST_SHARE = 0.30


def read_sheet(path: Path) -> list[dict]:
    if path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook

        ws = load_workbook(path, read_only=True).active
        rows = list(ws.iter_rows(values_only=True))
        header = [str(h).strip() if h else "" for h in rows[0]]
        return [{h: ("" if v is None else str(v)) for h, v in zip(header, r, strict=False)} for r in rows[1:]
                if any(v not in (None, "") for v in r)]
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f) if any((v or "").strip() for v in r.values())]


def write_sheet(path: Path, rows: list[dict], columns: list[str]) -> None:
    """Write back every column the sheet had (never drops your extra columns)."""
    out = path if path.suffix.lower() == ".csv" else path.with_suffix(".csv")
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    if out != path:
        print(f"Note: wrote ids and splits to {out} (the .xlsx was not modified).")


def normalise(rows: list[dict]) -> list[str]:
    errors = []
    for n, r in enumerate(rows, 2):
        for k in FIELDS:
            r[k] = (r.get(k) or "").strip()
        r["lang"] = LANG_ALIASES.get(r["lang"].lower(), r["lang"])
        r["task"] = r["task"].lower()
        r["split"] = r["split"].lower()
        if r["lang"] not in ("prs_AF", "pbt_AF"):
            errors.append(f"row {n}: lang '{r['lang']}' is not prs_AF or pbt_AF")
        if r["task"] not in TASK_CODES:
            errors.append(f"row {n}: task '{r['task']}' is not one of {sorted(TASK_CODES)}")
        if not r["input"] or not r["reference"]:
            errors.append(f"row {n}: input and reference must not be empty")
        if not r["author"]:
            errors.append(f"row {n}: author is empty")
        if r["split"] not in ("", "dev", "test"):
            errors.append(f"row {n}: split must be dev, test or empty")
        dim = (r.get("dimension") or "").strip().lower()
        diff = (r.get("difficulty") or "").strip().lower()
        r["dimension"], r["difficulty"] = dim, diff
        if dim and dim not in DIMENSIONS:
            errors.append(f"row {n}: dimension '{dim}' is not one of {sorted(DIMENSIONS)}")
        if diff and diff not in DIFFICULTIES:
            errors.append(f"row {n}: difficulty '{diff}' is not one of {sorted(DIFFICULTIES)}")
    return errors


def assign_ids(rows: list[dict]) -> None:
    used = {r["id"] for r in rows if r["id"]}
    counters = Counter()
    for r in rows:
        if r["id"]:
            continue
        prefix = f"AE-{r['lang'][:3].upper()}-{TASK_CODES[r['task']]}"
        while True:
            counters[prefix] += 1
            candidate = f"{prefix}-{counters[prefix]:04d}"
            if candidate not in used:
                break
        r["id"] = candidate
        used.add(candidate)


def assign_splits(rows: list[dict], seed: int) -> None:
    groups = defaultdict(list)
    for r in rows:
        groups[(r["lang"], r["task"])].append(r)
    rng = random.Random(seed)
    for (_, _), items in sorted(groups.items()):
        have_test = sum(r["split"] == "test" for r in items)
        want_test = round(len(items) * TEST_SHARE)
        empty = [r for r in items if not r["split"]]
        rng.shuffle(empty)
        need = max(0, want_test - have_test)
        for i, r in enumerate(empty):
            r["split"] = "test" if i < need else "dev"


def to_record(r: dict) -> dict:
    rec = {"id": r["id"], "lang": r["lang"], "task": r["task"], "input": r["input"],
           "reference": r["reference"], "source": "project", "author": r["author"],
           "checker": r["checker"], "split": r["split"], "notes": r["notes"]}
    for k in OPTIONAL:
        if r.get(k):
            rec[k] = r[k]
    return rec


def report(rows: list[dict]) -> None:
    print("\nProgress against v0.1 targets (per language):")
    print(f"{'task':<17}{'prs_AF':>8}{'pbt_AF':>8}{'target':>8}")
    count = Counter((r["lang"], r["task"]) for r in rows)
    for task, target in TARGETS.items():
        print(f"{task:<17}{count[('prs_AF', task)]:>8}{count[('pbt_AF', task)]:>8}{target:>8}")
    total = Counter(r["lang"] for r in rows)
    print(f"{'total':<17}{total['prs_AF']:>8}{total['pbt_AF']:>8}{sum(TARGETS.values()):>8}")
    split = Counter(r["split"] for r in rows)
    checked = sum(bool(r["checker"]) for r in rows)
    print(f"\nSplit: dev {split['dev']}, test {split['test']}. Second-checked: {checked} "
          f"({100 * checked / max(1, len(rows)):.0f}%, target 20%).")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sheet", type=Path)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = ap.parse_args(argv)

    rows = read_sheet(args.sheet)
    original = list(rows[0].keys()) if rows else list(FIELDS)
    columns = [c for c in FIELDS] + [c for c in OPTIONAL if c in original or any(r.get(c) for r in rows)]
    columns += [c for c in original if c and c not in columns]
    errors = normalise(rows)
    if errors:
        print("\n".join(errors))
        return 1
    assign_ids(rows)
    assign_splits(rows, args.seed)
    write_sheet(args.sheet, rows, columns)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for split in ("dev", "test"):
        with (args.out_dir / f"{split}.jsonl").open("w", encoding="utf-8") as f:
            for r in rows:
                if r["split"] == split:
                    f.write(json.dumps(to_record(r), ensure_ascii=False) + "\n")
    report(rows)
    print(f"\nWrote {args.out_dir / 'dev.jsonl'} and {args.out_dir / 'test.jsonl'} (test is git-ignored).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
