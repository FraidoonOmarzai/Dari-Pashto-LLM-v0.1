# All commands run through uv, using the exact versions in uv.lock.
.PHONY: setup setup-train setup-serve setup-quant setup-demo validate lint test eval comet train lock-check

setup:          ## core + dev tools (any laptop)
	uv sync

setup-train:    ## + QLoRA training stack (Linux GPU machine)
	uv sync --group train

setup-serve:    ## + vLLM serving stack (Linux GPU machine)
	uv sync --group serve

setup-quant:    ## + AWQ quantisation (Linux GPU machine; replaces the serve environment)
	uv sync --group quant

setup-demo:     ## + Gradio demo
	uv sync --group demo

validate:       ## check every dataset file
	uv run python datasets/validate.py

lint:
	uv run ruff check .

test:
	uv run pytest

eval:           ## make eval MODEL=<path-or-hf-id>
	uv run python -m eval.run --model $(MODEL) --split dev

comet:          ## make comet SRC=src.txt HYP=hyp.txt REF=ref.txt  (isolated environment, pinned)
	uvx --python 3.12 --from "unbabel-comet==2.2.7" comet-score -s $(SRC) -t $(HYP) -r $(REF)

train:          ## make train CONFIG=train/configs/run1.yaml
	uv run --group train python -m train.sft --config $(CONFIG)

lock-check:     ## fails if pyproject.toml and uv.lock disagree
	uv lock --check
