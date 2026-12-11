# MDRHE on SWE-bench Lite: smoke-test report

Date: 2026-12-11. Branch `dev`. All numbers come from `runs/swe_suite/*` and were produced by
`.venv/bin/python -m mdrhe compare runs/swe_suite/*`.

## TL;DR

- **The setup works end to end.** The loop (executor model → patch → official SWE-bench harness →
  diagnosis → model transformation → gate → held-out test) runs on real SWE-bench Lite instances
  with local open models (qwen2.5:7b and qwen3-coder:30b on Ollama).
- **Every evolving configuration did better than the static harness (B0) on the held-out test.**
  With qwen3-coder:30b, resolved instances went from 4/28 (B0) to 5/28 (B9 MDRHE), 7/28 (B6 MDE
  executor-only) and 10/28 (B1 fixed creator, free edits).
- **Full MDRHE (B9) did not win in this smoke test.** The best configuration was **B1**: it lets
  the LLM rewrite the harness freely and accepts every rewrite without a gate. B1 also costs the
  most, using about 3–4× more tokens per task.
- **The main reason is the gate, not the model-driven machinery.** The acceptance gate scores
  each candidate on a dev set of only 8 instances. On 8 instances the score noise (about ±0.1)
  is far larger than the gate's threshold (+0.02). Useful changes (adding issue analysis, a
  patch-validation loop, more context) were rejected at least once, sometimes because they scored
  slightly negative. B1 skipped the gate, so it kept them.
- **MDRHE's advantages showed up in cost and structure rather than in the number of resolved
  issues:**
  - The evolved executors stayed small, typed and inspectable.
  - Per-task cost stayed about 4–8k tokens, against 14–18k for B1.
  - Each change is a named rule with provenance.
  - On sympy, the creator learned repository-specific rules.

Treat these as smoke-test numbers: there are 28 test instances, 1–3 seeds and two small local
models. They are useful for debugging and choosing direction. They are not paper results.

## 1. Setup

### Task set

- SWE-bench Lite (`princeton-nlp/SWE-bench_Lite`), with each **repository treated as a task type**.
- Instances were filtered to those whose gold patch resolves under our arm64 harness and whose
  tests finish in under 120 s (the gold profile is in `runs/swe/gold_profile.json`; 80 of 81
  candidates passed). They were then shuffled with seed 0 (`experiments/swe/selection.json`).

| split | django | sympy | pytest | total | role |
|---|---|---|---|---|---|
| evolution stream | 8 | 6 | – | 14 | drives diagnosis; django first, sympy after the change point |
| dev (gate) | 4 | 4 | – | 8 | the gate scores candidates here |
| test (held out) | 12 | 8 | 8 | 28 | reported numbers; pytest is never seen during evolution |

### Harness and oracle

- The official `swebench==4.0.4` evaluation runs in Docker with images built locally for arm64
  (`--namespace none`).
- Each result is cached per (instance, patch hash), so a patch is never evaluated twice.
- **Headline metric: resolved.** A patch counts as resolved only if all FAIL_TO_PASS and
  PASS_TO_PASS tests pass.
- **Shaped score**, used only as the learning signal. A resolved instance scores 1.0. Otherwise
  partial credit adds up, to at most 0.8:
  - 0.05 for a non-empty patch;
  - 0.25 if the patch edits a file the gold patch edits;
  - up to 0.5 for the share of FAIL_TO_PASS tests fixed. This part is halved if any PASS_TO_PASS
    test breaks.

### Initial executor (E0, `swe_pipeline`)

`ReadIssue → SearchCode(BM25, top_k 10) → PickFile(n_files 1) → ReadCode → WritePatch (SEARCH/REPLACE) → Submit`

### Configurations

The baselines come from `docs/idea/baselines.md`. Every configuration uses the same loop; only
the parts that are allowed to change differ.

| id | what can change | how changes are made | gate |
|---|---|---|---|
| B0 | nothing | – | – |
| B1 | executor | the fixed creator lets the LLM rewrite the whole harness (non-MDE) | none, every edit is accepted |
| B5 | executor | free rewrites plus a portfolio of hand-written harnesses (non-MDE) | portfolio gate on dev |
| B6 | executor | typed M2M rules over the executor metamodel (MDE) | dev gate |
| B9 | executor **and** creator | MDE rules plus higher-order transformations (HOTs) that mine diagnostics, synthesize and specialize rules, and tune policies | dev gate plus creator regression suite |

