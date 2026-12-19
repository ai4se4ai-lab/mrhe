# Plan: adaptive creator evolution (MD-RHE extension)

Status: approved 2026-12-19 (Core tier; new libraries yes; 27B and other models may also run on the local GB10).

## 1. Why the current RQ2 is inconclusive

| Finding | Cause in the current design |
|---|---|
| B3 (fixed creator) captures most of the gain | Each run improves one executor (E0). LLM exploration finds the useful changes within the run (no exploration: -26.5 pp), so learned rules add little. The creator never meets different executors. |
| dPhi = +8.5 pp (30B) not significant after Holm | Two endpoints only; 10 seeds; 18 test tasks (one task = 5.6 pp per executor); seed SD of about 11 pp. |
| Learned creators do not help fresh runs | A full 10-step run with unlimited exploration saturates. Creators were adopted by phi-hat, which does not track Phi (r = -.05), and the gate never fired. |

## 2. Research questions

| RQ | Question | Replaces |
|---|---|---|
| RQ1 Executor evolution | Do typed, gated rule applications improve executors (B9/B3 vs B0, free-form, B0E)? Existing data. | RQ1 (B9-B3 demoted to setup) |
| RQ2 Cumulative improvement | Do successive creator versions, each evolved on a different unfamiliar executor, raise Phi on a fixed evaluation portfolio? | RQ2/H3 |
| RQ3 Adaptive creator management | Does forward/retain/rollback control beat unconditional evolution and a fixed creator (Phi, stability, cost)? | RQ2 transfer, phi-hat gate |
| RQ4 Changing and recurring environments | When the executor stream shifts and an environment recurs, is reactivating an archived creator better than evolving a new one? | new |
| RQ5 Generalisation | Do accepted creators transfer to the original portfolio, new libraries, another LLM, real issues? | fresh-run transfer |
| RQ6 Mechanisms and cost | Ablations, gates, tokens, plateau, and the cost of creator management. | RQ3 + RQ4 |

The old RQ2 results remain as a short pilot paragraph that motivates the redesign.

Policies (named P to avoid a clash with B0-B10):

| Policy | Forward | Retain | Rollback |
|---|---|---|---|
| P0 fixed initial creator | no | yes | no |
| P1 unconditional forward | yes | no | no |
| P2 selective (creator contract) | yes | yes | no |
| P3 P2 + predecessor rollback | yes | yes | parent only |
| P4 P2 + archive rollback | yes | yes | any eligible version |
| P5 P4 + context, cost | yes | yes | context-selected version |

## 3. Method

