# MD-RHE: Approach, Implementation, Results, and Plan for Next Steps

Date: 2026-12-17. Branch `dev`. The numbers come from the HPC runs in `hpc/fetched/`, aggregated by
`hpc/scripts/analyze.py` into `runs/hpc_results_v3.json`, and from the Φ runs of tag `phi`.

---

## 1. Problem

An LLM agent that repairs software follows a **harness**, the control logic that decides which steps it
takes (search, localise, patch, validate), what context it sees, and when it retries. For a fixed model,
the harness largely decides success.

Recent work improves harnesses automatically, and recursive approaches also let the **improver** rewrite
itself. We call the improved harness the **executor** and the improver the **creator**. A recent study
(Lu et al. 2026, *Improving the Improver*) found that recursive improvement does not emerge. Creator quality
fluctuates instead of accumulating, and ungated self-modification degrades the improver.

Our hypothesis is that these failures come from representing executors and creators as free-form text or  
code, which causes four problems.

| | Problem | MDE answer in MD-RHE |
|---|---|---|
| P1 | Structural defects (unreachable steps, missing inputs, unbounded loops) show up only in costly, noisy task runs | Executor metamodel with six static conformance checks C1 to C6 |
| P2 | Successful improvements are not stored as reusable knowledge | Typed transformation rules owned by a creator model |
| P3 | Nothing ensures that a rewritten creator still produces what it produced before | Higher-order transformations (HOTs) under a preservation gate |
| P4 | Regressions cannot be traced to the change that caused them | Provenance graph and counterfactual rollback |

### Research questions

- **RQ1 Effectiveness.** Does MD-RHE yield executors that resolve more unseen tasks than free-form and
ungated evolution, at comparable cost?
- **RQ2 Creator quality.** Does creator quality Φ grow along creator versions and transfer to unseen task
types? Φ(C) is the mean gain a frozen creator C achieves on a portfolio of held-out executors with a
fixed budget.
- **RQ3 Mechanisms.** How much does each mechanism contribute?
- **RQ4 Efficiency and scaling.** How do tokens and task runs grow with the number of task types?
- **RQ5 Realism.** Do the findings hold on SWE-bench Lite? (Not yet done, see Section 7.)

---

## 2. The approach in brief

MD-RHE has three connected algorithms that share a knowledge base K, a provenance graph P, and a
preservation suite S.

1. **Orchestrate (MAPE-K controller).** At each step it runs the executor on a window of new evolution

   tasks and on the development tasks of the task types seen so far. It diagnoses the failures and
    computes a state Σ, then picks one action. The actions are evolve the executor, evolve the creator, both
    (CoEvolve), freeze or resume the creator, roll back, or suspend.
2. **EvolveExecutor.** The creator proposes rules, either its own learned rules (exploit) or LLM bindings

   of generic rules (explore). Each candidate passes gates of increasing cost.
   1. Static conformance (C1 to C6), no task run.
   2. Screening, which reruns only the failed runs K that motivated the rule. The candidate must newly

      resolve at least one of them.
   3. The paired behavioural contract B1 to B5 on the development tasks. It requires no harness error, a

      gain of at least δ, a bounded number of lost tasks overall and per task type, bounded token cost,
       and no edits to tests.

       nothing is admitted, a bounded **lookahead** tries a neutral candidate together with one more rule
       a single change.
3. **EvolveCreator and Rollback.** Eleven HOTs learn, maintain, or extend creator rules.
   - Learning HOTs are Reify, ComposeRules and GeneralizePattern.
   - Maintenance HOTs are RefineGuard, IntroduceValidation, ResolveConflict, DeprecateRule and
   TuneSelectionPolicy.
   - LLM-assisted HOTs are MineDiagnostic, SynthesizeRule and SpecializeForTask.

    A new creator is adopted only if it conforms and passes every preservation test the old creator passed.
    Rollback replays the accepted changes without one root change and its dependents, and adopts the
    counterfactual executor only if it is better.

