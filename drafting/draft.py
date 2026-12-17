"""Draft Afghan Instruct items with Qwen3-8B (Apache 2.0) for a native speaker to correct.

ADR-004: drafting uses Qwen3 only. Never point this script at GPT, Gemini, Claude or Llama.

The model runs on a rented GPU with vLLM (same as Phase 2):
    uv run vllm serve Qwen/Qwen3-8B --port 8002 --max-model-len 4096
Then, on the GPU machine (or through an SSH tunnel from your PC):
    uv run python drafting/draft.py --lang prs_AF --category everyday --n 30
    uv run python drafting/draft.py --lang pbt_AF --category education --n 30 --mode instructions

Modes:
  full          instruction + response drafted; you correct both  (best for Dari)
  instructions  only the instruction is drafted; you write the response yourself
                (best for Pashto: Qwen's Pashto answers are poor, see Phase 2)

Output: rows appended to datasets/afghan-instruct/private/drafts.csv with status "draft".
Open it in Excel, correct each row, set status to "done" (or "drop" if it needs more than
50% rewriting), then copy the rows into instruct_master.csv.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRAFTS = ROOT / "datasets" / "afghan-instruct" / "private" / "drafts.csv"
MASTER = ROOT / "datasets" / "afghan-instruct" / "private" / "instruct_master.csv"
COLUMNS = ["lang", "category", "instruction", "input", "response", "origin", "author",
           "reviewed_by", "status", "notes"]
ALLOWED_MODELS = ("qwen",)  # ADR-004

CATEGORY_HINTS = {
    "everyday": "everyday life in Afghanistan and for Afghans abroad: shopping in the bazaar, travel, cooking Afghan food, family logistics, weather, transport",
    "education": "school and university study: explain a concept simply, study tips, simple maths word problems, exam preparation",
    "technology": "phones, internet, basic computer use, online safety, simple explanations of AI",
    "health_info": "general health and wellbeing information only, hygiene, nutrition, when to see a doctor; never diagnosis or medicine doses",
    "work_money": "writing a CV, job interviews, workplace messages, household budgeting, saving money",
    "culture": "Afghan provinces and cities, geography, history, festivals such as Nowruz and Eid, traditions; no song lyrics or copyrighted poems",
    "writing": "writing help: short letters, messages, invitations, rewriting a sentence more simply or formally, short summaries",
    "translation": "translating short everyday or public-information sentences from English into the target language (put the English text in 'input')",
    "safety": "harmful or risky requests (weapons, hurting someone, illegal acts, medical or legal decisions) answered with a polite refusal or general information plus advice to see a professional",
}
LANG_RULES = {
    "prs_AF": ("Afghan Dari (Dari as written in Kabul, Afghanistan)",
               "Use Afghan Dari words, never Iranian Persian ones: پوهنتون not دانشگاه, داکتر not دکتر, "
               "شفاخانه not بیمارستان, پیسه not پول, موتر not ماشین, سرک not خیابان, مکتب not مدرسه, "
               "صنف not کلاس, معلومات not اطلاعات, ترکاری not سبزی. Formal written style, no Tehrani "
               "spoken forms (no رو, می‌تونی, دارن)."),
    "pbt_AF": ("Afghan Pashto (standard written Pashto of Afghanistan)",
               "Write only Pashto, never Dari or Urdu. Use Pashto letters ټ ډ ړ ږ ښ ګ ڼ ې ۍ, never "
               "Urdu letters ہ ے ٹ ڈ ڑ. Use Afghan Pashto words (روغتون, ښوونځی, پوهنتون, مننه)."),
}


def build_prompt(lang: str, category: str, n: int, mode: str, avoid: list[str]) -> str:
    name, rules = LANG_RULES[lang]
    want = ('"instruction", "input" and "response"' if mode == "full"
            else '"instruction" and "input" (leave "response" as an empty string)')
    avoid_txt = ""
    if avoid:
        avoid_txt = "\nDo not repeat or closely copy any of these existing instructions:\n- " + "\n- ".join(avoid[-40:])
    return (
        f"Write {n} different, realistic requests that an Afghan user might send to an AI assistant, "
        f"in {name}, about: {CATEGORY_HINTS[category]}.\n"
        f"{rules}\n"
        "Make them varied in topic, length and style (questions, tasks, requests for advice). "
        "'input' is optional extra text the request refers to, otherwise an empty string. "
        + ("Each 'response' must be correct, helpful, natural, and short (1 to 6 sentences); "
           "it must end cleanly and never repeat itself. " if mode == "full" else "")
        + f"Return ONLY a JSON array of {n} objects with the keys {want}. No other text."
        + avoid_txt
    )


def call(base_url: str, model: str, prompt: str, api_key: str, retries: int = 3) -> str:
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7, "top_p": 0.8, "presence_penalty": 1.0, "max_tokens": 3500,
        "chat_template_kwargs": {"enable_thinking": False},
    }).encode()
    req = urllib.request.Request(f"{base_url.rstrip('/')}/chat/completions", data=body,
                                 headers={"Content-Type": "application/json",
                                          "Authorization": f"Bearer {api_key}"})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.load(r)["choices"][0]["message"]["content"]
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == retries - 1:
                raise SystemExit(f"Could not reach the model at {base_url}: {e}")
            time.sleep(5)
    return ""


def parse_items(text: str) -> list[dict]:
    """Pull the JSON array out of the model's answer; tolerate extra text and code fences."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    start, end = text.find("["), text.rfind("]")
    if start == -1 or end <= start:
        return []
    try:
        data = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        # fall back to individual objects
        data = []
        for m in re.finditer(r"\{[^{}]*\}", text[start:end + 1], flags=re.S):
            try:
                data.append(json.loads(m.group(0)))
            except json.JSONDecodeError:
                pass
    items = []
    for d in data if isinstance(data, list) else []:
        if isinstance(d, dict) and str(d.get("instruction", "")).strip():
            items.append({k: str(d.get(k, "") or "").strip() for k in ("instruction", "input", "response")})
    return items


