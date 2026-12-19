"""LLM clients with enforceable budgets, disk caching and robust JSON parsing.

The base language model M is fixed across creator and executor (C_i = (M, H^C_i),
E_j = (M, H^E_j)); only harness models evolve.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable


class BudgetExhausted(RuntimeError):
    """Raised *before* an operation that would exceed the remaining budget (Sec. 19.5)."""


@dataclass
class Usage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    calls: int = 0
    search_calls: int = 0
    seconds: float = 0.0

    @property
    def tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens

    def add(self, other: "Usage") -> None:
        self.prompt_tokens += other.prompt_tokens
        self.completion_tokens += other.completion_tokens
        self.calls += other.calls
        self.search_calls += other.search_calls
        self.seconds += other.seconds

    def to_dict(self) -> dict:
        return {"prompt_tokens": self.prompt_tokens, "completion_tokens": self.completion_tokens,
                "tokens": self.tokens, "llm_calls": self.calls, "search_calls": self.search_calls,
                "seconds": round(self.seconds, 3)}


class Budget:
    """Global computational budget B expressed in *cost units*.

    cost = tokens / 1000 + search_calls * search_cost. Every LLM call and search call is
    charged; an operation is refused when the remaining budget is below its reservation.
    Accounts are tagged by purpose so that executor, creator, validation and controller
    costs can be reported separately (RQ6).
    """

    def __init__(self, total: float = float("inf"), search_cost: float = 0.05,
                 reserve_per_call: float = 0.5):
        self.total = total
        self.search_cost = search_cost
        self.reserve_per_call = reserve_per_call
        self.spent = 0.0
        self.by_purpose: dict[str, Usage] = {}
        self._local = threading.local()
        self._lock = threading.Lock()

    @property
    def _purpose_stack(self) -> list[str]:
        st = getattr(self._local, "stack", None)
        if st is None:
            st = self._local.stack = ["unattributed"]
        return st

    # -- purpose attribution -------------------------------------------------
    def purpose(self, name: str):
        budget = self

        class _Ctx:
            def __enter__(self_inner):
                budget._purpose_stack.append(name)

            def __exit__(self_inner, *exc):
                budget._purpose_stack.pop()

        return _Ctx()

    @property
    def current_purpose(self) -> str:
        return self._purpose_stack[-1]

    @property
    def remaining(self) -> float:
        return self.total - self.spent

    @property
    def remaining_fraction(self) -> float:
        if self.total == float("inf"):
            return 1.0
        return max(0.0, self.remaining / self.total)

    def check(self, reservation: float | None = None) -> None:
        r = self.reserve_per_call if reservation is None else reservation
        if self.remaining < r:
            raise BudgetExhausted(f"budget exhausted: spent={self.spent:.2f} total={self.total:.2f}")

    def charge_llm(self, prompt_tokens: int, completion_tokens: int, seconds: float = 0.0) -> None:
        cost = (prompt_tokens + completion_tokens) / 1000.0
        with self._lock:
            self.spent += cost
            u = self.by_purpose.setdefault(self.current_purpose, Usage())
            u.add(Usage(prompt_tokens, completion_tokens, 1, 0, seconds))

    def charge_search(self, n: int = 1) -> None:
        self.check(self.search_cost * n)
        with self._lock:
            self.spent += self.search_cost * n
            u = self.by_purpose.setdefault(self.current_purpose, Usage())
            u.search_calls += n

    def report(self) -> dict:
        return {"total": self.total, "spent": round(self.spent, 3),
                "by_purpose": {k: v.to_dict() for k, v in self.by_purpose.items()}}


# ---------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------

def parse_json(text: str) -> Any:
    """Parse JSON produced by an LLM, tolerating fences and surrounding prose."""
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fence:
        text = fence.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    for open_c, close_c in (("{", "}"), ("[", "]")):
        start = text.find(open_c)
        end = text.rfind(close_c)
        if start != -1 and end > start:
            try:
                return json.loads(text[start:end + 1])
            except json.JSONDecodeError:
                continue
    raise ValueError(f"could not parse JSON from LLM output: {text[:200]!r}")


# ---------------------------------------------------------------------------
# Clients
# ---------------------------------------------------------------------------

@dataclass
class LLMResponse:
    text: str
    prompt_tokens: int
    completion_tokens: int
    cached: bool = False
    seconds: float = 0.0


class LLM:
    """Abstract base. Subclasses implement ``_complete``."""

    model: str = "abstract"

    def __init__(self, budget: Budget | None = None, cache_dir: str | os.PathLike | None = None,
                 temperature: float = 0.0, seed: int = 0):
        self.budget = budget or Budget()
        self.cache_dir = Path(cache_dir) if cache_dir else None
        if self.cache_dir:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.temperature = temperature
        self.seed = seed
        self.usage = Usage()
        self.calls_made = 0
        self.cache_hits = 0
        self.fresh_seconds = 0.0

    # subclasses -------------------------------------------------------------
    def _complete(self, messages: list[dict], json_mode: bool, max_tokens: int) -> LLMResponse:
        raise NotImplementedError

    # public ----------------------------------------------------------------
    def _cache_key(self, messages, json_mode, max_tokens) -> str:
        blob = json.dumps({"m": self.model, "msgs": messages, "j": json_mode, "t": self.temperature,
                           "s": self.seed, "mx": max_tokens}, sort_keys=True)
        return hashlib.sha256(blob.encode()).hexdigest()

    def chat(self, messages: list[dict], json_mode: bool = True, max_tokens: int = 512) -> LLMResponse:
        self.budget.check()
        self.calls_made += 1
        key = self._cache_key(messages, json_mode, max_tokens)
        resp = None
        if self.cache_dir:
            p = self.cache_dir / key[:2] / f"{key}.json"
            if p.exists():
                try:
                    d = json.loads(p.read_text())
                    resp = LLMResponse(d["text"], d["pt"], d["ct"], cached=True)
                    self.cache_hits += 1
                except (json.JSONDecodeError, KeyError):
                    resp = None
        if resp is None:
            t0 = time.time()
            resp = self._complete(messages, json_mode, max_tokens)
            resp.seconds = time.time() - t0
            self.fresh_seconds += resp.seconds
            if self.cache_dir:
                p = self.cache_dir / key[:2] / f"{key}.json"
                tmp = p.with_suffix(f".{os.getpid()}.{threading.get_ident()}.tmp")
                try:                     # the cache is an optimisation: a failing shared filesystem must not end a run
                    p.parent.mkdir(parents=True, exist_ok=True)
                    tmp.write_text(json.dumps({"text": resp.text, "pt": resp.prompt_tokens,
                                               "ct": resp.completion_tokens}))
                    os.replace(tmp, p)
                except OSError as e:
                    print(f"llm cache: write failed ({e}); continuing without caching this response", flush=True)
        # Cached calls are charged as if executed: cost accounting reflects the method.
        self.budget.charge_llm(resp.prompt_tokens, resp.completion_tokens, resp.seconds)
        self.usage.add(Usage(resp.prompt_tokens, resp.completion_tokens, 1, 0, resp.seconds))
        return resp

    def json(self, system: str, user: str, max_tokens: int = 512, retries: int = 1) -> Any:
        messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        last_err: Exception | None = None
        for attempt in range(retries + 1):
            resp = self.chat(messages, json_mode=True, max_tokens=max_tokens)
            try:
                return parse_json(resp.text)
            except ValueError as e:
                last_err = e
                messages = messages + [{"role": "assistant", "content": resp.text},
                                       {"role": "user", "content": "That was not valid JSON. Reply with JSON only."}]
        raise ValueError(str(last_err))


class OllamaLLM(LLM):
    """Client for a local Ollama server (default: qwen2.5:7b)."""

    def __init__(self, model: str = "qwen2.5:7b", host: str | None = None, num_ctx: int = 8192,
                 timeout: float = 300.0, **kw):
        super().__init__(**kw)
        self.model = model
        self.host = (host or os.environ.get("OLLAMA_HOST") or "http://localhost:11434").rstrip("/")
        if not self.host.startswith("http"):
            self.host = "http://" + self.host
        self.num_ctx = num_ctx
        self.timeout = timeout
        self._think: bool | None = os.environ.get("MDRHE_THINK", "0") == "1"

    def _complete(self, messages, json_mode, max_tokens) -> LLMResponse:
        payload = {"model": self.model, "messages": messages, "stream": False, "keep_alive": "30m",
                   "options": {"temperature": self.temperature, "seed": self.seed,
                               "num_ctx": self.num_ctx, "num_predict": max_tokens}}
        if json_mode:
            payload["format"] = "json"
        # Reasoning ("thinking") models would spend the num_predict budget on hidden reasoning and make costs
        # incomparable across models, so thinking is off unless MDRHE_THINK=1.
        if self._think is not None:
            payload["think"] = self._think
        last = None
        for attempt in range(4):
            req = urllib.request.Request(self.host + "/api/chat", data=json.dumps(payload).encode(),
                                         headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    d = json.loads(r.read())
                return LLMResponse(d["message"].get("content") or "", int(d.get("prompt_eval_count") or 0),
                                   int(d.get("eval_count") or 0))
            except urllib.error.HTTPError as e:
                body = e.read().decode(errors="replace")
                if e.code == 400 and "think" in body and "think" in payload:
                    payload.pop("think")          # model without a thinking switch
                    self._think = None
                    continue
                last = RuntimeError(f"HTTP {e.code}: {body[:200]}")
                time.sleep(2 * (attempt + 1))
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                last = e
                time.sleep(2 * (attempt + 1))
        raise RuntimeError(f"Ollama request failed: {last}")


class CallableLLM(LLM):
    """LLM backed by a Python function ``fn(system, user) -> str`` (used by tests and mocks)."""

    def __init__(self, fn: Callable[[str, str], str], model: str = "mock", **kw):
        super().__init__(**kw)
        self.fn = fn
        self.model = model

    def _complete(self, messages, json_mode, max_tokens) -> LLMResponse:
        system = next((m["content"] for m in messages if m["role"] == "system"), "")
        user = [m["content"] for m in messages if m["role"] == "user"][-1]
        text = self.fn(system, user)
        return LLMResponse(text, max(1, len((system + user).split())), max(1, len(text.split())))


class OpenAICompatLLM(LLM):
    """Client for an OpenAI-compatible server (vLLM, llama.cpp server, ...): ``openai:<model>@<url>``."""

    def __init__(self, model: str, base_url: str, timeout: float = 600.0, **kw):
        super().__init__(**kw)
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _complete(self, messages, json_mode, max_tokens) -> LLMResponse:
        payload = {"model": self.model, "messages": messages, "temperature": self.temperature,
                   "seed": self.seed, "max_tokens": max_tokens}
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        req = urllib.request.Request(self.base_url + "/v1/chat/completions", data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json",
                                              "Authorization": "Bearer " + os.environ.get("OPENAI_API_KEY", "none")})
        last = None
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    d = json.loads(r.read())
                u = d.get("usage") or {}
                return LLMResponse(d["choices"][0]["message"]["content"] or "", int(u.get("prompt_tokens") or 0),
                                   int(u.get("completion_tokens") or 0))
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                last = e
                time.sleep(3 * (attempt + 1))
        raise RuntimeError(f"OpenAI-compatible request failed: {last}")


def make_llm(spec: str, budget: Budget | None = None, cache_dir=None, temperature: float = 0.0,
             seed: int = 0, num_ctx: int = 16384) -> LLM:
    """``spec``: ``sim`` (simulated LLM for tests), ``openai:<model>@<url>``, or an Ollama model name."""
    if spec == "sim":
        from .sim_llm import SimLLM
        return SimLLM(budget=budget, cache_dir=None, temperature=temperature, seed=seed)
    if spec.startswith("openai:"):
        model, _, url = spec[len("openai:"):].partition("@")
        return OpenAICompatLLM(model, url or "http://localhost:8000", budget=budget, cache_dir=cache_dir,
                               temperature=temperature, seed=seed)
    return OllamaLLM(model=spec, budget=budget, cache_dir=cache_dir, temperature=temperature, seed=seed,
                     num_ctx=num_ctx)