Invariants that hold by construction:

- I1. Every executor change is a recorded, conforming change that satisfies the contract.
- I2. Every creator change preserves validated knowledge.
- I3. Every executor is a replay of recorded changes.
- I4. Rollback adopts only improving counterfactuals.

---

## 3. Codebase: how it is implemented

The package is `mdrhe/`, about 8.6k lines of Python. Tests are in `tests/` (27 tests).

| Area | File | What it does |
|---|---|---|
| Executor metamodel | `mdrhe/executor/metamodel.py` | `Executor`, `State`, `Transition`, the eleven capabilities and their typed input/output slots |
| Conformance | `mdrhe/executor/conformance.py` | Static checks C1 to C6 (types, defaults and priorities, reachability, inputs produced on every path, bounded cycles, validation before delivery) |
| Guards | `mdrhe/executor/guards.py` | Guard expressions over observable run conditions such as `patch_invalid` |
| Runtime | `mdrhe/executor/runtime.py` | Interprets an executor model on a task, calls the LLM per capability, records a run summary |
| Rules | `mdrhe/transform/rules.py` | Rules ⟨L, N, g, A, Q⟩, pattern matching, application with an application record, generic catalogue, binding of placeholders |
| Creator model | `mdrhe/creator/model.py` | Creator ⟨D, G, R, Π, H⟩, rule status, selection policy, knowledge K |
| Proposals | `mdrhe/creator/propose.py` | Ranked exploit proposals plus LLM bindings of generic rules (explore) |
| HOTs | `mdrhe/creator/hots.py` | The eleven HOTs |
| Preservation | `mdrhe/creator/preservation.py` | Preservation tests and the gate Pass(C′) ⊇ Pass(C) |
| Diagnosis | `mdrhe/evolution/diagnosis.py` | Evidence features per run and diagnostic rules mapping them to a failure type and a blamed capability |
| Contract | `mdrhe/evolution/contract.py` | Paired contract B1 to B5, with the granularity-aware per-type bound max(ε, 1/n) |
| Controller | `mdrhe/evolution/controller.py` | MAPE-K state Σ = (q, κ, ν, u, z, Rg, p, b) and the four prioritised decision rules |
| Provenance | `mdrhe/evolution/provenance.py` | Dependency graph of accepted changes, counterfactual replay |
| Engine | `mdrhe/evolution/engine.py` | Main loop of Algorithms 1 to 3, staged evaluation, tabu memory, lookahead, rollback, memoisation |
| Free-form baseline | `mdrhe/evolution/freeform.py` | B1 and B2, where the LLM rewrites the whole harness as text |
| Φ | `mdrhe/evolution/phi.py` | Freezes a creator version and evolves held-out executors to measure Φ |
| Configurations | `mdrhe/baselines.py` | B0 to B9 and seven ablations, each a switch on `Config` |
| Benchmark | `mdrhe/domains/repairbench/` | RepairBench-Py, 12 libraries × 10 injected faults, hidden and public tests |
| SWE-bench | `mdrhe/domains/swebench.py` | SWE-bench Lite adapter (Docker oracle), smoke-tested locally only |
| LLM client | `mdrhe/llm.py` | Ollama client with deterministic decoding, a response cache and token accounting |
| CLI | `mdrhe/cli.py` | `python -m mdrhe run`, `phi`, `tasks` |

HPC tooling is in `hpc/`.

- `hpc/scripts/fleet.py` deploys, submits Slurm arrays, watches and fetches.
- `hpc/bin/with_ollama.sh` starts a private Ollama per GPU job, copies the model to node-local disk and
checks that it runs on the GPU.
- `hpc/experiments/*.json` holds the experiment specs.
- `hpc/scripts/analyze.py` aggregates the results and runs the paired sign tests.

**A run writes** `summary.json`, `timeline.jsonl` (one line per step), `executors/E*.json`,
`creators/C*.json`, `provenance.json`, `preservation.json` and `final_executor.json`.

