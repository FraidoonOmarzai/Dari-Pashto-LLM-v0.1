"""Model backends. All use the same decoding settings (docs/05-evaluation-plan.md §5).

- hf:      local Hugging Face model with Transformers (needs `uv sync --group train`)
- openai:  any OpenAI-compatible chat endpoint: vLLM (`vllm serve`), or a provider's
           OpenAI-compatible API. Uses only the Python standard library.
- echo:    returns the prompt; for testing the pipeline without a model
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request

TEMPERATURE = 0.3
TOP_P = 0.9
MAX_NEW_TOKENS = 512

_THINK = re.compile(r"<think>.*?</think>", re.DOTALL)


def clean(text: str) -> str:
    """Remove reasoning blocks some models emit and trim whitespace."""
    return _THINK.sub("", text or "").strip()


class EchoBackend:
    name = "echo"

    def __init__(self, model: str = "echo"):
        self.model = model

    def generate(self, messages: list[dict]) -> str:
        return messages[-1]["content"]


class HFBackend:
    name = "hf"

    def __init__(self, model: str, seed: int = 42):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed

        set_seed(seed)
        self.model_id = model
        self.tok = AutoTokenizer.from_pretrained(model)
        self.model = AutoModelForCausalLM.from_pretrained(model, dtype="auto", device_map="auto")
        self.model.eval()
        self.torch = torch

    def generate(self, messages: list[dict]) -> str:
        text = self.tok.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,  # ignored by templates that do not use it
        )
        inputs = self.tok(text, return_tensors="pt").to(self.model.device)
        with self.torch.no_grad():
            out = self.model.generate(
                **inputs,
                max_new_tokens=MAX_NEW_TOKENS,
                do_sample=True,
                temperature=TEMPERATURE,
                top_p=TOP_P,
                pad_token_id=self.tok.pad_token_id or self.tok.eos_token_id,
            )
        new_tokens = out[0][inputs["input_ids"].shape[1] :]
        return clean(self.tok.decode(new_tokens, skip_special_tokens=True))


class OpenAICompatBackend:
    """POST {base_url}/chat/completions. API key read from an environment variable."""

    name = "openai"

    def __init__(
        self,
        model: str,
        base_url: str,
        api_key_env: str = "EVAL_API_KEY",
        disable_thinking: bool = False,
        max_retries: int = 5,
        timeout: int = 120,
        send_sampling: bool = True,
        max_tokens: int = MAX_NEW_TOKENS,
    ):
        self.model = model
        self.url = base_url.rstrip("/") + "/chat/completions"
        self.key = os.environ.get(api_key_env, "")
        self.disable_thinking = disable_thinking
        self.max_retries = max_retries
        self.timeout = timeout
        # Some hosted APIs reject temperature/top_p (e.g. Claude 4.7+ and Claude 5 models)
        self.send_sampling = send_sampling
        self.max_tokens = max_tokens

    def generate(self, messages: list[dict]) -> str:
        body = {"model": self.model, "messages": messages, "max_tokens": self.max_tokens}
        if self.send_sampling:
            body["temperature"] = TEMPERATURE
            body["top_p"] = TOP_P
        if self.disable_thinking:  # vLLM-served reasoning models such as Qwen3
            body["chat_template_kwargs"] = {"enable_thinking": False}
        data = json.dumps(body).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self.key:
            headers["Authorization"] = f"Bearer {self.key}"
        delay = 2.0
        for attempt in range(self.max_retries):
            req = urllib.request.Request(self.url, data=data, headers=headers, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
                return clean(payload["choices"][0]["message"].get("content") or "")
            except urllib.error.HTTPError as exc:
                if exc.code in (429, 500, 502, 503, 504) and attempt < self.max_retries - 1:
                    time.sleep(delay)
                    delay *= 2
                    continue
                detail = exc.read().decode("utf-8", "replace")[:500]
                raise RuntimeError(f"HTTP {exc.code} from {self.url}: {detail}") from exc
            except urllib.error.URLError:
                if attempt < self.max_retries - 1:
                    time.sleep(delay)
                    delay *= 2
                    continue
                raise
        raise RuntimeError("unreachable")


def make_backend(kind: str, model: str, base_url: str | None = None, api_key_env: str = "EVAL_API_KEY",
                 disable_thinking: bool = False, send_sampling: bool = True,
                 max_tokens: int = MAX_NEW_TOKENS):
    if kind == "echo":
        return EchoBackend(model)
    if kind == "hf":
        return HFBackend(model)
    if kind == "openai":
        if not base_url:
            raise ValueError("--base-url is required for the openai backend")
        return OpenAICompatBackend(model, base_url, api_key_env, disable_thinking,
                                   send_sampling=send_sampling, max_tokens=max_tokens)
    raise ValueError(f"Unknown backend: {kind}")