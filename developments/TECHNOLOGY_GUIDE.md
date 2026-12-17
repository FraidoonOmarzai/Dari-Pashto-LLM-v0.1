# Technology guide: every tool in this project, in simple words

**Project:** Dari-Pashto-LLM-v0.1 (AAII) · **Written:** 17 Dec 2026 · **Save as:** `docs/guides/technology-guide.md`

This guide explains each tool we use: **what it is**, **why we use it**, and **where it appears** in the project. Read it top to bottom once; later use it as a dictionary.

---

## 1. The big picture

```
 WRITE DATA            TEST MODELS             TEACH MODEL              SHARE MODEL
 ───────────           ───────────             ───────────              ───────────
 Excel sheet  ──►  AfghanEval + FLORES+  ──►  QLoRA fine-tuning  ──►  AWQ / GGUF  ──►  vLLM + FastAPI
 (CSV UTF-8)       + Belebele (harness)       (PEFT + TRL)             (smaller)        in Docker
      │                   │                          │                                      │
      ▼                   ▼                          ▼                                      ▼
   JSONL files       chrF++, accuracy,          MLflow logs                          Gradio demo
   (validated)       human ratings              each run                             on Hugging Face

 Under everything: Python + uv (packages) · Git + GitHub (code history) · DVC (big data files)
                   Make (short commands) · RunPod GPU (rented computer) · Hugging Face (models and data)
```

---

## 2. Foundations: the tools under everything

### Python 3.12
- **What:** the programming language all our code is written in.
- **Why:** almost every AI library is written for Python.
- **Where:** every `.py` file: `eval/run.py`, `scripts/...`, `drafting/draft.py`, `data/build_mix.py`.

