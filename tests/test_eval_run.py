import json
from pathlib import Path

import pytest

from eval import loaders, run

FIXTURES = Path(__file__).parent / "fixtures" / "public"


@pytest.fixture
def offline(monkeypatch, tmp_path):
    monkeypatch.setenv("AFGHANEVAL_LOCAL_PUBLIC", str(FIXTURES))
    monkeypatch.setattr(run, "OUT_ROOT", tmp_path / "outputs")
    ae = tmp_path / "afghaneval"
    ae.mkdir()
    items = [
        {"id": "AE-PRS-QA-0001", "lang": "prs_AF", "task": "qa", "input": "پایتخت افغانستان کدام شهر است؟",
         "reference": "کابل", "source": "project", "author": "FO", "checker": "", "split": "dev", "notes": ""},
        {"id": "AE-PRS-TEX-0001", "lang": "prs_AF", "task": "translate_en_xx", "input": "The car is red.",
         "reference": "موتر سرخ است.", "source": "project", "author": "FO", "checker": "", "split": "dev",
         "notes": ""},
    ]
    (ae / "dev.jsonl").write_text("\n".join(json.dumps(i, ensure_ascii=False) for i in items) + "\n",
                                  encoding="utf-8")
    monkeypatch.setattr(loaders, "AFGHANEVAL_DIR", ae)
    return tmp_path


def test_full_run_with_echo_backend(offline):
    rc = run.main(["--backend", "echo", "--model", "echo", "--no-mlflow", "--run-name", "t"])
    assert rc == 0
    out = offline / "outputs" / "t"
    scores = json.loads((out / "scores.json").read_text(encoding="utf-8"))["scores"]
    assert scores["afghaneval/prs_AF/qa"]["n"] == 1
    assert scores["flores/prs_AF/translate_en_xx"]["n"] == 3
    assert scores["flores/pbt_AF/translate_xx_en"]["n"] == 3
    assert "dialect_marker_rate" in scores["flores/prs_AF/translate_en_xx"]
    assert scores["belebele/pbt_AF/mc"]["n"] == 1
    assert scores["english/eng/qa"]["n"] == 100
    assert (out / "comet" / "flores_prs_AF_translate_en_xx.src.txt").exists()
    assert (out / "comet" / "afghaneval_prs_AF_translate_en_xx.hyp.txt").exists()


def test_resume_skips_done_items(offline, capsys):
    args = ["--backend", "echo", "--model", "echo", "--no-mlflow", "--run-name", "r", "--suites", "afghaneval"]
    run.main(args)
    capsys.readouterr()
    run.main(args)
    assert "2 already done, 0 to run" in capsys.readouterr().out
