import csv
import json

from eval import blind


def _run(folder, model, items):
    folder.mkdir(parents=True)
    with (folder / "outputs.jsonl").open("w", encoding="utf-8") as f:
        for i in items:
            f.write(json.dumps({"suite": "afghaneval", "id": i, "lang": "prs_AF", "task": "qa",
                                "prompt": "p", "reference": "r", "output": f"{model}-{i}",
                                "model": model}) + "\n")


def test_export_hides_models_and_score_unblinds(tmp_path, monkeypatch):
    monkeypatch.setattr(blind, "RATINGS_ROOT", tmp_path / "ratings")
    items = [f"I{n}" for n in range(10)]
    _run(tmp_path / "a", "model-a", items)
    _run(tmp_path / "b", "model-b", items)
    out = blind.export([tmp_path / "a", tmp_path / "b"], per_lang=5, name="t", seed=1, second_share=0.2)

    with (out / "sheet.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 10
    assert "model" not in rows[0]
    key = {r["rating_id"]: r["model"] for r in csv.DictReader((out / "key.csv").open(encoding="utf-8-sig"))}
    for r in rows:  # run a always rated 5/correct, run b 2/wrong
        good = key[r["rating_id"]] == "a"
        r.update(fluency="5" if good else "2", dialect="4", correctness="1" if good else "0")
    with (out / "sheet.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=blind.SHEET_FIELDS)
        w.writeheader()
        w.writerows(rows)

    report = blind.score("t")
    assert report["results"]["a/prs_AF"]["fluency"] == 5.0
    assert report["results"]["b/prs_AF"]["correctness"] == 0.0
    assert report["unrated_rows"] == 0
