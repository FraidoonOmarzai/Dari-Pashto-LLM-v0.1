"""Prompt construction for AfghanEval and the public test sets.

Decoding and system prompt are identical for every model (docs/05-evaluation-plan.md §5).
"""

SYSTEM_PROMPT = "Answer in the language of the question."

LANG_NAMES = {
    "prs_AF": "Afghan Dari",
    "pbt_AF": "Afghan Pashto",
}

# AfghanEval tasks whose `input` already contains the full native-language prompt
NATIVE_PROMPT_TASKS = {"qa", "instruct", "summarise"}
TRANSLATION_TASKS = {"translate_en_xx", "translate_xx_en"}
HUMAN_RATED_TASKS = {"qa", "instruct", "summarise"}


def translation_prompt(text: str, src: str, tgt: str) -> str:
    """English instruction wrapper for translation. `src` and `tgt` are display names."""
    return (
        f"Translate the following text from {src} into {tgt}. "
        f"Output only the translation, nothing else.\n\n{text}"
    )


def afghaneval_prompt(item: dict) -> str:
    task = item["task"]
    if task in NATIVE_PROMPT_TASKS:
        return item["input"]
    lang = LANG_NAMES[item["lang"]]
    if task == "translate_en_xx":
        return translation_prompt(item["input"], "English", lang)
    if task == "translate_xx_en":
        return translation_prompt(item["input"], lang, "English")
    raise ValueError(f"Unknown task: {task}")


def belebele_prompt(row: dict) -> str:
    options = "\n".join(f"{i}. {row[f'mc_answer{i}']}" for i in range(1, 5))
    return (
        "Read the passage and answer the question. "
        "Reply with the number of the correct option only (1, 2, 3 or 4).\n\n"
        f"Passage:\n{row['flores_passage']}\n\n"
        f"Question:\n{row['question']}\n\n"
        f"Options:\n{options}"
    )


def english_check_prompt(item: dict) -> str:
    return f"Answer briefly.\n\n{item['question']}"


def messages(user_content: str) -> list[dict]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]