Budget for every run: 8 evolution steps, a batch of 4, a change point at step 4, 3 candidates
per step, and `num_ctx` 16384.

## 2. Results

### 2.1 qwen3-coder:30b (seed 0)

| config | resolved (test, /28) | shaped score | localization hit | empty patches | F2P share | tokens / task | evolution tokens | exec. candidates (accepted) |
|---|---|---|---|---|---|---|---|---|
| B0 static | 4 | 0.234 | 0.46 | 0.29 | 0.16 | 4.2k | – | – |
| **B1 free edits, ungated** | **10** | **0.474** | **0.71** | **0.00** | **0.39** | 18.2k | 3.4M | 10 (7) |
| B6 MDE executor | 7 | 0.386 | 0.61 | 0.00 | 0.27 | 6.1k | 1.2M | 16 (3) |
| B9 MDRHE | 5 | 0.328 | **0.71** | 0.07 | 0.21 | 7.8k | 1.4M | 15 (4) |

Instance-level comparison:

- B1 resolves every instance that B9 resolves, plus 5 more (django-12708, django-13315,
  sympy-12481, sympy-13647, sympy-17139). With n=28 this is suggestive, not significant (exact
  sign test p ≈ 0.06).
- Against B6, B1 resolves 4 instances that B6 does not, and B6 resolves 1 that B1 does not
  (django-13590).
- On the unseen pytest repository, B1, B6 and B9 each resolve the same 2/8.

### 2.2 qwen2.5:7b (seeds 0–2; B5 only seed 0)

| config | resolved per seed (/28) | mean resolved | mean shaped score | tokens / task | evolution tokens |
|---|---|---|---|---|---|
| B0 static | 1 | 1.0 (3.6%) | 0.145 | 3.9k | – |
| **B1 free edits, ungated** | 4 / 3 / 4 | **3.7 (13.1%)** | **0.220** | 15.4k | 2.9M |
| B5 adaptive non-MDE | 2 | 2.0 | 0.166 | 6.0k | 4.5M |
| B6 MDE executor | 1 / 2 / 1 | 1.3 (4.8%) | 0.164 | 4.8k | 0.8M |
| B9 MDRHE | 1 / 1 / 3 | 1.7 (6.0%) | 0.184 | 5.2k | 1.2M |

- With the 7b model the learning signal is weak: most candidates score exactly +0.000 on dev and
  get rejected.
- B9 seed 2 was the one run that made real progress. It accepted a sympy-specialized rule
  (`n_files 2, context_lines 100, max_chars 15000`), and the share of empty patches dropped from
  0.25 to 0.04.
- B5's portfolio gate accepted only 1 of 24 candidates.

### 2.3 What each run learned (final executors)

- **B1 (30b):**
  - `SearchCode(top_k 20, issue paths first) → PickFile(n_files 5) → LocalizeElements(8) → ReadCode(150 lines, 20k chars) → AnalyzeIssue → WritePatch(max_edits 7) → ValidatePatch(lint)`
  - It also adds a repair loop, `patch_invalid ∧ ¬patch_empty → WritePatch`.
  - It reached this large executor through 7 accepted rewrites. Three of them lowered the dev
    score (−0.11, −0.09, −0.08) but were kept anyway.
- **B1 (7b, all seeds):** converged to nearly the same executor: issue paths first, then
  IssueAnalysis, then a compile-validation repair loop.
- **B6 (30b):** `IssueAnalysis → SearchCode(top_k 20) → PickFile → ElementLocalization → ReadCode → WritePatch` (3 accepted rules).
- **B9 (30b):**
  - `SearchCode(top_k 20) → LocalizeElements(5) → PickFile(n_files 3) → ReadCode → AnalyzeIssue → WritePatch`
  - It has two loops guarded only by `budget_available`, which spend tokens without adding
    value (see limitations).
  - Its creator gained, through HOTs:
    - 2 mined diagnostics;
    - 2 synthesized rules (`InsertIssueAnalysisBeforePatchGeneration`, `InsertElementLocalizationForSympy`);
    - one reified rule, one specialized rule and one tuned selection policy.
  - All 7 HOTs passed the creator regression suite.