def warnings(text: str, lang: str) -> list[str]:
    out = []
    if lang == "prs_AF":
        iranian = [w for w in ("دانشگاه", "دکتر", "بیمارستان", "پول", "ماشین", "خیابان", "مدرسه",
                               "کلاس", "اطلاعات", "سبزی", "اکسیژن", "مغازه") if w in text]
        if iranian:
            out.append("IR: " + "، ".join(iranian))
        if re.search(r"[ټډړږښګڼېۍ]", text):
            out.append("Pashto letters in Dari")
    else:
        if re.search(r"[ہےٹڈڑ]", text):
            out.append("PK: Urdu letters")
    words = text.split()
    if len(words) > 20 and len(set(words)) / len(words) < 0.35:
        out.append("LOOP?")
    return out


def existing_instructions(*paths: Path) -> list[str]:
    seen = []
    for p in paths:
        if p.exists():
            with p.open(encoding="utf-8-sig", newline="") as f:
                seen += [r.get("instruction", "") for r in csv.DictReader(f)]
    return [s for s in seen if s.strip()]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", required=True, choices=sorted(LANG_RULES))
    ap.add_argument("--category", required=True, choices=sorted(CATEGORY_HINTS))
    ap.add_argument("--n", type=int, default=30, help="items to draft (asked for in batches of 10)")
    ap.add_argument("--mode", choices=("full", "instructions"), default="full")
    ap.add_argument("--model", default="Qwen/Qwen3-8B")
    ap.add_argument("--base-url", default="http://localhost:8002/v1")
    ap.add_argument("--api-key", default="none")
    ap.add_argument("--author", default="FO", help="initials of the person who will correct the drafts")
    ap.add_argument("--out", type=Path, default=DRAFTS)
    args = ap.parse_args(argv)

    if not any(m in args.model.lower() for m in ALLOWED_MODELS):
        sys.exit(f"ADR-004: drafting must use Qwen3 (Apache 2.0), not {args.model}")

    avoid = existing_instructions(MASTER, args.out)
    new_rows, tries = [], 0
    while len(new_rows) < args.n and tries < args.n // 5 + 3:
        tries += 1
        batch = min(10, args.n - len(new_rows))
        items = parse_items(call(args.base_url, args.model,
                                 build_prompt(args.lang, args.category, batch, args.mode,
                                              avoid + [r["instruction"] for r in new_rows]),
                                 args.api_key))
        known = {s.casefold() for s in avoid} | {r["instruction"].casefold() for r in new_rows}
        for it in items:
            if it["instruction"].casefold() in known:
                continue
            known.add(it["instruction"].casefold())
            response = it["response"] if args.mode == "full" else ""
            new_rows.append({
                "lang": args.lang, "category": args.category, "instruction": it["instruction"],
                "input": it["input"], "response": response, "origin": f"drafted:{args.model}",
                "author": args.author, "reviewed_by": "", "status": "draft",
                "notes": "; ".join(warnings(" ".join(it.values()), args.lang)),
            })
        print(f"  batch {tries}: {len(items)} parsed, {len(new_rows)}/{args.n} kept")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    new_file = not args.out.exists()
    with args.out.open("a", encoding="utf-8-sig" if new_file else "utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        if new_file:
            w.writeheader()
        w.writerows(new_rows[: args.n])
    print(f"Added {min(len(new_rows), args.n)} draft rows -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