---

## 4. Running example, end to end

This is a real run, B9 with Qwen3-Coder-30B, seed 3, taken from
`hpc/fetched/rorqual/runs/mains__main_seeds__20261217-005316/tasks/54/out/B9/seed3/`.

**Start.** The initial executor E0 is a straight pipeline.

```
Intake → CodeSearch → FileLocalization → ContextRetrieval → PatchGeneration → Deliver
```

It resolves .411 of the 56 test tasks and .571 of the development tasks of the first task type. The typical
failure is the datelib case. The issue names `parse_date` in `api.py`, but the bug is in the shared helper
`normalize_day` in `core/calendar.py`. Search ranks `api.py` first, so the agent patches the symptom.

**Step 0 (CoEvolve).** Diagnosis groups the failed runs into WrongFileLocalization (3), SymptomPatch (2),
IncorrectFix (1) and RegressionIntroduced (1). Everything is new (novelty ν = 1) and no rule covers it
(coverage κ = 0), so the controller evolves both executor and creator. The LLM binds three generic rules.

| Change | Gate result |
|---|---|
| TA1 insert ElementLocalization before FileLocalization | **Rejected statically** (C4: it needs `selected_files`, which are produced later). No task was run. |
| TA2 set FileLocalization `n_files = 3` | Screening passed. Contract: +.286 on dev, +.333 on the motivating failures, 2 wins and 0 losses. **Accepted → E1** |
| TA3 insert PatchValidation after PatchGeneration | **Screened out**, because it resolved none of its motivating failures |

**Step 1.** The HOT **Reify** turns the application TA2 into a reusable rule R1 (creator C1). From now on,
every later creator must still derive E1 from E0, which is preservation test P1. Development quality is .90.
Three new proposals fail screening or C4.

**Step 2.** Two HOTs are applied.

- **TuneSelectionPolicy** lowers the share of exploration from .34 to .17, because exploited rules were
accepted twice as often.
- **SynthesizeRule** (LLM-assisted) creates RS2, which combines search `top_k = 15`, `n_files = 5` and a
repair loop on failed patch application.

Inserting IssueAnalysis (TA8) is tried and **rejected by the contract** (−.125, two lost tasks).

**Step 3 (lookahead).** Five proposals are screened out. RS2 (TA15) is neutral, with no loss. The lookahead
then combines a refined PatchGeneration instruction (TA12, screened out on its own) with RS2 as one change,
and the pair passes. **Result: E2, then E3.**

**Step 4.**

- **Reify** turns R3 and RS2 into rules, and **ComposeRules** builds RC4 from two learned rules.
- IssueAnalysis before FileLocalization (TA17), which was rejected at step 2, is now **accepted**: +.16 on
dev, 4 wins and 0 losses. **Result: E4.**

The same rule hurt on E1 and helps on E3, because the wider search now gives analysis more to work with.
This is why candidates are evaluated against the current executor.

**Steps 5 to 9.** Development quality reaches 1.0.

- At step 6 the controller evolves only the executor.
- At step 7, SynthesizeRule proposes RS6. At step 8, **ResolveConflict** finds that RS6 and RC4 set the same
parameters differently and deprecates RS6.
- No further executor change passes screening.

**Final executor E4.**

```
Intake → CodeSearch(top_k=15) → IssueAnalysis → FileLocalization(n_files=5) → ContextRetrieval
       → PatchGeneration(refined instruction) → PatchValidation(apply) → Deliver
                       ↑______ retry while patch_invalid (bounded counter, 3) ______|
```

**Outcome.**

- Test resolution rose from .411 to .821. Single-location faults reached .878 and multi-location faults .429.
- The run used 449k evolution tokens and 344 task runs, with 4 accepted executor changes and 8 accepted HOTs.
- Of 28 proposals, 3 were rejected statically and 21 by screening. Only 4 reached the contract on the
development set, and 19 repeated proposals were skipped by the tabu memory.
- Every step is recorded, so E4 can be replayed from E0, and removing any accepted change can be tested as a
counterfactual.

