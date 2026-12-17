"""Build the Phase 4 training mix from Afghan Instruct (+ optional English OASST1).

Run:  uv run python data/build_mix.py
      uv run python data/build_mix.py --english-share 0.15 --repeat 2

What it does, in order:
  1. Loads Afghan Instruct (datasets/afghan-instruct/prs.jsonl and pbt.jsonl).
  2. Holds out 5% of the Afghan items per language as validation (never repeated in training).
  3. Decontaminates: drops any item that shares an 8-word sequence with AfghanEval
     (dev and the local hidden test split) or FLORES+ devtest, or contains a whole
     AfghanEval question. Nothing from the benchmarks may leak into training.
  4. Repeats the Afghan training items (default 2x) so they weigh more.
  5. Adds English OASST1 conversations (Apache 2.0) as about 15% of the mix,
     so the model keeps its English.
  6. Writes chat-format JSONL (the chat template is applied at training time,
     so the same file works for Qwen3-8B and Llama 3.1 8B).

Outputs (track with DVC, never commit to git):
  data/processed/train_mix_v1.jsonl, data/processed/val_v1.jsonl, data/processed/mix_report.json
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AI_DIR = ROOT / "datasets" / "afghan-instruct"
AE_DIR = ROOT / "datasets" / "afghaneval"
OUT = ROOT / "data" / "processed"
NGRAM = 8


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def words(text: str) -> list[str]:
    text = unicodedata.normalize("NFC", text or "").replace("‌", " ").casefold()
    text = re.sub(r"[^\w\s]", " ", text)
    return text.split()


def ngrams(ws: list[str], n: int = NGRAM) -> set[tuple]:
    return {tuple(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def item_text(it: dict) -> str:
    return " ".join(str(it.get(k, "")) for k in ("instruction", "input", "response"))


def benchmark_texts(skip_flores: bool) -> tuple[list[str], int]:
    texts = []
    for name in ("dev.jsonl", "test.jsonl"):
        for r in read_jsonl(AE_DIR / name):
            texts += [str(r.get("input", "")), str(r.get("reference", ""))]
    n_ae = len(texts)
    if skip_flores:
        print("WARNING: FLORES+ decontamination skipped (--skip-flores). Do not use this for a final mix.")
        return texts, n_ae
    try:
        sys.path.insert(0, str(ROOT))
        from eval import loaders  # same loader the harness uses (needs HF_TOKEN, gated dataset)
        for lang in ("prs_AF", "pbt_AF"):
            for pair in loaders.load_flores_pairs(lang, limit=None):
                texts += [v for v in pair.values() if isinstance(v, str) and len(v) > 20]
    except Exception as e:  # noqa: BLE001
        sys.exit(f"Could not load FLORES+ for decontamination ({e}).\n"
                 "Set HF_TOKEN and accept the FLORES+ terms, or pass --skip-flores for a test build only.")
    return texts, n_ae


def load_english(n: int, seed: int, local: Path | None) -> list[dict]:
    if n <= 0:
        return []
    if local:
        rows = read_jsonl(local)
    else:
        from datasets import load_dataset
        ds = load_dataset("OpenAssistant/oasst1", split="train")
        msgs = {m["message_id"]: m for m in ds}
        rows = []
        for m in msgs.values():
            if m["role"] != "assistant" or m["lang"] != "en" or m.get("rank") != 0:
                continue
            parent = msgs.get(m["parent_id"])
            if parent and parent["role"] == "prompter" and parent["parent_id"] is None:
                rows.append({"id": m["message_id"], "instruction": parent["text"], "response": m["text"]})
    random.Random(seed).shuffle(rows)
    return rows[:n]


def to_chat(it: dict, source: str, lang: str) -> dict:
    user = it["instruction"] if not it.get("input") else f"{it['instruction']}\n\n{it['input']}"
    return {"id": it["id"], "lang": lang, "source": source,
            "messages": [{"role": "user", "content": user},
                         {"role": "assistant", "content": it["response"]}]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repeat", type=int, default=2, help="times each Afghan training item appears")
    ap.add_argument("--english-share", type=float, default=0.15)
    ap.add_argument("--val-share", type=float, default=0.05)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--english-jsonl", type=Path, help="local English rows instead of downloading OASST1")
    ap.add_argument("--skip-flores", action="store_true", help="test builds only")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--version", default="v1")
    args = ap.parse_args(argv)
    rng = random.Random(args.seed)

    afghan = read_jsonl(AI_DIR / "prs.jsonl") + read_jsonl(AI_DIR / "pbt.jsonl")
    afghan = [r for r in afghan if "EXAMPLE" not in item_text(r)]
    if not afghan:
        sys.exit("No Afghan Instruct items found. Run scripts/instruct_sheet_to_jsonl.py first.")

    # 1. decontaminate
    bench, n_ae = benchmark_texts(args.skip_flores)
    bench_grams = set().union(*(ngrams(words(t)) for t in bench)) if bench else set()
    bench_whole = {" ".join(words(t)) for t in bench[:n_ae] if len(words(t)) >= 5}
    kept, dropped = [], []
    for it in afghan:
        ws = words(item_text(it))
        joined = " ".join(ws)
        if ngrams(ws) & bench_grams or any(b in joined for b in bench_whole):
            dropped.append(it["id"])
        else:
            kept.append(it)

    # 2. validation split per language
    train, val = [], []
    for lang in ("prs_AF", "pbt_AF"):
        items = [r for r in kept if r["lang"] == lang]
        rng.shuffle(items)
        k = max(1, round(len(items) * args.val_share)) if len(items) >= 20 else 0
        val += items[:k]
        train += items[k:]

    # 3. repeat Afghan items, add English
    rows = [to_chat(it, "afghan-instruct", it["lang"]) for it in train for _ in range(args.repeat)]
    n_en = round(len(rows) * args.english_share / (1 - args.english_share)) if args.english_share > 0 else 0
    english = load_english(n_en, args.seed, args.english_jsonl)
    rows += [to_chat(e, "oasst1", "eng") for e in english]
    rng.shuffle(rows)
    val_rows = [to_chat(it, "afghan-instruct", it["lang"]) for it in val]

    args.out.mkdir(parents=True, exist_ok=True)
    for name, data in ((f"train_mix_{args.version}.jsonl", rows), (f"val_{args.version}.jsonl", val_rows)):
        with (args.out / name).open("w", encoding="utf-8", newline="\n") as f:
            for r in data:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    report = {
        "afghan_instruct_items": len(afghan),
        "dropped_by_decontamination": dropped,
        "flores_decontamination": not args.skip_flores,
        "afghan_train_unique": len(train), "afghan_val": len(val), "repeat": args.repeat,
        "english_oasst1": len(english),
        "train_rows_total": len(rows),
        "train_rows_by_source_lang": dict(Counter(f"{r['source']}:{r['lang']}" for r in rows)),
        "seed": args.seed,
    }
    (args.out / "mix_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