### uv
- **What:** a tool that installs Python itself and all the packages (libraries) the project needs, very fast.
- **Why:** an AI project needs hundreds of packages, and each must be the **exact** right version or things break. uv installs exactly the versions we chose, the same on your Windows PC, a Mac, and the Linux GPU machine.
- **Where:**
  - `pyproject.toml`: the list of packages we want, with exact versions (`sacrebleu==2.6.0`).
  - `uv.lock`: the full, frozen list of all 331 packages (including the packages our packages need). This is what makes the setup identical everywhere.
  - Commands: `uv sync` (install), `uv run python ...` (run inside the project's environment).
- **Groups:** packages are split by job, so you only install what you need: `train` (training), `serve` (vLLM), `quant` (shrinking the model), `demo` (Gradio), `dev` (tests).
- **Decision record:** ADR-005.

### Make and the Makefile
- **What:** a tool that turns long commands into short names.
- **Why:** you type `make test` instead of `uv run pytest -q`. Everyone runs things the same way, and the Makefile is a list of everything the project can do.
- **Where:** `Makefile`. Examples: `make sheet`, `make validate`, `make test`, `make eval`, `make blind-export`, `make blind-score`, `make glotlid`, `make instruct`, `make draft`, `make mix`.
- **Variables:** `make draft L=prs_AF CAT=everyday N=50` passes values into the command.

### Git, GitHub, branches and pull requests (PRs)
- **What:** Git records every change to the project's files, so you can see history and undo mistakes. GitHub stores that history online.
- **Why:** a professional project needs a record of who changed what and why. A **pull request** is a proposed set of changes you review before merging into `main`, like a company's code review.
- **Where:** `git add`, `git commit`, `git push`, PR on GitHub, `git tag data-v0.1` (a named bookmark for the frozen data).

### .gitignore
- **What:** a list of files Git must **never** save.
- **Why:** some files must stay private (the hidden test split, your master sheets, ratings) or are too big (model outputs).
- **Where:** `.gitignore` contains `datasets/afghaneval/test.jsonl`, `datasets/afghaneval/private/`, `eval/outputs/`, `eval/ratings/`, `datasets/afghan-instruct/private/`.

### DVC (Data Version Control)
- **What:** "Git for big data files". Git is bad with large files; DVC tracks them and stores a small pointer file in Git instead.
- **Why:** the training mix must be versioned (frozen), so we can always say exactly which data trained which model.
- **Where:** `uv run dvc add data/processed` creates `data/processed.dvc`, which goes into Git.

### CSV UTF-8 and JSONL
- **CSV:** a simple table file Excel can open. **UTF-8** is the text encoding that stores Dari and Pashto letters correctly. Always **Save As → CSV UTF-8**, or letters can break.
- **JSONL:** "JSON Lines": one record per line, readable by programs. Our datasets are JSONL (`dev.jsonl`, `prs.jsonl`, `pbt.jsonl`).
- **Why both:** humans write in CSV (Excel); programs read JSONL. Our scripts convert one into the other and check the rules on the way.
- **BOM:** an invisible character Excel adds at the start of CSV files. Our code reads files with `utf-8-sig` to ignore it (this caused the `KeyError 'lang'` bug in Phase 1).

### pytest and ruff
- **pytest:** runs automatic tests (small programs that check our code still works). `make test`.
- **ruff:** checks code style and common mistakes. `make lint`.
- **Why:** catch bugs before they spoil results.

---

## 3. Models and where they come from

### Large language model (LLM)
- **What:** a program that has read huge amounts of text and learned to continue text: answer questions, translate, summarise.
- **Parameters ("8B"):** the numbers inside the model that store what it learned. 8B = 8 billion. More parameters usually means smarter but slower and bigger.
- **Tokens:** models read text in small pieces called tokens (parts of words). Pashto often gets split into many small tokens, which makes it slower and harder for the model.

### Qwen3-8B and Llama 3.1 8B
- **What:** two ready-trained open models. Qwen3 by Alibaba (Apache 2.0 licence), Llama 3.1 by Meta (Llama Community Licence).
- **Why:** training a model from zero costs millions. We take a good model and **fine-tune** it (teach it a bit more) for Afghan Dari and Pashto.
- **Where:** ADR-001. Phase 2 compared them; Phase 4 fine-tunes both; the better one is released.
- **Qwen also drafts data** (ADR-004). Llama never drafts data.

### Hugging Face (Hub, `datasets`, `transformers`)
- **What:** the main website and libraries for open AI models and datasets.
  - **Hub:** where models and datasets are downloaded from (and where we will publish ours).
  - **`datasets`:** library to download and read datasets (FLORES+, Belebele, OASST1).
  - **`transformers`:** library to load and run models in Python.
- **Token (`HF_TOKEN`):** your password for the Hub. Needed for "gated" items (FLORES+, Llama) where you must accept terms first. **Never share it or show it in screenshots.**

### Chat template and "thinking"
- **Chat template:** each model expects conversations in its own special format (markers for "user" and "assistant"). The library adds this automatically. Our training file uses a neutral format (`messages`), so it works for both models.
- **Thinking mode:** Qwen3 can "think out loud" in `<think>` blocks before answering. We turn it off (`--disable-thinking`) so answers are clean and comparable.

---

## 4. Evaluation: measuring how good a model is

### The evaluation harness (`eval/`)
- **What:** our own code that sends the same questions to any model, saves the answers, and scores them.
- **Why:** fair comparison. Every model gets identical questions and settings (temperature 0.3, top-p 0.9, 512 tokens).
- **Where:** `eval/run.py` (runs everything), `eval/backends.py` (talks to models), `eval/loaders.py` (loads tests), `eval/prompts.py` (question wording), `eval/metrics.py` (scoring).
- **Backends:** `hf` (load the model directly), `openai` (talk to a model server such as vLLM), `echo` (returns the question; for testing the pipeline at no cost).
- **Resume:** if a run stops, the same command continues where it left off.

### The tests (benchmarks)
| Benchmark | What it tests | Why |
| --- | --- | --- |
| **AfghanEval** (ours) | Native Afghan Dari and Pashto QA, instructions, summaries, translation | The only test written in **Afghan** Dari and Pashto; dev split public, test split hidden |
| **FLORES+** | Translation of news sentences, English ↔ Dari and Pashto | Standard, widely used, allows comparison with other papers |
| **Belebele** | Pashto reading comprehension, 4-choice | Standard; guessing scores 25% |
| **English check** (ours) | 100 simple English questions | Makes sure the model has not lost its English |

**Dev and test splits:** the **dev** split is for everyday checking. The **test** split is hidden and used **once**, at the end, for the final numbers. If we looked at it during development, we would unconsciously tune for it, and the final numbers would be too optimistic.

### The scores
- **chrF++ (sacrebleu):** compares the model's text with a correct human text, by character and word pieces. 0 to 100, higher is better. Fast, automatic, works well for languages like Pashto.
- **Accuracy:** percentage of multiple-choice or short answers that are right (Belebele, English check).
- **COMET:** a smarter translation score that uses a neural model to judge meaning. Optional; runs in its own isolated environment (`uvx`).
- **Dialect marker rate:** share of answers containing Iranian Persian words (from `eval/dialect_markers.csv`), such as `دانشگاه` instead of `پوهنتون`.
- **Human ratings:** native speakers score answers for fluency (1–5), dialect (1–5), correctness (0/1) and faithfulness (0/1). See `docs/guides/rating-guide.md`.

### Blind rating (`eval/blind.py`)
- **What:** the sheet hides which model wrote each answer and shuffles them; `key.csv` holds the answer key.
- **Why:** if you know which model wrote an answer, you unconsciously favour one. Blind rating removes that bias.
- **Second rater and agreement:** a second native speaker rates 20%. If you agree within 1 point at least 80% of the time, the ratings are trustworthy (Phase 2: 91.7%).

### GlotLID and fasttext
- **What:** GlotLID is a language-identification model ("which language is this text?"). It runs on **fasttext**, a fast text-classification library (we use the `fasttext-predict` package, which works on Windows).
- **Why:** to check answers are in the right language.
- **Finding:** it confirms Pashto, but labels Afghan Dari as Persian (`fas_Arab`). It cannot tell Dari from Iranian Persian, so we also need dialect markers and human ratings.

---

## 5. Hardware and remote work

### GPU and CUDA
- **GPU:** a graphics card. It does thousands of calculations at once, which is exactly what AI models need. A model that takes minutes per answer on a normal processor answers in seconds on a GPU.
- **VRAM:** the GPU's own memory. An 8B model needs about 16 GB, so we rent cards with 24 GB or more.
- **CUDA:** NVIDIA's software that lets programs use the GPU.

### RunPod
- **What:** a website where you rent a GPU computer by the hour.
- **Why:** buying a big GPU costs thousands; renting one for a few hours cost about $4 for the whole Phase 2 baseline.
- **Lessons:** files in `/root` can be deleted when the pod stops; `/workspace` usually survives. Always download results before stopping the pod. Stop the pod when finished, or it keeps billing.

### SSH, SSH tunnel and scp
- **SSH:** a secure way to log in to another computer and type commands on it from your PC (`ssh root@<ip> -p <port>`).
- **SSH tunnel:** `ssh -N -L 8002:localhost:8002 ...` connects a port on your PC to a port on the GPU machine, so programs on your PC can talk to the model as if it were local. Used for drafting in Phase 3.
- **scp:** "secure copy": copies files between computers over SSH. (We used Jupyter's download button instead.)

### tmux
- **What:** a "terminal inside the remote computer" that keeps running when you disconnect.
- **Why:** model runs take hours. Without tmux, closing your laptop stops the run.
- **Key ideas:** one session (`tmux new -s eval`), several windows (window 0: server, window 1: evaluation). Come back with `tmux attach -t eval`. The green bar at the bottom means you are inside tmux.
- **Browser warning:** in a browser terminal, Ctrl+W closes the tab; type tmux commands instead of shortcuts there.

### Jupyter
- **What:** a web page on the GPU machine with a file browser and terminal.
- **Why we used it:** to download result files with a right-click.

---

## 6. Serving: running a model so others can use it

### vLLM
- **What:** a program that loads a model onto the GPU and answers requests very fast. It serves many requests at once and manages GPU memory cleverly.
- **Why:** plain `transformers` answers one request at a time and is slow. vLLM made the Phase 2 baseline (about 1,900 questions per model) take about an hour.
- **Where:** `uv run vllm serve Qwen/Qwen3-8B --port 8002 --max-model-len 4096`. Used in Phase 2 (evaluation), Phase 3 (drafting), Phase 5 (serving the final model).
- **Port:** a numbered "door" on a computer. Our server listens on port 8002. "Address already in use" means another server is already on that door.

### OpenAI-compatible API
- **What:** a standard way for programs to send a chat message to a model and get the answer back (`/v1/chat/completions`). vLLM speaks this "language".
- **Why:** our harness and drafting script can talk to any server that speaks it, without special code per model.

### FastAPI and uvicorn (Phase 5)
- **FastAPI:** a Python library for building a web API, our own front door to the model with our own rules (safety filters, limits, logging).
- **uvicorn:** the program that runs the FastAPI app.

### Docker (Phase 5)
- **What:** packs the app and everything it needs into a "container" that runs the same on any computer.
- **Why:** an organisation can run our model with one command, without installing anything else.

### Gradio and Hugging Face Spaces (Phase 6)
- **Gradio:** builds a simple chat web page for the model in a few lines of Python.
- **Spaces (ZeroGPU):** free hosting on Hugging Face for that demo, with shared GPU time.

---

## 7. Training: teaching the model (Phase 4)

### Fine-tuning
- **What:** taking a trained model and training it a little more on our own examples (Afghan Instruct).
- **Why:** it adjusts what the model already knows towards natural Afghan Dari and Pashto, short clean answers, and following instructions. It does not teach language from zero.

### LoRA and QLoRA
- **LoRA:** instead of changing all 8 billion numbers in the model, we add small extra layers ("adapters", a few million numbers) and train only those. Much cheaper and faster.
- **Quantisation (4-bit, NF4):** storing the model's numbers with less precision (4 bits instead of 16), so it fits in less GPU memory.
- **QLoRA = LoRA on a 4-bit model.** It lets us fine-tune an 8B model on one rented GPU in a few hours for a few dollars. Decision record: ADR-002.

### PEFT, TRL, bitsandbytes, accelerate, PyTorch
| Library | Job |
| --- | --- |
| **PyTorch** (`torch`) | The engine underneath: does the maths on the GPU |
| **bitsandbytes** | Loads the model in 4-bit (the "Q" in QLoRA) |
| **PEFT** | Adds and trains the LoRA adapters |
| **TRL** | Runs supervised fine-tuning (SFT) on chat examples |
| **accelerate** | Handles GPU details so the same code runs on different machines |

### Training mix (`data/build_mix.py`)
- **What:** the final training file: Afghan Instruct (repeated twice so it weighs more) plus about 15% English conversations (OASST1, Apache 2.0) so the model keeps its English.
- **Validation split:** 5% of Afghan items held back to check learning during training.
- **Decontamination:** removes any training item that overlaps AfghanEval or FLORES+. Otherwise the model could memorise test answers and look better than it is.

### MLflow
- **What:** a logbook for experiments: records settings, scores and results of each run.
- **Why:** when you train several runs, you must know exactly which settings gave which result.
- **Where:** the harness logs to the experiment "afghaneval" (`--no-mlflow` turns this off, as on the GPU). Training runs log here too.

---

## 8. Shrinking the model (Phase 5)

### AWQ (with llmcompressor)
- **What:** a way to compress the fine-tuned model to 4-bit for **GPU** serving, keeping quality high.
- **Why:** a smaller model is cheaper and faster to serve with vLLM.

### GGUF (with llama.cpp)
- **What:** a model file format for running on **normal computers without a GPU** (CPU), for example with llama.cpp or Ollama.
- **Why:** NGOs and users can run the model privately on their own laptop, so their text never leaves their machine. Decision record: ADR-003.

---

## 9. How we work: documents and rules

| Practice | What it is | Why |
| --- | --- | --- |
| **Docs-as-code** | All project documents are Markdown files in the repo (`docs/`) | Versioned with Git, reviewed in PRs, like a tech-company AI lab |
| **PRD, charter, design docs** | Product requirements, project plan, technical design, data plan, evaluation plan, safety, launch, operations, close-out | Each answers one question (what, why, how, how measured, how safe) |
| **ADR** (Architecture Decision Record) | A short document per big decision (`docs/adr/001` to `005`) | Records what we chose, the options, and why, so it is never argued again from memory |
| **Change request (CR)** | A document for changes to scope, dates or budget (`docs/changes/`) | Controlled change, as in a real company |
| **Registers** | `risks.csv`, `licences.csv`, `decisions.csv` | Lists we only add to: every risk, every data licence, every decision |
| **Status reports** | Short weekly updates (`docs/status/`) | Anyone can see progress, cost and risks |
| **CLAUDE.md files** | Instructions for AI coding assistants working in the repo | Keeps assistants following project rules (never commit the test split, Apache-only drafting) |
| **Licences** | Apache 2.0 (code), CC BY 4.0 (our data), CC BY-SA 4.0 (FLORES+, Belebele, loaded by script only), Llama Community (if Llama is released) | We may only use and share what licences allow |
| **Drafting rule (ADR-004)** | Only Qwen (Apache 2.0) drafts training data; never GPT, Gemini, Claude or Llama outputs | Those providers' terms forbid training other models on their outputs |

---

## 10. Quick dictionary

| Word | Meaning |
| --- | --- |
| Base model | The ready-trained model we start from (Qwen3-8B, Llama 3.1 8B) |
| Fine-tune | Train a ready model a little more on our own data |
| Adapter (LoRA) | The small extra part we train instead of the whole model |
| Prompt | The text we send to the model |
| Temperature | How random the model's answers are (0 = always the same; higher = more varied) |
| Top-p | Another randomness setting: only consider the most likely words |
| Max new tokens | The longest answer allowed (512 for us) |
| Repetition loop | The model repeats the same words until it hits the limit |
| Dev / test split | Everyday checking set / hidden final exam |
| Decontamination | Removing training data that overlaps the tests |
| Gated | Download requires accepting terms on Hugging Face |
| Freeze | Fix the data or code version so results are reproducible |
| Tag | A named bookmark in Git history (`data-v0.1`) |
| Pod | A rented GPU computer on RunPod |
| Port | A numbered "door" a server listens on (8002) |
