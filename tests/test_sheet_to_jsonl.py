import csv
import json

from scripts import sheet_to_jsonl as s2j


def _sheet(path, n_per_task=10):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=s2j.FIELDS)
        w.writeheader()
        for lang in ("dari", "pbt"):
            for task in s2j.TASK_CODES:
                for i in range(n_per_task):
                    w.writerow({"lang": lang, "task": task, "input": f"in {i}", "reference": f"ref {i}",
                                "author": "FO"})


def test_ids_and_stratified_split_are_written_back(tmp_path):
    sheet = tmp_path / "master.csv"
    _sheet(sheet)
    assert s2j.main([str(sheet), "--out-dir", str(tmp_path)]) == 0
    dev = [json.loads(x) for x in (tmp_path / "dev.jsonl").read_text(encoding="utf-8").splitlines()]
    test = [json.loads(x) for x in (tmp_path / "test.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(dev) + len(test) == 100
    assert len(test) == 30  # 3 of every 10 per language and task
    assert {r["lang"] for r in dev} == {"prs_AF", "pbt_AF"}
    rows = list(csv.DictReader(sheet.open(encoding="utf-8-sig")))
    assert all(r["id"].startswith("AE-") and r["split"] in ("dev", "test") for r in rows)

    # running again must not change ids or splits
    before = [(r["id"], r["split"]) for r in rows]
    s2j.main([str(sheet), "--out-dir", str(tmp_path)])
    after = [(r["id"], r["split"]) for r in csv.DictReader(sheet.open(encoding="utf-8-sig"))]
    assert before == after


def test_bad_rows_are_reported(tmp_path):
    sheet = tmp_path / "bad.csv"
    with sheet.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=s2j.FIELDS)
        w.writeheader()
        w.writerow({"lang": "farsi", "task": "qa", "input": "x", "reference": "", "author": ""})
    assert s2j.main([str(sheet), "--out-dir", str(tmp_path)]) == 1


def test_extra_and_optional_columns_are_kept(tmp_path):
    sheet = tmp_path / "m.csv"
    cols = [*s2j.FIELDS, "dimension", "difficulty", "my_comment"]
    with sheet.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerow({"lang": "prs_AF", "task": "qa", "input": "x", "reference": "y", "author": "FO",
                    "dimension": "Culture", "difficulty": "hard", "my_comment": "keep me"})
    assert s2j.main([str(sheet), "--out-dir", str(tmp_path)]) == 0
    row = next(csv.DictReader(sheet.open(encoding="utf-8-sig")))
    assert row["my_comment"] == "keep me" and row["dimension"] == "culture"
    rec = json.loads((tmp_path / ("dev.jsonl" if row["split"] == "dev" else "test.jsonl")).read_text(encoding="utf-8"))
    assert rec["dimension"] == "culture" and rec["difficulty"] == "hard"


def test_bad_dimension_is_reported(tmp_path):
    sheet = tmp_path / "m.csv"
    with sheet.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[*s2j.FIELDS, "dimension"])
        w.writeheader()
        w.writerow({"lang": "prs_AF", "task": "qa", "input": "x", "reference": "y", "author": "FO",
                    "dimension": "poetry"})
    assert s2j.main([str(sheet), "--out-dir", str(tmp_path)]) == 1