---

## 5. Evaluation strategy and how the experiments work

### Benchmark

RepairBench-Py has 120 tasks from 12 Python libraries, each with one injected fault.

- The faults were verified to be detected by the hidden tests.
- In 98 tasks the defective file is not the one named in the issue, and 11 faults span several locations.
- Nine libraries (91 tasks) form the evolution stream and three (29 tasks) are held out (intervals,
graphkit, matrixlite).
- Per seed: 36 evolution, 28 development and 56 test tasks, 29 of which come from held-out libraries.
- The evolution stream presents task types in a seeded order, so the distribution shifts during a run.

### Configurations

All configurations share the engine, model, splits and budget, and switch off only the named mechanisms.

| ID | Meaning |
|---|---|
| B0 | Static E0 |
| B1 | Free-form harness rewriting, ungated (the setting of Lu et al.) |
| B2 | Free-form rewriting with our gates |
| B3 | Typed rules, fixed creator (no HOTs) |
| B4 | Typed rules, no contract, no rollback |
| B5 | Creator frozen after a fixed number of steps |
| B6 | Co-evolution at every step |
| B7 | B9 without preservation |
| B8 | B9 without rollback |
| B9 | Full MD-RHE with the adaptive controller |
| A_* | Seven ablations of B9 (no exploration, learning HOTs only, no static checks, oracle-free diagnosis, no lookahead, no screening, evidence-ranked rollback roots) |

### Models and execution

- Three models: Qwen2.5-Coder-7B, Qwen3-Coder-30B-A3B (MoE) and Qwen3.8-27B (dense).
- All run on Ollama with deterministic decoding.
- Ten steps of six tasks, five seeds per configuration and model.
- About 200 Slurm array runs on fir, narval and rorqual (H100 MIG and A100).
- Each job starts a private Ollama server. Responses are cached per model and shared across configurations,
which makes runs deterministic and cheaper.

### Metrics and statistics

- **Effectiveness:** the test resolution rate q of the final executor, also reported for held-out libraries
and multi-location faults.
- **Cost:** evolution tokens, tokens per test task, and task runs. Wall time is not comparable because of
the shared cache.
- **Statistics:** paired wins and losses of B9 against each configuration over all test tasks and seeds,
with an exact two-sided sign test at α = .05.
- **Φ (RQ2):** we froze the first and last creator of each B9 run (30B and 27B, seeds 0 to 4). Each frozen
creator evolved four held-out executors for four steps on the held-out libraries, and we measured the
mean test gain.
- **Scaling (RQ4):** we ran B9 with 30B on 3, 6 and 9 evolution libraries, with three seeds each.

### How to reproduce

```bash
bash hpc/scripts/ssh-session.sh connect all
.venv/bin/python hpc/scripts/fleet.py deploy --sites narval,rorqual
.venv/bin/python hpc/scripts/fleet.py submit --spec hpc/experiments/main_v2.json --tag mainv2 --sites narval,rorqual
.venv/bin/python hpc/scripts/fleet.py watch --tag mainv2 && .venv/bin/python hpc/scripts/fleet.py fetch --tag mainv2
.venv/bin/python hpc/scripts/analyze.py --runs main,abl,main27,mainv2,ablv2,mains,abls --json runs/hpc_results_v3.json
```

### Main results (five seeds)

