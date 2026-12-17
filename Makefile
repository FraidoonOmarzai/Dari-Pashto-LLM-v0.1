# Dari-Pashto-LLM-v0.1
# All commands run through uv, using the exact versions in uv.lock. Run `make help` to list them.

BACKEND ?= hf
MASTER  ?= datasets/afghaneval/private/master.csv
INSTRUCT ?= datasets/afghan-instruct/private/instruct_master.csv
export PYTHONUTF8 := 1

.PHONY: help setup setup-train sheet validate test lint eval comet glotlid blind-export blind-score

help:           ## list all commands
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

setup:          ## install core packages and dev tools
	uv sync

setup-train:    ## also install torch and transformers (needed to run a real model)
	uv sync --group train

sheet:          ## master sheet -> dev.jsonl + test.jsonl (fills ids and splits, shows progress)
	uv run python scripts/sheet_to_jsonl.py $(MASTER)

validate:       ## check every dataset file
	uv run python datasets/validate.py

test:           ## run the tests
	uv run pytest -q

lint:           ## check code style
	uv run ruff check .

eval:           ## make eval MODEL=<id> [BACKEND=hf|openai|echo] [ARGS="--limit 10 --run-name x"]
	uv run python -m eval.run --backend $(BACKEND) --model $(MODEL) $(ARGS)

comet:          ## make comet SRC=src.txt HYP=hyp.txt REF=ref.txt
	uvx --python 3.12 --from "unbabel-comet==2.2.7" comet-score -s $(SRC) -t $(HYP) -r $(REF)

glotlid:        ## show GlotLID language labels for AfghanEval items
	uv run python -m eval.glotlid_check

blind-export:   ## make blind-export RUNS="eval/outputs/a eval/outputs/b" NAME=dryrun
	uv run python -m eval.blind export --runs $(RUNS) --name $(NAME)

blind-score:    ## make blind-score NAME=dryrun
	uv run python -m eval.blind score --name $(NAME)

instruct:       ## Afghan Instruct sheet -> prs.jsonl + pbt.jsonl, with progress report
	uv run python scripts/instruct_sheet_to_jsonl.py $(INSTRUCT)

draft:          ## make draft L=prs_AF CAT=everyday N=30 [MODE=instructions]
	uv run python drafting/draft.py --lang $(L) --category $(CAT) --n $(or $(N),30) --mode $(or $(MODE),full)

mix:            ## build the training mix (needs HF_TOKEN for FLORES+ decontamination)
	uv run python data/build_mix.py
