# MDRHE — Model-Driven Recursive Harness Engineering

Reference implementation of the approach described in [docs/idea/mrhe-v0.md](docs/idea/mrhe-v0.md), with the
controlled baselines of [docs/idea/baselines.md](docs/idea/baselines.md) (§11, B0–B9).

Creator and executor harnesses are explicit models. Executors evolve through contract-governed
model-to-model (M2M) transformations, creators evolve through higher-order transformations (HOTs), and a
MAPE-K controller decides when each level evolves. A provenance model supports counterfactual
change-impact analysis and rollback.

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[mde,langgraph,dev]'
.venv/bin/python -m pytest -q                                         # offline tests (mock LLM)
.venv/bin/python -m mdrhe --model mock run --baseline B9 --steps 8    # end-to-end without a model server
.venv/bin/python -m mdrhe --model qwen2.5:7b run --baseline B9 --steps 10 --change 5 --dev 4
.venv/bin/python -m mdrhe report runs/B9-mdrhe-qwen2.5_7b-s0          # timeline, provenance, rule library
.venv/bin/python -m mdrhe --model qwen2.5:7b phi runs/B9-mdrhe-qwen2.5_7b-s0   # creator capability Phi(C_i)
.venv/bin/python -m mdrhe --model qwen2.5:7b run --baseline B0,B4,B6,B9        # compare configurations
.venv/bin/python -m mdrhe codegen sequential       # M2T: executor model -> LangGraph program
.venv/bin/python -m mdrhe ecore --out metamodels   # export metamodels as .ecore (PyEcore)
```

Any Ollama model can be used (`--model qwen2.5:7b`, `llama3.1:8b`, ...). LLM calls are cached on disk
(`.cache/llm`) keyed by the full prompt, so reruns are deterministic at temperature 0. Cached calls are still
charged to the budget.

## Mapping from the design document to code

| Design (mrhe-v0.md) | Module |
|---|---|
| §5 Executor metamodel MM_E: typed capabilities, data-flow signatures, guards, params | [mdrhe/metamodels/executor.py](mdrhe/metamodels/executor.py) |
| §5.3, §19.1–19.2 OCL-style constraints, typed data flow, bounded cycles, verification obligation | [mdrhe/validation/structural.py](mdrhe/validation/structural.py) |
| §6 Creator metamodel MM_C (diagnostics, rule library, selection/evaluation/evolution policies, HOTs) | [mdrhe/metamodels/creator.py](mdrhe/metamodels/creator.py) |
| §7 Runtime models: execution evidence (oracle kept separate), failure models, evolution state | [mdrhe/metamodels/runtime.py](mdrhe/metamodels/runtime.py), [mdrhe/runtime/monitor.py](mdrhe/runtime/monitor.py) |
| §7.3 Diagnosis T_D (declarative diagnostic rules), problem clustering | [mdrhe/creator/diagnosis.py](mdrhe/creator/diagnosis.py) |
| §8.1 Rules R = ⟨P,G,A,Q,I,V⟩, condition DSL, HOT metamodel | [mdrhe/metamodels/transformation.py](mdrhe/metamodels/transformation.py) |
| §8 Independent M2M engine: semantic pattern matching with NACs, slot instantiation, rewrite actions, postconditions, invariants, replay | [mdrhe/transformations/engine.py](mdrhe/transformations/engine.py) |
| §8.4 T_G: model interpreter and model-to-text LangGraph generator | [mdrhe/runtime/interpreter.py](mdrhe/runtime/interpreter.py), [mdrhe/runtime/codegen.py](mdrhe/runtime/codegen.py) |
| §9 Behavioral contracts K_E = ⟨O,P,B,ε⟩ (creators may only tighten them) | [mdrhe/validation/behavioral.py](mdrhe/validation/behavioral.py) |
| §10 HOTs: Reify, GeneralizePattern, RefineGuard, ComposeRules, IntroduceValidation, ResolveConflict, DeprecateRule, MineDiagnostic, SynthesizeRule, SpecializeForTaskSemantics, TuneSelectionPolicy | [mdrhe/transformations/higher_order.py](mdrhe/transformations/higher_order.py) |
| §14.3 Creator validation: conformance and a creator regression suite | [mdrhe/validation/creator_validation.py](mdrhe/validation/creator_validation.py) |
| §11, §14.4–14.5 MAPE-K controller (guarded policy with hysteresis, plus a utility variant) | [mdrhe/controller/mapek.py](mdrhe/controller/mapek.py) |
| §13.1, §19.3–19.4 Knowledge K, provenance, dependency graph, frozen-creator consistency | [mdrhe/provenance/store.py](mdrhe/provenance/store.py) |
| §13.3 Counterfactual transformation analysis and rollback | [mdrhe/provenance/impact.py](mdrhe/provenance/impact.py) |
| §13.4 Static conflict detection (delete-use, produce-forbid, write-write, cost-objective) | [mdrhe/transformations/conflicts.py](mdrhe/transformations/conflicts.py) |
| §15 Algorithm 1, baselines B0–B9 | [mdrhe/experiments/runner.py](mdrhe/experiments/runner.py) |
| §17 Creator capability Φ(C_i), Δ_i, G_i, discovery efficiency | [mdrhe/evaluation/creator_eval.py](mdrhe/evaluation/creator_eval.py) |
| §4, §12 Running-example benchmark: single-fact, multi-constraint (Orion trap), enumeration | [mdrhe/benchmarks/synthetic.py](mdrhe/benchmarks/synthetic.py) |
| §21.1 Ecore metamodels | [mdrhe/metamodels/ecore_export.py](mdrhe/metamodels/ecore_export.py) |

## Baselines (baselines.md §11)

| ID | Configuration | M2M | HOT | Adaptive | Provenance |
|---|---|---|---|---|---|
| B0 | Static executor | – | – | – | – |
| B1 | Fixed creator, unrestricted harness editing | – | – | – | – |
| B2 | Full autonomous co-evolution (creator rewrites its own prompt every step) | – | – | – | – |
| B3 | Partial co-evolution (creator evolves for the first half only) | – | – | – | – |
| B4 | Performance-gated co-evolution | – | – | – | – |
| B5 | Adaptive non-MDE evolution | – | – | ✓ | – |
| B6 | Model-driven executor evolution | ✓ | – | – | – |
| B7 | Model-driven recursive evolution (creator every 2 steps) | ✓ | ✓ | – | – |
| B8 | Adaptive model-driven recursive evolution | ✓ | ✓ | ✓ | – |
| B9 | Complete MDRHE | ✓ | ✓ | ✓ | ✓ |

The external baselines (Meta-Harness, HSI, HyperAgents, HarnessMinusMinus, RRSI, …) are not vendored.
baselines.md §12 recommends connecting them through adapters against the same benchmark interface
(`Task`, `World`, `score`) and the same executor portfolio.

## Benchmark

Each split (`evo`, `dev`, `probe`, `test`) is a separately generated fictional world with disjoint entity names.
`evo` drives evolution, `dev` backs contract validation, `probe` is adaptation data for Φ, and `test` is used
only for final measurement. Multi-constraint questions reproduce the Project Orion trap from §4.1: another
institute launched a project with the same name, and the director once worked at or visited that institute.
Enumeration tasks appear partway through the stream (`--change`), the task change described in §12.

### SWE-bench Lite domain (`--domain swe`)

The same loop and baselines run on SWE-bench Lite. The executor metamodel has a software-repair capability family:
`CodeSearch`, `FileLocalization`, `ElementLocalization`, `ContextRetrieval`, `IssueAnalysis`, `PatchGeneration`
(SEARCH/REPLACE edits) and `PatchValidation` (apply and compile checks, optional pyflakes, no tests). Each family
has its own typed signatures, parameters and guards (`patch_valid`, `patch_invalid`). An executor declares its
domain, and structural validation rejects capabilities from other domains. The initial creator
(`initial_creator("swe")`) has seed rules over this family and SWE diagnostics (UnresolvedIssue,
WrongFileLocalization, EmptyPatch).

- **Task type.** The task type is the repository. A new repository in the stream is the task-distribution change.
- **Oracle.** The official SWE-bench harness (`swebench==4.0.4`, Docker, images built locally for arm64) checks
  each patch. Results are cached by (instance, patch hash) under `.cache/swe/eval`. The executor reads source
  extracted from the instance image and never runs tests.
- **Scoring.** The headline metric is *resolved*. Evolution uses a shaped score that is documented in
  `mdrhe/benchmarks/swebench_lite.py`. It credits a non-empty patch, edits to a gold file, and the fraction of
  FAIL_TO_PASS tests that pass.
- **Instance selection.** `experiments/swe/selection.json` holds the chosen instances. Each one's gold patch
  resolves on the local harness and its tests run in under 120 s. Splits are disjoint: django from the start,
  sympy after `--change`, and pytest only in the held-out test.

```bash
scripts/swe_suite.sh 0 "B0 B6 B9 B1 B5"                # one seed, five configurations
.venv/bin/python -m mdrhe compare runs/swe_suite/*     # comparison table
```

## Stable infrastructure versus evolvable models

Creators cannot modify the following: structural validation, the transformation engine, behavioral contracts
(a creator's evaluation strategy can only make them stricter), node I/O formats, the provenance store, or the
held-out evaluation. Node *instructions*, workflow structure and parameters belong to the executor model and
can evolve. Diagnostics, rules, selection policy and HOT enablement belong to the creator model and can evolve.

## Limitations

- **Smoke-scale data.** The synthetic benchmark is small. Results from it validate the mechanics, not the
  research hypotheses.
- **Benchmark-mode diagnostics.** Diagnostic mining uses oracle-derived features when `with_oracle=True`
  (benchmark mode). Open-world mode relies only on observations.
- **Controller thresholds** are illustrative and need calibration (§14.5).
