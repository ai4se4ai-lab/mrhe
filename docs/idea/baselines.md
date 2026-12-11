For **Model-Driven Recursive Harness Engineering (MDRHE)**, I would select GitHub repositories from three complementary research areas:

1. **Harness optimization:** Systems that automatically improve prompts, tools, workflows, and agent implementations.
2. **Recursive self-improvement:** Systems that modify the mechanisms responsible for generating improvements.
3. **Adaptive and continual evolution:** Systems that adapt agent harnesses as tasks and operating conditions change.

The second and third categories are particularly important because they directly compete with your proposed higher-order model transformations and adaptive creator–executor evolution controller.

I have located several relevant public repositories through GitHub. I would distinguish experimental baselines from frameworks used to implement your approach.

## 1. Most relevant research baselines

| Repository        | Research approach                     | Relevance to MDRHE |
| ----------------- | ------------------------------------- | ------------------ |
| Meta-Harness      | End-to-end harness optimization       | Very high          |
| HyperAgents       | Recursive agent self-modification     | Very high          |
| Continual Harness | Continual harness adaptation          | Very high          |
| ADAS              | Automated design of agentic systems   | High               |
| GEPA              | Reflective optimization and evolution | High               |

The original paper explicitly discusses Meta-Harness, Hyperagents, and continual self-directed harness improvement as related research directions.

## 2. Direct competitors that should receive the highest priority

After examining additional repositories and their documentation, I identified several particularly relevant approaches. Some overlap substantially with your proposed research.

### 2.1 Hierarchical Self-Improvement (HSI)

**TailinZhou/hsi**

Hierarchical Self-Improvement: A Framework for Task-Specific Evolvable Agent Harnesses

**Relevance: Extremely high**

This is one of the closest architectural competitors to MDRHE.

HSI uses a fixed LLM operating across three hierarchical levels:

**Meta-evolver**

Modifies the evolution strategy

**Evolver**

Rewrites the task harness

**Task harness**

Executes downstream tasks

Its meta-evolver can modify the strategy responsible for evolving the executor, while a stable outer execution mechanism constrains self-modification.

This closely resembles your proposed separation between creator evolution and executor evolution.

| HSI                            | MDRHE                                |
| ------------------------------ | ------------------------------------ |
| Task harness code              | Executor metamodel                   |
| Evolver strategy               | Creator metamodel                    |
| Code and strategy modification | M2M and higher-order transformations |
| Hierarchical evolution         | Adaptive hierarchical evolution      |
| Empirical validation           | Structural and behavioral validation |

**Why use it:** To demonstrate whether explicit metamodels, reusable transformations, and adaptive scheduling provide benefits beyond hierarchical self-improvement.

Repository documentation

---

### 2.2 HyperAgents — Meta AI

**facebookresearch/HyperAgents**

Self-referential self-improving agents

**Relevance: Extremely high**

HyperAgents integrates task-solving and self-modification within a self-referential architecture.

The repository already separates several relevant components:

```
HyperAgents/
├── agent/
├── domains/
├── analysis/
├── utils/
├── meta_agent.py
├── task_agent.py
├── run_meta_agent.py
└── generate_loop.py
```

These components correspond naturally to your proposed architecture.

| HyperAgents component | MDRHE equivalent                |
| --------------------- | ------------------------------- |
| `task_agent.py`       | Executable executor model       |
| `meta_agent.py`       | Executable creator model        |
| `run_meta_agent.py`   | Creator evolution mechanism     |
| `generate_loop.py`    | Adaptive evolution controller   |
| `domains/`            | Portfolio of evaluation domains |

The difference is that HyperAgents performs self-modification over executable software, whereas MDRHE would make the harnesses and transformation mechanisms explicit modeling artifacts.

**Why use it:** This is a strong direct baseline for evaluating whether model-driven recursive evolution provides advantages over code-level self-modification.

The repository also includes links to experiment logs, which could help with replication.

Its documented license is CC BY-NC-SA 4.0, so review the licensing conditions before incorporating its implementation into your framework.

Paper · Repository documentation

---

### 2.3 HarnessMinusMinus — Microsoft Research and Tsinghua University

**microsoft/HarnessMinusMinus**

Recursive Self-Improvement for Harness Token Efficiency

**Relevance: Extremely high, particularly for the MDE contribution**

