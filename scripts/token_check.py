"""Average tokens per word on AfghanEval dev references, per language."""
import json
import sys

from transformers import AutoTokenizer

MODELS = sys.argv[1:] or ["Qwen/Qwen3-8B", "meta-llama/Llama-3.1-8B-Instruct"]
with open("datasets/afghaneval/dev.jsonl", encoding="utf-8") as f:
    rows = [json.loads(line) for line in f if line.strip()]

for model in MODELS:
    tok = AutoTokenizer.from_pretrained(model)
    for lang in ("prs_AF", "pbt_AF"):
        # skip translate_xx_en: its references are English
        texts = [r["reference"] for r in rows if r["lang"] == lang and r["task"] != "translate_xx_en"]
        tokens = sum(len(tok(t)["input_ids"]) for t in texts)
        words = sum(len(t.split()) for t in texts)
        print(f"{model:40s} {lang}  {tokens / words:.2f} tokens/word")