| Config               | q 7B | q 30B    | q 27B    | B9 W/L 30B | B9 W/L 27B | Evo. ktok 30B (median) |
| -------------------- | ---- | -------- | -------- | ---------- | ---------- | ---------------------- |
| B0 static            | .300 | .436     | .561     | 94/6       | 84/5       | 72                     |
| B1 free-form ungated | .000 | .000     | .000     | 210/0      | 236/0      | 140                    |
| B2 free-form gated   | .300 | .429     | .561     | 96/6       | 84/5       | 90                     |
| B3 fixed creator     | .325 | .671     | .886     | 37/15      | 14/26      | 658                    |
| B4 no contract       | .307 | .711     | .764     | 35/24      | 43/21      | 909                    |
| B5 partial           | .304 | .775     | .893     | 19/26      | 9/23       | 484                    |
| B6 full co-evolution | .296 | .786     | .886     | 14/24      | 8/20       | 456                    |
| B7 no preservation   | .293 | .750     | .846     | 13/13      | 0/1        | 361                    |
| B8 no rollback       | .300 | .761     | .854     | 4/7        | 0/3        | 439                    |
| **B9 MD-RHE**        | .293 | **.750** | **.843** | —          | —          | 361                    |

 p < .05. W/L counts the test tasks B9 resolves and the other configuration does not (W), and the reverse (L).

Key findings:

- **Gain over the static harness.** MD-RHE raises the test rate by 28 to 31 points with the two stronger
models. On held-out libraries the rate rises from .32 to .67 with 30B and from .50 to .81 with 27B.
- **Free-form fails.** B1 breaks every harness it rewrites. B2 never admits a rewrite: 135 of 150 rewrites
violate a conformance check.
- **The contract saves cost.** Without it, quality is the same with 30B at 2.5 times the evolution tokens,
and significantly worse with 27B at 3.4 times the tokens.
- **Creator evolution helps 30B only.** It beats the fixed creator with 30B and is no better with 27B.
- **The adaptive controller does not pay off.** It is no better than the simple schedules B5 and B6, and is
significantly worse with 27B.
- **Ablations (30B).**
  - Removing LLM exploration, the LLM-assisted HOTs or the static checks makes results significantly worse.
  - Screening cuts the evolution tokens by two thirds at the same quality.
  - Preservation, rollback and lookahead rarely act.
- **Φ does not grow.**
  - With 30B it goes from .211 to .261. With 27B it stays at .244.
  - Over the 40 executor-and-seed pairs, the last creator is better in 11 cases and worse in 11.
  - The last creators cost 2.6 times the tokens.
- **Scaling.** Tripling the task types raises the median evolution tokens 1.7 times (215k, 338k, 361k), and
the gain holds at every size.
- **7B.** No configuration differs significantly from B0.

---

## 6. Limitations of the current results and experiments

### Approach

1. **No recursive improvement yet.** Φ does not grow along creator versions. The gates make creator change

   safe but not productive. Learned rules help on later steps of the same run, but a later creator is not a
    better improver of new executors.
2. **The adaptive controller is not justified.** It skips creator evolution at a few steps and loses quality

   against co-evolving at every step. It also never suspends. The development rate usually stops changing
    after step 6, so steps 7 to 10 spend tokens without effect.
3. **Exploration is the bottleneck.**
   - 72% of proposals fail screening, and the LLM repeats rejected ideas. For example, ElementLocalization
    before FileLocalization violated C4 three times in the running example.
   - Most improvement comes from LLM bindings, so the outcome depends on the model's ideas. With 7B almost
   nothing passes.
4. **Preservation, rollback and lookahead are rarely exercised.** In ten-step runs on a stable benchmark

   these mechanisms are almost never triggered. Their value is untested, not disproven.
5. **The capability library is fixed and small** (eleven capabilities). Evolution can only recombine and

   parameterise them. It cannot invent new tools or new kinds of steps.

### Experiments

1. **Benchmark realism.**
   - The faults are injected and single-file in most cases.
   - The libraries are small and synthetic in style.
   - Only 11 faults span several locations, so the multi-location numbers are very noisy.
2. **SWE-bench Lite was not run at scale.** The adapter works locally with Docker, but the clusters do not

   offer Docker, and the earlier smoke run used an older version of the engine.
3. **Φ is measured coarsely.** Held-out executors are evaluated on only 9 tasks, so one task moves a gain by

   .
   11. Four steps per executor may be too short to show differences between creators.
