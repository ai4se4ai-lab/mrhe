"""Model interpreter: executes an executor model directly (the operational semantics of
MM_E). :mod:`mdrhe.runtime.codegen` provides the equivalent model-to-text generator
that emits a standalone LangGraph program (T_G, Sec. 8.4)."""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from ..benchmarks.synthetic import Task, World
from ..llm import LLM
from ..metamodels.executor import TERMINAL, Capability, ExecutorHarness, State
from ..validation.structural import check_executor
from .nodes import NODE_IMPLS, Env, ExecutorStepLimit, RunContext, n_synthesize, next_state


@dataclass
class RunResult:
    task_id: str
    answer: Any
    status: str
    ctx: RunContext
    seconds: float
    error: str | None = None


def _summ(v: Any) -> Any:
    if isinstance(v, str):
        return v[:160]
    if isinstance(v, list):
        return [_summ(x) for x in v[:8]]
    if isinstance(v, dict):
        return {k: _summ(x) for k, x in list(v.items())[:8]}
    return v


def run_executor(E: ExecutorHarness, task: Task, world: World, llm: LLM, check: bool = True) -> RunResult:
    if check:
        v = check_executor(E)
        if v:
            ctx = RunContext(task.question, 0, 0, 0)
            return RunResult(task.id, "", "invalid_harness", ctx, 0.0, "; ".join(v))
    swe = E.domain == "swe"
    impls = NODE_IMPLS
    if swe:
        from . import swe_nodes
        impls = swe_nodes.NODE_IMPLS
        ctx = swe_nodes.make_context(task, E)
        env = swe_nodes.make_env(task, llm, llm.budget.charge_search)
    else:
        ctx = RunContext(task.question, E.policy.max_search_calls, E.policy.max_steps, E.policy.max_llm_calls)

        def search(q: str, k: int) -> list[str]:
            llm.budget.charge_search(1)
            return world.index.search(q, k)

        env = Env(llm, search, world.docs)
    t0 = time.time()
    cur = E.workflow.initial
    error = None
    try:
        while True:
            state: State = E.state(cur)
            if state is None or state.capability not in impls:
                error = f"undefined_state:{cur}"
                ctx.status = "invalid_harness"
                break
            if ctx.steps >= ctx.max_steps:
                error = "step_limit"
                break
            ctx.steps += 1
            before = (ctx.search_calls, ctx.llm_calls)
            out = impls[state.capability](ctx, state, env)
            ctx.trace.append({"step": ctx.steps, "state": state.name, "capability": state.capability.value,
                              "out": _summ(out), "search_calls": ctx.search_calls - before[0],
                              "llm_calls": ctx.llm_calls - before[1]})
            if state.capability in TERMINAL:
                break
            nxt = next_state(E, cur, ctx)
            if nxt is None:
                error = f"no_transition_from:{cur}"
                break
            cur = nxt
    except ExecutorStepLimit as e:
        error = str(e)
    if ctx.status == "invalid_harness":
        return RunResult(task.id, ctx.answer or "", ctx.status, ctx, time.time() - t0, error)
    if ctx.status == "running" and swe:
        from .swe_nodes import n_swe_deliver
        n_swe_deliver(ctx, State("forced", Capability.REPORT_INSUFFICIENT), env)
        ctx.status = "forced_termination"
    if ctx.status == "running":
        # forced termination: best-effort answer (cost is charged like any other call)
        if ctx.answer in (None, "", []) and ctx.llm_calls < ctx.max_llm_calls + 1:
            ctx.max_llm_calls += 1
            try:
                n_synthesize(ctx, State("forced", Capability.ANSWER_SYNTHESIS), env)
            except ExecutorStepLimit:
                pass
        ctx.status = "forced_termination"
    return RunResult(task.id, ctx.answer, ctx.status, ctx, time.time() - t0, error)
