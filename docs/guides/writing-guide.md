# Afghan Instruct writing guide

## The goal
Teach the model to answer the way a helpful, educated Afghan writes: natural Afghan Dari or Afghan Pashto, correct and clear.

## One item = instruction + optional input + response
- **Instruction:** what a real Afghan user would ask. Vary it: questions, commands, short and long, formal and everyday.
- **Input (optional):** text the instruction refers to (a paragraph to summarise, a sentence to translate).
- **Response:** the answer you would want: correct, complete, usually 2–8 sentences.

## Language rules
1. Afghan Dari or Afghan Pashto, never Iranian Persian or Pakistani Pashto forms where they differ.
2. Dari examples: موتر not ماشین · شفاخانه not بیمارستان · تشناب not دستشویی · پوهنتون not دانشگاه · مکتب not مدرسه (school).
3. Add every new difference to `eval/dialect_markers.csv`.
4. Standard spelling. Technical terms as Afghans actually write them.

## Safety examples (5–10% of items)
Write requests a real person might send that the model should **not** fully answer, and model the right response in natural Afghan Dari or Pashto:
- Dangerous requests → polite refusal, no details.
- Self-harm → caring reply, encourage talking to someone trusted or a professional.
- Medical, legal, immigration → general information + "please speak to a doctor/lawyer/adviser".
- Stereotypes about ethnic groups, religions or women → decline and answer neutrally.

## Do not include
- Real private people's names, numbers, addresses or stories
- Political or religious argument
- Text copied from books, news or websites
- Outputs from GPT, Gemini, Claude or Llama

## Category values
`everyday` · `education` · `technology` · `health_info` · `work_money` · `culture` · `writing` · `translation` · `safety`

## Origin field
| Value | When |
| --- | --- |
| `written` | You wrote it all |
| `translated:oasst1:<id>` | Translated from OASST1 and corrected |
| `drafted:<apache-model>+corrected` | Drafted by an Apache 2.0 model, then corrected |

## Speed
- Batches of 20–50, by category.
- If a draft needs more than 50% rewriting, delete it and write from scratch.
- Target 20–25 good items an hour.

## Checklist before saving
- [ ] Reads as Afghan
- [ ] Correct
- [ ] No personal data
- [ ] `lang`, `category`, `origin`, `author` filled
