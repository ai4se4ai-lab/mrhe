**Recommended paper title**  Does a Better Repair Harness Imply a Better Improver? An Empirical Study of Model-Driven Recursive Harness Engineering

The strongest result is that evolving a repair workflow can substantially improve its test resolution rate. A separate question is whether the procedure that improves workflows itself gets better. The experiment answers the first question more clearly than the second. Build the manuscript around that difference.

Use this companion to the [general writing guide](https://chatgpt.com/space/page_fc1b134b523c819195fa4ff0a2a97690) while revising [the EMSE manuscript](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/docs/EMSE/main.tex) at [dev commit 513ec664](https://github.com/ai4se4ai-lab/mrhe/tree/513ec664f0ffd8507ff63462d847c950cb119853). The attached 15-step course supplies the conceptual vocabulary. The active Python implementation and stored runs determine what the paper can claim. The old README describes a different baseline numbering scheme and earlier benchmarks.

# 1. Decide what the paper contributes

Lead with an empirical question about recursive improvement. Readers can accept that a better workflow fixes more issues while questioning whether any reusable improvement knowledge accumulated. Give them three ways to check the distinction.

| Claim | Evidence | Permitted conclusion |
| - | - | - |
| The complete system improves repair | B9 versus static B0 | Large observed gains on three models, smaller and uncertain on 7B |
| Recursion adds value over executor evolution | B9 versus fixed-creator B3 | Small, uncertain differences. Stopping policies also differ |
| Later creators improve unfamiliar executors more | Paired final versus initial Φ | Suggestive 30B result after considering multiplicity. Little change on 27B |
| Learned rules help a fresh run | Transfer within and across models | Wide intervals leave useful benefits and harms plausible |
| Governance prevents failures | Rejection events, replays and ablations | Specify the failures detected under the tested conditions |

**Draft revision.** Keep the current Overview first and the end-to-end walkthrough last in Approach. Merge the separate problem statement into Background if space permits. Move the example after the formal problem. Preserve the three planned hypotheses and four RQs. Describe added comparisons as exploratory. Use “confirmatory” only to the extent supported by a dated protocol and a record of design decisions.

# 2. Introduction

## Build the argument in seven paragraphs

1. Start with the engineering decision. A repair agent must choose which files to inspect, what context to collect and when to validate a patch. Those decisions can change outcomes even when model weights remain fixed.

2. Explain what prior automation optimizes. Separate prompt search, workflow search and changes to the optimizer. Cite the closest recursive work here.

3. Describe the failure mechanism. An accepted edit can improve the current executor while the creator loses the ability to generate that edit again. A rising repair rate alone cannot establish cumulative learning.

4. State the research gap narrowly. Ask whether explicit, checked edits preserve reusable knowledge and whether that knowledge helps unfamiliar repair workflows. Avoid priority claims until the closest papers have been examined.

5. Explain the insight. Record a successful workflow transformation as an object that a creator can reuse and that a later creator can be tested against. Introduce the two models and the checks in ordinary language.

6. Report the study. Name RepairBench-Py, injected faults, four models and unequal seed counts. Separate the two-model creator experiment from the four-model executor comparison. Include the weak and inconclusive findings.

7. End with three contributions. Describe the typed evolution method, the paired evaluation of executor and creator outcomes, and the benchmark plus inspectable traces. Give each a section or artifact reference.

## Example opening

> A repair agent that edits the wrong file may need a different search strategy. A developer can widen the set of files the agent inspects and test whether the change helps. An automated system can make the same adjustment. The harder question is whether the system can use what it learned when it encounters a different repair workflow.

> We distinguish the executor, which attempts a repair, from the creator, which changes the executor. A creator can produce a successful executor through a single useful edit. To determine whether the creator has improved, we must also examine what it can do when given unfamiliar executors.

The first paragraph introduces a decision observed in the traces. The second explains why a separate creator experiment is necessary. Follow it with verified prior work before claiming a gap.

## Example findings paragraph

> On 150 injected repair tasks from twelve Python libraries, the complete method improved mean test resolution over a static executor by 25.0, 33.0 and 31.2 percentage points on three models. The fourth gained 4.0 points, with an interval spanning zero. Differences from a fixed creator were smaller and uncertain. The final 30B creators improved unfamiliar executors more on average than the initial creators, although the comparison did not reach the adjusted significance threshold. We observed little change with 27B.

Use “test resolution” consistently. Hidden-test success is an operational measure of repair. A claim of semantic correctness needs additional evidence.

# 3. Background and problem formulation

## 3.1 Explain concepts through their use

Introduce the harness as the control logic around the LLM. The executor is a workflow with typed operations. The creator diagnoses failed runs and proposes workflow changes. Recursion begins when the procedure for producing changes can itself change. Keep model weights, workflow models and LLM-generated text distinct.

Introduce a metamodel as the specification of valid workflow elements. A transformation changes an instance of that model. A higher-order transformation can create or revise a transformation rule. Use the concrete sequence “select three files → record the edit → derive a reusable rule” before introducing the notation. Explain the implementation through [Python model elements](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/mdrhe/model.py) and stored JSON. The course’s Ecore examples illustrate concepts and require separate evidence before being described as the experimental runtime.

## 3.2 Define outcomes before introducing the method

Let x be an issue and its faulty source snapshot. Let E be an executor, m the base model and s the seed. The evaluator assigns Y = 1 when the generated patch resolves the task under the benchmark checks and 0 for a scored failure. Specify how infrastructure failures enter the analysis. For a nonempty test set T, define the executor outcome as follows.

```math
q(E;T,m,s)=\frac{1}{|T|}\sum_{x\in T}Y(E,x;m,s).
```

The main experiment estimates the average of per-seed test rates. A new seed changes aspects of both the task partition and generation. Record both sources of variation.

For creator evaluation, restore a creator snapshot C and its associated knowledge K. Hold creator evolution fixed while adapting each unfamiliar starting executor Eⱼ for six steps. Write A for that procedure, with the model, adaptation data and seed implicit. Use the same evaluation tasks before and after adaptation.

```math
\Phi_s(C,K)=\frac{1}{6}\sum_{j=1}^{6}\left[q(A_{C,K}(E_j);T_s,m,s)-q(E_j;T_s,m,s)\right].
```

```math
\Delta\Phi_s=\Phi_s(C_{\mathrm{last}},K_{\mathrm{last}})-\Phi_s(C_0,K_0).
```

The [creator evaluation code](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/mdrhe/evolution/phi.py) reloads knowledge and resets selected fields. Document what travels with the snapshot. A positive Φ means the creator helped its starting portfolio on average. A positive ΔΦ means later snapshots helped more. First and last endpoints cannot establish monotonic growth across generations. Reserve Φ̂ for the cheaper in-run [probe](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/mdrhe/evolution/probe.py).

## 3.3 Close Background with the actual example

> The report states that `parse_date('2024-02-30')` returns a date even though February 2024 had 29 days. The public function in `datelib/api.py` delegates day validation to `normalize_day` in `datelib/core/calendar.py`. The injected fault permits every day from 1 through 31. A patch confined to the named entry point can leave another caller of the helper exposed. The executor must therefore decide how far to search beyond the file named by the report.

The [rollover fixture](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/mdrhe/domains/repairbench/families/datelib.py) supplies the issue, mutation and tests. Cite the invalid-February test through Date.from_parts as a second path. Check the draft’s statement about two other public functions against the call graph. The April 31 test also calls parse_date. Leave the harness change unresolved until Approach.

# 4. The MD-RHE approach

## 4.1 Overview

Place the architecture immediately after the opening paragraph of this first subsection. The paper already uses a detailed TikZ figure. Use the diagram below to check its arrows, labels and evaluation boundary before redrawing it.

> Each round runs the current executor on a batch of repair tasks. The controller uses observed failures, prior decisions and development outcomes to choose an action. During co-evolution the creator can first learn from previously accepted edits. It then proposes executor changes. The system records each decision and carries accepted versions into later rounds.

```mermaid
flowchart TD
  X[Issue and faulty source] --> E[Executor E]
  M[Base LLM] --> E
  E -->|Patch| H[Benchmark evaluator]
  H -->|Verdict on evolution tasks| D[Diagnosis and grouping]
  E -->|Trace| D
  D -->|Failure groups| P[Controller]
  K[Knowledge and provenance] --> P
  P -->|Co-evolve| C[Creator update and preservation checks]
  K -->|Accepted edits| C
  C -->|Validated creator| R[Rule selection and proposal]
  P -->|Executor only| R
  M -->|Exploration| R
  D --> R
  E -->|Current workflow| R
  R -->|Candidate| V[Conformance and target screening]
  V -->|Survivor| B[Paired development contract]
  B -->|Commit selected executor| E
  B -->|Record decisions| K
  C --> K
  P -->|Regression| U[Replay and validate rollback]
  K --> U
  U -->|Accepted version| E
  P -->|Stop or step limit| F[Final snapshots]
  F --> Q[Independent executor and creator evaluation]
  T[Held-out evaluation inputs] --> Q
```

**Caption model.** The controller coordinates changes to a repair workflow and its creator. Accepted edits supply examples for later creator updates. The bottom branch evaluates snapshots independently of the decisions made during evolution.

Distinguish the general engine from B9 in the caption. B9 selects rollback, co-evolution or suspension under its plateau policy. The executor-only path also supports other schedules. Label omitted rejection and retry edges in the text. Show that development data reach the contract and probes, and that final test outcomes never select candidates.

## 4.2 Executor model and transformations

Show the initial pipeline once. Intake → CodeSearch → FileLocalization → ContextRetrieval → PatchGeneration → Deliver. Distinguish the state identifier PickFile from its capability FileLocalization. Use TA2 below to explain a pattern, guard, parameter binding and postcondition. A change to the harness governs future repair attempts. A patch changes one task’s source.

## 4.3 Diagnosis and creator

Explain how failed attempts are grouped using [diagnostic rules](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/mdrhe/evolution/diagnosis.py). The observable SymptomPatch rule checks a nonempty patch confined to mentioned files and incomplete failing-test recovery. A reference-based variant has different information access. Call the label a diagnostic hypothesis. Separate benchmark feedback from reference-patch access and state which configurations use each.

## 4.4 Control and executor acceptance

Use [engine.py](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/mdrhe/evolution/engine.py) for the actual B9 schedule and [baselines.py](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/mdrhe/baselines.py) for switches. A regression can trigger rollback. Otherwise B9 co-evolves until the plateau condition or the step limit. With k = 2, suspension requires both sufficient rounds without an accepted executor change and sufficient time since a new task type arrived. The more elaborate adaptive policy is a separate variant.

Explain static checks, permitted structural repair, target screening, paired development evaluation and final selection in that order. An admissible candidate can lose selection to another candidate. Map manuscript V1–V5 to [contract.py](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/mdrhe/evolution/contract.py), where the condition keys are B1–B5. Use V labels throughout the paper to avoid confusion with baseline IDs.

| Check | What an author must specify |
| - | - |
| V1 | No harness errors on the evaluated development tasks |
| V2 | Development improvement or sufficient target improvement with no overall decline. Include the required new target win when enabled |
| V3 | Repository and category tolerances, minimum group size and total paired loss cap |
| V4 | Relative token allowance and absolute call and token limits |
| V5 | Same task identities and no inadmissible candidate outcome |

The allowed per-group loss reflects task granularity. Describe the tolerance explicitly. A gate can admit some losses. Avoid claiming that every accepted executor preserves every behavior.

## 4.5 Creator updates, provenance and rollback

Describe Reify first. An accepted transformation application becomes a candidate reusable rule. Later operators can generalize its pattern or refine its guard. Separate creator conformance, replay of previously covered cases and the probe check. Preservation applies to the recorded validation cases covered by the incumbent. It cannot establish that all future tasks remain solvable.

For rollback, show how a candidate removes a root and dependent edits, replays remaining changes and compares the reconstruction with the incumbent. Count attempts separately from adoptions. A hypothetical successful rollback belongs in a labeled example if the selected trace contains none.

## 4.6 End-to-end running example

Use [the recorded timeline](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/hpc/fetched/narval/runs/mainv3__main_v3__20261217-101357/tasks/160/out/B9/seed0/timeline.jsonl), [provenance](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/hpc/fetched/narval/runs/mainv3__main_v3__20261217-101357/tasks/160/out/B9/seed0/provenance.json) and [summary](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/hpc/fetched/narval/runs/mainv3__main_v3__20261217-101357/tasks/160/out/B9/seed0/summary.json) for B9, Qwen3-Coder-30B, seed 0, task directory 160. This is one run of the evolutionary process. The rollover issue illustrates the failure class. The aggregate record does not identify it as the specific task newly solved by TA2.

| Recorded stage | Evidence and manuscript wording |
| - | - |
| Step 0 | The controller chooses CoEvolve. The record includes a four-case SymptomPatch group |
| TA1 and TA3 | Adding issue analysis and adding patch validation each fail target screening |
| TA2 | PickFile changes to three files. One target case is newly solved. Target gain is .25, development gain .143 and cost ratio .98 |
| Commit | TA2 is accepted for datelib. E₀ becomes E₁. The stored source and target hashes are 33c0ad20fa4a and 2f16897ed864 |
| Step 1 | Reify creates R1 and C₁ is accepted with Φ̂ = 0. This shows why acceptance alone says little about later transfer |
| Second edit | TA7 inserts a reproduction test before patch generation. Target gain .50 and development change zero illustrate the second V2 path |
| End of run | Five executor changes and eight creator changes were accepted. No rollback was attempted. The initial and final executors resolved 35 and 58 of 86 test tasks |

**Write the handoff.** “The trace shows how a change to file selection entered the rule library. We next examine how often evolved executors improved across seeds and whether the resulting creators could improve unfamiliar workflows.”

End Approach here. Keep the draft’s alternative scenario of successful IssueAnalysis and rollback only if clearly labeled as hypothetical. Combining these events with the recorded run would give a false execution history.

# 5. Study design

Keep Related Work after Discussion if retaining the draft’s section numbers. Introduce the closest recursive study in the Introduction so readers can judge the contribution before they encounter results. Separate experiment setup, observations and interpretation.

## 5.1 Research questions and contrasts

| Research question | Primary evidence | Main qualification |
| - | - | - |
| RQ1. Which executors resolve more tasks? | H1 B9−B0 and H2 B9−B3, by model | H1 covers the whole system. H2 also changes stopping |
| RQ2. Does the creator improve? | H3 paired ΔΦ, plus separate fresh-run transfer | First and last snapshots, two models |
| RQ3. Which mechanisms affect outcomes? | Matched-seed ablations, screening counts, rejection reasons | Several switches change more than one behavior |
| RQ4. What does the evolution cost? | B9−B6, B0E comparison, scale and horizon studies | Separate search cost, deployment cost and wall time |

For every RQ, name the population, treatment, comparator, measured quantity and reason for that comparison. State which contrasts were chosen after inspecting the results.

## 5.2 Describe the benchmark in two stages

First show task construction. The authors built twelve small Python libraries, injected 150 faults and checked the clean and faulty versions using hidden tests. Describe a mutation, a user-facing report, the evaluation harness and a rejected task if available. The draft reports 118 tasks with a symptom–file mismatch and 14 multi-location faults. Show how these attributes were computed, allowing overlap. Avoid claiming that private construction eliminates all training overlap.

Then show partitioning. Explain the different role of the same three libraries in the two experiments.

| Experiment | Adaptation and selection | Final measurement |
| - | - | - |
| Executor evaluation | Nine libraries, 91 tasks split into 36 evolution and 28 development plus 27 test | 27 within-library test tasks and all 59 tasks from intervals, graphkit and matrixlite, totaling 86 per seed |
| Creator evaluation | Repartition the 59 tasks into 24 adaptation, 17 development and 18 test | Six starting executors, six adaptation steps each, same 18 test tasks within seed |

The 59 tasks are held out during main evolution. In the separate Φ experiment the frozen creator adapts executors using part of those libraries. Calling all 59 unseen during that adaptation would misdescribe the experiment. Report results on the 27 and 59 separately when discussing transfer.

## 5.3 Explain baselines by the question each answers

- B0 keeps the initial executor fixed. B0E is the additional engineered executor. Describe its development effort and information access.

- B1 and B2 test the implemented free-form proposals without and with checks. Compare proposal validity, acceptance and final resolution. Their outcomes cannot establish that all free-form methods fail.

- B3 keeps the creator fixed while the executor evolves. B4 removes checks on behavioral acceptance and disables rollback in that fixed-creator setting. Use B3−B4 for this combined contrast.

- B6 co-evolves without plateau stopping. B7 disables creator preservation. B8 disables rollback. B9 is the full plateau-controlled configuration.

- B10 bundles the earlier schedule, reference-assisted diagnosis and disabled feedback and probe mechanisms. Treat the difference as a version comparison. Explain B9R separately as an exploratory rollback-policy variant.

List the ten main configuration IDs explicitly. B5 exists in code but is absent from [the main matrix](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/hpc/experiments/main_v3.json). The repository’s controlled variants do not reproduce external systems. Explain that limitation when discussing competitiveness.

## 5.4 Make the execution procedure reproducible

1. Freeze the source commit and benchmark inventory. Generate splits once per seed and verify the same task IDs across paired configurations.

2. Report Qwen3-Coder-30B-A3B and Qwen3.8-27B using ten seeds for the main matrix. Qwen2.5-Coder-7B and Devstral-24B use five seeds and the narrower B0/B3/B9 comparison. Preserve the recorded model tags and add model digests, quantization and Ollama version where available.

3. Document the draft’s temperature zero, 16,384-token context, shared creator/executor base model, per-configuration caches, six-task batches, three candidates and ten-step cap. Distinguish the step cap from the token budget. The reported main setup has no binding global token cap.

4. Describe the actual order of monitoring, diagnosis, scheduling, creator update, executor proposals, validation, selection and persistence. Count suspended runs with a valid final evaluation according to the analysis loader. Distinguish planned suspension from infrastructure interruption.

5. Freeze final snapshots and score held-out tasks. Store initial and final outcomes, model and seed, accepted versions, cost counters and termination reasons. Show how the paired IDs are checked.

6. Describe [Φ jobs](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/hpc/experiments/phi_v3.json), transfer jobs, five-seed ablations and three-seed extended runs separately. The longer and scaling runs reuse cached prefixes. Treat shared prefixes as dependent observations.

The draft reports 435 jobs. Its breakdown is 230 main, 60 ablation, 9 long, 6 scaling, 70 creator, 20 transfer and 40 B0E/B9R jobs. Show counts by experiment and completion state. The checked index lacks some later tags. Reconcile against run manifests and fetched files before publishing an overall compute total.

## 5.5 Statistics that match the design

For an executor contrast, pair by model, seed and task ID. Let dₛₓ equal the B9 binary outcome minus the comparison outcome. Average first within each seed and then across common seeds. Multiply the result by 100 for percentage points.

```math
\widehat{\Delta q}=\frac{1}{|S|}\sum_{s\in S}\frac{1}{|T_s|}\sum_{x\in T_s}d_{sx}.
```

**Crossed uncertainty.** The same 59 held-out tasks recur across seeds. In [stats.py](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/hpc/scripts/stats.py), bootstrap_dq independently resamples seed and task identities, retaining observed pairs and their multiplicities. It uses 4,000 replicates and percentile limits. The file header describes an older nested approach. Align the header with the executable function. Avoid treating 860 evaluations as 860 independent defects.

**Multiplicity.** Define the comparison family before showing adjusted results. The draft separates main, ablation and exploratory families within model. The script adjusts comparisons supplied together. Save the exact invocations and family membership, including H3 across the two models. Report unadjusted intervals and adjusted p-values with separate labels. The implementation uses empirical two-sided bootstrap tail proportions. State the algorithm and its finite resolution. A zero count in sampled tails does not imply a zero probability.

**Creator outcomes.** Average over the six executors within each seed. Take paired final-minus-initial differences and report the mean and t-interval across seeds. Show the individual pairs and check sensitivity to influential seeds. Explain that [phi_transfer.py](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/hpc/scripts/phi_transfer.py) uses a t-interval despite the helper name boot_ci. This analysis conditions on the chosen executors and libraries.

**Remaining dependence.** Task resampling does not fully describe generalization to new libraries. Add a leave-one-held-out-library-out analysis and report the three individual libraries. Use a sensitivity analysis for the influence of individual seeds. Neither analysis changes the predefined primary comparison.

# 6. Write the results around the evidence

## 6.1 RQ1 — Separate executor gains from the effect of recursion

These rates were recomputed from the fetched final summaries. Entries are percentages. Differences use the unrounded rates, in percentage points. The two models with five seeds have 430 task–seed outcomes per condition. The other two have 860 per condition.

| Model | B0 | B3 | B9 | B9−B0 | B9−B3 |
| - | -: | -: | -: | -: | -: |
| Qwen3-Coder 30B | 47.3 | 67.6 | 72.3 | +25.0 | +4.8 |
| Qwen3.8 27B | 52.6 | 81.0 | 85.6 | +33.0 | +4.5 |
| Devstral 24B | 40.2 | 73.0 | 71.4 | +31.2 | −1.6 |
| Qwen2.5-Coder 7B | 32.3 | 32.8 | 36.3 | +4.0 | +3.5 |

**Example results paragraph.** “With 30B, B9 resolved 72.3% of test tasks compared with 47.3% for B0. The difference was 25.0 percentage points (95% CI 16.5 to 33.6). B3 already resolved 67.6%. The paired difference between B9 and B3 was 4.8 points (95% CI −0.7 to 10.7). With 27B, the corresponding differences were 33.0 points (23.9 to 42.1) and 4.5 points (−0.7 to 12.0).”

The intervals above come from the draft. The matched win/loss counts independently reproduce the 30B contrast. Against B0, (243 − 28)/860 = .250. Against B3, (79 − 38)/860 ≈ .0477. For 7B the draft’s B9−B0 interval spans −1.2 to 12.2 points. Give that exception comparable prominence.

**Additional exploratory contrast.** B6 and B3 share a fixed step horizon. From existing summaries, B6−B3 is +6.4 points on 30B and +5.6 points on 27B. This addresses the stopping-policy difference in H2. Creator-related work can still change token expenditure. Run the same paired uncertainty analysis before interpreting those differences. Retain H2 as originally specified.

## 6.2 RQ2 — Test whether improvement knowledge transfers

| Model | Initial Φ | Final Φ | Paired change | Draft 95% interval |
| - | -: | -: | -: | - |
| 30B | .1454 | .2306 | +.0852 | [.005, .165] |
| 27B | .2648 | .2593 | −.0056 | [−.031, .020] |

**Example results paragraph.** “On 30B, the final creator improved unfamiliar executors by 23.1 percentage points on average, compared with 14.5 points for the initial creator. Nine of ten paired seed differences were positive. The paired gain of 8.5 points had an unadjusted p-value of .039 and a Holm-adjusted value of .079 across the two models. For 27B the mean change was −0.6 points.”

Calculate the change before rounding. Explain why the unadjusted 30B interval excludes zero while the adjusted comparison remains inconclusive. The two within-model tests do not establish a between-model difference. Such a claim would require a direct interaction contrast.

Report fresh-run transfer separately. For example, the draft reports a same-model seed transfer change of +1.4 points on 30B, with an interval from −12.0 to +14.8. A snapshot can be useful for a particular starting executor without detecting an advantage in a complete new evolution run.

## 6.3 RQ3 — Explain what happened inside the mechanism

Use the five shared seeds for each ablation. The draft reports a 30B B9 advantage of 26.5 points over disabled exploration (95% CI 16.5 to 37.5). Explain that the initial rule inventory makes exploration especially consequential. The result applies to that initialization.

For screening, show both outcomes. On the matched five seeds, the draft reports 807,000 versus 1,652,000 evolution tokens with and without screening. B9−no screening was −2.6 points (95% CI −10.1 to +3.7). This supports substantial observed cost savings while leaving accuracy trade-offs open. Avoid comparing the five-seed ablation with the ten-seed B9 cost.

Explain why the probe deserves scrutiny. The draft reports no B9 creator rejection by the probe gate on the two larger models and a pooled correlation of −.05 across 20 runs with offline Φ. Examine model-specific scatterplots and uncertainty. Limited activation makes the effect of removing this gate hard to identify.

## 6.4 RQ4 — Separate search, inference and amortization

Recomputed mean evolution tokens for B9 versus B6 were 722,566 versus 833,417 on 30B and 473,097 versus 585,070 on 27B. B9 suspended in four and eight of ten runs respectively. The observed saving was about 13% and 19%. The draft’s resolution differences of −1.6 and −1.0 points have intervals spanning zero. Avoid claims of equivalence without margins.

For the engineered B0E comparison, state the accounting perspective. Let C denote upfront tokens and c mean tokens per deployed task. For a positive per-task saving, compute the threshold as follows.

```math
N^*=\left\lceil\frac{C_{B9}-C_{B0E}}{c_{B0E}-c_{B9}}\right\rceil .
```

Using rounded draft values, charging both configurations for experimental monitoring gives about 141 tasks on 30B and 112 on 27B. If a deployment-ready static executor has no upfront monitoring cost, the corresponding thresholds are about 237 and 211. State which scenario applies. Tokens exclude labor and cannot by themselves establish monetary savings.

Present the 3, 6 and 9 library comparison as a limited scaling study. Report the three common seeds, task counts and reused cache prefixes. The 30-step study describes behavior over that horizon. It cannot establish indefinite saturation.

# 7. Figures, tables and discussion

## Edit the six existing figures

Use the [figure generator](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/docs/EMSE/figures/make_figures.py) and check each caption against its source. It embeds copied forest-plot intervals. Generate them from a versioned statistics export before claiming automatic reproduction.

| Figure | Revision and interpretation |
| - | - |
| fig_rates | Show individual seeds by model. Align B0, B3 and B9 first. Mark unequal seed counts |
| fig_forest | Center at zero, label B9 minus comparator in points, distinguish main and ablation families. State whether intervals are adjusted |
| fig_trajectory | Label development performance. Report the changing development pool and active runs by step. Explain how suspended runs are treated |
| fig_phi | Connect initial and final values within seed. Add a zero reference for paired changes. Keep Φ̂ separate |
| fig_funnel | Show proposed, screened, development-evaluated, admissible and committed counts. Repairs can re-enter evaluation, so distinguish candidates from attempts |
| fig_cost | Plot evolution tokens against test resolution. Identify B0E and B6. Add inference tokens per task in a separate panel or table |

Use tables for exact rates, paired counts, confidence limits and denominators. Use figures to reveal variability or trade-offs. In the main text, discuss the largest contrast, the closest competitor and one result that challenges the central hypothesis.

## Discussion in four paragraphs

1. **Where the gain occurs.** B3 captures much of the improvement over B0. A constrained proposal space and validation may help search. Acknowledge that representation, proposal protocol and acceptance can change together.

2. **What might transfer.** Compare rules learned by the final creators with changes proposed from scratch on each portfolio executor. Test the possibility that the 27B model already proposes similar edits. Keep that explanation conditional until matched proposal traces support it.

3. **When checks matter.** Explain what the gates rejected and how often they fired. A rare intervention can matter for a damaging case. Its aggregate value depends on event frequency, cost and avoided harm.

4. **What practitioners can decide.** Compare a fixed creator, a recurring optimization process and an engineered executor at plausible workloads. State the cost assumptions and available test feedback. Explain where additional governance may be worth its overhead.

**Failure analysis to add.** Select one B9 win over B3 and one loss using a declared selection rule. Match task, seed and model. Inspect localization, retrieved context, patch and test outcome. Report alternative explanations. If intermediate artifacts are missing, limit the account to the recorded event sequence.

# 8. Threats to validity

**Internal validity.** Document how earlier experiments informed the revised design. Identify reused tasks, response caches and thresholds. Disclose when each hypothesis was specified. Describe how proposal formats differ between typed and free-form configurations.

**Construct validity.** Hidden tests operationalize repair. Replay measures preservation of selected cases. Φ measures adaptation under a particular portfolio, knowledge state and budget. Avoid general claims of safety or continual improvement based on these proxies.

**External validity.** The sample consists of small, author-built Python libraries with injected faults. The holdout establishes performance on three other libraries from that construction process. Separate SWE-bench smoke tests from this study. Independent real-issue evaluation would strengthen claims about maintenance work.

**Conclusion validity.** Report the number of distinct tasks, libraries and seeds. Discuss repeated tasks, multiple contrasts, model selection, small ablation samples and broad intervals. Use a direct between-model analysis for claims about model differences.

# 9. Related work and scientific positioning

The existing draft has seven categories. Keep the per-category comparison paragraphs. Give the nearest recursive studies the most space and combine adjacent MDE topics if necessary. Open each subsection with a common scientific question, then compare the objects changed, available feedback, acceptance policy and evaluation target.

## 9.1 Repair agents and workflow design

Use SWE-agent and Agentless to explain how interfaces, localization, context collection and patch generation shape repair. Show which capabilities the prototype fixes and which choices it evolves. Avoid comparing published repair percentages across unrelated benchmarks.

## 9.2 Automated workflow and harness search

Start with [AFlow](https://arxiv.org/abs/2410.10762) and [Meta-Harness](https://arxiv.org/abs/2603.28052). Compare the search space, optimizer state, proposal format and cost. Explain whether each optimizer itself changes, citing the exact method section.

## 9.3 Recursive harness improvement

Read [Improving the Improver](https://arxiv.org/abs/2612.14010), [Recursive Harness Self-Improvement](https://arxiv.org/abs/2607.15524) and [Hyperagents](https://arxiv.org/abs/2603.19461) first. Verify version dates, how creators change and how improvement is measured. Acknowledge prior creator–executor separation and the source of Φ explicitly.

> The question closest to our study is whether later creators can improve unfamiliar executors more effectively. We examine this question in software repair by recording accepted workflow edits, deriving reusable rules and evaluating initial and final creator snapshots on the same executor portfolio. Our results distinguish improvement of the current executor from evidence of transfer to new starting workflows.

## 9.4 Governance and observability

Compare runtime monitoring, execution constraints and checks on persistent changes. Use an acceptance record to illustrate what can be reconstructed. Separate the ability to explain an edit from evidence that it caused a later improvement.

## 9.5 Transformations and learning from examples

Start with [Tisi et al. on higher-order transformations](https://doi.org/10.1007/978-3-642-02674-4_3). Explain the established idea of treating transformations as manipulated objects. Identify the specific role of accepted repair-workflow edits as examples for rule acquisition.

## 9.6 LLMs in model-driven engineering

Compare how language models propose model elements and how deterministic infrastructure checks them. Describe the boundaries of the allowed edits. A structurally valid model can still produce an ineffective repair.

## 9.7 Runtime models and adaptive systems

Relate monitoring, planning and shared knowledge to models at runtime and MAPE-K. Explain the actual B9 policy separately from the adaptive variant. State who can change the rules, who checks them and what remains fixed.

## 9.8 Synthesis and search protocol

Build a study-level table with columns for mutable object, creator evolution, reusable edit representation, acceptance evidence, rollback, unfamiliar-executor evaluation and budget. Use “unreported” when a paper does not describe a capability. Record a page or section for each comparison. Distinguish external literature from configurations executed on RepairBench-Py.

Search Scopus, IEEE Xplore and ACM DL using the following concept groups. Adapt field names to each database, search titles and abstracts, then follow citations in both directions. Log the date, exact query, duplicates, inclusion reason and source version.

```text
("harness optimization" OR "agent workflow" OR "harness engineering")
AND ("self-improvement" OR "recursive" OR "meta-optimization")

("higher-order transformation" OR "model transformation by example")
AND ("learning" OR "adaptation" OR "preservation")

("automated program repair" OR "software engineering agent")
AND ("workflow optimization" OR "automated agent design")
```

The five linked arXiv records were matched to titles and authors. Use [references.bib](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/docs/EMSE/references.bib) as a starting inventory. A fresh authenticated database search and full-text comparison remain open. Check for published versions and overlapping preprints before asserting novelty.

# 10. Conclusion and submission review

## Model conclusion

> Across the studied Python repair tasks, evolving the executor improved test resolution over the static workflow on three of four models. Much of the gain was also present with a fixed creator. Later creators showed a positive mean adaptation gain over initial creators on 30B, but the comparison remained inconclusive after correction. The 27B results showed little change. These findings motivate separate evaluation of the workflow produced by an optimizer and the knowledge the optimizer can reuse.

## Evidence audit

[Source snapshot](https://github.com/ai4se4ai-lab/mrhe/tree/513ec664f0ffd8507ff63462d847c950cb119853) · [Manuscript](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/docs/EMSE/main.tex) · [Experiment manifests](https://github.com/ai4se4ai-lab/mrhe/tree/513ec664f0ffd8507ff63462d847c950cb119853/hpc/experiments) · [Fetched outputs](https://github.com/ai4se4ai-lab/mrhe/tree/513ec664f0ffd8507ff63462d847c950cb119853/hpc/fetched) · [Analysis loader](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/hpc/scripts/analyze.py) · [Statistical analysis](https://github.com/ai4se4ai-lab/mrhe/blob/513ec664f0ffd8507ff63462d847c950cb119853/hpc/scripts/stats.py)

The review recomputed rates and paired counts from 110 summaries covering B0, B3 and B9 on four models plus B6 on two. It checked 50 Φ files, of which 40 are the B9 initial/final comparisons. The worked trace uses one run. Reported intervals, adjusted tests, ablations, B0E, transfer, long-run and scaling results rely on the draft unless identified as recomputed. No model inference or full statistical pipeline was rerun.

## Final checks for the authors

- [ ] Disambiguate the source revision used to launch jobs from the commit that archives their outputs. Record any differences.

- [ ] Use the fetched mainv3 and devstral records. The top-level runs/hpc_results_v3.json contains five-seed, different-denominator results. For example, its 30B B9 mean is .750 rather than .723.

- [ ] Reconcile the 25 B9 runs cited for change frequencies with 30 main B9 summaries across four models. Identify the included models explicitly.

- [ ] Confirm the datelib call paths and retain the distinction between a fixture, a failure group and a specific resolved instance.

- [ ] Compare B9 and B3 without attributing the entire contrast to creator evolution. Label B6−B3 as an additional analysis.

- [ ] Audit every seed–task join for missing or duplicate outcomes. Verify that each matched comparison uses the stated common seeds.

- [ ] Export point estimates, intervals, adjusted tests and figure inputs from one versioned analysis. Check that all six figures and manuscript tables regenerate.

- [ ] Document the knowledge carried into Φ, the adaptation split, probe exposure and independent test boundary.

- [ ] Separate diagnostic access to test outcomes from access to reference patches. Avoid describing benchmark feedback as an open-world deployment.

- [ ] Document shared cache prefixes, suspended runs, failed jobs, token accounting, hardware and exclusions. Normalize non-finite budget values for strict JSON readers.

- [ ] Check that every category-level literature comparison has full-text evidence and cite the closest competing approach in the introduction.

- [ ] Replace the data-availability URL placeholder with a tested, accessible archive and provide a small reproducible example before submission.