## 3. Why B1 beat MDRHE here

1. **The gate is noisier than its threshold.** Look at one candidate in the B9 30b log,
   "insert IssueAnalysis before PatchGeneration":
   - it scored −0.162 at step 2;
   - it scored −0.056 and −0.081 a few steps later;
   - it was finally accepted at +0.044.

   The baseline dev score for an *unchanged* executor also moved between 0.50 and 0.34 from step
   to step. The reasons are LLM sampling and the window of focus tasks. With 8 dev instances and
   a +0.02 threshold, the gate mostly accepts or rejects at random. Its bias is toward rejection,
   because a tie counts as a rejection.
2. **The benefits come from combining several steps.** The changes that helped on test (issue
   paths first, issue analysis, wider context, a validation-and-repair loop) each scored about
   ±0 alone on 8 dev tasks. B1 adds them together in one rewrite and never asks whether each one
   pays off on its own. MDE rules change one thing at a time, and each change must clear the
   gate separately.
3. **For these models, larger pipelines pay off on test.** B1's executors cost 3–4× more tokens
   per task and resolve 2–3× more instances. The gate's guard against regressions mostly blocked
   those gains.

None of these reasons comes from typed models, rules or HOTs themselves. MDE runs that got
through the gate learned the same steps that B1 found (IssueAnalysis, ElementLocalization,
top_k 20), but fewer of them.

## 4. What this suggests changing (not done yet)

- **A gate that tolerates noise.** Use more dev instances (at least 20) or repeated runs per
  candidate, accept ties that are not regressions, and use a paired per-instance test instead of
  a fixed +0.02 threshold.
- **Composite rules.** Let the creator propose a short sequence of rules, gated together, so
  that steps that only help in combination can be accepted.
- **Structural check for budget-only loops.** Reject a loop whose only guard is
  `budget_available`. B9 30b accepted two such loops.
- **A cost-aware objective.** Report resolved per 1k tokens next to the raw resolved rate. B1's
  advantage is partly bought with tokens.
- **Rerun B5 and B9 at matched compute.** Give them more steps and candidates, about the same
  total LLM budget B1 uses.

## 5. Limitations and caveats

- **Small n:**
  - The test set has 28 instances and the dev set has 8.
  - qwen2.5:7b ran 3 seeds, qwen3-coder:30b ran 1, and B5 ran 1.
  - One extra resolved instance is 3.6 points.
- **Selection bias:** only instances whose gold patch resolves on arm64 with tests under 120 s
  were used. They are easier and faster than Lite as a whole. These numbers cannot be compared
  with published SWE-bench Lite leaderboards.
- **The shaped score uses the gold file list** ("edits a gold file"). That is oracle information
  in the learning signal. It is fine for studying the loop, but it must be removed or reported for
  any headline claim. The resolved numbers themselves do not depend on it.
- **Fixes made during the experiment.** Runs made before the fixes were moved to
  `runs/swe_suite_v1_pre_fix/` and are not reported. The fixes were:
  - patch application and recovery;
  - name-insensitive deduplication of candidates;
  - one specialization per (parent rule, task semantics);
  - a domain-loss bug that made every non-MDE candidate invalid. After that bug was fixed, B1 and
    B5 were rerun.

  The qwen2.5 B9 runs still ran before the specialization fix, so they repeated the same
  specialization many times.
- **External agents such as SWE-agent and Agentless were not run.** "Baselines" here means the
  configurations in `docs/idea/baselines.md`.
- **Local open models only.** The ranking may change with stronger models, because a gate with
  less noise matters less when every candidate is clearly better or worse.

## 6. Reproducing

```bash
# one-off: gold profile + selection already in experiments/swe/selection.json
MODEL=qwen2.5:7b      scripts/swe_suite.sh "0 1 2" "B0 B1 B5 B6 B9"
MODEL=qwen3-coder:30b scripts/swe_suite.sh "0"     "B0 B1 B6 B9"
.venv/bin/python -m mdrhe compare runs/swe_suite/*
```

Environment variables: `MDRHE_PARALLEL=4` for executor tasks and `MDRHE_SWE_WORKERS=8` for
harness workers. Logs are in `runs/logs/swe_<config>_<model>_s<seed>.log`.
