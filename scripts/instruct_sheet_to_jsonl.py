"""Afghan Instruct master sheet (CSV) -> datasets/afghan-instruct/prs.jsonl and pbt.jsonl.

Run:  uv run python scripts/instruct_sheet_to_jsonl.py datasets/afghan-instruct/private/instruct_master.csv

Sheet columns (one row per item):
  lang          prs_AF or pbt_AF
  category      everyday, education, technology, health_info, work_money,
                culture, writing, translation, safety
  instruction   the request, in Dari or Pashto (or English for translation items)
  input         optional extra text (for example the text to summarise); may be empty
  response      the answer, in natural Afghan Dari or Afghan Pashto
  origin        written | drafted:Qwen/Qwen3-8B | translated:<source>:<id>
  author        initials of the person who wrote or corrected it
  reviewed_by   initials of the second checker (optional; 10% target)
  status        draft | done | drop      (only "done" rows are exported)
  notes         anything (not exported)

Rules this script enforces:
  * only status == done rows are exported; draft and drop rows are skipped
  * drafted rows marked done get origin "drafted:<model>+corrected"
  * origins from GPT, OpenAI, Gemini, Claude or Llama are rejected (ADR-004)
  * exact duplicate instructions (per language) are dropped, with a warning
  * ids are stable: AI-PRS-00001, AI-PBT-00001, ... in sheet order
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "datasets" / "afghan-instruct"
LANGS = {"prs_AF": "PRS", "pbt_AF": "PBT"}
CATEGORIES = ("everyday", "education", "technology", "health_info", "work_money",
              "culture", "writing", "translation", "safety")
# Target share of each category (docs/04-data-plan.md section 2)
SHARE = {"everyday": .15, "education": .15, "technology": .10, "health_info": .10,
         "work_money": .10, "culture": .10, "writing": .10, "translation": .10, "safety": .10}
BANNED = ("gpt", "openai", "gemini", "claude", "llama")
REQUIRED = ("lang", "category", "instruction", "response", "origin", "author", "status")


def norm(text: str) -> str:
    text = unicodedata.normalize("NFC", text or "").replace("\r\n", "\n")
    return "\n".join(line.rstrip() for line in text.strip().split("\n"))


def read_sheet(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = [{(k or "").strip().lower(): (v or "") for k, v in r.items()} for r in csv.DictReader(f)]
    if not rows:
        sys.exit(f"{path} has no rows")
    missing = set(REQUIRED) - set(rows[0])
    if missing:
        sys.exit(f"{path} is missing columns: {sorted(missing)}")
    return rows


def convert(rows: list[dict]) -> tuple[dict[str, list[dict]], list[str], Counter]:
    out: dict[str, list[dict]] = {lang: [] for lang in LANGS}
    problems: list[str] = []
    skipped: Counter = Counter()
    seen: dict[str, set[str]] = {lang: set() for lang in LANGS}
    for n, r in enumerate(rows, start=2):  # row 1 is the header
        status = r.get("status", "").strip().lower()
        if status != "done":
            skipped[status or "empty status"] += 1
            continue
        lang, cat = r["lang"].strip(), r["category"].strip().lower()
        instruction, response = norm(r["instruction"]), norm(r["response"])
        origin = r["origin"].strip()
        errors = []
        if lang not in LANGS:
            errors.append(f"lang must be prs_AF or pbt_AF (got {lang!r})")
        if cat not in CATEGORIES:
            errors.append(f"category must be one of {', '.join(CATEGORIES)} (got {cat!r})")
        if not instruction or not response:
            errors.append("instruction and response must not be empty")
        if "EXAMPLE" in instruction or "EXAMPLE" in response:
            errors.append("still contains the EXAMPLE placeholder")
        if not origin:
            errors.append("origin is empty")
        if any(b in origin.lower() for b in BANNED):
            errors.append(f"origin {origin!r} uses a model whose terms forbid training use (ADR-004)")
        if not r["author"].strip():
            errors.append("author is empty")
        if errors:
            problems += [f"row {n}: {e}" for e in errors]
            continue
        key = instruction.casefold()
        if key in seen[lang]:
            problems.append(f"row {n}: duplicate instruction in {lang}, skipped")
            continue
        seen[lang].add(key)
        if origin.startswith("drafted:") and not origin.endswith("+corrected"):
            origin += "+corrected"
        out[lang].append({
            "id": f"AI-{LANGS[lang]}-{len(out[lang]) + 1:05d}",
            "lang": lang, "category": cat, "instruction": instruction,
            "input": norm(r.get("input", "")), "response": response, "origin": origin,
            "author": r["author"].strip(), "reviewed_by": r.get("reviewed_by", "").strip(),
            "license": "CC-BY-4.0",
        })
    return out, problems, skipped


def report(out: dict[str, list[dict]], target: int) -> None:
    total = sum(len(v) for v in out.values())
    print(f"\nExported {total} items (target {target}, minimum 600):")
    for lang, items in out.items():
        print(f"  {lang}: {len(items)}  (Pashto should be at least half)" if lang == "pbt_AF"
              else f"  {lang}: {len(items)}")
    print(f"\n{'category':12s} {'prs_AF':>7s} {'pbt_AF':>7s} {'share':>6s} {'target':>7s}")
    for cat in CATEGORIES:
        a = sum(i["category"] == cat for i in out["prs_AF"])
        b = sum(i["category"] == cat for i in out["pbt_AF"])
        share = (a + b) / total if total else 0
        print(f"{cat:12s} {a:7d} {b:7d} {share:6.0%} {SHARE[cat]:7.0%}")
    reviewed = sum(bool(i["reviewed_by"]) for v in out.values() for i in v)
    drafted = sum(i["origin"].startswith("drafted:") for v in out.values() for i in v)
    print(f"\nSecond-checked: {reviewed} ({reviewed / total:.0%} of items; target 10%)" if total else "")
    print(f"Drafted then corrected: {drafted}; written by hand: {total - drafted}" if total else "")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sheet", type=Path)
    ap.add_argument("--target", type=int, default=1000)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = ap.parse_args(argv)

    out, problems, skipped = convert(read_sheet(args.sheet))
    if problems:
        print("Problems (these rows were NOT exported):")
        print("\n".join(f"  {p}" for p in problems))
    if skipped:
        print("Skipped (not done): " + ", ".join(f"{k} {v}" for k, v in skipped.items()))
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for lang, items in out.items():
        path = args.out_dir / f"{lang.split('_')[0]}.jsonl"
        with path.open("w", encoding="utf-8", newline="\n") as f:
            for item in items:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        print(f"Wrote {len(items)} items -> {path}")
    report(out, args.target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
