import csv
import json

from scripts.instruct_sheet_to_jsonl import main

COLS = ["lang", "category", "instruction", "input", "response", "origin", "author",
        "reviewed_by", "status", "notes"]


def write(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows([{c: r.get(c, "") for c in COLS} for r in rows])


def test_only_done_rows_exported_and_rules_enforced(tmp_path):
    sheet = tmp_path / "s.csv"
    write(sheet, [
        dict(lang="pbt_AF", category="education", instruction="لمر څه دی؟", response="لمر ستوری دی.",
             origin="drafted:Qwen/Qwen3-8B", author="FO", status="done"),
        dict(lang="pbt_AF", category="education", instruction="سپوږمۍ؟", response="x",
             origin="written", author="FO", status="draft"),
        dict(lang="prs_AF", category="safety", instruction="سوال", response="جواب",
             origin="drafted:gpt-4o", author="FO", status="done"),
        dict(lang="prs_AF", category="everyday", instruction="EXAMPLE: x", response="y",
             origin="written", author="FO", status="done"),
    ])
    out = tmp_path / "out"
    main([str(sheet), "--out-dir", str(out)])
    pbt = [json.loads(l) for l in (out / "pbt.jsonl").read_text(encoding="utf-8").splitlines()]
    prs = (out / "prs.jsonl").read_text(encoding="utf-8")
    assert len(pbt) == 1
    assert pbt[0]["id"] == "AI-PBT-00001"
    assert pbt[0]["origin"] == "drafted:Qwen/Qwen3-8B+corrected"
    assert pbt[0]["license"] == "CC-BY-4.0"
    assert prs == ""  # gpt origin and EXAMPLE row rejected