4. **Statistical power.**
   - Five seeds and pooled sign tests treat tasks across seeds as independent, although the seeds share
    task types.
   - Differences of 3 to 5 points between B5, B6 and B9 cannot be resolved reliably.
5. **Shared response cache.** Configurations reuse each other's LLM responses. This is good for paired

   comparison, but it correlates the runs and hides variance from sampling. Identical decisions give
    identical runs (B7 equals B9 with 27B).
6. **Oracle in diagnosis.** By default, diagnosis sees the reference-fix files of evolution tasks, which is

   unavailable in practice. The oracle-free variant is five points lower, not significantly, but it should
    become the default.
7. **Design tuned on pilots.** Two fixes (the contract granularity and the tabu key) were made after pilot

   runs that also showed test results. All reported runs use the final version, but a fresh confirmatory
    run is needed.
8. **One model family.** All three models are Qwen models served by Ollama, and no frontier or other-family

   model was tested.
9. **Paper length.** The paper is exactly at the 12-page limit, so any new result must replace text.

---

## 7. Plan for next steps

The plan has three phases. Phase A fixes what the current results already show. Phase B targets the central
open question, recursive improvement. Phase C establishes external validity. Each item names the expected
evidence and the experiment that produces it.

### Phase A. Consolidate the approach (about 1 to 2 weeks)

| # | Change | Why | Experiment | Success criterion |
|---|---|---|---|---|
| A1 | Replace the adaptive controller with "co-evolve every step, suspend on plateau" (no change in dev rate and no acceptance for k steps) | B6 ≥ B9, and steps 7 to 10 are wasted | B6+plateau vs B6 vs B9, 3 models × 5 seeds | Same q as B6 with ≥ 30% fewer evolution tokens |
| A2 | Make oracle-free diagnosis the default | Realism (limitation 6) | Rerun B9 and B3 with oracle-free diagnosis | Gap to oracle diagnosis ≤ 3 points |
| A3 | Rejection memory for the explore prompt. Feed back recent static and screening rejections with their reasons, and add the effect to the tabu memory across bases when the failure is structural | Exploration repeats C4 violations and screened-out ideas | Count of repeated rejected effects, screening pass rate | Pass rate from 18% to ≥ 30% |
| A4 | Repair-before-reject. When a candidate violates C4 or C2, try an automatic fix (e.g. insert the missing producer state) before rejecting | Many structural rejections are near misses | Static-reject rate, accepted changes per run | Fewer static rejects, more accepted changes, same q or better |
| A5 | Confirmatory rerun with a fresh cache and fresh seeds 5 to 9 | Addresses pilot tuning and cache correlation | Final configuration set, 3 models × 5 new seeds, no shared cache between configurations | Effect directions of RQ1 replicate |

### Phase B. Make recursion productive (about 3 to 4 weeks)

The key insight from Φ is that **no gate selects creators for being better improvers**. Preservation only
checks that they do not forget. Phase B adds that missing signal.

| # | Change | Why | Experiment | Success criterion |
|---|---|---|---|---|
| B1 | **Φ-gated creator evolution.** Keep a small creator-development portfolio (two executors × one library not used for test). Accept a HOT only if it does not lower Φ on this portfolio, and accept LLM-assisted HOTs only if they raise it | Today HOTs are judged only by conformance and preservation | Φ along versions for B9+Φgate vs B9 | Φ of the last creator > Φ of the first, significant over ≥ 10 seeds |
| B2 | Better Φ measurement. Enlarge the held-out libraries to about 30 tasks each, use 8 evolution steps per executor and 6 executors | One task currently moves a gain by .11 | Rerun Φ with the larger portfolio | Standard error of Φ ≤ .03 |
| B3 | **Cross-run creator transfer.** Start a new run with the final creator of an earlier run, on a different library order and a different model | Tests whether learned knowledge is an asset beyond one run | B9 with C0 vs B9 with C_final of another seed or model | Higher q at equal or lower tokens, especially in early steps |
| B4 | **Long-horizon and shifting streams.** 30 to 50 steps, with libraries revisited after shifts and adversarial phases (e.g. a phase where wider localisation hurts) | Preservation and rollback can only show value over long horizons with interference | B9 vs B7 vs B8 on the long stream | B7 shows forgetting (q drops on revisited types), B8 keeps harmful changes longer |
| B5 | **Capability evolution.** Allow a HOT to propose a new capability as a composition of existing tool calls with a typed signature, checked by conformance | The fixed library caps what evolution can reach | Count of new capabilities accepted, q on multi-location faults | Gain on ML faults without loss elsewhere |