This repository is especially interesting because it already represents an agent harness as an **Executable Decision Graph (EDG)**.

In this representation:

- Nodes represent reasoning operations, tool calls, and conditions.
- Edges represent control flow and execution dependencies.
- Evolution modifies nodes and edges.
- Candidate graph modifications are evaluated for task performance and token consumption.

Simplified illustration of the graph-based approach described in HarnessMinusMinus.

Its graph operations resemble model-to-model transformations.

This creates an important novelty consideration for your research: **representing an executor as a graph and evolving its structure is not sufficient on its own to establish novelty.**

Your contribution must go further.

| HarnessMinusMinus                   | MDRHE                                                      |
| ----------------------------------- | ---------------------------------------------------------- |
| Executable Decision Graph           | Typed executor and creator metamodels                      |
| Node and edge transformations       | Contract-governed M2M transformations                      |
| Harness token optimization          | Multi-objective creator and executor improvement           |
| Graph evolution                     | Evolution of transformation definitions through HOT        |
| Empirical acceptance of graph edits | Cross-generation improvement capability evaluation         |
| Guarded decision reuse              | Semantic transformation reuse across harness architectures |

The key differentiator would be whether the **creator's transformation mechanisms themselves become increasingly effective on unseen executor architectures**.

**Why use it:** It is arguably the most important structural-model baseline for establishing the contribution of MDE.

Paper · Repository documentation

---

### 2.4 RRSI — Google Research

**google-research/rrsi**

Regularized Recursive Self-Improvement of Agent Harnesses

**Relevance: Extremely high**

RRSI addresses several of the same problems that motivate MDRHE:

- Benchmark overfitting.
- Excessive harness modifications.
- Repeated unsuccessful improvement attempts.
- Evaluation uncertainty.
- Unnecessary computational costs.
- Accumulation of ineffective components.

It maintains an edit history, screens proposed modifications for benchmark-specific logic, rejects gains that fall within evaluation noise, and prunes components that no longer provide benefits.

Its repository contains particularly useful components:

| Source file         | Responsibility                        |
| ------------------- | ------------------------------------- |
| `rrsi/history.py`   | Historical improvement evidence       |
| `rrsi/schedule.py`  | Edit-budget scheduling                |
| `rrsi/analyst.py`   | Harness failure analysis              |
| `rrsi/propose.py`   | Candidate generation                  |
| `rrsi/critic.py`    | Screening candidate modifications     |
| `rrsi/selection.py` | Performance-based candidate selection |
| `rrsi/evaluate.py`  | Candidate evaluation                  |
| `rrsi/calibrate.py` | Evaluation uncertainty estimation     |

This is highly relevant to our proposed behavioral contracts, transformation provenance, and adaptive controller.

The main distinction is that RRSI regularizes the trajectory through an open harness-editing space. MDRHE would instead introduce typed transformation artifacts, formally defined applicability conditions, higher-order transformations, and explicit creator-level evolution.

**Why use it:** It provides a strong alternative explanation for improved stability and generalization. You need to show that MDRHE's benefits cannot be achieved merely by better selection and regularization.

Paper · Repository documentation

---

### 2.5 Meta-Harness — Stanford

**stanford-iris-lab/meta-harness**

Meta-Harness: End-to-End Optimization of Model Harnesses

**Relevance: Very high**

Meta-Harness automatically searches over executable harness designs while keeping the base language model fixed.

Its implementation provides reference experiments for text classification and Terminal-Bench 2.0.

```
meta-harness/
├── reference_examples/
│   ├── text_classification/
│   └── terminal_bench_2/
├── ONBOARDING.md
└── README.md
```

The framework supports adaptation to new domains through a domain-specific evaluation and implementation plan.

### Comparing optimization mechanisms

**Meta-Harness**

Proposer agent

Code modifications

Improved harness

**MDRHE**

Creator model

Typed M2M rules

Executor model

**Why use it:** It tests whether structured model transformations outperform direct code-level harness optimization.

Its MIT license also makes it an attractive implementation starting point.

Paper · Repository documentation

---

### 2.6 Darwin Gödel Machine (DGM)

**jennyzzt/dgm**

Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents

**Relevance: Very high**

DGM iteratively modifies its own code and evaluates the resulting agents using software engineering benchmarks.

