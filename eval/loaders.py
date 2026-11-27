"""Load evaluation sets.

AfghanEval and the English check come from this repository.
FLORES+ and Belebele (CC BY-SA 4.0) are downloaded from Hugging Face at run time and are
never written into the repository. FLORES+ is gated: accept its terms on its Hugging Face
page and log in once with `uv run hf auth login`.

For offline tests, set AFGHANEVAL_LOCAL_PUBLIC=<folder> containing flores_<code>.jsonl and
belebele_pbt_Arab.jsonl; the loaders then read those files instead of downloading.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AFGHANEVAL_DIR = ROOT / "datasets" / "afghaneval"
ENGLISH_CHECK = Path(__file__).resolve().parent / "english_check.jsonl"

FLORES_REPO = "openlanguagedata/flores_plus"
FLORES_SPLIT = "devtest"
BELEBELE_REPO = "facebook/belebele"

# FLORES+ language codes used here (check the dataset page if a download fails)
FLORES_CODES = {"eng": "eng_Latn", "prs_AF": "prs_Arab", "pbt_AF": "pbt_Arab"}
BELEBELE_CODE = "pbt_Arab"  # Belebele has Pashto but no Dari


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_afghaneval(split: str = "dev") -> list[dict]:
    """split: 'dev' (public) or 'test' (hidden, local only)."""
    rows = read_jsonl(AFGHANEVAL_DIR / f"{split}.jsonl")
    return [r for r in rows if r.get("split", split) == split]


def load_english_check() -> list[dict]:
    return read_jsonl(ENGLISH_CHECK)


def _local_public_dir() -> Path | None:
    value = os.environ.get("AFGHANEVAL_LOCAL_PUBLIC")
    return Path(value) if value else None


def _flores_rows(code: str) -> list[dict]:
    local = _local_public_dir()
    if local:
        return read_jsonl(local / f"flores_{code}.jsonl")
    from datasets import load_dataset  # imported here so tests run without network

    try:
        ds = load_dataset(FLORES_REPO, code, split=FLORES_SPLIT)
    except Exception as exc:
        raise RuntimeError(
            f"Could not load FLORES+ '{code}'. Accept the dataset terms on Hugging Face, run "
            f"`uv run hf auth login`, and check the config name on {FLORES_REPO}. ({exc})"
        ) from exc
    return [{"id": r["id"], "text": r["text"]} for r in ds]


def load_flores_pairs(lang: str, limit: int | None = 200) -> list[dict]:
    """Aligned English/target sentence pairs from FLORES+ devtest.

    Returns dicts: id, eng, xx, lang. `limit` keeps API cost down; None = all (~1,000).
    """
    eng = {r["id"]: r["text"] for r in _flores_rows(FLORES_CODES["eng"])}
    tgt = {r["id"]: r["text"] for r in _flores_rows(FLORES_CODES[lang])}
    ids = sorted(set(eng) & set(tgt), key=lambda x: int(x) if str(x).isdigit() else str(x))
    if limit:
        ids = ids[:limit]
    return [{"id": f"flores-{lang}-{i}", "eng": eng[i], "xx": tgt[i], "lang": lang} for i in ids]


def load_belebele(limit: int | None = None) -> list[dict]:
    local = _local_public_dir()
    if local:
        rows = read_jsonl(local / f"belebele_{BELEBELE_CODE}.jsonl")
    else:
        from datasets import load_dataset

        try:
            ds = load_dataset(BELEBELE_REPO, BELEBELE_CODE, split="test")
        except Exception:  # noqa: BLE001  older layout: one split per language
            ds = load_dataset(BELEBELE_REPO, split=BELEBELE_CODE)
        rows = [dict(r) for r in ds]
    rows = rows[:limit] if limit else rows
    keep = ("flores_passage", "question", "mc_answer1", "mc_answer2", "mc_answer3", "mc_answer4")
    out = []
    for n, r in enumerate(rows):
        item = {k: r[k] for k in keep}
        item["answer"] = str(r["correct_answer_num"]).strip()
        item["id"] = f"belebele-pbt-{n}"
        out.append(item)
    return out
