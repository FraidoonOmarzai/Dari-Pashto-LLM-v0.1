"""Automatic metrics. Human ratings are handled in eval/blind.py."""

from __future__ import annotations

import csv
import re
import unicodedata
from pathlib import Path

import sacrebleu

MARKERS_FILE = Path(__file__).resolve().parent / "dialect_markers.csv"

_ARABIC_TO_PERSIAN = str.maketrans({"ي": "ی", "ى": "ی", "ك": "ک", "ة": "ه", "ـ": ""})
_SPLIT = re.compile("[\\s\u200c\u200f\u200e.,;:!?\u060c\u061b\u061f\"'()\\[\\]{}\u00ab\u00bb\\-]+")
_PERSIAN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def normalise(text: str) -> str:
    text = unicodedata.normalize("NFC", text or "")
    return text.translate(_ARABIC_TO_PERSIAN)


def chrf_pp(hypotheses: list[str], references: list[str]) -> float:
    """Corpus chrF++ (character n-grams + word bigrams)."""
    if not hypotheses:
        return float("nan")
    return sacrebleu.corpus_chrf(hypotheses, [references], word_order=2).score


def parse_choice(text: str) -> str | None:
    """First option number 1-4 in a reply (handles Persian/Arabic digits)."""
    match = re.search(r"[1-4]", (text or "").translate(_PERSIAN_DIGITS))
    return match.group(0) if match else None


def accuracy(predictions: list[str | None], answers: list[str]) -> float:
    if not answers:
        return float("nan")
    return 100.0 * sum(p == a for p, a in zip(predictions, answers, strict=True)) / len(answers)


def english_match(output: str, aliases: list[str]) -> bool:
    out = " " + re.sub(r"[^a-z0-9 ]+", " ", (output or "").lower()) + " "
    out = re.sub(r"\s+", " ", out)
    for alias in aliases:
        a = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", alias.lower())).strip()
        if a and f" {a} " in out:
            return True
    return False


def load_markers(path: Path = MARKERS_FILE, lang: str = "prs") -> list[str]:
    """Non-Afghan forms (e.g. Iranian Persian words) to flag in outputs."""
    with path.open(encoding="utf-8") as f:
        return [normalise(r["other_form"]) for r in csv.DictReader(f) if r["lang"] == lang]


def has_marker(text: str, markers: list[str]) -> bool:
    tokens = [t for t in _SPLIT.split(normalise(text)) if t]
    return any(tok.startswith(m) for tok in tokens for m in markers)


def marker_rate(outputs: list[str], markers: list[str]) -> float:
    """Share (%) of outputs containing at least one non-Afghan marker. Lower is better."""
    if not outputs or not markers:
        return float("nan")
    return 100.0 * sum(has_marker(o, markers) for o in outputs) / len(outputs)