Its open-ended exploration mechanism is particularly interesting because it maintains alternative agent configurations rather than relying exclusively on one linear evolution trajectory.

```
dgm/
├── coding_agent.py
├── DGM_outer.py
├── swe_bench/
├── polyglot/
├── tools/
├── prompts/
├── tests/
└── analysis/
```

You could compare DGM's evolutionary search over agent implementations with MDRHE's search over explicit models and transformation definitions.

| DGM                                 | MDRHE                                          |
| ----------------------------------- | ---------------------------------------------- |
| Agent source-code evolution         | Harness model evolution                        |
| Archive of agent variants           | Versioned models and transformation provenance |
| Open-ended evolutionary exploration | Adaptive model-driven exploration              |
| Empirical benchmark evaluation      | Structural and empirical validation            |

**Why use it:** Particularly valuable if you evaluate MDRHE on software engineering tasks using SWE-bench.

Paper · Repository documentation

---

## 3. Baselines for adaptive evolution and knowing when to stop

These repositories are especially relevant to your idea of dynamically deciding when to continue, suspend, or resume harness evolution.

### 3.1 Continual Harness

**Repository:** sethkarten/continual-harness

Continual Harness modifies an agent during continuous task execution, rather than requiring a complete restart after each improvement.

It evolves four harness components:

\\[ H_t=\langle P_t,G_t,K_t,M_t\rangle \\]

Where \\(P\\) represents prompts, \\(G\\) subagents, \\(K\\) skills, and \\(M\\) memory.

It uses trajectory windows to detect failures such as repeated actions, stalled progress, missed exploration, and tool failures.

Of particular interest is:

`agents/utils/harness_evolver.py`

The repository uses Pokémon environments, meaning adaptation to your web search or software engineering benchmarks would be necessary.

**Research comparison:** Online harness refinement versus model-driven runtime adaptation with separate creator and executor evolution.

Paper

### 3.2 Test-Time Harness Evolution (TTHE)

**Repository:** junnie00/TTHE

TTHE evolves executable agent harnesses during evaluation using unlabeled execution traces.

It maintains alternative harness branches and uses an agentic judge to select a configuration that carries forward to subsequent tasks.

The implementation covers:

| Directory        | Benchmark          |
| ---------------- | ------------------ |
| `text_to_sql/`   | BIRD               |
| `livecodebench/` | LiveCodeBench      |
| `ds1000/`        | DS-1000            |
| `swe/`           | SWE-bench Verified |

This is important for MDRHE because a deployed self-adaptive system will not always have access to ground-truth task outcomes.

Your runtime controller should be evaluated under similarly realistic conditions.

**Research comparison:** Test-time harness adaptation versus adaptive creator–executor evolution based on runtime models.

Paper · Repository documentation

### 3.3 Adaptive Auto-Harness

**Paper:** Adaptive Auto-Harness: Sustained Self-Improvement for Agentic System Deployment on Open-Ended Task Streams

This paper is explicitly cited in the original study's references.

It is highly relevant to your adaptive stopping and resumption mechanism.

I located a similarly named GitHub repository, but its README was inaccessible, and I could not establish that it was the authors' official implementation. I would therefore include the paper in the related-work review but not yet treat that repository as a verified executable baseline.

---

## 4. Baselines for cumulative knowledge and transformation provenance

### 4.1 SkillHone — Tencent

**Repository:** Tencent/SkillHone

SkillHone focuses on continual skill evolution through persistent decision histories.

Its improvement process connects failures, evidence, proposed repairs, tests, and version-controlled changes.

Execution failure

Issue and supporting evidence

Skill repair and testing

Persistent decision history

Future agents reuse validated knowledge

This directly overlaps with MDRHE's proposed longitudinal evolution knowledge repository.

However, our proposed approach would additionally represent semantic relationships between transformation rules and use higher-order transformations to evolve those rules.

**Research comparison:** Persistent skill evolution versus model-driven transformation knowledge evolution.

Paper · Repository documentation

### 4.2 GEPA — Genetic-Pareto

**Repository:** gepa-ai/gepa

GEPA uses LLM-based reflection over execution traces combined with evolutionary search.

It supports optimization over prompts, code, architectures, and configurations.

Its search process is broadly:

\\[ Candidate \rightarrow Execute \rightarrow Reflect \rightarrow Mutate \rightarrow Select \\]

