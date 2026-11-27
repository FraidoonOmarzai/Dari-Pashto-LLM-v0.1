"""Check which GlotLID labels your Dari and Pashto text gets.

    uv run python -m eval.glotlid_check                 # uses AfghanEval dev items
    uv run python -m eval.glotlid_check "متن یک" "متن دوه"   # or your own sentences

Downloads the GlotLID model (cis-lmu/glotlid) once into the Hugging Face cache.
Record the labels you see (e.g. for Afghan Dari, Pashto and Iranian Persian) in eval/README.md;
Phase 3 uses them to filter training data.
"""

from __future__ import annotations

import sys
from collections import Counter

from eval.loaders import load_afghaneval


def load_model():
    import fasttext
    from huggingface_hub import hf_hub_download

    return fasttext.load_model(hf_hub_download("cis-lmu/glotlid", "model.bin"))


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    model = load_model()
    if argv:
        samples = [("custom", s) for s in argv]
    else:
        items = load_afghaneval("dev")
        samples = [(it["lang"], it["input"]) for it in items if it["task"] != "translate_en_xx"]
        samples += [(it["lang"], it["reference"]) for it in items if it["task"] == "translate_en_xx"]
    if not samples:
        print("No sentences found. Pass sentences as arguments or add AfghanEval items first.")
        return 1

    top_by_lang = {}
    for lang, text in samples:
        labels, probs = model.predict(text.replace("\n", " "), k=3)
        top_by_lang.setdefault(lang, Counter())[labels[0]] += 1
        shown = ", ".join(f"{lab.replace('__label__', '')} {p:.2f}" for lab, p in zip(labels, probs, strict=True))
        print(f"[{lang}] {text[:60]!r} -> {shown}")

    print("\nMost common top label per language:")
    for lang, counter in top_by_lang.items():
        total = sum(counter.values())
        parts = ", ".join(f"{lab.replace('__label__', '')} {n}/{total}" for lab, n in counter.most_common(3))
        print(f"  {lang}: {parts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