* Lifelong loop: round r draws an unfamiliar executor E_r from the evolution portfolio and adapts it with the active creator for k=4 steps, HOTs enabled. The result is a child creator.
* Creator Evolution Controller: compares active, child and archived versions.
  * Forward needs the creator contract on the decision portfolio: a mean paired Phi-dec gain >= delta_C (3 pp), with no decision executor losing more than one task.
  * Rollback (P3-P5) needs a paired challenge on the current executor: the alternative creator adapts E_r frozen, and it must beat the active creator's gain by >= delta_C without losing on Phi-dec.
    * P3/P4 challenge on deterioration (online gain <= 0 or below the alternative's mean by delta_C).
    * P5 also challenges on a context change, picks the challenger by context similarity (behavioural failure-type histogram plus structural signature), weights Phi-dec by context and charges tokens.
* Each archive version stores (C, K, preservation suite, parent, origin, contexts, online gains, Phi-dec vector). A rollback restores the stored triple. Rule ids are not unique across branches, so K is not merged.
* Measures:
  * The decision measure Phi-dec uses decision executors, adapts for 3 steps on evolution-library evo/dev tasks, and scores on the within-library test tasks.
  * The evaluation measure Phi-eval uses evaluation executors on the held-out libraries, with 2-fold cross-fitting and budgets k in {2,4}.
* Executor generator: five weakness families (A localisation, B validation, C issue analysis, D excessive context, E multiple). Each family has 7 variants: 4 evolution, 1 decision and 2 evaluation. The original 6 Phi executors serve as the original portfolio for RQ5.
* Preregistration (OSF) of H4-H7 before X1.

### Design refinements made during implementation (2026-12-19)

* Creator screening: before measuring the full decision portfolio, a child is measured on the decision executor whose structure is closest to E_r. It is rejected unless it beats the active version there, mirroring executor screening. Without screening, decision measurement cost about 5x a round in the simulation.
* Rollback restores the stored (C, K, suite) triple of a version, because rule ids are not unique across branches.
* Round tasks: evolution tasks are interleaved across the nine evolution libraries and rotated per round, so every round sees every library. Online gain is measured on the development tasks. Phi-dec scores on the within-library test tasks, which rounds never use.
* Common random numbers: all policies of a (model, seed) share the LLM response cache and the Phi-dec cache, so they coincide until their first different decision.
* Low-budget Phi: the engine records the executor after k=2 steps (`snapshot_steps`), so one measurement yields Phi at k=2 and k=4.
* Retention: the share of all preservation cases recorded in the run (all branches) that the active creator passes.
* New libraries: gradebook, shipcalc, exprcalc (48 tasks, 35 distant, 3 multi-location) in `families_x`, loaded only with `RepairBench(extended=True)`.
* Headroom: the first generator gave decision executors q0 of 0.52 to 0.85 and almost no gain. Generated executors now start from E0-level settings plus one family weakness. Calibration (30B, decision split) gave q0 of 0.33 to 0.74 for families A, B, C and E. Family D (wide search, five files) stayed at 0.74 to 0.85 with a large context budget, so D now squeezes that context into 3,000 to 5,000 characters, which truncates the relevant code. Recalibration left D at 0.74 to 0.85: the model lists the selected files by relevance and the library files are small, so the faulty code still fits. D is kept as a high-baseline family, where a creator change shows up mainly as a regression (contract condition W3) rather than a gain.
* Cluster pinning: decoding differs across clusters (the same 1-step run gained 0 on fir and rorqual but +0.22 on narval). All jobs of one (model, seed) therefore run on one cluster: seed mod 3 = 0 on fir, 1 on narval, 2 on rorqual. The specs `ace_x0_*_{fir,narval,rorqual}.json` follow this rule.
* Phi token accounting: `measure` counts the tokens of each executor's evolution as the difference of the shared LLM budget, not the engine's running total.

## 4. Cluster experiments (Core tier first)

| ID | Purpose | Matrix | GPU-h |
|---|---|---|---|
| X0a | Gate: Phi-dec of the 70 creators whose Phi was measured (target r >= .5; proceed if the lower CI bound is > .3) | `ace_x0_signal.json`, 70 jobs | ~40 |
| X0p | Pilot: P1, P2, P5, mixed stream, 15 rounds, for cost and power | `ace_x0_pilot.json`, 18 jobs | ~60 |
| X1 | Main policy comparison, 15 rounds, Phi at 0/5/10/15 | `ace_x1_main.json`, P0-P5 x 2 models x 12 seeds = 144 jobs | ~800 |
| X4 | Decision accuracy: fork options at sampled rounds, Phi-eval each | 5 seeds | ~100 |
| X5a-c | Generalisation: original portfolio, 3 new libraries, cross-model | from X1 | ~150 |
| X2, X3, X6, X5d | Horizon, environments, controller ablations, SWE-bench | Extended tier | ~1,500 |

The 27B runs and other models can use the local GB10 (qwen3.8:27b is installed).

## 5. Implementation

1. `mdrhe/executor/generator.py`: weakness families and frozen portfolios.
2. `mdrhe/evolution/lifelong.py`: archive, resumable round loop, snapshot manifest.
3. `mdrhe/evolution/creator_controller.py`: P0-P5.
4. `mdrhe/evolution/phi.py`: cross-fitting, budgets, any portfolio, Phi-dec, hash-keyed results.
5. CLI `mdrhe lifelong`, `mdrhe phi-snap`, `mdrhe portfolio`; `hpc/experiments/ace_*.json`.
6. Three new RepairBench-Py libraries in `families_x` (opt-in, so existing task sets are unchanged).
7. `hpc/scripts/ace_analyze.py`.

## 6. Commands

```bash
python hpc/scripts/ace_collect.py signal                                   # X0a spec
python hpc/scripts/ace_collect.py lifelong --name ace_x0_pilot --policies P1,P2,P5 --seeds 0-2
python hpc/scripts/ace_collect.py lifelong --name ace_x1_main --seeds 0-11
python hpc/scripts/fleet.py submit --spec hpc/experiments/ace_x0_signal.json --tag acex0 --sites fir,narval,rorqual
# after fetch: Phi-eval jobs for every checkpoint creator (deduplicated by content key)
python hpc/scripts/ace_collect.py phi --runs 'hpc/fetched/*/runs/acex0p__*' --name ace_phi_x0
python hpc/scripts/ace_analyze.py signal | pilot | main
```

## 7. X0 results (2026-12-19)

**X0a signal check (70 creators, 21.8 GPU-h).** Phi-dec correlates with the old Phi at r = 0.40 [0.14, 0.61] (Spearman 0.34; 30B 0.43, 27B 0.29; first/last order agreement 12/20). The preregistered gate (lower bound above 0.3) fails. The old probe gave r = -0.05.

* Reliability: split-half over test tasks, Phi-dec 0.70; old Phi (split over executors) 0.68. The highest correlation two such measures can reach is about 0.69, and the disattenuated r is 0.58.
* Phi-dec mostly reflects E5 (gain sd 0.16; A5 0.09, C5 0.07, B5 0.06, D5 0.04). Split over executors, Phi-dec's reliability is 0.17: creator gains on one generated executor barely predict gains on another.

**X0 pilot (12 of 18 runs done, 0.7 to 1.3 GPU-h per 15-round run).**

| Model | Seed | P1 gain (forwards) | P2 gain (forwards) | P5 gain (forwards) |
|---|---|---|---|---|
| 30B | 0 | 0.052 (15) | 0.040 (0) | 0.026 (0) |
| 27B | 0 | 0.112 (15) | 0.133 (0) | 0.129 (1) |
| 30B | 1 | 0.110 (15) | 0.081 (1) | 0.098 (2) |
| 27B | 1 | 0.174 (15) | 0.102 (0) | 0.107 (0) |

* The controller almost never moves forward (0 to 2 of 15 rounds), so P2 to P5 behave like the fixed creator P0 and no rollback can occur. Strict screening on one decision executor rejects most children, because single-executor gains are usually 0.
* Runs cost far less than estimated, so X1 (144 runs) needs only about 150 to 200 GPU-h at the current design.

**Changes for X0b (approved 2026-12-19).**

* Decision portfolio: two variants each of families A, B, C and E (A4, A5, B4, B5, C4, C5, E4, E5). D4 and D5 are spares. Each family now has three evolution variants, so the 15-round mixed stream uses each evolution executor once. Executor parameters are unchanged; only roles moved.
* Screening: a child is measured on the two decision executors most similar to E_r. It continues to the full Phi-dec and the contract if it is worse on neither and better on at least one.
* Reruns: `ace_x0b_signal_*` (the same 70 creators) and `ace_x0b_pilot_*` (P1, P2, P5 x 2 models x seeds 0 to 2), pinned as before. Analysis: `ace_analyze.py signal` and `ace_analyze.py pilot` (both default to the X0b runs).