### Phase C. External validity (about 3 to 4 weeks, partly in parallel with B)

| # | Change | Why | Experiment | Success criterion |
|---|---|---|---|---|
| C1 | **SWE-bench Lite on HPC.** Convert the per-instance evaluation images to Apptainer, stage them on scratch, and adapt the oracle in `mdrhe/domains/swebench.py` to run tests through Apptainer | RQ5 and realism | B0, B1, B3, B6, B9 on about 150 Lite instances, repository as task type, 30B and 27B, 3 seeds | B9 > B0 significantly, B9 ≥ B1 at lower tokens |
| C2 | **Real-bug benchmark in between.** Add BugsInPy or a curated set of real fixes from mature libraries in the RepairBench format | Bridges injected faults and SWE-bench | Same configurations as RQ1 | Effect directions of RQ1 replicate |
| C3 | **More models.** Add one model from another family (e.g. a Llama or DeepSeek coder of similar size) and one frontier API model on a small budget | Generality beyond Qwen | B0, B3, B6, B9 with 3 seeds | Gains hold for models of at least 30B class |
| C4 | **Stronger statistics.** 10 seeds for the final configuration set, mixed-effects logistic regression with task and seed as random effects, and effect sizes with confidence intervals | Limitation 4 | Reanalysis of A5 and C runs | Conclusions stated with CIs, not only p-values |

### Compute estimate

Current cost: one evolution run takes about 5 to 30 minutes of GPU time with a warm cache, and up to 2
hours cold on an H100 MIG slice.

| Block | Runs | GPU hours (rough) |
|---|---|---|
| A1, A2, A5 | ~150 | 150 to 250 |
| B1, B2 (Φ) | ~60 Φ runs | 100 to 150 |
| B3, B4 | ~60 (B4 runs are 3 to 5 times longer) | 150 to 250 |
| C1 SWE-bench Lite | ~90 | 300 to 500 (dominated by test execution) |
| C2, C3 | ~120 | 150 to 250 |

The fir and rorqual H100 slices should host the 30B and 27B runs. Narval A100s suit Φ and the scaling runs,
and nibi should take only light jobs.

### Paper strategy

- **Current submission.** The current results already support a clear and honest paper. The
model-driven representation is what makes harness evolution work, the gates make it cheap, and recursive
improvement does not emerge even with safe creator changes. The paper can be submitted as is, with the
Phase A confirmatory rerun (A5) added before submission if time allows.
- **Follow-up paper.** If B1 (Φ-gated creators) shows significant growth of Φ, it becomes the main result of
a follow-up paper, together with SWE-bench Lite (C1) and long-horizon streams (B4).

### Immediate actions (this week)

1. Implement A1 (plateau suspension, simple schedule) and A2 (oracle-free default). Add unit tests.
2. Implement A3 (rejection memory in the explore prompt) and measure the screening pass rate locally with

   7B and 30B on one seed.
3. Prepare the confirmatory spec (A5) with per-configuration caches, and submit it to fir and rorqual.
4. Start C1 by building one SWE-bench Lite instance as an Apptainer image on narval and running the gold

   patch through the oracle.
5. Enlarge the held-out libraries for B2 (20 more faults each), and verify them with the hidden tests.
