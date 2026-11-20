"""Validate AfghanEval and Afghan Instruct JSONL files. Run: python datasets/validate.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).parent
LANGS = {"prs_AF", "pbt_AF"}
AE_TASKS = {"qa", "instruct", "summarise", "translate_en_xx", "translate_xx_en"}
AE_KEYS = {"id", "lang", "task", "input", "reference", "source", "author", "checker", "split", "notes"}
AI_KEYS = {"id", "lang", "category", "instruction", "input", "response", "origin", "author", "reviewed_by", "license"}
AI_CATS = {"everyday", "education", "technology", "health_info", "work_money", "culture", "writing", "translation", "safety"}
BANNED_ORIGINS = ("gpt", "openai", "gemini", "claude", "llama")

def check(path, keys, extra):
    errors, ids = [], set()
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"{path.name}:{n} bad JSON: {e}"); continue
        missing = keys - row.keys()
        if missing:
            errors.append(f"{path.name}:{n} missing {sorted(missing)}")
        if row.get("id") in ids:
            errors.append(f"{path.name}:{n} duplicate id {row.get('id')}")
        ids.add(row.get("id"))
        if row.get("lang") not in LANGS:
            errors.append(f"{path.name}:{n} lang must be one of {sorted(LANGS)}")
        errors += [f"{path.name}:{n} {e}" for e in extra(row)]
    return errors, len(ids)

def ae_rules(r):
    out = []
    if r.get("task") not in AE_TASKS: out.append(f"task must be one of {sorted(AE_TASKS)}")
    if r.get("split") not in {"dev", "test"}: out.append("split must be dev or test")
    if not r.get("input") or not r.get("reference"): out.append("input and reference must not be empty")
    return out

def ai_rules(r):
    out = []
    if r.get("category") not in AI_CATS: out.append(f"category must be one of {sorted(AI_CATS)}")
    if not r.get("instruction") or not r.get("response"): out.append("instruction and response must not be empty")
    origin = str(r.get("origin", "")).lower()
    if any(b in origin for b in BANNED_ORIGINS): out.append("origin uses a model whose terms forbid training use")
    if r.get("license") != "CC-BY-4.0": out.append("license must be CC-BY-4.0")
    return out

def main():
    all_errors, counts = [], {}
    for p in sorted((ROOT / "afghaneval").glob("*.jsonl")):
        e, c = check(p, AE_KEYS, ae_rules); all_errors += e; counts[p.name] = c
    for p in sorted((ROOT / "afghan-instruct").glob("*.jsonl")):
        e, c = check(p, AI_KEYS, ai_rules); all_errors += e; counts[p.name] = c
    for name, c in counts.items():
        print(f"{name}: {c} items")
    if all_errors:
        print("\n".join(all_errors)); sys.exit(1)
    print("OK")

if __name__ == "__main__":
    main()
