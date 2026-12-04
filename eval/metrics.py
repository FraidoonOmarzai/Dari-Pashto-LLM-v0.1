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
    # utf-8-sig: files saved by Excel start with an invisible BOM character
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]
    missing = {"lang", "other_form"} - set(rows[0] if rows else {})
    if missing:
        raise ValueError(f"{path.name} needs the columns lang and other_form; missing {sorted(missing)}. "
                         "Check the header line and that the file is comma-separated.")
    return [normalise(r["other_form"]) for r in rows if r["lang"] == lang and r["other_form"]]


# Suffixes that may follow a word without a space (Dari and Pashto). A marker matches a token only
# if the rest of the token is one of these, so "پول" flags "پولها" but not "پولیس".
_SUFFIXES = {"", "ها", "های", "ی", "ای", "ان", "ام", "ات", "اش", "م", "ت", "ش", "مان", "تان", "شان",
             "یم", "ید", "ند", "ونه", "ې", "و", "ه", "ته", "کې"}


def _tokens(text: str) -> list[str]:
    return [t for t in _SPLIT.split(normalise(text)) if t]


def has_marker(text: str, markers: list[str]) -> bool:
    """True if any marker occurs. Single words match whole tokens (plus a short suffix);
    multi-word markers (e.g. "شیر آب") match the same words in a row."""
    tokens = _tokens(text)
    joined = " " + " ".join(tokens) + " "
    for m in markers:
        parts = _tokens(m)
        if not parts:
            continue
        if len(parts) > 1:
            if " " + " ".join(parts) + " " in joined:
                return True
        elif any(tok.startswith(parts[0]) and tok[len(parts[0]):] in _SUFFIXES for tok in tokens):
            return True
    return False


def marker_rate(outputs: list[str], markers: list[str]) -> float:
    """Share (%) of outputs containing at least one non-Afghan marker. Lower is better."""
    if not outputs or not markers:
        return float("nan")
    return 100.0 * sum(has_marker(o, markers) for o in outputs) / len(outputs)