You could use GEPA as a general-purpose optimization baseline operating over:

- Unstructured agent prompts.
- Python harness implementations.
- Serialized executor models.
- Serialized creator configurations.

The last two comparisons are particularly useful because they help distinguish the benefit of structured representation from the benefit of explicit transformation semantics.

Paper · Repository documentation

### 4.3 ADAS — Automated Design of Agentic Systems

**Repository:** ShengranHu/ADAS

ADAS introduces Meta Agent Search, where a meta-agent generates new agent designs in code based on previous discoveries.

It is a valuable baseline for investigating whether reusable model transformation rules are more effective than generating new agent architectures through code.

The implementation provides relatively self-contained search experiments for different domains.

Paper · Repository documentation

---

## 5. A useful replication repository

**Repository:** alphaXiv/recursive-harness-self-improvement

This is an independent, downscaled reproduction of the paper *Recursive Harness Self-Improvement* rather than the original authors' implementation.

Interestingly, its documented experiments exhibit the same general problem motivating MDRHE: an initial improvement is followed by a regression.

### Reported mean executable score

Results reported in the reproduction repository, not independently replicated here.

The reproduction uses Qwen2.5-Coder-14B-Instruct and deterministic programming tasks.

This could provide a relatively bounded initial experiment to examine whether your model-driven mechanisms help preserve the improvement observed after the first revision.

Original paper · Reproduction documentation

---

# 6. Comparison of all research baselines

The following table summarizes how the approaches relate to MDRHE. It describes the primary mechanisms documented in the repositories, rather than claiming that competing systems cannot be extended to support additional features.

| Approach             | Primary evolution mechanism     | Evolves the improver         | Online adaptation | Explicit structural representation |
| -------------------- | ------------------------------- | ---------------------------- | ----------------- | ---------------------------------- |
| Meta-Harness         | Harness code search             | —                            | —                 | Code                               |
| ADAS                 | Meta-agent code generation      | —                            | —                 | Code                               |
| GEPA                 | Reflective evolutionary search  | Configurable                 | Configurable      | Text/configuration                 |
| DGM                  | Self-modifying code             | Yes                          | —                 | Code                               |
| HyperAgents          | Self-referential modification   | Yes                          | —                 | Code                               |
| HSI                  | Hierarchical strategy evolution | Yes                          | —                 | Code/strategy                      |
| RRSI                 | Regularized harness search      | Not its primary focus        | —                 | Code                               |
| HarnessMinusMinus    | Graph-based harness evolution   | Requires further examination | —                 | Decision graph                     |
| Continual Harness    | Online harness refinement       | Not its primary focus        | Yes               | Harness components                 |
| TTHE                 | Test-time harness evolution     | Not its primary focus        | Yes               | Executable harness                 |
| SkillHone            | Persistent skill refinement     | Not its primary focus        | Yes               | Skills and history                 |
| **MDRHE (proposed)** | **M2M + HOT**                   | **Yes**                      | **Yes**           | **Typed metamodels**               |

# 7. Which baselines should be used for each research question?

I would avoid running every repository against every research question. Instead, select competitors according to their relevant capabilities.

| MDRHE research question                                | Most appropriate baselines                              |
| ------------------------------------------------------ | ------------------------------------------------------- |
| RQ1: Does explicit modeling improve harness evolution? | Meta-Harness, HarnessMinusMinus, ADAS                   |
| RQ2: Does creator capability accumulate?               | HyperAgents, HSI, DGM                                   |
| RQ3: When should creator evolution stop or resume?     | Continual Harness, TTHE, fixed and partial co-evolution |
| RQ4: Do improvements transfer to unseen harnesses?     | Meta-Harness, RRSI, GEPA                                |
| RQ5: Can cumulative harmful modifications be detected? | RRSI, SkillHone, DGM                                    |
| RQ6: Does the approach reduce computational costs?     | HarnessMinusMinus, RRSI, GEPA                           |

This creates a defensible experimental design in which each comparison investigates a specific scientific contribution.

---

# 8. GitHub repositories for implementing MDRHE

These are not direct research competitors. They are software engineering frameworks that could support the development of the proposed approach.

| Repository                          | Purpose in MDRHE                                         |
| ----------------------------------- | -------------------------------------------------------- |
| pyecore/pyecore                     | Creator and executor metamodels                          |
| eclipse-emf/org.eclipse.emf         | Eclipse Modeling Framework                               |
| eclipse-henshin/henshin             | Graph-based model transformations                        |
| epsilonlabs/epsilon                 | Model management and transformation languages            |
| langchain-ai/langgraph              | Executable agent workflows                               |
| langchain-ai/deepagents             | Base agent harness                                       |
| networkx/networkx                   | Transformation dependencies and impact analysis          |
| open-telemetry/opentelemetry-python | Runtime execution monitoring                             |
| pytest-dev/pytest                   | Regression and behavioral testing                        |
| nasa/fret                           | Structured formal requirements                           |
| spotbugs/spotbugs                   | Static analysis for generated Java components, if needed |

For an initial implementation, I would primarily use PyEcore, LangGraph, Deep Agents, NetworkX, and Pytest rather than introducing a large collection of MDE technologies.

## Why Deep Agents is particularly important

The authors of the original paper use LangChain's Deep Agents as their underlying agent framework.

Using the same underlying infrastructure would make it easier to control experimental differences.

---

# 9. Benchmark repositories

I would use the original paper's benchmarks first and subsequently introduce software engineering tasks.

| Benchmark       | Repository or resource         | Purpose                                     |
| --------------- | ------------------------------ | ------------------------------------------- |
| BrowseComp-Plus | texttron/BrowseComp-Plus       | Multi-step fixed-corpus retrieval           |
| WideSearch      | ByteDance-Seed/WideSearch      | Broad information retrieval and enumeration |
| DeepSearchQA    | Paper                          | Comprehensive set-valued answers            |
| SWE-bench       | SWE-bench/SWE-bench            | Software repair                             |
| SWE-agent       | SWE-agent/SWE-agent            | Existing software repair executor           |
| Mini-SWE-agent  | SWE-agent/mini-swe-agent       | Lightweight coding executor                 |
| Terminal-Bench  | laude-institute/terminal-bench | Terminal-based agentic tasks                |
| AgentBench      | THUDM/AgentBench               | Heterogeneous agent environments            |
| WebArena        | web-arena-x/webarena           | Web interaction tasks                       |

An important experiment would be to evolve a creator on one family of executors and subsequently evaluate its ability to improve a different executor family.

**Creator evolution environment**

BrowseComp-Plus and WideSearch

**Evolved creator Cₙ**

Reusable transformation knowledge

Unseen search agent

SWE-agent

Terminal agent

Evaluate whether the creator learns a general improvement capability rather than domain-specific solutions.

---

# 10. Which repositories I would clone first

For your research, I would prioritize the following seven repositories.

You can clone these repositories into a separate baseline workspace using:

```
mkdir -p mdrhe-baselines
cd mdrhe-baselines

# Hierarchical and recursive evolution
git clone https://github.com/TailinZhou/hsi.git
git clone https://github.com/facebookresearch/HyperAgents.git
git clone https://github.com/jennyzzt/dgm.git

# Structural and regularized harness evolution
git clone https://github.com/microsoft/HarnessMinusMinus.git
git clone https://github.com/google-research/rrsi.git
git clone https://github.com/stanford-iris-lab/meta-harness.git

# Adaptive harness evolution
git clone https://github.com/junnie00/TTHE.git
git clone https://github.com/sethkarten/continual-harness.git

# Persistent improvement knowledge
git clone https://github.com/Tencent/SkillHone.git

# General optimization
git clone https://github.com/gepa-ai/gepa.git

# Implementation infrastructure
git clone https://github.com/langchain-ai/deepagents.git
git clone https://github.com/langchain-ai/langgraph.git
git clone https://github.com/pyecore/pyecore.git

# Benchmarks
git clone https://github.com/texttron/BrowseComp-Plus.git
git clone https://github.com/ByteDance-Seed/WideSearch.git
```

For reproducible experiments, record the exact Git commit of each repository after cloning.

---

# 11. The experimental baselines I would implement myself

External repositories alone are insufficient to demonstrate the effectiveness of MDRHE. Different systems use different base models, tools, task distributions, and computational budgets.

I would implement controlled variants within our own framework.

| ID | Experimental configuration                | M2M | HOT | Adaptive controller | Provenance |
| -- | ----------------------------------------- | --- | --- | ------------------- | ---------- |
| B0 | Static executor                           | —   | —   | —                   | —          |
| B1 | Fixed creator                             | —   | —   | —                   | —          |
| B2 | Full autonomous co-evolution              | —   | —   | —                   | —          |
| B3 | Partial co-evolution                      | —   | —   | —                   | —          |
| B4 | Performance-gated co-evolution            | —   | —   | —                   | —          |
| B5 | Adaptive non-MDE evolution                | —   | —   | Yes                 | —          |
| B6 | Model-driven executor evolution           | Yes | —   | —                   | —          |
| B7 | Model-driven recursive evolution          | Yes | Yes | —                   | —          |
| B8 | Adaptive model-driven recursive evolution | Yes | Yes | Yes                 | —          |
| B9 | Complete MDRHE                            | Yes | Yes | Yes                 | Yes        |

These variants would allow you to isolate the contribution of each proposed mechanism.

For example:

- B6 versus B4 investigates the benefits of M2M transformations beyond performance-gated optimization.
- B7 versus B6 investigates whether higher-order transformations improve the improver.
- B8 versus B7 investigates adaptive creator–executor scheduling.
- B9 versus B8 investigates longitudinal provenance and regression analysis.

External baselines establish competitiveness against existing research. Internal controlled baselines establish why your proposed approach works.

---

# 12. Recommended implementation starting point

If I were developing MDRHE, I would use the following combination.

### Recommended research stack

**Base implementation: Meta-Harness + Deep Agents**

Reusable harness optimization and agent execution infrastructure.

---

**Structural modeling: PyEcore**

Separate typed creator and executor models.

---

**Recursive evolution reference: HSI + HyperAgents**

Study existing hierarchical and self-referential improvement loops.

---

**Graph evolution reference: HarnessMinusMinus**

Study guarded graph operations and model-level execution optimization.

---

**Assurance reference: RRSI + SkillHone**

Evidence-driven acceptance, regression management and persistent improvement knowledge.

I would not merge all these repositories into one codebase. Instead, build MDRHE as an independent framework and introduce adapters for existing baselines.

```
MDRHE/
├── core/
│   ├── metamodels/
│   ├── transformations/
│   ├── higher_order/
│   ├── runtime_models/
│   ├── adaptive_controller/
│   └── provenance/
│
├── adapters/
│   ├── deepagents/
│   ├── meta_harness/
│   ├── hyperagents/
│   ├── hsi/
│   ├── harnessmm/
│   ├── rrsi/
│   └── tthe/
│
├── benchmarks/
│   ├── browsecomp_plus/
│   ├── widesearch/
│   └── swe_bench/
│
├── baselines/
├── ablations/
├── experiments/
└── evaluation/
```

## 13. Implications for the novelty of MDRHE

The repositories I found suggest that several individual aspects of our proposed research already exist in related forms.

| Proposed idea                                  | Existing overlapping work |
| ---------------------------------------------- | ------------------------- |
| Separate improvement and task execution levels | HSI, HyperAgents          |
| Graph-based harness representation             | HarnessMinusMinus         |
| Guarded harness modifications                  | HarnessMinusMinus, RRSI   |
| Persistent improvement history                 | RRSI, SkillHone           |
| Online adaptation                              | Continual Harness, TTHE   |
| Recursive self-modification                    | DGM, HyperAgents          |

However, a compelling research opportunity remains in the combination of:

**Explicit creator and executor metamodels + higher-order model transformations + adaptive scheduling of independent evolution processes + longitudinal transformation assurance.**

More importantly, your work should demonstrate that higher-order transformations improve the creator's ability to discover, select, and generalize useful transformations on previously unseen executor architectures.

That is a stronger contribution than merely demonstrating that structured harness evolution improves task performance.

I verified the README documentation of the primary research repositories through GitHub. I did not install or execute them, and the auxiliary MDE and benchmark repositories were not all inspected individually. I also found no GitHub URL in the attached *Improving the Improver* paper, so its official replication implementation remains unverified.

**My three highest-priority competitors for MDRHE would be HSI, HarnessMinusMinus, and RRSI**, with HyperAgents as the principal additional recursive self-improvement baseline. Together, they provide strong comparisons against your hierarchical evolution architecture, model-driven representation, and evidence-based improvement mechanisms.