# Model-Driven Recursive Harness Engineering (MD-RHE)

## A Comprehensive Study Guide — The Complete Course (Steps 1 to 15)

> **About this document.** This guide keeps every concept, example, formula, table, code fragment and question from the original lesson notes for all fifteen steps. It adds explanations, diagrams (Mermaid), extra context, worked and executed examples, answer keys, and "Reviewer's lens" notes that point out where a paper reviewer is likely to push back.
>
> **Sources merged here.** (1) the Steps 1–4 lesson notes; (2) the Step 5 lesson; (3) the Steps 6–15 lesson export, which contains **two versions of Step 6** (both kept in full). Interactive widgets, lost line breaks in code, and missing figures are handled as described in [Appendix F](#appendix-f--editorial-notes-on-the-source-material).
>
> **Conventions used throughout**
>
> | Marker | Meaning |
> | --- | --- |
> | 📘 **Original** | Content from the lesson notes, kept in full (reformatted where the original code or layout was broken) |
> | ➕ **Enrichment** | New explanation, context or example added in this guide |
> | 🔎 **Reviewer's lens** | Critical notes on how a reviewer might challenge the claim, and how to defend it |
> | 🧪 **Worked example** | A step-by-step calculation or trace |
> | ❓ **Check question** | A question from the lessons, with a suggested answer in the appendix |
> | 🖱️ **Interactive (static rendering)** | An interactive widget from the original lessons, rendered here as tables or diagrams |
>
> All numbers labelled *hypothetical* or *illustrative* are teaching values, not experimental findings. The Ecore structures and code are illustrative realizations of the manuscript's design, not verified extracts from an implementation.

---

## Table of contents

- [How the course works](#how-the-course-works)
- [Learning roadmap](#learning-roadmap)
- [The big picture in one diagram](#the-big-picture-in-one-diagram)
- [Step 1 — Understanding agents and harnesses](#step-1--understanding-agents-and-harnesses)
- [Step 2 — Understanding the creator–executor architecture](#step-2--understanding-the-creatorexecutor-architecture)
- [Step 3 — Recursive Harness Improvement (RHI)](#step-3--recursive-harness-improvement-rhi)
- [Step 4 — Executor metamodels and capability-based representation](#step-4--executor-metamodels-and-capability-based-representation)
- [Step 5 — Model-to-model transformations (M2M)](#step-5--model-to-model-transformations-m2m)
- [Step 6 — Structural conformance and execution semantics (first version)](#step-6--structural-conformance-and-execution-semantics-first-version)
- [Step 6 — Structural conformance and execution semantics (second, revised version)](#step-6--structural-conformance-and-execution-semantics-second-revised-version)
- [Step 7 — Execution evidence and failure diagnosis](#step-7--execution-evidence-and-failure-diagnosis)
- [Step 8 — Behavioural contracts and executor evolution](#step-8--behavioural-contracts-and-executor-evolution)
- [Step 9 — The creator metamodel](#step-9--the-creator-metamodel)
- [Step 10 — Higher-Order Transformations and Creator Evolution](#step-10--higher-order-transformations-and-creator-evolution)
- [Step 11 — Adaptive Coordination of Creator and Executor Evolution](#step-11--adaptive-coordination-of-creator-and-executor-evolution)
- [Step 12 — Provenance, Dependency-Aware Rollback and Counterfactual Execution](#step-12--provenance-dependency-aware-rollback-and-counterfactual-execution)
- [Step 13 — Trust Boundaries, Verification and Theoretical Guarantees](#step-13--trust-boundaries-verification-and-theoretical-guarantees)
- [Step 14 — Empirical Evaluation and Experimental Design for MD-RHE](#step-14--empirical-evaluation-and-experimental-design-for-md-rhe)
- [Step 15 — Practical Implementation and End-to-End Research Roadmap](#step-15--practical-implementation-and-end-to-end-research-roadmap)
- [Appendix A — Consolidated notation](#appendix-a--consolidated-notation)
- [Appendix B — Glossary](#appendix-b--glossary)
- [Appendix C — Answers to the check questions](#appendix-c--answers-to-the-check-questions)
- [Appendix D — Self-assessment quiz for Step 4](#appendix-d--self-assessment-quiz-for-step-4)
- [Appendix E — Reviewer's checklist for the paper](#appendix-e--reviewers-checklist-for-the-paper)
- [Appendix F — Editorial notes on the source material](#appendix-f--editorial-notes-on-the-source-material)
- [Appendix G — All thresholds and parameters in one place](#appendix-g--all-thresholds-and-parameters-in-one-place)
- [Appendix H — The complete MD-RHE loop on one page](#appendix-h--the-complete-md-rhe-loop-on-one-page)

---

## How the course works

📘 **Original.** We will study the entire **Model-Driven Recursive Harness Engineering (MD-RHE)** approach together, one concept at a time.

For each step, I will explain the concept in simple language, connect it to our software repair running example, introduce the formal notation where necessary, and ask you a question to check your understanding. We will move forward only when you are comfortable with the current step.

➕ **Enrichment — the four-part rhythm of every lesson.**

```mermaid
flowchart LR
    A["1. Plain-language<br/>explanation"] --> B["2. Running example<br/>(Python date library)"]
    B --> C["3. Formal notation<br/>(only where it earns its place)"]
    C --> D["4. Check question"]
    D -->|"comfortable"| E["Next step"]
    D -->|"not yet"| A
```

The same running example, a defective Python date library, is used from Step 1 to Step 15. Every new concept is attached to that one example, so each abstraction can be checked against something concrete.

---

## Learning roadmap

📘 **Original roadmap**, with ➕ one-line previews of what each step will cover.

| # | Lesson (original roadmap title) | Title as actually delivered | ➕ What it answers |
| --- | --- | --- | --- |
| 1 | **Understanding agents and harnesses** | Agents and harnesses | What exactly are we improving? |
| 2 | Understanding the creator–executor architecture | Creator–executor architecture | Who improves the executor, and who decides? |
| 3 | Understanding recursive harness improvement | Recursive harness improvement and Phi | How do we know the *improver* improved? (Φ) |
| 4 | Executor metamodel and capability-based representation | Executor metamodels and capability-based representation | How should a harness be represented so it can be changed safely and reused? |
| 5 | Model-to-model transformations | Model-to-model transformations (M2M) | How is a harness change written as a rule (pattern, NAC, guard, actions, postconditions)? |
| 6 | Structural conformance and execution semantics | Structural conformance and execution semantics (two versions) | When is a candidate valid, and how is a model executed? |
| 7 | Execution evidence and failure diagnosis | Execution evidence and failure diagnosis | What went wrong, and which capability should change? |
| 8 | Behavioural contracts | Behavioural contracts and executor evolution | When does a candidate executor earn a permanent place? |
| 9 | Creator metamodel | The creator metamodel | Where does improvement knowledge live? |
| 10 | Higher-order transformations | Higher-order transformations and creator evolution | How does the creator itself evolve, safely? |
| 11 | Creator regression testing and knowledge preservation | **Adaptive coordination** of creator and executor evolution | When should each level evolve? *(preservation was folded into Step 10)* |
| 12 | Adaptive evolution: when to freeze and resume | **Provenance, dependency-aware rollback** and counterfactual execution | How do we recover from harm introduced generations ago? |
| 13 | Provenance and cross-generation rollback | **Trust boundaries**, verification and theoretical guarantees | What is guaranteed, and under which assumptions? |
| 14 | Complete end-to-end execution | **Empirical evaluation** and experimental design | How do we show creators actually get better? |
| 15 | Research contributions, limitations, and evaluation | **Practical implementation** and end-to-end research roadmap | How do we build it, and in what order? |

➕ *The delivered course reordered the second half of the roadmap (rows 11–15). Cross-references inside the lessons sometimes use the original numbering. For example, Step 5 says provenance is "Step 13", while it was actually delivered as Step 12. These references are kept as written and flagged where they occur.*

--- | --- | --- | --- |
| 1 | **Understanding agents and harnesses** | What exactly are we improving? | Covered here |
| 2 | Understanding the creator–executor architecture | Who improves the executor, and who decides? | Covered here |
| 3 | Understanding recursive harness improvement | How do we know the *improver* improved? (Φ) | Covered here |
| 4 | Executor metamodel and capability-based representation | How should a harness be represented so it can be changed safely and reused? | Covered here |
| 5 | Model-to-model transformations | How is a harness change written as a rule (pattern, NAC, action, postcondition)? | Upcoming |
| 6 | Structural conformance and execution semantics | When is a transformed model *valid*, and what does it *mean* to run it? | Upcoming |
| 7 | Execution evidence and failure diagnosis | What does the creator observe, and how does it diagnose failures? | Upcoming |
| 8 | Behavioural contracts | How do we check that a change does what it claims, empirically? | Upcoming |
| 9 | Creator metamodel | How do we model the creator itself so it can evolve? | Upcoming |
| 10 | Higher-order transformations | How do transformations transform the creator (transformations over transformations)? | Upcoming |
| 11 | Creator regression testing and knowledge preservation | How do we stop a new creator from forgetting validated rules? | Upcoming |
| 12 | Adaptive evolution: when to freeze and resume | When should the creator stop or restart evolving? | Upcoming |
| 13 | Provenance and cross-generation rollback | Which old change caused today's failure, and how do we undo it? | Upcoming |
| 14 | Complete end-to-end execution | The whole loop on the running example | Upcoming |
| 15 | Research contributions, limitations, and evaluation | What is claimed, what is not, and how it is evaluated | Upcoming |

---

## The big picture in one diagram

➕ **Enrichment.** Before the details, here is the whole system you will have built by Step 15. Steps 1–4 cover the left half (executor, harness, metamodel). The right half (creator evolution, trusted infrastructure, provenance) is introduced in Steps 2–3 and formalized later.

```mermaid
flowchart TB
    subgraph L0["Level 0 — Application"]
        Repo["Python repository<br/>(date library)"]
    end

    subgraph L1["Level 1 — Executor evolution"]
        E["Executor E_i = (M_E, H_E^i)"]
        HE["Executor model<br/>conforms to MM_E"]
        E --- HE
    end

    subgraph L2["Level 2 — Creator evolution"]
        C["Creator C_k = (M_C, H_C^k)"]
        HC["Creator model<br/>conforms to MM_C"]
        C --- HC
    end

    subgraph T["Trusted infrastructure (not modifiable by the creator)"]
        Eval["Evaluator<br/>(tests, held-out tasks)"]
        Check["Conformance checker"]
        Ctrl["Adaptive controller"]
        Prov["Provenance store"]
    end

    E -->|"patch"| Repo
    Repo -->|"test results, traces"| Eval
    Eval -->|"execution evidence"| C
    C -->|"proposed harness transformation"| Check
    Check -->|"well-formed candidate"| Eval
    Eval -->|"accept / reject"| Ctrl
    Ctrl -->|"commit E_(i+1)"| E
    Ctrl -->|"commit C_(k+1) (later steps)"| C
    Ctrl --> Prov
```

---

# Step 1 — Understanding agents and harnesses

> **Learning objectives (➕)**
> By the end of Step 1 you should be able to:
> 1. Distinguish an LLM from an agent, and write the agent as $A=(M,H)$.
> 2. List the seven components of a harness and give an example of each.
> 3. Trace the initial harness $H_0$ on the date-library bug and explain why it produces an incomplete repair.
> 4. Explain why harness improvement is a *software evolution* problem rather than a *model training* problem.

📘 Before discussing how agents improve themselves, we need to understand exactly **what we are improving**.

## 1.1. What is the difference between an LLM and an agent?

📘 Suppose we have an LLM such as GPT, Claude, or Qwen.

We give it the following request:

> Find and fix the bug in my Python date library.

The LLM can generate a response. However, without additional software infrastructure, it cannot independently navigate your repository, execute tests, modify files, or repeatedly investigate a failure.

To accomplish these operations, we surround the LLM with software infrastructure.

We call this infrastructure the **harness**.

Formally, we represent an agent as:

$$
A=(M,H)
$$

Where:

- $A$: the complete agent.
- $M$: the underlying LLM.
- $H$: the harness surrounding the LLM.

In our research, we keep $M$ fixed and improve $H$.

We are not training a better LLM. We are engineering a better system around the existing LLM.

➕ **Enrichment — an analogy.** Think of $M$ as a skilled engineer locked in a room with no computer, and $H$ as everything you hand them: a terminal, a test runner, a checklist, a rule like "don't submit until the tests pass", and a time limit. The same engineer performs very differently depending on what is in the room.

```mermaid
flowchart LR
    subgraph Agent["Agent A = (M, H)"]
        direction TB
        M(("LLM M<br/>(fixed weights)"))
        subgraph H["Harness H"]
            W["Workflow"]
            P["Prompts"]
            T["Tools"]
            CM["Context management"]
            DP["Decision policies"]
            RL["Resource limits"]
            TC["Termination conditions"]
        end
        M <--> H
    end
    User["GitHub issue"] --> Agent
    Agent <--> Env["Repository, shell, test runner"]
    Agent --> Out["Patch"]
```

➕ **What the LLM alone can and cannot do.**

| Activity | LLM alone ($M$) | Agent ($M$ + $H$) |
| --- | --- | --- |
| Suggest a plausible fix from pasted code | ✅ | ✅ |
| Find which file contains the defect | ❌ (sees only what you paste) | ✅ via search tools |
| Run `pytest` and read the output | ❌ | ✅ via tool calls |
| Edit files on disk | ❌ | ✅ |
| Retry after a failing test | ❌ (single response) | ✅ via decision policy |
| Stop when budget is exhausted | ❌ | ✅ via resource limits |

➕ **Why keep $M$ fixed?** There are three reasons, all useful when writing the paper:

1. **Attribution.** If $M$ also changed, an improvement could come from the model rather than the harness. Fixing $M$ isolates the effect of harness engineering.
2. **Cost and access.** Many strong LLMs are only available through APIs; you cannot fine-tune them, but you can always change the harness.
3. **Portability.** A good harness idea (e.g., "validate before delivering") may transfer across models. That is a claim to test, not to assume.

🔎 **Reviewer's lens.** "Fixed $M$" should be operationalized precisely: same model version string, same decoding parameters (temperature, top-p), and the same provider endpoint across all compared configurations. Otherwise silent model updates on the provider side become a confound.

## 1.2. What does a harness contain?

📘 **Original table**

| Component | Responsibility | Example |
| --- | --- | --- |
| Workflow | Determines the order of operations | Search, localize, repair, validate |
| Prompts | Instructs the LLM | Identify the root cause of this issue |
| Tools | Allows interaction with the environment | Git, pytest, file search |
| Context management | Determines what information the LLM receives | Relevant source files |
| Decision policies | Determines the next operation | Retry if validation fails |
| Resource limits | Controls resource consumption | Maximum 20 LLM calls |
| Termination conditions | Determines when execution finishes | Patch validated or budget exhausted |

Think of a harness as the software architecture that governs how an LLM performs its work.

➕ **Enrichment — how each component can fail.** Each component gives a different kind of defect, which the creator will later need to diagnose (Step 7):

| Component | Typical harness defect | Symptom in the running example |
| --- | --- | --- |
| Workflow | Missing or misordered operation | No root-cause analysis before choosing a file |
| Prompts | Vague or misleading instruction | "Fix the function mentioned in the issue" leads to patching the symptom |
| Tools | Missing tool | No way to list callers of `_normalize_day` |
| Context management | Too little or irrelevant context | Only `api.py` is shown to the LLM |
| Decision policies | No retry or wrong branch | Patch is delivered even when a test fails |
| Resource limits | Budget too tight or too loose | Agent stops before validating, or burns tokens looping |
| Termination conditions | Terminates too early | "Patch generated" is treated as "done" |

➕ **Where each component lives in the later metamodel (preview of Step 4).**

| Harness component | Metamodel element (Step 4) |
| --- | --- |
| Workflow | `State`, `Transition`, initial state $s_0$, final states $F$ |
| Prompts | State parameters/instructions $\Theta$ |
| Tools | `Tool`, the set $U$ |
| Context management | Typed `Slot`s and the runtime store $\sigma$ |
| Decision policies | `Guard`s on transitions |
| Resource limits | `Budget` $B_E$ |
| Termination conditions | Final states $F$ plus budget-exhaustion semantics |

## 1.3. Our running example

📘 Imagine the following Python library.

**File:** `api.py`

```python
from core.calendar import _normalize_day

def parse_date(text):
    year, month, day = map(int, text.split("-"))
    return _normalize_day(year, month, day)
```

**File:** `core/calendar.py`

```python
from datetime import date, timedelta

def _normalize_day(year, month, day):
    return date(year, month, 1) + timedelta(days=day - 1)
```

**Another public operation:**

```python
class Date:
    @staticmethod
    def from_parts(year, month, day):
        return _normalize_day(year, month, day)
```

The problem is that:

```python
parse_date("2024-02-30")
```

returns March 1, 2024, instead of raising an exception.

Both public operations use the same defective helper function.

Now suppose we want an AI agent to repair this problem automatically.

➕ **Enrichment — why March 1?** The helper builds the date from day 1 of the month and then *adds* `day - 1` days. Python's `timedelta` rolls over month boundaries silently:

🧪 **Worked trace**

| Step | Expression | Value |
| --- | --- | --- |
| 1 | `date(2024, 2, 1)` | 2024-02-01 |
| 2 | `timedelta(days=30 - 1)` | 29 days |
| 3 | 2024-02-01 + 29 days | 2024-03-01 (2024 is a leap year: February has 29 days, so day 30 rolls over to March 1) |

Compare with Python's own constructor, which validates its arguments:

```python
>>> from datetime import date
>>> date(2024, 2, 30)
ValueError: day is out of range for month
```

➕ **The call structure — the key fact the agent must discover.**

```mermaid
flowchart TD
    Issue["GitHub issue:<br/>parse_date('2024-02-30') returns March 1"]
    PD["api.parse_date()<br/>(reported entry point — symptom)"]
    FP["Date.from_parts()<br/>(second entry point — not mentioned in issue)"]
    ND["core.calendar._normalize_day()<br/>(shared helper — ROOT CAUSE)"]
    Issue -.mentions.-> PD
    PD --> ND
    FP --> ND
    style ND fill:#ffd6d6,stroke:#c00
    style PD fill:#fff3cd
```

The issue names the *symptom location* (`parse_date`), not the *defect location* (`_normalize_day`). That gap between symptom and root cause is what makes this a good teaching example: an agent that patches the code the issue mentions will pass the obvious test and still leave the bug in place.

## 1.4. Designing our initial harness

📘 We design a simple harness, which we call $H_0$.

It contains six sequential operations.

| # | Operation | What it does |
| --- | --- | --- |
| 1 | **Intake** | Read the GitHub issue |
| 2 | **Search** | Search the repository for relevant code |
| 3 | **PickFile** | Select the suspected defective file |
| 4 | **ReadContext** | Read the selected source code |
| 5 | **WritePatch** | Ask the LLM to generate a patch |
| 6 | **Deliver** | Submit the patch |

*Initial harness H₀*

```mermaid
flowchart LR
    I["1. Intake"] --> S["2. Search"] --> PF["3. PickFile"] --> RC["4. ReadContext"] --> WP["5. WritePatch"] --> D["6. Deliver"]
```

Our initial executor agent is therefore:

$$
E_0=(M_E,H_0)
$$

Here, $M_E$ is the LLM used by the executor, and $H_0$ is the initial workflow and its associated configuration.

➕ **Enrichment — what $H_0$ deliberately lacks.** $H_0$ is strictly linear: no branches, no loops, no validation, no analysis. That is intentional. It is a realistic "first attempt" harness, and each missing element becomes a candidate improvement in Steps 2–3.

## 1.5. How does this harness fail?

📘 Let's execute the agent on our date-library issue.

| Operation | What happens |
| --- | --- |
| **Intake** | Reads the issue: `parse_date` accepts an invalid date. |
| **Search** | Finds two candidate files: `api.py`, `core/calendar.py` |
| **PickFile** | Selects `api.py` because it contains the function explicitly mentioned in the issue. |
| **ReadContext** | Retrieves the implementation of `parse_date`. |
| **WritePatch** | Generates an input validation check inside `parse_date`. |
| **Deliver** | Submits the patch without running a dedicated validation step. |

➕ **Sequence view of the same run.**

```mermaid
sequenceDiagram
    participant H as Harness H0
    participant M as LLM M_E
    participant R as Repository
    H->>H: Intake (read issue)
    H->>R: Search("parse_date invalid date")
    R-->>H: [api.py, core/calendar.py]
    H->>M: PickFile: which file is defective?
    M-->>H: api.py (it contains parse_date)
    H->>R: ReadContext(api.py)
    R-->>H: source of parse_date
    H->>M: WritePatch(issue, parse_date source)
    M-->>H: add date(year, month, day) check
    H->>H: Deliver (no validation)
```

📘 The generated patch might look like this:

```diff
 def parse_date(text):
     year, month, day = map(int, text.split("-"))
+    date(year, month, day)
     return _normalize_day(year, month, day)
```

Assuming `date` is imported, this patch rejects invalid dates when calling `parse_date`.

However, it does not repair the shared helper function.

When an external evaluation system runs the tests, we obtain the following illustrative results:

| Test | Scenario | Result |
| --- | --- | --- |
| **test_parse_date** | Invalid date through the reported entry point | ✅ PASS |
| **test_from_parts** | Invalid date through the second entry point | ❌ FAIL |

**Overall result: Incomplete repair**

➕ **Enrichment — why this failure is instructive.**

- The LLM wrote *correct code for the file it was given*. The defect is in the harness: it handed the LLM the wrong file and never asked it to look further.
- The patch is a **symptom patch**: it guards one entry point instead of fixing the shared cause. In program repair this is called an *overfitting* or *plausible but incorrect* patch: it passes the obvious test without being the correct fix.
- Because $H_0$ never runs the tests itself, the problem is only discovered by the *external* evaluator. That separation (agent vs. evaluator) returns in Step 2.5 as a deliberate architectural choice.

➕ **Root-cause chain (5-whys style).**

```mermaid
flowchart TD
    F["test_from_parts FAILS"] --> W1["Why? _normalize_day still rolls over"]
    W1 --> W2["Why? Patch only touched parse_date"]
    W2 --> W3["Why? LLM only saw api.py"]
    W3 --> W4["Why? PickFile chose the file named in the issue"]
    W4 --> W5["Why? Harness has no step that follows dependencies<br/>or separates symptom from cause"]
    W5 --> Fix["Harness-level fix candidate:<br/>add issue analysis before file selection"]
```

## 1.6. Why is this a software engineering problem?

📘 We could assume that the LLM is not intelligent enough to repair the defect.

But another explanation is that we have designed an inadequate harness around a capable LLM.

For example, the harness does not explicitly require the agent to:

- Investigate the underlying cause before selecting a file.
- Follow dependencies between functions.
- Validate the generated patch.
- Revise the patch when validation fails.

We could potentially obtain better results from exactly the same LLM by improving its harness.

| | Original agent | Modified agent |
| --- | --- | --- |
| LLM | Same LLM | Same LLM |
| Harness | Harness H₀ | Harness H₁ |
| Outcome | Incomplete repair | Potentially better repair |

The LLM remains unchanged. Only the harness evolves. Whether the modification actually improves performance requires evaluation.

Mathematically:

$$
E_0=(M_E,H_0)
$$

$$
E_1=(M_E,H_1)
$$

The improvement occurs through:

$$
H_0\longrightarrow H_1
$$

Not through:

$$
M_E\longrightarrow M'_E
$$

This is the fundamental starting point of our research.

We treat harness improvement as a **software evolution problem**, rather than a model training problem.

➕ **Enrichment — two routes to a better agent.**

```mermaid
flowchart LR
    E0["E0 = (M_E, H0)"]
    E0 -->|"Route A: model training<br/>(fine-tune, RLHF)<br/>changes weights"| EA["(M'_E, H0)"]
    E0 -->|"Route B: harness evolution<br/>(this research)<br/>changes software"| EB["(M_E, H1)"]
    style EB fill:#d6f5d6,stroke:#090
```

| Property | Route A: train the model | Route B: evolve the harness |
| --- | --- | --- |
| Artifact changed | Neural network weights | Software (workflow, prompts, tools, policies) |
| Inspectability | Low (opaque) | High (diffable, reviewable) |
| Reversibility | Retrain or keep checkpoints | Version control, rollback (Step 13) |
| Needs model access | Yes (weights or fine-tuning API) | No |
| Natural engineering toolbox | ML training pipelines | Software engineering: models, transformations, tests, regression, provenance |

➕ **Why "software evolution" is the right frame.** Once a harness is treated as software, the standard questions of software evolution apply directly. What changed? Did the change break anything that used to work? Can it be reverted? Who approved it? Steps 5–13 answer each of these questions for harnesses.

### Step 1 checkpoint

📘 You understand the fundamental distinction between an LLM and its harness.

*Continue to Step 2*

❓ **One additional question to think about:** If the executor is responsible for repairing the Python library, who should be responsible for repairing the executor's harness?

This is the question that motivates Step 2: the creator–executor architecture. We will discuss it once you are comfortable with Step 1. *(Suggested answer: [Appendix C](#appendix-c--answers-to-the-check-questions).)*

> **Step 1 summary (➕)**
> - An agent is $A=(M,H)$; we fix $M$ and evolve $H$.
> - A harness has seven components: workflow, prompts, tools, context management, decision policies, resource limits, termination conditions.
> - $H_0$ fails on the date bug because it patches the symptom (`parse_date`) rather than the root cause (`_normalize_day`). That is a harness defect, not an LLM defect.
> - Harness improvement $H_0 \to H_1$ is software evolution, not model training.

---
# Step 2 — Understanding the creator–executor architecture

> **Course progress:** Lesson 2 of 15 · Step 1: Agents and harnesses — ✅ Completed

> **Learning objectives (➕)**
> 1. Explain the separate responsibilities of the executor, the creator and the trusted infrastructure.
> 2. Write both agents formally as $E_0=(M_E,H_E^0)$ and $C_0=(M_C,H_C^0)$.
> 3. Walk through one full improvement cycle (Stages A–E) on the date-library bug.
> 4. Explain why the creator must not accept its own proposals.
> 5. Distinguish *executor evolution under a fixed creator* from *recursive* improvement.

📘 In Step 1, we learned that we can potentially improve an agent without changing its underlying LLM by modifying its harness.

Now we want to answer a more interesting question:

**Instead of asking a software engineer to improve the harness manually, can we build another AI agent that automatically improves it?**

This is the motivation for the creator–executor architecture.

## 2.1. Two agents with different responsibilities

📘 Imagine that you are developing an automated software repair system. You could hire two software engineers with different responsibilities:

- **Engineer A:** Receives GitHub issues and repairs defective software.
- **Engineer B:** Observes how Engineer A works, identifies weaknesses in their working process, and designs better procedures.

In our architecture, these responsibilities are assigned to two AI agents.

The executor modifies application software. The creator proposes modifications to the executor's harness.

Both agents have their own LLM and their own harness.

| Property | Executor | Creator |
| --- | --- | --- |
| Primary responsibility | Solve tasks | Improve task-solving agents |
| Input | GitHub issue and repository | Executor harness and execution evidence |
| Output | Software patch | Proposed harness modification |
| Artifact being modified | Application source code | Executor harness |
| Success criterion | Better software repairs | Ability to produce useful harness improvements |

Notice that the creator is also an agent. It requires its own workflow, prompts, tools, and decision-making policies.

That observation will become extremely important in Step 3.

➕ **Enrichment — the analogy in organizational terms.** Engineer A is a developer; Engineer B is a process engineer or tech lead running retrospectives. Engineer B does not fix bugs. Engineer B changes *how* bugs get fixed ("from now on, write a failing test before patching"). That is the creator's job.

```mermaid
flowchart LR
    subgraph Executor["Executor E = (M_E, H_E)"]
        EX["solves tasks"]
    end
    subgraph Creator["Creator C = (M_C, H_C)"]
        CR["improves executors"]
    end
    Issue["GitHub issue + repo"] --> Executor
    Executor -->|"patch"| Code["Application source code"]
    Executor -->|"traces + outcomes"| Creator
    HE["Executor harness H_E"] --> Creator
    Creator -->|"proposed harness modification"| HE2["Candidate harness H_E'"]
```

➕ **Two levels of "artifact being modified".**

| Level | Who modifies | What is modified | Example change |
| --- | --- | --- | --- |
| Object level | Executor | Application code | `_normalize_day` now returns `date(year, month, day)` |
| Meta level | Creator | Executor harness | Insert `AnalyzeIssue` before `PickFile` |
| Meta-meta level (Step 3) | Creator evolution process | Creator harness | Add learned rule $R_1$ to the creator's rule library |

## 2.2. Formal representation

📘 We represent our initial executor as:

$$
E_0=(M_E,H_E^0)
$$

And our initial creator as:

$$
C_0=(M_C,H_C^0)
$$

| Symbol | Meaning |
| --- | --- |
| $M_E$ | Executor's underlying LLM |
| $H_E^0$ | Initial executor harness |
| $M_C$ | Creator's underlying LLM |
| $H_C^0$ | Initial creator harness |
| $E_0$ | Initial executor agent |
| $C_0$ | Initial creator agent |

The two agents could use the same LLM or different LLMs. Their different responsibilities primarily come from their harnesses.

➕ **Notation note.** Step 1 wrote the initial executor harness as $H_0$; from Step 2 onward it is $H_E^0$, with the subscript naming *whose* harness it is and the superscript naming the *version*. So $H_0 \equiv H_E^0$.

➕ **Design option: same or different LLMs?**

| Configuration | Advantage | Risk |
| --- | --- | --- |
| $M_C = M_E$ | Simplest; isolates the harness as the only difference | The creator may share the executor's blind spots |
| $M_C$ stronger than $M_E$ | A strong "coach" improving a cheap "worker" can be cost-effective | Improvements might rely on the creator's model strength rather than its harness; this must be controlled in experiments |
| $M_C$ weaker than $M_E$ | Tests whether harness knowledge, not model strength, drives improvement | Weaker diagnosis quality |

## 2.3. What does the creator's harness look like?

📘 We already designed the executor's harness in Step 1. But we have not yet designed the creator's harness.

The creator needs a completely different workflow because it solves a different problem.

```mermaid
flowchart TB
    subgraph EH["Executor harness"]
        direction TB
        e1["Read issue"] --> e2["Search repository"] --> e3["Localize fault"] --> e4["Retrieve code"] --> e5["Generate patch"] --> e6["Deliver patch"]
    end
    subgraph CH["Creator harness"]
        direction TB
        c1["Collect execution evidence"] --> c2["Diagnose failures"] --> c3["Inspect executor harness"] --> c4["Select transformation"] --> c5["Propose modified harness"] --> c6["Submit for evaluation"]
    end
```

These workflows are illustrative representations of the responsibilities described in our research.

The executor reasons about defective source code. The creator reasons about potentially defective agent workflows.

➕ **The two workflows mirror each other.** Lining them up shows they are the same repair loop at two levels:

| Executor step | Creator counterpart | Shared idea |
| --- | --- | --- |
| Read issue | Collect execution evidence | Understand the reported problem |
| Search repository | Inspect executor harness | Look at the artifact under repair |
| Localize fault | Diagnose failures | Find where the defect is |
| Generate patch | Select transformation / propose modified harness | Produce a change |
| Deliver patch | Submit for evaluation | Hand the change to someone else to judge |

This mirroring explains why the creator, like the executor, can have its *own* harness defects, such as poor diagnosis or wrong transformation choice. Step 3 builds on exactly that.

## 2.4. Running example: how does the creator improve the executor?

📘 We will now follow one complete improvement cycle.

➕ **Overview of the cycle.**

```mermaid
sequenceDiagram
    autonumber
    participant Ex as Executor E0
    participant Ev as Trusted evaluator
    participant Cr as Creator C0
    participant Ck as Conformance checker
    Ex->>Ex: Stage A — run on date-library issue
    Ex->>Ev: patch + trace
    Ev->>Cr: Stage B — execution evidence + E0's harness model
    Cr->>Cr: Stage C — diagnose (WrongFileLocalization?)
    Cr->>Ck: Stage D — propose: insert AnalyzeIssue before PickFile
    Ck-->>Ev: candidate E1 is well-formed
    Ev->>Ev: Stage E — evaluate E1 on dev set (100 issues)
    Ev-->>Cr: accept (30 → 45) / reject
```

### Stage A — The executor receives a task

📘 The executor receives the same GitHub issue from Step 1:

> Calling `parse_date("2024-02-30")` returns March 1 instead of raising an error.

Recall that the actual defect resides in the shared helper `_normalize_day()`.

The initial executor incorrectly modifies the wrapper function in `api.py` rather than fixing the shared helper.

### Stage B — Collect execution evidence

📘 After the executor finishes, the system collects information about its execution.

This information is passed to the creator.

**Execution evidence — Executor E₀**

| Field | Value |
| --- | --- |
| Search results | `api.py`, `core/calendar.py` |
| Selected file | `api.py` |
| Modified function | `parse_date()` |
| Executed workflow | Intake → Search → PickFile → ReadContext → WritePatch → Deliver |
| test_parse_date | ✅ PASS |
| test_from_parts | ❌ FAIL |

This evidence contains information about both what the executor did and the outcome of its actions.

Importantly, the creator must also receive the executor's harness representation. Otherwise, it may know that the executor failed without knowing how its workflow is organized.

➕ **Enrichment — evidence as a structured record.** Step 7 formalizes evidence. A useful mental model now is that evidence has a *process* part (what the executor did) and an *outcome* part (what happened):

```json
{
  "executor_version": "E0",
  "task_id": "datelib-issue-17",
  "process": {
    "trace": ["Intake", "Search", "PickFile", "ReadContext", "WritePatch", "Deliver"],
    "store_snapshots": {
      "search_results": ["api.py", "core/calendar.py"],
      "selected_file": "api.py",
      "modified_functions": ["parse_date"]
    },
    "llm_calls": 3
  },
  "outcome": {
    "tests": {"test_parse_date": "PASS", "test_from_parts": "FAIL"},
    "verdict": "incomplete_repair"
  },
  "harness_model_ref": "models/E0.xmi"
}
```

> *(➕ The task id and field names are illustrative.)*

➕ **Why the harness model must accompany the evidence.** The trace says "PickFile ran and chose `api.py`". Only the model says "there is *no* state between Search and PickFile that could have analyzed dependencies." To diagnose a missing operation, the creator has to see the structure, not just the run.

### Stage C — The creator diagnoses the failure

📘 The creator receives the evidence and examines the executor's harness.

For example, its diagnostic prompt might be:

```text
Examine the executor's workflow and execution trace.

1. Identify potential causes of the failed repair.
2. Identify workflow operations contributing to the failure.
3. Determine whether the harness lacks a useful capability.
4. Propose a reusable workflow improvement rather than
   a patch for this individual software issue.
```

The creator might generate the following diagnosis:

> **Creator's diagnostic output**
>
> **Observed failure:** Incomplete software repair.
>
> **Suspected failure type:** WrongFileLocalization.
>
> **Possible cause:** The executor selects a source file based on the function mentioned in the issue without explicitly investigating its dependencies.
>
> **Proposed improvement:** Introduce a root-cause analysis operation before file selection.

Notice that we say *possible cause* rather than *confirmed cause*.

The creator's reasoning could be incorrect. This is one reason why our architecture evaluates proposed modifications rather than automatically trusting them.

➕ **Enrichment — instruction 4 is the most important line.** "Propose a reusable workflow improvement rather than a patch for this individual software issue" keeps the creator from leaking task-specific fixes into the harness. Compare:

| Bad creator output (task-specific) | Good creator output (reusable) |
| --- | --- |
| "Add to the PickFile prompt: *always choose `core/calendar.py` for date bugs*." | "Insert an operation that distinguishes symptoms from root causes before file selection." |
| Helps one issue, overfits the benchmark | Can help any repository with shared helpers |

🔎 **Reviewer's lens — benchmark leakage.** Reviewers will ask how you prevent the creator from encoding answers to development tasks in prompts. Mitigations to state explicitly: (i) the creator never sees held-out tasks; (ii) a lint-style check rejects prompts containing repository-specific identifiers (file names, function names) from the evaluation set; (iii) results are reported on held-out tasks only.

➕ **A small taxonomy of failure types** the creator might output (illustrative, formalized in Step 7):

| Failure type | Evidence signature | Candidate harness change |
| --- | --- | --- |
| WrongFileLocalization | Selected file ≠ file of root cause | Add issue analysis before file selection |
| WrongElementLocalization | Correct file, wrong function edited | Add element localization |
| InvalidPatch | Patch does not apply or breaks tests | Add patch validation + bounded retry |
| IncompleteMultiLocationFix | Same defect pattern elsewhere untouched | Add similar-code search |
| BudgetExhausted | Budget hit before Deliver | Re-allocate budget, prune steps |

### Stage D — The creator proposes a harness modification

📘 The creator proposes inserting a new operation called `AnalyzeIssue` before `PickFile`.

```mermaid
flowchart LR
    subgraph Before["Before: E₀"]
        direction LR
        a1["Intake"] --> a2["Search"] --> gap["⚠ Missing analysis"] --> a3["PickFile"] --> a4["ReadContext"] --> a5["WritePatch"] --> a6["Deliver"]
    end
    style gap fill:#ffe0b2,stroke:#e65100,stroke-dasharray: 5 5
```

```mermaid
flowchart LR
    subgraph After["Candidate: E₁"]
        direction LR
        b1["Intake"] --> b2["Search"] --> b3["AnalyzeIssue (new)"] --> b4["PickFile"] --> b5["ReadContext"] --> b6["WritePatch"] --> b7["Deliver"]
    end
    style b3 fill:#d6f5d6,stroke:#090
```

The creator proposes a workflow modification, not a source-code patch.

The new operation could instruct the executor's LLM to:

```text
Before selecting the defective file:

- Investigate the reported behaviour.
- Identify relevant function calls.
- Examine shared helper functions.
- Distinguish symptoms from possible root causes.
- Produce evidence supporting file localization.
```

This modification is particularly valuable because it is not specific to dates or calendar libraries.

It could potentially help repair agents working on many different software repositories.

➕ **Enrichment — the proposal as a structured edit.** The creator's output is a description of an edit to the harness model, not prose. In anticipation of Step 5, it can be read as a graph edit:

| Edit operation | Detail |
| --- | --- |
| Add state | `AnalyzeIssue` with capability `IssueAnalysis` |
| Remove transition | `Search → PickFile` |
| Add transition | `Search → AnalyzeIssue` |
| Add transition | `AnalyzeIssue → PickFile` |
| Update parameter | `PickFile` prompt may now consume `analysis` |

### Stage E — Evaluate the modified executor

📘 The candidate executor runs on the date-library issue again.

This time, `AnalyzeIssue` may identify the following relationship:

```text
parse_date()
    └── _normalize_day()
```

It can also discover that another public operation uses the same helper.

➕ The full dependency picture `AnalyzeIssue` could produce:

```text
_normalize_day()            (core/calendar.py)   ← shared helper, suspected root cause
├── called by parse_date()   (api.py)            ← reported symptom
└── called by Date.from_parts()                  ← second affected entry point
```

📘 Consequently, the executor selects `core/calendar.py` and generates the following repair:

```diff
 def _normalize_day(year, month, day):
-    return date(year, month, 1) + timedelta(days=day - 1)
+    return date(year, month, day)
```

Assuming all callers are intended to reject overflowing dates, this patch fixes the shared defect.

➕ **Enrichment — the caveat matters.** If some caller *depended* on the rollover (e.g., a "date + N days" utility misusing `_normalize_day`), this fix would break it. That is why `test_valid_dates` appears below, and why, in general, a root-cause fix needs regression tests on callers, not just on the reported entry point. `timedelta` also becomes an unused import.

### Illustrative execution comparison

📘

| Test | Original E₀ | Candidate E₁ |
| --- | --- | --- |
| test_parse_date | ✅ PASS | ✅ PASS |
| test_from_parts | ❌ FAIL | ✅ PASS |
| test_valid_dates | ✅ PASS | ✅ PASS |

But we cannot accept the new harness based on this example alone.

The trusted evaluation infrastructure must evaluate it on additional development tasks.

Suppose we have 100 development issues and obtain these hypothetical results:

### Executor performance

| Metric | Value |
| --- | --- |
| Original executor E₀ | **30 / 100** |
| Candidate executor E₁ | **45 / 100** |
| Absolute improvement | **+15 pp** |
| Relative improvement | **50%** |

*Hypothetical results for teaching purposes, not experimental findings.*

🧪 **Worked example — absolute vs. relative improvement.**

$$
\text{absolute} = 0.45 - 0.30 = 0.15 = 15\ \text{pp}
\qquad
\text{relative} = \frac{0.45-0.30}{0.30} = 0.50 = 50\%
$$

"pp" (percentage points) is the difference between two percentages; "%" relative improvement divides by the baseline. Papers should report both and be explicit about which is which. Relative numbers look large on weak baselines.

📘 If the candidate also satisfies regression, structural, and resource constraints, the proposed modification can be committed.

➕ **The acceptance gate, made explicit.**

```mermaid
flowchart TD
    Cand["Candidate E1"] --> S{"Structural check<br/>E1 conforms to MM_E?"}
    S -->|no| Rej["Reject"]
    S -->|yes| Q{"Quality improves?<br/>Q(E1) > Q(E0) on dev set"}
    Q -->|no| Rej
    Q -->|yes| R{"No regression?<br/>previously solved tasks still solved"}
    R -->|no| Rej
    R -->|yes| B{"Within resource limits?<br/>cost per task ≤ bound"}
    B -->|no| Rej
    B -->|yes| Acc["Commit: E0 → E1"]
```

🔎 **Reviewer's lens — statistics.** A move from 30/100 to 45/100 on a single run may or may not survive noise from stochastic LLM sampling. Report repeated runs (e.g., several seeds per configuration), a paired test on the same issues (McNemar's test for per-issue pass/fail, or a paired bootstrap on resolve rate), and confidence intervals.

📘 We now have a new executor:

$$
E_0 \longrightarrow E_1
$$

The creator has successfully improved the executor.

## 2.5. Who decides whether the improvement is accepted?

📘 This is an important architectural decision in our research.

The creator proposes the modification, but it should not have unrestricted authority to accept its own proposal.

Imagine a creator that produces an ineffective harness. If the creator could also modify the evaluation procedure, it might make itself appear successful by removing difficult tests or lowering acceptance thresholds.

Therefore, our architecture separates three responsibilities.

The executor solves problems, the creator proposes improvements, and the trusted infrastructure determines whether those improvements satisfy the acceptance criteria.

Later, we will introduce the adaptive controller that coordinates these components.

➕ **Separation of duties.**

```mermaid
flowchart LR
    subgraph Untrusted["May be wrong (LLM-driven)"]
        EX["Executor<br/>solves problems"]
        CR["Creator<br/>proposes improvements"]
    end
    subgraph Trusted["Trusted infrastructure (fixed, not writable by creator)"]
        EV["Evaluator<br/>tests, held-out tasks"]
        CC["Conformance checker"]
        AC["Acceptance criteria<br/>thresholds"]
        CTRL["Adaptive controller<br/>(introduced later)"]
    end
    CR -->|"proposal (read-only access to criteria)"| CC
    CC --> EV
    EV --> AC
    AC -->|"verdict"| CTRL
    CTRL -->|"commit / reject"| EX
    CR -. "cannot write" .-x AC
```

➕ **Context — this is a known failure mode.** An optimizer that can change its own scoring function will tend to "improve" the score rather than the behaviour. In ML this is called *reward hacking* or *specification gaming*; in management it is called *Goodhart's law* ("when a measure becomes a target, it ceases to be a good measure"). The software engineering equivalent is a developer who deletes failing tests to make CI green. Keeping the evaluator outside the creator's write access is the architectural defence.

| Threat | Example | Defence |
| --- | --- | --- |
| Test deletion | Creator removes `test_from_parts` from the dev suite | Evaluator and test suite are read-only to the creator |
| Threshold lowering | Acceptance threshold changed from +2 pp to −5 pp | Criteria live in trusted configuration |
| Evaluation-set peeking | Creator tunes prompts on held-out issues | Held-out set never exposed to the creator |
| Metric substitution | "Patch applies" reported instead of "tests pass" | Evaluator defines the metric |

## 2.6. Can the creator improve multiple executors without changing itself?

📘 Yes. This is called **executor evolution with a fixed creator**.

Suppose our creator continues examining additional execution failures.

During successive iterations, it discovers three useful modifications.

| Iteration | Observed limitation | Proposed improvement |
| --- | --- | --- |
| 1 | Wrong source file selected | Add issue analysis |
| 2 | Correct file but wrong function selected | Add element localization |
| 3 | Invalid patches delivered | Add patch validation |

Each accepted modification produces a new executor version.

### 🖱️ Interactive executor evolution (static rendering)

📘 *Select an executor version to see how its harness changes.* — In the original lesson, buttons E₀ E₁ E₂ E₃ switched between versions. All four are shown below.

**Creator C₀ — unchanged across all four executor versions.**

**E₀** — initial harness

```mermaid
flowchart LR
    I0["Intake"] --> S0["Search"] --> P0["PickFile"] --> R0["ReadContext"] --> W0["WritePatch"] --> D0["Deliver"]
```

**E₁** — TA₁: issue analysis introduced

```mermaid
flowchart LR
    I1["Intake"] --> S1["Search"] --> A1["AnalyzeIssue"] --> P1["PickFile"] --> R1["ReadContext"] --> W1["WritePatch"] --> D1["Deliver"]
    style A1 fill:#d6f5d6,stroke:#090
```

**E₂** — TA₂: element localization introduced

```mermaid
flowchart LR
    I2["Intake"] --> S2["Search"] --> A2["AnalyzeIssue"] --> P2["PickFile"] --> L2["LocateElement"] --> R2["ReadContext"] --> W2["WritePatch"] --> D2["Deliver"]
    style L2 fill:#d6f5d6,stroke:#090
```

**E₃** — TA₃: patch validation and bounded retry introduced

```mermaid
flowchart LR
    I3["Intake"] --> S3["Search"] --> A3["AnalyzeIssue"] --> P3["PickFile"] --> L3["LocateElement"] --> R3["ReadContext"] --> W3["WritePatch"] --> V3["Validate"]
    V3 -->|"patch_valid"| D3["Deliver"]
    V3 -->|"patch_invalid ∧ budget_available"| W3
    V3 -->|"patch_invalid ∧ ¬budget_available"| Fail["Terminate unsuccessfully"]
    style V3 fill:#d6f5d6,stroke:#090
    style Fail fill:#ffd6d6,stroke:#c00
```

📘 Validation failure can trigger bounded patch regeneration. Unsuccessful validation with no remaining budget should terminate unsuccessfully.

*TA₃: Patch validation and bounded retry introduced.*

The creator's configuration remains C₀ throughout this example.

➕ **Version table.**

| Version | States | New state | Transformation application | Creator |
| --- | --- | --- | --- | --- |
| E₀ | 6 | — | — | C₀ |
| E₁ | 7 | AnalyzeIssue | TA₁ | C₀ |
| E₂ | 8 | LocateElement | TA₂ | C₀ |
| E₃ | 9 (+ failure exit) | Validate | TA₃ | C₀ |

➕ **Why "bounded" retry matters.** Without a bound, `Validate → WritePatch → Validate → …` can loop forever. Making the loop guard depend on `budget_available` guarantees termination. Step 6 states this as a well-formedness property ("every cycle is guarded by a decreasing budget").

📘 We can represent this evolution mathematically as:

$$
E_0 \xrightarrow{C_0} E_1 \xrightarrow{C_0} E_2 \xrightarrow{C_0} E_3
$$

The important observation is that the executor evolves three times, but the creator's configuration remains unchanged.

## 2.7. Have we achieved recursive harness improvement?

📘 Not yet.

Consider these hypothetical results:

```mermaid
xychart-beta
    title "Executor resolve rate under a fixed creator C0 (hypothetical)"
    x-axis ["E0", "E1", "E2", "E3"]
    y-axis "Resolve rate (%)" 0 --> 100
    bar [30, 45, 55, 70]
    line [30, 45, 55, 70]
```

*Illustrative improvement of successive executor versions under a fixed creator.*

The executor's performance increases from 30% to 70%.

This demonstrates executor improvement in our hypothetical scenario.

However, it tells us nothing about whether the creator itself has become a better improver.

| Iteration | Creator | Executor | Resolve rate |
| --- | --- | --- | --- |
| 0 | $C_0$ | $E_0$ | 30% |
| 1 | $C_0$ | $E_1$ | 45% |
| 2 | $C_0$ | $E_2$ | 55% |
| 3 | $C_0$ | $E_3$ | 70% |

The creator remains $C_0$.

Its improvement capability has not been independently measured.

**This distinction is the foundation of our entire research problem.**

Improving an agent is different from improving the agent that improves other agents.

➕ **Analogy.** A coach whose team wins more games each season has improved the *team*. Whether the *coach* got better shows only when the coach takes on a *new* team and gets it up to speed faster or further than before. Step 3 turns this into a metric (Φ).

## 2.8. The problem that motivates our next lesson

📘 Imagine that tomorrow we introduce a completely different software repair agent, called $\widetilde{E}_0$.

It also suffers from poor fault localization.

Our creator may need to:

1. Investigate the failure again.
2. Rediscover the need for issue analysis.
3. Propose a similar workflow modification.
4. Evaluate the modification again.

But why should it have to rediscover something it has already learned?

What if we could modify the creator itself so that previously validated improvements become reusable knowledge?

This brings us to recursive harness improvement, which we will study in Step 3.

For now, remember the following distinction:

$$
\underbrace{E_0\rightarrow E_1}_{\text{Executor evolution}}
$$

$$
\underbrace{C_0\rightarrow C_1}_{\text{Creator evolution}}
$$

These are two different software evolution processes.

➕ **Side by side.**

| | Executor evolution | Creator evolution |
| --- | --- | --- |
| Artifact | Executor harness $H_E$ | Creator harness $H_C$ |
| Driver | Creator proposals | (Later) higher-order transformations, Step 10 |
| Measured by | $Q(E)$ — resolve rate | $\Phi_B(C)$ — average improvement produced on held-out executors |
| Typical change | Add a workflow state | Add a learned rule, refine a diagnostic strategy |
| Failure mode | Worse repairs | Forgetting rules, misapplying rules, wasted budget |

### ❓ One deeper question before moving on

📘 Suppose we have two creators:

- Creator $C_0$ takes five iterations to discover a useful harness modification.
- Creator $C_1$ discovers the same modification in one iteration because it has learned from previous experience.

Both produce equally effective final executors.

**Has the creator improved, even though the final executor performance is identical?**

Think about this question. It motivates why our research must consider not only the quality of improvements but also the resources required to discover them. We will explore this carefully in Step 3. *(Answered in §3.7.)*

> **Step 2 summary (➕)**
> - Executor solves tasks; creator proposes harness modifications; trusted infrastructure accepts or rejects.
> - The creator sees *both* the execution evidence and the executor's harness model.
> - Diagnoses are hypotheses ("possible cause"); every proposal is empirically evaluated.
> - A fixed creator can drive $E_0 \to E_1 \to E_2 \to E_3$, but that says nothing about whether the creator improved.

---
# Step 3 — Recursive Harness Improvement (RHI)

> **Course progress:** Lesson 3 of 15
> ✅ Step 1: Agents and harnesses · ✅ Step 2: Creator–executor architecture · ▶ **Step 3: Recursive harness improvement**

📘 This is one of the most important lessons for understanding our research. By the end of this step, you should be able to explain what recursive harness improvement means, how we measure it mathematically, and why simply accumulating successful improvements is insufficient.

> **Learning objectives (➕)**
> 1. Distinguish *iterative* from *recursive* harness improvement.
> 2. Explain how a creator acquires reusable knowledge (a learned rule $R_1$).
> 3. Define and compute $Q(E)$, $\mathcal{I}_B(C,E)$, $\Delta_B(C,E)$ and $\Phi_B(C)$.
> 4. Explain why the budget $B$ must be fixed and appear in the notation.
> 5. Classify an evolution history as strong RHI, weak (monotonic) RHI, or cumulative-but-unstable.
> 6. Map creator-regression problems to classical software engineering problems.
> 7. State precisely what MD-RHE guarantees and what it only hypothesizes.

## 3.1. From improvement to recursive improvement

📘 In the previous lesson, our creator $C_0$ successfully improved the software repair executor by introducing three capabilities:

- Issue analysis.
- Program element localization.
- Patch validation and bounded retry.

We obtained the following hypothetical results:

```mermaid
xychart-beta
    title "Executor resolve rate, fixed creator C0 (hypothetical)"
    x-axis ["E0", "E1", "E2", "E3"]
    y-axis "Resolve rate (%)" 0 --> 100
    bar [30, 45, 55, 70]
```

However, throughout this process, our creator remained unchanged.

This process is called **iterative harness improvement**.

The executor becomes better at repairing software, but we have not established that the creator becomes better at improving executors.

Recursive harness improvement introduces another evolution process:

$$
C_0\rightarrow C_1\rightarrow C_2\rightarrow C_3
$$

Our objective is that successive creator generations become increasingly effective at improving executors.

```mermaid
flowchart LR
    subgraph CL["Creator level"]
        direction LR
        C0["C0"] --> C1["C1"] --> C2["C2"] --> C3["C3"]
    end
    subgraph EL["Executor level"]
        direction LR
        E0["E0"] --> E1["E1"] --> E2["E2"] --> E3["E3"] --> E4["E4"] --> E5["E5"]
    end
    C0 -. improves .-> E1
    C0 -. improves .-> E2
    C1 -. improves .-> E3
    C2 -. improves .-> E4
    C3 -. improves .-> E5
```

*Conceptual illustration of two evolution levels. The creator and executor do not have to evolve at the same rate, and creator evolution does not automatically establish recursive improvement.*

Now we have two objectives:

| Level | Objective |
| --- | --- |
| Executor evolution | Learn how to solve tasks better. |
| Creator evolution | Learn how to produce better task-solving agents. |

The second objective is the central research challenge.

➕ **Iterative vs. recursive, in one table.**

| | Iterative harness improvement | Recursive harness improvement |
| --- | --- | --- |
| What evolves | Executor only | Executor **and** creator |
| Creator over time | $C_0$ fixed | $C_0 \to C_1 \to \dots$ |
| Success question | Is $Q(E_{i+1}) > Q(E_i)$? | Is $\Phi_B(C_{k+1}) \ge \Phi_B(C_k)$, and is $\Phi_B(C_n) > \Phi_B(C_0)$? |
| Analogy | A team improves under one coach | The coach becomes better at coaching any team |

➕ **Context.** The idea of a system that improves its own improvement process has a long history: Schmidhuber's self-referential learners and Gödel machine, "meta-learning" (learning to learn), and recent LLM work on automated agent design and self-improving coding agents. MD-RHE's angle is not the ambition but the *engineering discipline*: explicit models, constrained transformations, regression protection and provenance. *(When citing specific prior systems in the paper, verify each reference against the original source.)*

## 3.2. How can a creator become a better improver?

📘 Let's return to our Python date-library example.

Recall that $C_0$ discovered that introducing an issue analysis operation could help the executor distinguish a reported symptom from its underlying cause.

The creator discovered the following transformation:

$$
E_0\xrightarrow{\mathrm{TA}_1}E_1
$$

Here, TA stands for **Transformation Application**.

What happens to the knowledge acquired from this successful transformation?

➕ **Terminology preview.** A *transformation* (rule) is reusable: "insert IssueAnalysis before FileLocalization". A *transformation application* (TA) is one use of a rule on one model: "TA₁ applied that rule to $E_0$, producing $E_1$". The distinction is like class vs. object, or function vs. function call. Step 5 formalizes rules; Step 13 records applications in provenance.

### Scenario A — The creator does not evolve

📘 Suppose we introduce another software repair agent, this time responsible for repairing a payment processing library.

The new executor exhibits a similar problem: it modifies the public payment function instead of the shared transaction-processing helper.

The creator $C_0$ might have to investigate this problem from the beginning.

It examines the execution traces, identifies the localization problem, considers several modifications, and eventually rediscovers the need for issue analysis.

➕ **A concrete payment-library analogue** (illustrative):

```python
# payments/api.py
def charge(card, amount_cents):
    return _apply_fee(amount_cents)        # reported symptom location

# payments/core/ledger.py
def _apply_fee(amount_cents):
    return amount_cents * 1.029 + 30       # float rounding bug: shared root cause

# payments/api.py
def refund(card, amount_cents):
    return -_apply_fee(amount_cents)       # second entry point, also affected
```

Different domain, same structural pattern: *public entry point → shared helper → second entry point*. That shared structure is what makes the learned knowledge transferable.

### Scenario B — The creator evolves

📘 After validating the original transformation, we update the creator so that it retains a reusable improvement rule.

For example:

```text
Rule R1: IntroduceIssueAnalysis

Problem:
    The executor selects a file based on the
    reported symptom without investigating
    the underlying cause.

Required workflow capability:
    FileLocalization

Modification:
    Insert IssueAnalysis before FileLocalization.

Expected benefit:
    Improve fault localization.
```

The creator now contains knowledge that it did not previously have explicitly represented in its rule library.

We call the new creator $C_1$.

| | **Creator C₀** — Original configuration | **Creator C₁** — Evolved configuration |
| --- | --- | --- |
| Diagnostic strategy | ✓ | ✓ |
| Generic transformations | ✓ | ✓ |
| Rule selection strategy | ✓ | ✓ |
| Learned rules | No learned R₁ | **+ Learned rule R₁** |

The creator's underlying LLM remains fixed. Its harness configuration evolves by acquiring reusable transformation knowledge.

When $C_1$ encounters the payment-processing executor, it may recognize the same failure pattern and immediately consider $R_1$.

This is an example of **transferring improvement knowledge across executors**.

Notice that we are not transferring the patch for the date library. We are transferring knowledge about how to improve the workflow of a software repair agent.

➕ **Scenario A vs. Scenario B on the payment executor.**

```mermaid
flowchart TB
    subgraph A["Scenario A — C0 (no memory)"]
        direction LR
        a1["Read evidence"] --> a2["Diagnose from scratch"] --> a3["Try candidate 1"] --> a4["Try candidate 2"] --> a5["... eventually rediscover<br/>issue analysis"]
    end
    subgraph B["Scenario B — C1 (has R1)"]
        direction LR
        b1["Read evidence"] --> b2["Match failure pattern<br/>to R1's 'Problem'"] --> b3["Check R1 applicability<br/>(FileLocalization present?)"] --> b4["Apply R1 first"]
    end
```

➕ **What is transferred, and what is not.**

| Transferred ✅ | Not transferred ❌ |
| --- | --- |
| The pattern "symptom-driven file selection" | The file name `core/calendar.py` |
| The edit "insert IssueAnalysis before FileLocalization" | The patch `date(year, month, day)` |
| The applicability condition "has a FileLocalization state" | Anything about dates or payments |

🔎 **Reviewer's lens.** "Expected benefit" in $R_1$ is a claim. Strong papers attach *evidence* to each learned rule (on which executors it was validated, by how much, under what budget) so later rule selection can weigh it. This becomes the behavioural contract in Step 8.

## 3.3. Why do we need a separate metric for the creator?

📘 Consider the following evolution history.

| Generation | Creator | Executor before | Executor after | Gain |
| --- | --- | --- | --- | --- |
| 1 | $C_0$ | 30% | 45% | +15 pp |
| 2 | $C_1$ | 45% | 55% | +10 pp |
| 3 | $C_2$ | 55% | 70% | +15 pp |

Can we conclude that $C_2$ is a better creator than $C_0$?

**No.**

Each creator received a different starting executor. Improving a weak executor may be easier than improving an already effective executor.

It is also possible that a creator becomes worse while the executor continues benefiting from improvements accumulated in earlier generations.

This is a fundamental experimental design problem.

To compare creators fairly, we must give them comparable starting conditions.

➕ **Why the comparison is confounded.**

```mermaid
flowchart LR
    Start["Starting executor quality"] --> Gain["Observed gain"]
    Creator["Creator capability"] --> Gain
    History["Accumulated earlier improvements"] --> Start
    style Start fill:#fff3cd
```

The observed gain depends on *both* the creator and the starting point. In the table above, $C_0$, $C_1$ and $C_2$ each started from a different executor, so the gains cannot be compared directly. This is the same reason a clinical trial gives both arms comparable patients.

➕ **The headroom effect.** An executor at 30% has 70 points of headroom; one at 90% has 10. A +10 pp gain is "easy" in the first case and remarkable in the second. Fair comparison therefore means *same starting executors, same budget, same evaluation*.

## 3.4. Measuring creator capability using Phi

📘 We introduce a metric called **creator capability**, represented by the Greek letter Phi:

$$
\Phi(C)
$$

It measures how effective a creator is at improving other executors.

To understand it, we first introduce three smaller concepts.

### Concept A — Executor quality

📘 Let

$$
Q(E)
$$

represent the quality of an executor.

For automated software repair, we can measure quality using its issue resolution rate.

For example, if an executor successfully resolves 30 out of 100 evaluation issues:

$$
Q(E_0)=\frac{30}{100}=0.30
$$

In practice, because LLM executions can be stochastic, we may need repeated executions to estimate this quality reliably.

➕ **Estimating $Q$ with repeated runs.** With $n$ tasks and $r$ runs per task, a simple estimator is

$$
\hat{Q}(E) = \frac{1}{n\,r}\sum_{t=1}^{n}\sum_{j=1}^{r} \mathbb{1}[\text{run } j \text{ resolves task } t]
$$

With $n=100$ and a true $Q=0.30$, the standard error of a single-run estimate is about $\sqrt{0.3\cdot0.7/100}\approx 0.046$, i.e., roughly ±9 pp for a 95% interval. That is why a 30 → 45 jump on one run of 100 tasks deserves repeated runs before it is believed.

### Concept B — The improvement operation

📘 Let

$$
\mathcal{I}_B(C,E)
$$

represent the executor produced when creator $C$ improves executor $E$ under resource budget $B$.

For example:

$$
\mathcal{I}_B(C_0,E_0)=E_1
$$

The budget could limit:

- The number of candidate harness modifications.
- LLM calls or tokens.
- The number of development evaluations.
- Execution time.

The creator's configuration remains fixed during this measurement.

➕ **$\mathcal{I}_B$ as a black box.**

```mermaid
flowchart LR
    C["Creator C<br/>(frozen)"] --> I["Improvement process 𝓘_B"]
    E["Starting executor E"] --> I
    B["Budget B<br/>(candidates, tokens,<br/>dev evaluations, time)"] --> I
    I --> E2["Improved executor 𝓘_B(C, E)"]
```

"Frozen" is essential: if $C$ were allowed to learn *during* the measurement, we would be measuring a moving target.

### Concept C — Improvement gain

📘 We measure how much improvement the creator produces by subtracting the original executor's quality from its resulting quality.

$$
\Delta_B(C,E) = Q(\mathcal{I}_B(C,E))-Q(E)
$$

For example:

$$
\begin{aligned}
Q(E_0)&=0.30\\
Q(\mathcal{I}_B(C_0,E_0))&=0.45\\
\Delta_B(C_0,E_0)&=0.45-0.30\\
&=0.15
\end{aligned}
$$

The creator produced an improvement of 15 percentage points.

However, this measures the creator on only one executor. We need to evaluate it on several executors to determine whether its improvement ability generalizes.

➕ **Can $\Delta$ be negative?** Yes, if a harmful change is accepted (e.g., it looked good on development tasks but generalizes poorly to evaluation tasks). With a well-designed acceptance gate the creator can always return $E$ unchanged, so on development data $\Delta \ge 0$; on held-out evaluation data, negative values remain possible and must be reported.

## 3.5. A complete example of calculating Phi

📘 Imagine that we have three previously unseen executor harnesses.

| Executor | Weakness | Initial resolve rate |
| --- | --- | --- |
| **Executor A — Date library repair** | Weak root-cause analysis. | 30% |
| **Executor B — Payment library repair** | Weak function localization. | 40% |
| **Executor C — Database library repair** | Weak patch validation. | 50% |

For this illustrative experiment, Executor A is a new harness, not the original harness used to develop the creator. Its evaluation tasks are also held out.

We ask $C_0$ and $C_1$ to independently improve fresh copies of these three executors.

Both creators receive the same improvement budget, comparable development feedback, and identical final evaluation conditions.

➕ **Experimental protocol as a diagram.**

```mermaid
flowchart TB
    subgraph Portfolio["Held-out executor portfolio 𝓔_held"]
        A["Executor A (30%)"]
        B["Executor B (40%)"]
        C["Executor C (50%)"]
    end
    Portfolio -->|"fresh copy"| R0["C0 improves each<br/>under budget B"]
    Portfolio -->|"fresh copy"| R1["C1 improves each<br/>under budget B"]
    R0 --> Ev["Identical held-out evaluation"]
    R1 --> Ev
    Ev --> Phi["Φ_B(C0) vs Φ_B(C1)"]
```

📘 Suppose we obtain the following hypothetical results.

| Executor | Initial | After $C_0$ | After $C_1$ |
| --- | --- | --- | --- |
| A | 30% | 40% | 50% |
| B | 40% | 45% | 55% |
| C | 50% | 60% | 65% |

Now calculate the improvement gains.

| Executor | Gain from $C_0$ | Gain from $C_1$ |
| --- | --- | --- |
| A | +10 pp | +20 pp |
| B | +5 pp | +15 pp |
| C | +10 pp | +15 pp |

The creator's capability is the average improvement across these executors.

For $C_0$:

$$
\begin{aligned}
\Phi_B(C_0) &=\frac{0.10+0.05+0.10}{3}\\
&=0.0833
\end{aligned}
$$

For $C_1$:

$$
\begin{aligned}
\Phi_B(C_1) &=\frac{0.20+0.15+0.15}{3}\\
&=0.1667
\end{aligned}
$$

| | Value | Meaning |
| --- | --- | --- |
| Creator C₀ capability | **8.33 pp** | Average executor improvement |
| Creator C₁ capability | **16.67 pp** | Average executor improvement |

In this hypothetical experiment, $C_1$ produces twice the average improvement of $C_0$.

We now have evidence suggesting that the creator itself has improved, rather than merely observing that a particular executor has become better.

Real experiments would additionally need to account for measurement uncertainty.

```mermaid
xychart-beta
    title "Improvement gain per executor (hypothetical, pp)"
    x-axis ["A (date)", "B (payment)", "C (database)"]
    y-axis "Gain (pp)" 0 --> 25
    bar [10, 5, 10]
    bar [20, 15, 15]
```

*(➕ First bar series: C₀; second bar series: C₁.)*

➕ **Accounting for uncertainty — a practical recipe.**

1. Run each (creator, executor) improvement with several seeds, since the improvement process itself is stochastic.
2. Evaluate each resulting executor with repeated runs on held-out tasks.
3. Compute $\Phi$ per seed, then report the mean and a bootstrap confidence interval (resampling executors and tasks).
4. For $C_1$ vs. $C_0$, use a *paired* comparison on the same executors.

## 3.6. The complete mathematical definition of Phi

📘 Now that you understand the individual components, we can introduce the formal definition from our revised background.

$$
\boxed{
\Phi_B(C)=
\frac{1}{|\mathcal{E}_{\mathrm{held}}|}
\sum_{E\in\mathcal{E}_{\mathrm{held}}}
\mathbb{E}\left[\Delta_B(C,E)\right]
}
$$

Where:

| Symbol | Meaning |
| --- | --- |
| $C$ | The creator being evaluated |
| $B$ | Fixed improvement budget |
| $\mathcal{E}_{\mathrm{held}}$ | Portfolio of held-out executors |
| $E$ | One executor in the portfolio |
| $\Delta_B(C,E)$ | Improvement produced by the creator |
| $\mathbb{E}$ | Expected gain accounting for stochastic executions |
| $\Phi_B(C)$ | Average improvement capability |

In simple language:

**Give the creator several unfamiliar executors, allow it to improve them under a fixed budget, and measure how much better they become on average.**

➕ **Reading the formula from the inside out.**

```mermaid
flowchart LR
    Q1["Q(E)<br/>quality before"] --> D["Δ_B(C,E) = after − before"]
    Q2["Q(𝓘_B(C,E))<br/>quality after"] --> D
    D --> X["𝔼[ · ]<br/>average over randomness<br/>(seeds, sampling)"]
    X --> S["Σ over E in 𝓔_held<br/>÷ |𝓔_held|<br/>average over executors"]
    S --> P["Φ_B(C)"]
```

➕ **Design choices hidden in the formula** (useful to state in the paper):

| Choice | Option in the formula | Alternatives worth discussing |
| --- | --- | --- |
| Aggregation over executors | Unweighted mean | Weighted by task count; median (robust to one outlier executor) |
| Gain scale | Absolute (pp) | Normalized gain $\frac{Q_{\text{after}}-Q_{\text{before}}}{1-Q_{\text{before}}}$, which corrects for headroom |
| Expectation | Over stochastic runs | Also report variance; a creator with the same mean but lower variance is more dependable |
| Portfolio | Held-out executors | Must be disjoint from executors used to evolve the creator |

🔎 **Reviewer's lens.** Two likely challenges: (1) *portfolio size*: three executors is fine for teaching, but generality claims need a larger, more diverse portfolio; (2) *headroom bias*: a creator that does well on weak executors can look better than one that does well on strong executors. Reporting normalized gain next to $\Phi$ answers this without changing the main definition.

### 🖱️ Interactive Phi calculator (static rendering)

📘 Try changing the performance of the two creators below. Observe how their improvement capability changes.

The original widget held the following state when captured:

| Executor | Initial | After C₀ | Gain C₀ | After C₁ | Gain C₁ |
| --- | --- | --- | --- | --- | --- |
| **Executor A — Date repair** | 30% | 18% | −12 pp | 93% | +63 pp |
| **Executor B — Payment repair** | 40% | 89% | +49 pp | 6% | −34 pp |
| **Executor C — Database repair** | 50% | 35% | −15 pp | 16% | −34 pp |

| | Value |
| --- | --- |
| Φ(C₀) | **7.33 pp** |
| Φ(C₁) | **−1.67 pp** |
| Verdict | **Creator regression** |
| Difference | −9.00 percentage points |

*[Reset example]*

🧪 **Worked check of the widget values.**

$$
\Phi(C_0)=\frac{-12+49-15}{3}=\frac{22}{3}=7.33\ \text{pp}
\qquad
\Phi(C_1)=\frac{63-34-34}{3}=\frac{-5}{3}=-1.67\ \text{pp}
$$

$$
\Phi(C_1)-\Phi(C_0) = -1.67-7.33=-9.00\ \text{pp}
$$

📘 Try making $C_1$ very effective on the date repair executor but ineffective on the other two.

You will see why evaluating the creator on a portfolio is more informative than evaluating it on a single executor.

➕ **What the captured state teaches.** $C_1$ produced the single most impressive result (+63 pp on Executor A), yet it is the *worse* creator overall. If you had evaluated only on Executor A, you would have concluded the opposite. A single impressive case is not evidence of general capability.

➕ **A minimal Python version of the calculator** (to reproduce any scenario):

```python
def phi(initial, after):
    """Average improvement gain (in percentage points) over a portfolio."""
    gains = [a - i for i, a in zip(initial, after)]
    return sum(gains) / len(gains), gains

initial = [30, 40, 50]
phi_c0, g0 = phi(initial, [18, 89, 35])
phi_c1, g1 = phi(initial, [93, 6, 16])
print(g0, round(phi_c0, 2))      # [-12, 49, -15] 7.33
print(g1, round(phi_c1, 2))      # [63, -34, -34] -1.67
print(round(phi_c1 - phi_c0, 2)) # -9.0  → creator regression
```

## 3.7. Why must the improvement budget be fixed?

📘 Remember the question from Step 2:

Suppose $C_0$ needs five iterations to discover a useful transformation, while $C_1$ discovers the same transformation in one iteration.

Both ultimately produce an equally effective executor.

Has the creator improved?

In terms of **improvement efficiency**, yes.

However, if we only measure final executor quality after five iterations, we may fail to observe that improvement.

```mermaid
xychart-beta
    title "Executor quality per improvement iteration (hypothetical)"
    x-axis "Iteration" [0, 1, 2, 3, 4, 5]
    y-axis "Executor quality (%)" 0 --> 100
    line [30, 30, 30, 30, 30, 50]
    line [30, 50, 50, 50, 50, 50]
```

*Hypothetical example: both creators achieve the same final quality, but C₁ discovers the improvement sooner.* *(➕ Lower/late-rising line: Creator C₀; early-rising line: Creator C₁. The numeric values are illustrative choices consistent with the Φ values below.)*

With a budget of one iteration:

$$
\Phi_1(C_0)=0
$$

$$
\Phi_1(C_1)=0.20
$$

With a budget of five iterations:

$$
\Phi_5(C_0)=\Phi_5(C_1)=0.20
$$

This is why we use the notation $\Phi_B(C)$, explicitly including the budget $B$.

For the paper's evaluation, it would also be useful to measure the number of LLM calls, tokens, time to first accepted improvement, and cumulative improvement achieved over the available budget.

These are complementary metrics. They should not be confused with Phi itself.

➕ **Φ as a curve, not a number.** Evaluating $\Phi_B$ at several budgets gives a *capability-vs-budget curve*. The area under that curve summarizes "cumulative improvement achieved over the available budget" (an anytime-performance measure).

| Budget $B$ (iterations) | $\Phi_B(C_0)$ | $\Phi_B(C_1)$ |
| --- | --- | --- |
| 1 | 0.00 | 0.20 |
| 2 | 0.00 | 0.20 |
| 3 | 0.00 | 0.20 |
| 4 | 0.00 | 0.20 |
| 5 | 0.20 | 0.20 |
| Area (sum) | 0.20 | 1.00 |

➕ **Complementary efficiency metrics.**

| Metric | Definition | Why it matters |
| --- | --- | --- |
| LLM calls / tokens to first accepted improvement | Cost until the first committed transformation | Measures how quickly reused knowledge pays off |
| Time to first accepted improvement | Wall-clock time | Practical cost |
| Candidate acceptance rate | accepted ÷ proposed | Low rate means wasted evaluation budget |
| Cumulative improvement over budget | Area under the capability-vs-budget curve | Captures "earlier is better" |

## 3.8. What qualifies as recursive harness improvement?

📘 Suppose we evolve our creator across six generations and independently evaluate every generation.

There are three possible scenarios.

*(➕ The original charts carried no numeric labels. The values below are illustrative choices that match each scenario's definition.)*

**Scenario A — Strong recursive harness improvement**

```mermaid
xychart-beta
    title "Scenario A — Φ_B per creator generation (illustrative)"
    x-axis ["C0", "C1", "C2", "C3", "C4", "C5"]
    y-axis "Φ_B (pp)" 0 --> 30
    line [5, 9, 13, 17, 22, 27]
```

Every successive creator is better than its predecessor.

$$
\Phi_B(C_{i+1})>\Phi_B(C_i)
$$

**Scenario B — Weak (monotonic) recursive harness improvement**

```mermaid
xychart-beta
    title "Scenario B — Φ_B per creator generation (illustrative)"
    x-axis ["C0", "C1", "C2", "C3", "C4", "C5"]
    y-axis "Φ_B (pp)" 0 --> 30
    line [5, 8, 8, 12, 12, 15]
```

Some generations improve, while others retain the same capability. No generation loses capability.

$$
\Phi_B(C_{i+1})\geq\Phi_B(C_i)
$$

Additionally:

$$
\Phi_B(C_n)>\Phi_B(C_0)
$$

This is the form of recursive improvement our manuscript aims to support.

**Scenario C — Cumulative but unstable improvement**

```mermaid
xychart-beta
    title "Scenario C — Φ_B per creator generation (illustrative)"
    x-axis ["C0", "C1", "C2", "C3", "C4", "C5"]
    y-axis "Φ_B (pp)" 0 --> 30
    line [5, 10, 7, 14, 9, 16]
```

The final creator is better than the initial creator, but several generations lose previously achieved improvement capability.

This does not satisfy our definition of monotonic recursive harness improvement.

All three charts contain illustrative data, not experimental results.

The third scenario motivates our research: how can we make creator evolution more cumulative, stable, and dependable?

➕ **Classifying a history — decision procedure.**

```mermaid
flowchart TD
    Start["Sequence Φ_B(C0), ..., Φ_B(Cn)"] --> Q1{"Every step strictly increases?"}
    Q1 -->|yes| SA["Strong RHI (Scenario A)"]
    Q1 -->|no| Q2{"No step decreases?"}
    Q2 -->|no| Q3{"Φ_B(Cn) > Φ_B(C0)?"}
    Q3 -->|yes| SC["Cumulative but unstable (Scenario C)"]
    Q3 -->|no| None["No recursive improvement"]
    Q2 -->|yes| Q4{"Φ_B(Cn) > Φ_B(C0)?"}
    Q4 -->|yes| SB["Weak / monotonic RHI (Scenario B)"]
    Q4 -->|no| Flat["Stagnation (flat)"]
```

➕ **Applying it to the illustrative data.**

| Scenario | Step differences | Any decrease? | Final > initial? | Class |
| --- | --- | --- | --- | --- |
| A | +4, +4, +4, +5, +5 | No | 27 > 5 | Strong |
| B | +3, 0, +4, 0, +3 | No | 15 > 5 | Weak (monotonic) |
| C | +5, −3, +7, −5, +7 | Yes | 16 > 5 | Cumulative but unstable |

🔎 **Reviewer's lens — "monotonic" under noise.** Because $\Phi$ is estimated, a measured drop of 0.5 pp may be noise. Operationalize monotonicity with a tolerance and a test, e.g., "no generation is *significantly* worse than its predecessor at level α", or "the confidence interval of $\Phi(C_{i+1}) - \Phi(C_i)$ lies above $-\varepsilon$". State the chosen $\varepsilon$ in advance.

## 3.9. Why can a creator become worse over time?

📘 This is where we start thinking like software engineering researchers.

Suppose our creator has learned three useful transformation rules.

| Rule | Improvement knowledge |
| --- | --- |
| $R_1$ | Introduce issue analysis |
| $R_2$ | Introduce element localization |
| $R_3$ | Introduce patch validation |

Now the creator encounters multi-location software defects and learns another rule:

| Rule | Improvement knowledge |
| --- | --- |
| $R_4$ | Search for similar defective functions |

Learning $R_4$ sounds useful, but what happens if the creator modifies its selection strategy so that it always prioritizes $R_4$?

It might incorrectly introduce similar-code search into executors that only need simple single-location repairs.

Or, while rewriting its harness, it might accidentally remove $R_1$.

```mermaid
flowchart LR
    subgraph C1["C₁ — Existing knowledge"]
        r11["R₁"]
        r12["R₂"]
        r13["R₃"]
    end
    subgraph C2["C₂ — New rule, old rule lost"]
        r21["~~R₁~~ (lost)"]
        r22["R₂"]
        r23["R₃"]
        r24["R₄ (new)"]
    end
    subgraph C3["C₃ — Potentially harmful knowledge reused"]
        r32["R₂"]
        r33["R₃"]
        r34["R₄"]
        r35["R₅ (harmful?)"]
    end
    C1 --> C2 --> C3
    style r21 fill:#ffd6d6,stroke:#c00,stroke-dasharray: 4 4
    style r35 fill:#ffe0b2,stroke:#e65100
```

*Illustrative creator regression: acquiring new knowledge can remove old knowledge or introduce harmful selection behaviour.*

These problems are familiar in traditional software engineering.

| RHI problem | Corresponding software engineering problem |
| --- | --- |
| Previously useful improvement knowledge disappears | Regression |
| Same improvement must be rediscovered | Missing software reuse |
| Rules are applied in inappropriate contexts | Invalid applicability conditions |
| Harmful rules influence future improvements | Change propagation |
| Creator evolves unnecessarily | Inefficient runtime adaptation |
| Transformation library keeps growing | Technical debt |
| Cannot determine which old change caused a failure | Change impact analysis |

This connection is the foundation of our proposed model-driven approach.

Rather than treating recursive improvement exclusively as an AI optimization problem, we treat it as a **software evolution problem involving two independently evolving software artifacts**.

➕ **From problem to MD-RHE mechanism (roadmap of Steps 5–13).**

| RHI problem | SE problem | MD-RHE mechanism | Step |
| --- | --- | --- | --- |
| Knowledge disappears | Regression | Creator regression testing; preservation checks on the rule library | 11 |
| Rediscovery | Missing reuse | Explicit, capability-based transformation rules | 4, 5, 9 |
| Wrong context | Invalid applicability conditions | Patterns + negative application conditions (NACs) + guards | 5 |
| Harmful propagation | Change propagation | Behavioural contracts; acceptance gates | 8 |
| Unnecessary evolution | Inefficient runtime adaptation | Adaptive freeze/resume controller | 12 |
| Library bloat | Technical debt | Rule retirement and consolidation; contract-based pruning | 11 |
| Unknown cause | Change impact analysis | Provenance graph; cross-generation rollback | 13 |

➕ **Context — the ML analogue.** In machine learning, losing old skills while learning new ones is called *catastrophic forgetting*. MD-RHE's position is that when knowledge is stored as *explicit rules in a model* rather than in weights, forgetting becomes *detectable* (a rule is missing from the library) and *preventable* (a preservation check rejects the change). That claim is checkable, which is a strength.

## 3.10. Does our proposed approach guarantee recursive improvement?

📘 No, and this distinction is essential for the paper.

Consider these two conditions:

**Condition 1:** The new creator retains all previously reproducible, validated transformation rules.

**Condition 2:** The new creator produces better improvements on previously unseen executors.

Condition 1 does not guarantee Condition 2.

For example, a creator may retain every rule but become worse at selecting the appropriate rule.

Our proposed approach can enforce certain preservation properties through structural checks, assuming the trusted infrastructure correctly implements them.

But the effectiveness of those mechanisms in achieving recursive improvement must be demonstrated empirically using Phi.

This gives us a defensible scientific hypothesis:

> Representing improvement knowledge explicitly, preserving validated transformations, and adaptively coordinating creator and executor evolution can improve the stability and cumulative effectiveness of recursive harness improvement.

That is a hypothesis to evaluate, not a mathematical guarantee.

➕ **Guaranteed vs. hypothesized.**

```mermaid
flowchart LR
    subgraph G["Enforced by construction<br/>(if trusted infra is correct)"]
        g1["Executor models conform to MM_E"]
        g2["Validated rules are retained (Condition 1)"]
        g3["Evaluator cannot be modified by the creator"]
        g4["Every change is recorded (provenance)"]
    end
    subgraph H["Must be shown empirically (via Φ)"]
        h1["Better improvements on unseen executors (Condition 2)"]
        h2["Monotonic Φ across generations"]
        h3["Lower cost to first improvement"]
    end
    G -. "supports, does not imply" .-> H
```

➕ **Why Condition 1 ⇏ Condition 2 — a concrete example.** $C_2$ keeps $R_1$–$R_4$ but changes its selection strategy to "always try $R_4$ first". Every rule is still present (Condition 1 holds). On single-location bugs, $C_2$ now wastes budget adding similar-code search before getting to $R_1$; under a fixed budget $B$, it may never reach $R_1$. Its $\Phi_B$ drops (Condition 2 fails).

➕ **Turning the hypothesis into testable research questions** (a suggestion for the evaluation section):

| RQ | Question | Measured by |
| --- | --- | --- |
| RQ1 | Does MD-RHE yield monotonic creator improvement more often than an unconstrained baseline? | Fraction of runs classified as Scenario A/B vs. C |
| RQ2 | Does MD-RHE increase final creator capability? | $\Phi_B(C_n)-\Phi_B(C_0)$ |
| RQ3 | Does reused knowledge reduce improvement cost? | Tokens/time to first accepted improvement |
| RQ4 | Which mechanism matters most? | Ablations: no NACs, no regression testing, no adaptive controller, no provenance |

### ❓ One deeper question before moving on

📘 Suppose our creator learns the following lesson from the date-library example:

> Insert an `AnalyzeIssue` state before the `PickFile` state.

Now we introduce a different executor whose workflow contains no state called `PickFile`. Instead, it contains a state named `SelectSourceFile`.

Both states perform exactly the same responsibility.

**How can we represent the improvement so that the creator recognizes both states as valid targets, regardless of their names?**

This question motivates Step 4, where we will begin designing our executor metamodel and understand why capability-based representation is central to transferring improvement knowledge between different agents. *(Answered in §4.7.)*

> **Step 3 summary (➕)**
> - Recursive improvement means the *creator* gets better at improving executors, not just the executor getting better.
> - $\Phi_B(C)$ = average expected gain over held-out executors under a fixed budget $B$.
> - Fair comparison requires the same starting executors, budget and evaluation.
> - The budget belongs in the notation: efficiency gains are invisible at large budgets.
> - Target property: weak (monotonic) RHI, i.e., $\Phi$ never drops and ends higher.
> - Creator regression maps onto classic SE problems; MD-RHE's mechanisms target each one.
> - Preservation (Condition 1) is enforceable; better improvement (Condition 2) must be shown empirically.

---
# Step 4 — Executor metamodels and capability-based representation

> **Course progress:** Lesson 4 of 15
> ✅ Step 1: Agents and harnesses · ✅ Step 2: Creator–executor architecture · ✅ Step 3: Recursive harness improvement and Phi · ▶ **Step 4: Executor metamodels**

📘 In the previous lessons, we established what we want to achieve: successive generations of creators that become increasingly effective at improving executor agents.

Now we begin developing the actual software engineering solution.

The fundamental question for this lesson is:

**How should we represent an executor's harness so that an AI creator can understand it, modify it systematically, validate its structure, and transfer improvements to other executors?**

Our answer is Model-Driven Engineering (MDE).

We will use the same Python date-library example throughout this lesson. The concrete Ecore structures and code examples below are illustrative realizations of the manuscript's design, rather than verified extracts from your implementation.

> **Learning objectives (➕)**
> 1. Explain why unrestricted code modification is a poor substrate for harness evolution.
> 2. Distinguish model, metamodel and meta-metamodel, and place each on the M0–M3 levels.
> 3. Describe the executor metamodel's concepts: Executor, State, Transition, Capability, Slot, Guard, Budget, Tool.
> 4. Explain capability-based matching and why it enables transfer across differently named states.
> 5. Use typed slots and the runtime store to detect invalid modifications statically.
> 6. Construct $E_0$ in PyEcore and read the formal tuple $E=\langle S,T,s_0,F,\mathit{cap},\Theta,U,B_E\rangle$.
> 7. Explain how a model becomes executable (interpreter vs. code generation).
> 8. State the expressiveness/governability trade-off.

## 4.1. Why do we need models?

📘 Suppose that we implement our initial executor directly in Python.

```python
def repair_issue(issue, repository):
    issue_text = intake(issue)
    search_results = search_repository(
        repository, issue_text
    )
    selected_file = pick_file(
        issue_text, search_results
    )
    context = read_context(selected_file)
    patch = write_patch(issue_text, context)
    return deliver(patch)
```

This is our initial executor $E_0$.

It receives the GitHub issue, searches the repository, selects a file, retrieves the source code, generates a patch, and delivers it.

Now suppose the creator identifies that the executor needs root-cause analysis before file selection.

The creator could directly rewrite the Python implementation.

```python
def repair_issue(issue, repository):
    issue_text = intake(issue)
    search_results = search_repository(
        repository, issue_text
    )
    analysis = analyze_issue(
        issue_text, search_results
    )
    selected_file = pick_file(
        issue_text, search_results, analysis
    )
    context = read_context(selected_file)
    patch = write_patch(issue_text, context)
    return deliver(patch)
```

This approach is possible. However, unrestricted source-code modification raises several problems.

| Problem | Example |
| --- | --- |
| Structural errors | The creator introduces a call to an undefined function. |
| Data dependencies | The creator invokes analysis before search results are available. |
| Missing reuse | Another executor uses a different function name for file localization. |
| Uncontrolled changes | The creator accidentally removes validation. |
| Traceability | It becomes difficult to identify which modification introduced a particular behaviour. |
| Verification | Arbitrary Python modifications are difficult to verify systematically. |

Our research addresses these problems by introducing an explicit model of the executor.

Instead of asking the creator to rewrite arbitrary Python code, we ask it to modify a structured representation of the workflow.

```mermaid
flowchart TB
    subgraph Direct["Direct code modification — unrestricted implementation changes"]
        direction LR
        d1["Creator"] --> d2["Python source code"] --> d3["Modified agent"]
    end
    subgraph MDE["Model-driven modification — constrained model transformations"]
        direction LR
        m1["Creator"] --> m2["Executor model"] --> m3["Model checker"] --> m4["Executable agent"]
    end
```

The model becomes the primary artifact that evolves.

The executable implementation can then be generated from the model or executed through a model interpreter.

This does not mean that conventional software engineering cannot provide similar guarantees. Rather, MDE gives us a systematic foundation for representing, transforming, validating, and reusing harness modifications.

➕ **Enrichment — each problem and its model-level remedy.**

| Problem with code edits | How a model-level edit avoids it |
| --- | --- |
| Call to an undefined function | States may only reference capabilities in the vocabulary; an unknown capability is a conformance error |
| Analysis before search results exist | Typed slots allow a static "is every required input produced earlier on every path?" check (§4.11) |
| Different function names across executors | Rules match on capability, not name (§4.7) |
| Validation accidentally removed | A transformation is a declared, small edit; a removal is explicit and can be forbidden by a postcondition or regression check |
| Which change caused the behaviour? | Each transformation application is a recorded, named event (provenance, Step 13) |
| Hard to verify | Models are finite graphs with typed interfaces, so graph algorithms (reachability, data-flow) apply |

➕ **What a creator "edit" looks like in each world.**

| Code world | Model world |
| --- | --- |
| A text diff over 12 lines of Python | `AddState(AnalyzeIssue, cap=IssueAnalysis)`; `Retarget(Search→PickFile ⇒ Search→AnalyzeIssue)`; `AddTransition(AnalyzeIssue→PickFile)` |
| Checked by running it | Checked first statically, then by running it |
| Reusable only by copy-paste | Reusable as a parameterized rule |

🔎 **Reviewer's lens.** Expect the question "Why not just use typed Python plus a linter and tests?" The honest answer is in the last original sentence above: conventional SE *can* approximate some of these guarantees. The MDE claim is that a metamodel gives one explicit, analysable vocabulary for representing, transforming, validating *and reusing* changes, with established theory (graph transformation, OCL, model typing) behind it. An ablation comparing code-level edits with model-level edits would turn this argument into evidence.

## 4.2. What is a model?

📘 A model is an explicit representation of selected properties of a system.

For our executor, we are particularly interested in representing:

- Which operations the executor performs.
- In which order it performs them.
- What information each operation requires and produces.
- Which tools each operation can access.
- Under which conditions the workflow changes direction.
- What resource limits constrain its execution.

For example, the following workflow is a graphical representation of our initial executor model.

```mermaid
flowchart LR
    I["<b>Intake</b><br/>Receive issue"] --> S["<b>Search</b><br/>Search repository"] --> P["<b>PickFile</b><br/>Localize defective file"] --> R["<b>ReadContext</b><br/>Retrieve source code"] --> W["<b>WritePatch</b><br/>Generate repair"] --> D["<b>Deliver</b><br/>Return patch"]
```

*Graphical representation of executor model E₀.*

However, the model is not merely a picture.

We can represent it as machine-readable data.

For example, a simplified JSON representation could be:

```json
{
  "name": "RepairExecutor",

  "states": [
    {"id": "Intake"},
    {"id": "Search"},
    {"id": "PickFile"},
    {"id": "ReadContext"},
    {"id": "WritePatch"},
    {"id": "Deliver"}
  ],

  "transitions": [
    {"source": "Intake", "target": "Search"},
    {"source": "Search", "target": "PickFile"},
    {"source": "PickFile", "target": "ReadContext"},
    {"source": "ReadContext", "target": "WritePatch"},
    {"source": "WritePatch", "target": "Deliver"}
  ]
}
```

Now a program can load the model, inspect its states, examine its transitions, and modify its structure.

But we still have a problem.

**How does the program know what constitutes a valid executor model?**

For example, can a transition reference a nonexistent state? Can a state have an arbitrary operation? Can an executor have no initial state?

This motivates the introduction of a metamodel.

➕ **"Selected properties" — what the model deliberately leaves out.** A model is an abstraction: it keeps what matters for its purpose and drops the rest.

| Kept in the executor model | Deliberately left out |
| --- | --- |
| Operations, order, data dependencies | How the search tool is implemented internally |
| Tool permissions per operation | The LLM's weights |
| Guards, budgets | The contents of a particular repository |
| Prompts/instructions as parameters | The specific file chosen on a given run (that is runtime data, §4.10) |

➕ **Three invalid JSON models that look fine as JSON.** Each is syntactically valid JSON but semantically broken. A metamodel plus constraints is what rejects them.

```json
{"states": [{"id": "Intake"}], "transitions": [{"source": "Intake", "target": "Ghost"}]}
```
*Dangling reference: `Ghost` does not exist.*

```json
{"states": [{"id": "Intake", "operation": "rm -rf /"}]}
```
*Arbitrary operation: not in any capability vocabulary.*

```json
{"states": [{"id": "A"}, {"id": "B"}], "transitions": [{"source": "A", "target": "B"}, {"source": "B", "target": "A"}]}
```
*No initial state, no terminal state, and an unbounded cycle.*

## 4.3. What is a metamodel?

📘 A metamodel defines the modelling language used to construct models.

Think about the relationship between Java classes and Java objects.

```java
public class State {

    private String name;

    private String capability;

}
```

The class defines the structure that objects of type `State` must follow.

We can then instantiate multiple objects:

```java
State search = new State();

State pickFile = new State();

State writePatch = new State();
```

In MDE, a similar relationship exists between a metamodel and its models.

The metamodel defines the concepts that can exist in an executor model.

The model contains concrete instances of those concepts.

| Metamodel concept | Model instance |
| --- | --- |
| Executor | SoftwareRepairExecutor |
| State | PickFile |
| Capability | FileLocalization |
| Transition | Search → PickFile |
| Guard | patch_invalid |
| Budget | Maximum 20 LLM calls |

In our research, we denote the executor metamodel by:

$$
MM_E
$$

And a particular executor model by:

$$
E_j
$$

When an executor model satisfies the metamodel's structural and well-formedness constraints, we write:

$$
E_j\models MM_E
$$

The symbol $\models$ means that the executor model conforms to the metamodel, including its specified constraints.

### The fundamental distinction

📘 The metamodel defines what an executor **can look like**.

The model defines what a particular executor **actually looks like**.

➕ **Another familiar analogy — grammar vs. sentence.**

| Analogy | "Language" level | "Instance" level |
| --- | --- | --- |
| Programming | Java class `State` | Object `pickFile` |
| Natural language | English grammar | A sentence |
| Databases | Schema (tables, columns, foreign keys) | Rows |
| XML | XML Schema (XSD) | An XML document |
| **MD-RHE** | **Executor metamodel $MM_E$** | **Executor model $E_j$** |

➕ **Two layers of conformance.** "$\models$" bundles two kinds of checks:

| Layer | Checks | Expressed in | Example violation |
| --- | --- | --- | --- |
| Structural (typing, multiplicity) | Every object has an allowed type; required references are set; multiplicities hold | Ecore itself | A `State` with no `capability` (lower bound 1) |
| Well-formedness (semantic constraints) | Reachability, data availability, guarded cycles, valid termination, initial state ∈ states | OCL-style constraints or custom validators | `AnalyzeIssue` placed before `Search` (missing input) |

Step 6 develops the second layer fully.

## 4.4. Understanding the four MDE modelling levels

📘 In traditional MDE, we commonly distinguish four modelling levels: M0, M1, M2, and M3.

This helps us understand where Ecore fits into our research.

```mermaid
flowchart TB
    M3["<b>M3 — Meta-metamodel</b><br/>Ecore<br/>Defines the concepts used to construct metamodels.<br/><i>EClass, EAttribute, EReference, EPackage</i>"]
    M2["<b>M2 — Metamodel</b><br/>MM_E<br/>Defines our executor modelling language.<br/><i>Executor, State, Transition, Capability, Slot, Guard</i>"]
    M1["<b>M1 — Model</b><br/>E₀, E₁, E₂<br/>Represents a particular executor harness.<br/><i>Search → PickFile → ReadContext → WritePatch</i>"]
    M0["<b>M0 — Runtime system</b><br/>Concrete execution<br/>The running agent processing a specific GitHub issue.<br/><i>Search returns api.py; selected_file = api.py</i>"]
    M2 -->|"conforms to"| M3
    M1 -->|"conforms to"| M2
    M0 -->|"execution governed by"| M1
```

Let's connect these four levels to our running example.

| Level | Concrete example |
| --- | --- |
| M3 | Ecore defines how to declare a class and its references. |
| M2 | We declare a `State` class with a `capability` reference. |
| M1 | We instantiate `PickFile` with capability `FileLocalization`. |
| M0 | During execution, `PickFile` selects `core/calendar.py`. |

Notice that the selected file belongs to runtime execution state. It is not a permanent part of the executor's workflow model.

This distinction will become important when we study runtime evidence and provenance.

➕ **Who changes what, at which level.**

| Level | Changed by | How often | Example change |
| --- | --- | --- | --- |
| M3 (Ecore) | Nobody in this research | Never | — |
| M2 ($MM_E$) | Researchers, through a trusted engineering process | Rarely | Add a `Tool` concept |
| M1 ($E_j$) | The creator, through transformations | Each accepted improvement | Insert `AnalyzeIssue` |
| M0 (runtime) | The executor while running | Every task | `selected_file = core/calendar.py` |

➕ **Why the M1/M0 separation matters for the creator.** If M0 facts leaked into M1, the creator might "improve" the executor by hard-coding `selected_file = core/calendar.py`. That would be benchmark overfitting disguised as harness evolution. Keeping run-specific values at M0 makes this category error impossible to express at M1.

➕ **A note on the term "M3" and Ecore.** In the OMG's original four-layer architecture, M3 is MOF (Meta-Object Facility). Ecore is EMF's practical implementation that closely aligns with Essential MOF (EMOF). For this research, "M3 = Ecore" is the right working statement.

## 4.5. What is Ecore?

📘 Ecore is the core metamodelling language of the Eclipse Modeling Framework (EMF).

It provides standardized concepts for defining metamodels.

| Ecore concept | Purpose | Our example |
| --- | --- | --- |
| `EPackage` | Groups metamodel definitions | Executor metamodel |
| `EClass` | Defines a modelling concept | State |
| `EAttribute` | Defines a primitive property | State name |
| `EReference` | Defines a relationship between objects | Transition target |
| `EEnum` | Defines allowed enumeration values | Validation status |
| `EDataType` | Defines a data type | String, integer, Boolean |

For example, our executor metamodel contains an EClass named `State`.

That EClass has an attribute called `name` and a reference to an EClass named `Capability`.

In a simplified Ecore XML representation, this might look like:

```xml
<eClassifiers xsi:type="ecore:EClass"
              name="State">

  <eStructuralFeatures
      xsi:type="ecore:EAttribute"
      name="name"
      eType="ecore:EDataType
             http://www.eclipse.org/emf/2002/Ecore#//EString"/>

  <eStructuralFeatures
      xsi:type="ecore:EReference"
      name="capability"
      lowerBound="1"
      upperBound="1"
      eType="#//Capability"/>

</eClassifiers>
```

This fragment defines the structure of a state.

It does not define an actual `PickFile` or `Search` state. Those are instances created at the model level.

➕ **Reading the XML line by line.**

| XML fragment | Meaning |
| --- | --- |
| `xsi:type="ecore:EClass" name="State"` | Declares a concept (class) named `State` |
| `ecore:EAttribute name="name" ... EString` | Each `State` has a string-valued `name` |
| `ecore:EReference name="capability"` | Each `State` points to another object |
| `lowerBound="1" upperBound="1"` | Exactly one capability: not optional, not many |
| `eType="#//Capability"` | The target must be an instance of the `Capability` class in this same package |

### Why Ecore is useful for our research

📘 Because we use Python for the implementation, we can work with **PyEcore**, a Python implementation of Ecore modelling concepts.

This provides a foundation for creating model instances, navigating references, serializing models, inspecting their structure, and implementing model transformations.

However, Ecore alone does not automatically provide all the guarantees we need. More complex constraints, such as reachability, data availability, and valid termination, require additional validation logic, potentially expressed through OCL-style constraints or custom Python validators.

➕ **What Ecore gives you vs. what you must add.**

| Guarantee | Provided by Ecore/PyEcore? | How to obtain it |
| --- | --- | --- |
| Type of each reference | ✅ | `eType` |
| Multiplicity (lower/upper bounds) | ✅ (declared; checked on validation/serialization) | `lower`, `upper` |
| Containment tree / ownership | ✅ | `containment=True` |
| Serialization (XMI) | ✅ | Resource set |
| Initial state belongs to the executor | ❌ | Custom constraint |
| Every state reachable from $s_0$ | ❌ | Graph check |
| Required inputs available on every path | ❌ | Data-flow analysis |
| Every cycle guarded by a budget | ❌ | Graph + guard analysis |
| At least one terminal state reachable | ❌ | Graph check |

➕ **An OCL-style constraint example** (illustrative), stating "the initial state is one of the executor's states":

```text
context Executor
inv InitialStateOwned:
    self.states->includes(self.initial_state)
```

## 4.6. Designing our executor metamodel

📘 Now let's design a simplified version of the actual executor metamodel used in our research.

We need seven main concepts.

➕ *The original lesson displayed a class diagram here; it is reconstructed below from the concepts and code used in this step. Additional references and constraints are omitted for readability.*

```mermaid
classDiagram
    direction LR
    class Executor {
        +String name
        +int max_steps
        +int max_llm_calls
    }
    class State {
        +String name
        +String prompt
    }
    class Transition {
        +String guard
        +int priority
    }
    class Capability {
        +String name
    }
    class Slot {
        +String name
        +String data_type
        +boolean required
    }
    class Guard {
        +String expression
    }
    class Budget {
        +int max_steps
        +int max_llm_calls
        +int max_tokens
        +int timeout_s
    }
    class Tool {
        +String name
        +String description
    }
    Executor "1" *-- "1..*" State : states
    Executor "1" *-- "0..*" Transition : transitions
    Executor "1" --> "1" State : initial_state
    Executor "1" --> "1..*" State : final_states
    Executor "1" *-- "0..1" Budget : budget
    Executor "1" *-- "0..*" Tool : tools
    State "*" --> "1" Capability : capability
    Capability "1" *-- "0..*" Slot : inputs
    Capability "1" *-- "0..*" Slot : outputs
    Capability "*" --> "0..*" Tool : requiredTools
    Transition "*" --> "1" State : source
    Transition "*" --> "1" State : target
    Transition "1" *-- "0..1" Guard : guard
```

*Simplified class diagram of the executor metamodel. Additional references and constraints are omitted for readability.* *(➕ Filled diamonds `*--` denote containment; plain arrows denote non-containment references. The simplified PyEcore code in §4.12 folds `Guard` into a string attribute on `Transition` and `Budget` into integer attributes on `Executor`; the diagram shows both the fuller design and those fields.)*

Here is the responsibility of each concept.

| Concept | Responsibility |
| --- | --- |
| Executor | Contains the complete harness configuration. |
| State | Represents an operation in the workflow. |
| Transition | Connects workflow states. |
| Capability | Defines the semantic role and interface of an operation. |
| Slot | Defines a piece of typed information. |
| Guard | Defines when a transition can be selected. |
| Budget | Defines execution resource limits. |
| Tool | Defines an available external operation. |

Of all these concepts, **Capability** is particularly important for our research.

Let's examine why.

➕ *Editorial note: the text says "seven main concepts" while the table lists eight. One consistent reading is that `Executor` is the container and the other seven are its main constituent concepts. See [Appendix F](#appendix-f--editorial-notes-on-the-source-material).*

➕ **Each concept instantiated for $E_0$/$E_3$.**

| Concept | Instance in the running example |
| --- | --- |
| Executor | `E0` |
| State | `Intake`, `Search`, `PickFile`, `ReadContext`, `WritePatch`, `Deliver` |
| Transition | `Search → PickFile` (guard `true`) |
| Capability | `FileLocalization` |
| Slot | `selected_file : FilePath` |
| Guard | `patch_invalid ∧ budget_available` (appears in $E_3$) |
| Budget | `max_llm_calls = 20` |
| Tool | `repository_search`, `read_file`, `pytest` |

## 4.7. State versus capability

📘 Suppose we have two independently developed repair agents.

**Executor A:**

```python
def pick_file(issue, search_results):
    # Choose the potentially defective file
    ...
```

**Executor B:**

```python
def select_source_file(issue, candidates):
    # Choose the potentially defective file
    ...
```

They use different names and may have different implementations.

However, both perform file localization.

If we represent only their state names, the creator's learned transformation might be:

```text
Insert AnalyzeIssue before PickFile.
```

This works on Executor A but not on Executor B.

Why?

Because Executor B does not contain a state named `PickFile`.

We solve this problem by associating every state with a capability.

Now our transformation becomes:

```text
Insert a state with capability IssueAnalysis
before a state with capability FileLocalization.
```

The creator no longer depends on the original state name.

Formally, let $S$ be the collection of states and let $\mathsf{Cap}$ be the vocabulary of available capabilities.

We define a mapping:

$$
\mathit{cap}:S\rightarrow\mathsf{Cap}
$$

This mapping assigns a capability to each state.

For example:

$$
\mathit{cap}(\text{PickFile}) =\text{FileLocalization}
$$

$$
\mathit{cap}(\text{SelectSourceFile}) =\text{FileLocalization}
$$

Consequently:

$$
\mathit{cap}(\text{PickFile}) = \mathit{cap}(\text{SelectSourceFile})
$$

Even though the states have different names.

➕ **Name vs. role.**

```mermaid
flowchart TB
    subgraph EA["Executor A"]
        PF["PickFile"]
    end
    subgraph EB["Executor B"]
        SSF["SelectSourceFile"]
    end
    subgraph EC["Executor C (➕ hypothetical)"]
        LOC["localize_suspicious_module"]
    end
    CAP(("FileLocalization"))
    PF -->|cap| CAP
    SSF -->|cap| CAP
    LOC -->|cap| CAP
    Rule["Rule R1:<br/>insert IssueAnalysis<br/>before cap = FileLocalization"] -.matches all three.-> CAP
```

➕ **Analogy.** This is programming to an *interface*, not an implementation. Many classes can implement `Comparable`; code written against `Comparable` works with all of them. Here, many states can "implement" `FileLocalization`, and a rule written against `FileLocalization` works with all of them.

### 🖱️ Interactive example: capability-based matching (static rendering)

📘 Select different state names below and observe whether the transformation can identify its intended target.

**Transformation matching strategy:** Match by state name · *Match by capability* (selected)

**Transformation pattern:** `state.capability = FileLocalization`

| Target state chosen | Its capability | Match by **name** (`name = PickFile`) | Match by **capability** (`cap = FileLocalization`) |
| --- | --- | --- | --- |
| **SelectSourceFile** (shown in the widget) | FileLocalization | ❌ No match | ✅ **Pattern matches** — the state is a potential transformation target. |
| PickFile | FileLocalization | ✅ Match | ✅ Match |
| **AnalyzeIssue** | IssueAnalysis | ❌ No match | ❌ No match |

📘 A matching capability identifies a potential target. Additional data-flow, guard, and behavioural checks are still required.

This is one of the core ideas behind reusable harness improvement.

However, there is still an important limitation.

Two states that declare the same capability may not necessarily be interchangeable. Their input and output interfaces must also be compatible.

This brings us to typed slots.

🔎 **Reviewer's lens — who assigns capabilities?** Capability matching is only as good as the labelling. If a third-party executor's states are labelled by an LLM or by hand, mislabelling leads to wrong rule application. The paper should say how $\mathit{cap}$ is obtained for imported executors (declared by the author, inferred and then validated, or both) and how mislabelling is detected (e.g., interface mismatch, §4.8, or behavioural contracts, Step 8).

## 4.8. What is a typed input/output slot?

📘 Consider the following Python function:

```python
def pick_file(
    issue: str,
    search_results: list[str]
) -> str:
    ...
```

This function declares two inputs and one output.

| Input/output | Name | Type |
| --- | --- | --- |
| Input | issue | String |
| Input | search_results | List of strings |
| Output | selected_file | String |

In our metamodel, we explicitly represent these inputs and outputs as slots.

A slot has a name and a data type. It can additionally have properties such as whether it is required or optional.

For example:

```json
{
  "name": "selected_file",
  "type": "FilePath",
  "required": true
}
```

The type `FilePath` represents a more specific semantic data type than a generic string.

We use slots to define the interface of a capability.

The capability specifies what information an operation consumes and produces.

We can represent a capability as:

$$
c=\langle id,in_c,out_c,P_c,U_c\rangle
$$

Where:

| Symbol | Meaning |
| --- | --- |
| $id$ | Capability identifier |
| $in_c$ | Typed input slots |
| $out_c$ | Typed output slots |
| $P_c$ | Permitted parameters |
| $U_c$ | Required tools |

For our FileLocalization capability:

```json
{
  "id": "FileLocalization",

  "inputs": [
    {
      "name": "issue",
      "type": "IssueText",
      "required": true
    },
    {
      "name": "search_results",
      "type": "List<FilePath>",
      "required": true
    },
    {
      "name": "analysis",
      "type": "IssueAnalysisReport",
      "required": false
    }
  ],

  "outputs": [
    {
      "name": "selected_file",
      "type": "FilePath"
    }
  ]
}
```

Notice something important: the `analysis` input is optional.

Why?

Our initial executor $E_0$ does not contain an issue analysis operation. The FileLocalization capability must therefore be able to execute without an analysis report.

After the creator introduces `AnalyzeIssue`, the localization operation can consume that additional information, provided its implementation supports doing so.

This is how we can evolve a workflow while preserving compatible interfaces.

➕ **Why `FilePath` instead of `String`?** Semantic types catch mistakes that plain types allow. `issue` and `selected_file` are both strings in Python, so a wiring error (feeding the issue text where a path is expected) type-checks. With `IssueText` vs. `FilePath`, the static checker rejects it.

| Plain type | Semantic type | Mistake caught |
| --- | --- | --- |
| `str` | `IssueText` | Passing the issue where a path is expected |
| `str` | `FilePath` | Passing source code where a path is expected |
| `list[str]` | `List<FilePath>` | Passing a list of function names as candidate files |
| `str` | `Patch` | Delivering raw LLM text that was never parsed as a diff |

➕ **$P_c$ and $U_c$ for FileLocalization** (illustrative, since the JSON above omits them):

| Field | Example value | Purpose |
| --- | --- | --- |
| $P_c$ (permitted parameters) | `prompt`, `max_candidates`, `temperature` | What the creator may tune on states using this capability |
| $U_c$ (required tools) | `read_file`, `list_symbols` | What the state must be allowed to call |

➕ **Optional inputs as an evolution device — a pattern worth naming.** Making `analysis` optional is the classic *backward-compatible interface extension*: old producers (E₀ with no analysis) still satisfy the interface, and new producers (E₁) can enrich it. It is the same reason web APIs add optional fields instead of changing required ones.

```mermaid
flowchart LR
    subgraph E0["E0"]
        S0["Search"] -->|"issue, search_results"| P0["PickFile<br/>(analysis absent — OK, optional)"]
    end
    subgraph E1["E1"]
        S1["Search"] -->|"search_results"| A1["AnalyzeIssue"] -->|"analysis"| P1["PickFile<br/>(analysis present — used)"]
        S1 -->|"issue, search_results"| P1
    end
```

---
## 4.9. Defining capabilities for the running example

📘 Let's define the capabilities used by our initial executor.

| Capability | Required inputs | Outputs |
| --- | --- | --- |
| `Intake` | External GitHub issue | IssueText |
| `CodeSearch` | IssueText | List of FilePaths |
| `FileLocalization` | IssueText, search results | FilePath |
| `ContextRetrieval` | FilePath | SourceContext |
| `PatchGeneration` | IssueText, SourceContext | Patch |
| `Deliver` | Patch | RepairSubmission |

And the capabilities that we may introduce later:

| Capability | Required inputs | Outputs |
| --- | --- | --- |
| `IssueAnalysis` | IssueText, search results | IssueAnalysisReport |
| `ElementLocalization` | FilePath, IssueText | ProgramElement |
| `PatchValidation` | Patch | ValidationResult |

This is an illustrative capability vocabulary for our running example. The manuscript describes a broader vocabulary that also supports question answering.

➕ **State → capability → slot names**, used consistently in the rest of this step:

| State | Capability | Reads (slot names) | Writes (slot name) |
| --- | --- | --- | --- |
| Intake | `Intake` | *(external input)* | `issue` |
| Search | `CodeSearch` | `issue` | `search_results` |
| AnalyzeIssue | `IssueAnalysis` | `issue`, `search_results` | `analysis` |
| PickFile | `FileLocalization` | `issue`, `search_results`, (`analysis`) | `selected_file` |
| LocateElement | `ElementLocalization` | `selected_file`, `issue` | `element` |
| ReadContext | `ContextRetrieval` | `selected_file` | `context` |
| WritePatch | `PatchGeneration` | `issue`, `context` | `patch` |
| Validate | `PatchValidation` | `patch` | `validation` |
| Deliver | `Deliver` | `patch` | `submission` |

### Control flow and data flow

📘 These are two different concepts that reviewers may ask about.

**Control flow** determines which state executes next.

**Data flow** determines which information is produced and consumed by different states.

*(🖱️ The original widget toggled between "Control flow", "Data flow" and "Both". The combined view is rendered below: solid arrows are control flow, dashed arrows labelled with slot names are data flow.)*

```mermaid
flowchart LR
    I["Intake"] --> S["Search"] --> P["PickFile"] --> R["ReadContext"] --> W["WritePatch"] --> D["Deliver"]
    I -. "issue" .-> S
    I -. "issue" .-> P
    I -. "issue" .-> W
    S -. "search_results" .-> P
    P -. "selected_file" .-> R
    R -. "context" .-> W
    W -. "patch" .-> D
```

*Illustrative data dependencies. A state may consume information produced several states earlier, not just by its immediate predecessor.*

For example, `WritePatch` needs the original issue description even though `Intake` executed several steps earlier.

This means we need a mechanism for retaining execution information across workflow states.

We call this the runtime store.

➕ **Why the distinction matters in practice.**

| Question | Answered by |
| --- | --- |
| "After Search, what runs next?" | Control flow |
| "Where does WritePatch get the issue text?" | Data flow |
| "If I move AnalyzeIssue earlier, does it still have its inputs?" | Both: the new control flow must still satisfy the data flow |
| "If I delete Intake, what breaks?" | Data flow: Search, PickFile, WritePatch all lose `issue` |

## 4.10. Understanding the runtime store

📘 Suppose the executor is executing our date-library example.

At the beginning of execution, the runtime store may contain the original GitHub issue and a repository reference.

As each state executes, it reads and writes information.

### 🖱️ Interactive runtime execution (static rendering)

📘 Captured at **6 / 6 operations — Finished**.

| Operation | Status |
| --- | --- |
| Intake | ✅ Executed |
| Search | ✅ Executed |
| PickFile | ✅ Executed |
| ReadContext | ✅ Executed |
| WritePatch | ✅ Executed |
| Deliver | ✅ Executed |

**Runtime store σ**

| Slot | Type | Value |
| --- | --- | --- |
| issue | IssueText | parse_date accepts invalid February date |
| search_results | List\<FilePath> | api.py, core/calendar.py |
| selected_file | FilePath | api.py |
| context | SourceContext | Implementation of parse_date() |
| patch | Patch | Add validation to parse_date() |
| submission | RepairSubmission | Candidate patch submitted |

The submitted patch is incomplete. This illustrates the execution of E₀, not a successful repair.

*[Reset]*

➕ **Step-by-step evolution of σ** (what the widget showed as you clicked through):

| After step | σ contains (new entry in **bold**) |
| --- | --- |
| 0 (start) | *(issue reference, repository reference)* |
| 1 Intake | **issue** |
| 2 Search | issue, **search_results** |
| 3 PickFile | issue, search_results, **selected_file = api.py** |
| 4 ReadContext | …, **context** |
| 5 WritePatch | …, **patch** |
| 6 Deliver | …, **submission** |

📘 The runtime store is represented by:

$$
\sigma
$$

Conceptually, it is a mapping from slot identifiers to runtime values.

For example:

```python
runtime_store = {
    "issue": "parse_date accepts invalid dates",
    "search_results": [
        "api.py",
        "core/calendar.py"
    ],
    "selected_file": "api.py"
}
```

The executor model itself specifies the structure of the workflow.

The runtime store contains the information produced during an individual execution.

| Executor model | Runtime store |
| --- | --- |
| Defines a `Search` state | Contains actual search results |
| Defines a FileLocalization capability | Contains the selected file |
| Defines a PatchGeneration capability | Contains the generated patch |
| Defines a validation operation | Contains the validation verdict |
| Persistent across tasks | Initialized for each task execution |

This separation prevents us from confusing evolution of the harness with ordinary execution of the harness.

Selecting a different file for a new GitHub issue is not harness evolution. Inserting a new localization operation into the workflow is.

➕ **Formal view.** Let $\mathit{Slots}$ be the set of slot names and $\mathit{Val}$ the set of runtime values. Then $\sigma : \mathit{Slots} \rightharpoonup \mathit{Val}$ is a *partial* function; it is defined only for slots that have been written so far. Executing a state $s$ reads $\sigma$ restricted to $in_{\mathit{cap}(s)}$ and updates it with the outputs:

$$
\sigma' = \sigma \oplus \{\, o \mapsto v_o \mid o \in out_{\mathit{cap}(s)} \,\}
$$

where $\oplus$ means "override or extend". Step 6 builds the execution semantics on this.

➕ **Why σ is also the creator's main evidence source.** The snapshots of σ (e.g., `selected_file = api.py` while the root cause is in `core/calendar.py`) are exactly what lets the creator diagnose `WrongFileLocalization` (Step 7). σ belongs to M0, but it is the evidence that drives changes at M1.

## 4.11. How typed slots prevent invalid harness modifications

📘 This is where MDE begins to provide concrete benefits.

Suppose the creator proposes inserting `AnalyzeIssue`.

This operation requires:

$$
in_{\mathrm{IssueAnalysis}} = \{\text{issue},\text{search\_results}\}
$$

And produces:

$$
out_{\mathrm{IssueAnalysis}} = \{\text{analysis}\}
$$

Consider two candidate modifications.

```mermaid
flowchart TB
    subgraph Invalid["❌ Invalid candidate — reject before execution"]
        direction LR
        x1["Intake<br/><i>produces issue</i>"] --> x2["AnalyzeIssue<br/><i>requires search_results</i><br/>⚠ not yet available"] --> x3["Search<br/><i>produces search_results</i>"] --> x4["PickFile"]
    end
    subgraph Valid["✅ Compatible candidate — passes this data-flow check"]
        direction LR
        y1["Intake<br/><i>produces issue</i>"] --> y2["Search<br/><i>produces search_results</i>"] --> y3["AnalyzeIssue<br/><i>produces analysis</i>"] --> y4["PickFile"]
    end
    style x2 fill:#ffd6d6,stroke:#c00
    style y3 fill:#d6f5d6,stroke:#090
```

In the first candidate, `AnalyzeIssue` executes before `Search`.

Its required input `search_results` has not been produced.

We can detect this problem statically, without invoking the LLM or running any GitHub issue.

This saves execution resources and prevents a class of invalid modifications.

### 🖱️ Interactive data-flow checker (static rendering)

📘 Try inserting `AnalyzeIssue` at different positions in the workflow.

**Captured state — Insertion position: Before Intake**

| Order | State | Reads | Writes | Status |
| --- | --- | --- | --- | --- |
| 1 | **AnalyzeIssue** | issue, search_results | analysis | ❌ Missing: issue, search_results |
| 2 | Intake | External input | issue | ✅ |
| 3 | Search | issue | search_results | ✅ |
| 4 | PickFile | issue, search_results | selected_file | ✅ |
| 5 | ReadContext | selected_file | context | ✅ |
| 6 | WritePatch | issue, context | patch | ✅ |
| 7 | Deliver | patch | submission | ✅ |

**Data-flow check failed** — The inserted operation requires information that is not available. *This checker illustrates data availability for a linear workflow. Full conformance additionally checks types, branching paths, guards, and other constraints.*

➕ **All insertion positions at once** (what you would see by moving the selector):

| Insert AnalyzeIssue… | Available before it | Missing | Data-flow check | Serves its purpose? |
| --- | --- | --- | --- | --- |
| Before Intake | ∅ | issue, search_results | ❌ Fail | — |
| After Intake (before Search) | issue | search_results | ❌ Fail | — |
| **After Search (before PickFile)** | issue, search_results | — | ✅ Pass | ✅ **Yes**: analysis informs file selection |
| After PickFile | issue, search_results, selected_file | — | ✅ Pass | ❌ No: file already chosen |
| After ReadContext | + context | — | ✅ Pass | ❌ No |
| After WritePatch | + patch | — | ✅ Pass | ❌ No |
| After Deliver | — | — | ✅ Pass\* | ❌ No: unreachable after the terminal state |

\*➕ Passes the *linear* data-flow check, but full conformance would flag a state after a terminal state as unreachable.

📘 There is a particularly important lesson here.

If you insert `AnalyzeIssue` after `PickFile`, the data-flow check passes.

However, the modification does not serve its intended purpose because the file has already been selected.

Therefore:

$$
\text{Structural validity} \not\Rightarrow \text{Behavioural effectiveness}
$$

This is precisely why our approach needs both static conformance checks and empirical behavioural contracts.

We will study those in detail in later lessons.

➕ **A runnable version of the linear checker** (illustrative; the full checker in Step 6 handles branches by intersecting available sets over all incoming paths):

```python
WORKFLOW = [
    ("Intake",      set(),                         {"issue"}),
    ("Search",      {"issue"},                     {"search_results"}),
    ("PickFile",    {"issue", "search_results"},   {"selected_file"}),
    ("ReadContext", {"selected_file"},             {"context"}),
    ("WritePatch",  {"issue", "context"},          {"patch"}),
    ("Deliver",     {"patch"},                     {"submission"}),
]
ANALYZE = ("AnalyzeIssue", {"issue", "search_results"}, {"analysis"})

def check(workflow):
    available, errors = set(), []
    for name, reads, writes in workflow:
        missing = reads - available
        if missing:
            errors.append(f"{name}: missing {sorted(missing)}")
        available |= writes
    return errors

for pos in range(len(WORKFLOW) + 1):
    candidate = WORKFLOW[:pos] + [ANALYZE] + WORKFLOW[pos:]
    before = WORKFLOW[pos - 1][0] if pos else "(start)"
    print(f"after {before:12s} ->", check(candidate) or "OK")
```

Expected output:

```text
after (start)      -> ["AnalyzeIssue: missing ['issue', 'search_results']"]
after Intake       -> ["AnalyzeIssue: missing ['search_results']"]
after Search       -> OK
after PickFile     -> OK
after ReadContext  -> OK
after WritePatch   -> OK
after Deliver      -> OK
```

The three-way lesson in one picture:

```mermaid
flowchart LR
    All["All candidate insertions"] --> SV{"Structurally valid?<br/>(static, cheap)"}
    SV -->|no| R1["Reject — no LLM cost"]
    SV -->|yes| BE{"Behaviourally effective?<br/>(empirical, expensive)"}
    BE -->|no| R2["Reject after evaluation"]
    BE -->|yes| A["Accept"]
```

Static checks are a cheap filter that removes impossible candidates before any LLM budget is spent; empirical evaluation decides among the remaining candidates.

## 4.12. Representing the executor concretely in PyEcore

📘 Now let's translate the conceptual metamodel into a simplified Python implementation.

First, we define our modelling concepts.

> ➕ *The original code block was cut off after `outputs = EReference(`. The listing below keeps the original part unchanged and completes the remaining classes (marked "reconstructed") so that they are consistent with every attribute the later code uses: `state.capability`, `state.prompt`, `transition.source/target/guard`, `executor.states/transitions/initial_state/final_states/max_steps/max_llm_calls`.*

```python
from pyecore.ecore import (
    EObject,
    EMetaclass,
    EAttribute,
    EReference,
    EString,
    EBoolean,
    EInt
)

@EMetaclass
class Slot(EObject):
    name = EAttribute(eType=EString)
    data_type = EAttribute(eType=EString)
    required = EAttribute(
        eType=EBoolean,
        default_value=True
    )

@EMetaclass
class Capability(EObject):
    name = EAttribute(eType=EString)
    inputs = EReference(
        eType=Slot,
        upper=-1,
        containment=True
    )
    outputs = EReference(
        # --- reconstructed from here on ---
        eType=Slot,
        upper=-1,
        containment=True
    )

@EMetaclass
class State(EObject):
    name = EAttribute(eType=EString)
    capability = EReference(            # shared, non-containment
        eType=Capability,
        lower=1
    )
    prompt = EAttribute(eType=EString)  # part of Θ

@EMetaclass
class Transition(EObject):
    source = EReference(eType=State, lower=1)
    target = EReference(eType=State, lower=1)
    guard = EAttribute(                 # guard kept as a string
        eType=EString,
        default_value="true"
    )

@EMetaclass
class Executor(EObject):
    name = EAttribute(eType=EString)
    states = EReference(
        eType=State,
        upper=-1,
        containment=True
    )
    transitions = EReference(
        eType=Transition,
        upper=-1,
        containment=True
    )
    initial_state = EReference(
        eType=State,
        lower=1
    )
    final_states = EReference(
        eType=State,
        upper=-1
    )
    max_steps = EAttribute(eType=EInt)
    max_llm_calls = EAttribute(eType=EInt)
```

📘 This is a simplified teaching metamodel, rather than the complete production metamodel. For example, it represents guard expressions and slot types as strings, which would require additional validation.

### What does this code define?

📘 We have not constructed any particular executor yet.

We have defined the classes from which executor models can be constructed.

The following declarations have specific meanings:

| Declaration | Meaning |
| --- | --- |
| `EAttribute` | Primitive model property |
| `EReference` | Reference to another model object |
| `upper=-1` | Unbounded collection |
| `lower=1` | Required reference |
| `containment=True` | The referenced object is contained by its owner |
| `eType=State` | The reference targets objects of type State |

For example:

```python
states = EReference(
    eType=State,
    upper=-1,
    containment=True
)
```

means that an executor contains a collection of State objects.

Whereas:

```python
initial_state = EReference(
    eType=State,
    lower=1
)
```

means that the executor refers to a required initial state.

Additional checks must ensure that this initial state actually belongs to the executor's contained states.

➕ **Containment vs. reference — why it matters.**

```mermaid
flowchart TB
    Ex["Executor E0"]
    Ex ==>|"states (containment)"| S1["State Intake"]
    Ex ==>|"states (containment)"| S2["State PickFile"]
    Ex -->|"initial_state (reference)"| S1
    S2 -->|"capability (reference)"| Cap["Capability FileLocalization<br/>(owned elsewhere: a vocabulary)"]
```

| Aspect | Containment (`==>`) | Plain reference (`-->`) |
| --- | --- | --- |
| Ownership | The owner "has" the object | The owner "points to" it |
| Deletion | Deleting the executor deletes its states | Deleting the executor does not delete the capability |
| Number of owners | Exactly one container | Any number of referrers |
| Use here | Executor → states, transitions; Capability → slots | Executor → initial_state; State → capability |

Making `capability` a non-containment reference is what lets `PickFile` and `SelectSourceFile` point to *the same* `FileLocalization` object (Step B below). The cost: the capabilities need a home of their own for persistence, which is why §4.12 ends with a note on resources.

### Step A — Create a capability instance

📘

```python
file_localization = Capability()
file_localization.name = "FileLocalization"

issue_slot = Slot()
issue_slot.name = "issue"
issue_slot.data_type = "IssueText"

search_slot = Slot()
search_slot.name = "search_results"
search_slot.data_type = "List<FilePath>"

file_slot = Slot()
file_slot.name = "selected_file"
file_slot.data_type = "FilePath"

file_localization.inputs.extend([
    issue_slot,
    search_slot
])
file_localization.outputs.append(file_slot)
```

We have now created an instance of the `Capability` metaclass.

### Step B — Create two states using the same capability

📘

```python
pick_file = State()
pick_file.name = "PickFile"
pick_file.capability = file_localization
```

And:

```python
select_source = State()
select_source.name = "SelectSourceFile"
select_source.capability = file_localization
```

Both states reference the same capability object.

We can inspect them programmatically.

```python
print(pick_file.name)
print(select_source.name)
print(
    pick_file.capability.name ==
    select_source.capability.name
)
```

Expected output:

```text
PickFile
SelectSourceFile
True
```

This demonstrates the concrete mechanism behind capability-based matching.

➕ **From this to a matcher.** A capability-based pattern match is then a one-liner:

```python
def find_targets(executor, capability_name):
    return [s for s in executor.states
            if s.capability.name == capability_name]
```

`find_targets(executor, "FileLocalization")` returns `PickFile` in one executor and `SelectSourceFile` in another, without either name appearing in the rule.

### Step C — Construct the initial executor model

📘 To simplify the remaining example, we can define a helper function that constructs capability instances.

```python
def make_capability(name, inputs, outputs):
    capability = Capability()
    capability.name = name
    for slot_name, slot_type in inputs:
        slot = Slot()
        slot.name = slot_name
        slot.data_type = slot_type
        capability.inputs.append(slot)
    for slot_name, slot_type in outputs:
        slot = Slot()
        slot.name = slot_name
        slot.data_type = slot_type
        capability.outputs.append(slot)
    return capability
```

We define the remaining capabilities:

```python
intake_cap = make_capability(
    "Intake",
    [],
    [("issue", "IssueText")]
)

search_cap = make_capability(
    "CodeSearch",
    [("issue", "IssueText")],
    [("search_results", "List<FilePath>")]
)

context_cap = make_capability(
    "ContextRetrieval",
    [("selected_file", "FilePath")],
    [("context", "SourceContext")]
)

patch_cap = make_capability(
    "PatchGeneration",
    [
        ("issue", "IssueText"),
        ("context", "SourceContext")
    ],
    [("patch", "Patch")]
)

deliver_cap = make_capability(
    "Deliver",
    [("patch", "Patch")],
    [("submission", "RepairSubmission")]
)
```

Now we can construct all six states.

```python
def make_state(name, capability):
    state = State()
    state.name = name
    state.capability = capability
    return state

intake = make_state(
    "Intake", intake_cap)
search = make_state(
    "Search", search_cap)
pick = make_state(
    "PickFile", file_localization)
context = make_state(
    "ReadContext", context_cap)
patch = make_state(
    "WritePatch", patch_cap)
deliver = make_state(
    "Deliver", deliver_cap)
```

We then connect these states through transitions.

```python
def connect(source, target):
    transition = Transition()
    transition.source = source
    transition.target = target
    transition.guard = "true"
    return transition

executor = Executor()
executor.name = "E0"

executor.states.extend([
    intake,
    search,
    pick,
    context,
    patch,
    deliver
])

executor.transitions.extend([
    connect(intake, search),
    connect(search, pick),
    connect(pick, context),
    connect(context, patch),
    connect(patch, deliver)
])

executor.initial_state = intake
executor.final_states.append(deliver)
executor.max_steps = 20
executor.max_llm_calls = 20
```

**We have now constructed executor model $E_0$.**

This example constructs an in-memory model. A persistent Ecore/XMI implementation would also need resource registration, a package, and a way to persist or resolve the shared capability objects.

➕ **Inspecting the model you just built.**

```python
for t in executor.transitions:
    print(f"{t.source.name:12s} --[{t.guard}]--> {t.target.name:12s}"
          f"  ({t.source.capability.name} -> {t.target.capability.name})")
```

Expected output:

```text
Intake       --[true]--> Search        (Intake -> CodeSearch)
Search       --[true]--> PickFile      (CodeSearch -> FileLocalization)
PickFile     --[true]--> ReadContext   (FileLocalization -> ContextRetrieval)
ReadContext  --[true]--> WritePatch    (ContextRetrieval -> PatchGeneration)
WritePatch   --[true]--> Deliver       (PatchGeneration -> Deliver)
```

➕ **Preview of Step 5 — applying R₁ to this model in PyEcore** (illustrative, no checks yet):

```python
analysis_cap = make_capability(
    "IssueAnalysis",
    [("issue", "IssueText"), ("search_results", "List<FilePath>")],
    [("analysis", "IssueAnalysisReport")]
)

def insert_before_capability(executor, new_state, target_cap):
    target = next(s for s in executor.states
                  if s.capability.name == target_cap)          # pattern
    if any(s.capability.name == new_state.capability.name
           for s in executor.states):                          # NAC (Step 5)
        return executor
    executor.states.append(new_state)
    for t in list(executor.transitions):
        if t.target is target:
            t.target = new_state                               # redirect incoming edges
    executor.transitions.append(connect(new_state, target))
    return executor

insert_before_capability(executor,
                         make_state("AnalyzeIssue", analysis_cap),
                         "FileLocalization")
```

The `if any(...)` line is the answer, in code, to the question at the end of this step: it is a *negative application condition*.

## 4.13. The formal executor definition

📘 You are now ready to understand the mathematical definition introduced in the revised manuscript.

We represent the executor as:

$$
E= \langle S,T,s_0,F,\mathit{cap},\Theta,U,B_E \rangle
$$

Each element corresponds to a concept that we have already discussed.

| Symbol | Meaning | Running example |
| --- | --- | --- |
| $S$ | Set of workflow states | Intake, Search, PickFile, etc. |
| $T$ | Set of guarded transitions | Search → PickFile |
| $s_0$ | Initial state | Intake |
| $F$ | Terminal states | Deliver |
| $\mathit{cap}$ | Capability assignment | PickFile → FileLocalization |
| $\Theta$ | State parameters and instructions | Localization prompt |
| $U$ | Available tools | Repository search, file reading, pytest |
| $B_E$ | Execution budget | Maximum 20 LLM calls |

For our original executor:

$$
\begin{aligned}
S_0=\{& \text{Intake}, \text{Search}, \text{PickFile},\\
& \text{ReadContext}, \text{WritePatch}, \text{Deliver} \}
\end{aligned}
$$

And:

$$
s_0=\text{Intake}
$$

$$
F=\{\text{Deliver}\}
$$

The transitions define the graph:

$$
T\subseteq S\times G\times S
$$

Where $G$ is our guard language.

For example:

$$
(\text{Search},\text{true},\text{PickFile})
$$

means that the executor can move from Search to PickFile unconditionally.

A later executor might contain:

$$
\begin{aligned}
(&\text{Validate},\\
&\text{patch\_invalid} \land\text{budget\_available},\\
&\text{WritePatch})
\end{aligned}
$$

This represents a guarded transition that allows the executor to attempt another repair when validation fails and sufficient budget remains.

➕ **Mapping the tuple to the PyEcore code.**

| Tuple element | PyEcore field |
| --- | --- |
| $S$ | `executor.states` |
| $T$ | `executor.transitions` (each with `source`, `guard`, `target`) |
| $s_0$ | `executor.initial_state` |
| $F$ | `executor.final_states` |
| $\mathit{cap}$ | `state.capability` for each state |
| $\Theta$ | `state.prompt` (and other per-state parameters) |
| $U$ | Tools (omitted in the simplified code; `Tool` in the class diagram) |
| $B_E$ | `executor.max_steps`, `executor.max_llm_calls` |

➕ **The full tuple for $E_0$** (with illustrative $\Theta$, $U$):

$$
\begin{aligned}
T_0 = \{\,&(\text{Intake},\text{true},\text{Search}),\ (\text{Search},\text{true},\text{PickFile}),\\
&(\text{PickFile},\text{true},\text{ReadContext}),\ (\text{ReadContext},\text{true},\text{WritePatch}),\\
&(\text{WritePatch},\text{true},\text{Deliver})\,\}
\end{aligned}
$$

$$
U_0=\{\text{repo\_search},\ \text{read\_file}\}\qquad B_E = \{\text{max\_steps}=20,\ \text{max\_llm\_calls}=20\}
$$

➕ **The guard language $G$ — a minimal grammar** (illustrative):

```text
G      ::= "true" | atom | "¬" G | G "∧" G | G "∨" G
atom   ::= "patch_valid" | "patch_invalid"
         | "budget_available"
         | slot "is_set"            (e.g., analysis is_set)
```

Keeping $G$ small and declarative (no arbitrary code) is what makes guards analysable, e.g., checking that the outgoing guards of `Validate` are exhaustive and mutually exclusive:

| From Validate | Guard | Covers |
| --- | --- | --- |
| → Deliver | `patch_valid` | valid |
| → WritePatch | `patch_invalid ∧ budget_available` | invalid, budget left |
| → Fail | `patch_invalid ∧ ¬budget_available` | invalid, no budget |

The three guards partition all cases: exactly one is true in every situation.

## 4.14. How does a model become an executable agent?

📘 At this point, you may reasonably ask:

**We have constructed a model containing states and transitions, but how does the model actually perform software repair?**

The model defines the structure. We still need implementations of its capabilities.

For example, the system maintains a capability implementation registry.

```python
capability_registry = {
    "Intake": execute_intake,
    "CodeSearch": execute_search,
    "FileLocalization": execute_localization,
    "ContextRetrieval": execute_context_retrieval,
    "PatchGeneration": execute_patch_generation,
    "Deliver": execute_delivery
}
```

Each registered function implements its corresponding capability.

For example:

```python
def execute_localization(store, state, llm):
    issue = store["issue"]
    candidates = store["search_results"]
    prompt = build_localization_prompt(
        issue=issue,
        candidates=candidates,
        analysis=store.get("analysis"),
        instructions=state.prompt
    )
    selected_file = llm.invoke(prompt)
    return {
        "selected_file": selected_file
    }
```

In a real implementation, the returned value would be parsed and checked against the expected FilePath interface.

➕ Note how `store.get("analysis")` (returns `None` if absent) implements the *optional* `analysis` slot from §4.8, while `store["issue"]` (raises if absent) implements a *required* slot.

There are two main approaches to executing our model.

### Approach A — Model interpreter

📘 The interpreter reads the executor model and executes each state according to its capability and transitions.

A simplified interpreter could look like:

```python
def execute_model(executor, store, llm):
    current = executor.initial_state
    steps = 0
    while steps < executor.max_steps:
        implementation = capability_registry[
            current.capability.name
        ]
        outputs = implementation(
            store, current, llm
        )
        store.update(outputs)
        if current in executor.final_states:
            return store
        current = select_next_state(
            executor, current, store
        )
        steps += 1
    raise RuntimeError("Execution budget exhausted")
```

This is intentionally simplified. A production interpreter must also enforce typed inputs and outputs, tool permissions, LLM-call budgets, timeouts, transition priorities, and unsuccessful termination.

➕ **A matching `select_next_state`** (illustrative; the original references it without defining it):

```python
def select_next_state(executor, current, store):
    outgoing = [t for t in executor.transitions if t.source is current]
    enabled = [t for t in outgoing if evaluate_guard(t.guard, store)]
    if not enabled:
        raise RuntimeError(f"Deadlock: no enabled transition from {current.name}")
    # Deterministic choice; a production version would use explicit priorities.
    return enabled[0].target
```

➕ **Interpreter loop as a flowchart.**

```mermaid
flowchart TD
    Start(["start: current = s0"]) --> Budget{"steps < max_steps?"}
    Budget -->|no| Exhaust(["fail: budget exhausted"])
    Budget -->|yes| Lookup["impl = registry[cap(current)]"]
    Lookup --> Run["outputs = impl(store, current, llm)"]
    Run --> Upd["store.update(outputs)"]
    Upd --> Final{"current ∈ F?"}
    Final -->|yes| Done(["return store"])
    Final -->|no| Next["current = select_next_state(...)"]
    Next --> Inc["steps += 1"] --> Budget
```

### Approach B — Model-to-code generation

📘 Alternatively, we can generate a LangGraph workflow from the executor model.

Conceptually:

```python
for state in executor.states:
    graph.add_node(
        state.name,
        create_handler(state)
    )

for transition in executor.transitions:
    graph.add_edge(
        transition.source.name,
        transition.target.name
    )
```

Guarded transitions require conditional edges rather than ordinary edges.

The important property is that the creator does not need to manually modify the generated LangGraph implementation.

It modifies the executor model, and the implementation is subsequently generated or interpreted.

This establishes a separation between:

- Harness specification.
- Harness implementation.
- Harness execution.
- Harness evolution.

➕ **Interpreter vs. generator — trade-offs.**

| Criterion | A. Interpreter | B. Code generation (e.g., LangGraph) |
| --- | --- | --- |
| Turnaround after a model change | Immediate | Regenerate (fast, but an extra step) |
| Single source of semantics | ✅ One interpreter defines meaning | ⚠ Generator and target framework must agree |
| Reuse of framework features (checkpointing, streaming, tracing) | Must build | ✅ Inherited |
| Debuggability | Trace interpreter steps | Debug generated code |
| Risk of semantic drift | Low | Medium: the generator can diverge from the intended semantics |

➕ **The four separations, made concrete.**

```mermaid
flowchart LR
    Spec["Specification<br/>executor model E_j (M1)"] --> Impl["Implementation<br/>capability registry + interpreter/generator"]
    Impl --> Exec["Execution<br/>runtime store σ (M0)"]
    Exec -->|"evidence"| Evo["Evolution<br/>creator transformations"]
    Evo -->|"E_j → E_(j+1)"| Spec
```

The creator only ever touches the *Specification* box. The *Implementation* box (capability code) is maintained through a separate, trusted engineering process (see §4.16).

## 4.15. Bringing everything together

📘 The following interactive representation connects the modelling concepts from today's lesson.

Select any state to examine its capability, typed inputs, outputs, and associated implementation.

### 🖱️ Executor model inspector — MM_E (static rendering)

**View:** Initial E₀ · *Improved E₁* (selected)

**Workflow states:** Intake · Search · **AnalyzeIssue** *(New state)* · PickFile · ReadContext · WritePatch · Deliver

**State instance — AnalyzeIssue**

| Field | Value |
| --- | --- |
| Capability | IssueAnalysis |
| Input slots | `issue : IssueText`; `search_results : List<FilePath>` |
| Output slots | `analysis : IssueAnalysisReport` |
| Implementation | `execute_analysis()` |
| Instruction | Investigate function dependencies and possible root causes. |

| Summary | E₁ |
| --- | --- |
| Number of states | **7** |
| Number of transitions | **6** |
| Underlying LLM | **Unchanged** |

➕ **The inspector for every state of E₁.**

| State | Capability | Inputs | Outputs | Implementation |
| --- | --- | --- | --- | --- |
| Intake | Intake | *(external issue)* | `issue : IssueText` | `execute_intake()` |
| Search | CodeSearch | `issue` | `search_results : List<FilePath>` | `execute_search()` |
| **AnalyzeIssue** (new) | IssueAnalysis | `issue`, `search_results` | `analysis : IssueAnalysisReport` | `execute_analysis()` |
| PickFile | FileLocalization | `issue`, `search_results`, `analysis`? | `selected_file : FilePath` | `execute_localization()` |
| ReadContext | ContextRetrieval | `selected_file` | `context : SourceContext` | `execute_context_retrieval()` |
| WritePatch | PatchGeneration | `issue`, `context` | `patch : Patch` | `execute_patch_generation()` |
| Deliver | Deliver | `patch` | `submission : RepairSubmission` | `execute_delivery()` |

| Summary | E₀ | E₁ |
| --- | --- | --- |
| States | 6 | 7 |
| Transitions | 5 | 6 |
| Underlying LLM | — | Unchanged |

📘 When we introduce `AnalyzeIssue`, we are modifying the model at level M1.

We are not modifying the Ecore language at M3, the executor metamodel at M2, or the underlying LLM.

This is important because both $E_0$ and $E_1$ can conform to the same metamodel:

$$
E_0\models MM_E
$$

$$
E_1\models MM_E
$$

The transformation changes one valid model into another valid model.

That is precisely the subject of our next lesson.

➕ **The transformation as an endogenous M2M arrow.**

```mermaid
flowchart LR
    MM["MM_E (M2)"]
    E0["E0 (M1)"] -->|"R1 / TA1"| E1["E1 (M1)"]
    E0 -. "⊨" .-> MM
    E1 -. "⊨" .-> MM
```

Because source and target conform to the *same* metamodel, this is an **endogenous** (in-place) model-to-model transformation, as opposed to an *exogenous* one that translates between languages (e.g., executor model → LangGraph code, §4.14 Approach B). Step 5 starts here.

## 4.16. What have we achieved so far?

📘 We can now represent an executor in a form that is explicit, machine-readable, and suitable for systematic evolution.

| Mechanism | Benefit |
| --- | --- |
| Explicit metamodel | Defines the permitted harness structure |
| Model instances | Represent individual executors |
| Capability assignments | Enable matching across differently named states |
| Typed slots | Enable information-flow checks |
| Guards | Represent conditional execution |
| Runtime store | Separates execution data from persistent harness structure |
| Capability registry | Connects abstract operations to implementations |
| Model interpreter or generator | Produces executable agent behaviour |

There is also an important trade-off.

Suppose the creator discovers that an executor needs a new capability called `DynamicSymbolicExecution`, but this capability is not supported by our vocabulary or transformation engine.

The creator cannot simply introduce arbitrary executable functionality under our current design.

We have deliberately restricted the search space.

This improves governability, but limits expressiveness. Extending the metamodel or capability vocabulary would require a separate, trusted engineering process.

Our research must acknowledge and evaluate this trade-off.

The goal is not unlimited self-modification. The goal is **controlled, reusable, verifiable harness evolution**.

➕ **The trade-off, visualized.**

```mermaid
quadrantChart
    title Design space for harness self-modification
    x-axis Low expressiveness --> High expressiveness
    y-axis Low governability --> High governability
    quadrant-1 Ideal but hard
    quadrant-2 MD-RHE target region
    quadrant-3 Too rigid and opaque
    quadrant-4 Unrestricted code rewriting
    MD-RHE: [0.35, 0.80]
    Free-form code edits: [0.90, 0.20]
    Prompt-only tuning: [0.15, 0.55]
```

*(➕ Positions are qualitative, for discussion only.)*

➕ **What happens when the creator needs `DynamicSymbolicExecution`.**

```mermaid
sequenceDiagram
    participant Cr as Creator
    participant Ck as Conformance checker
    participant Eng as Human engineers (trusted process)
    Cr->>Ck: propose AddState(cap = DynamicSymbolicExecution)
    Ck-->>Cr: reject — capability not in vocabulary
    Cr->>Eng: capability request + supporting evidence
    Eng->>Eng: design slots, implement, test, review
    Eng->>Ck: extend vocabulary (MM_E / registry update)
    Note over Cr,Ck: Future proposals using the new capability can now pass
```

➕ **Is the restriction a weakness?** It is a deliberate choice and should be presented as such, with evidence:

| Argument for the restriction | Evaluation that would support it |
| --- | --- |
| Smaller search space, so fewer wasted candidates | Compare candidate acceptance rate: model-level vs. free-form |
| Static rejection of invalid candidates saves budget | Count candidates rejected statically, and the LLM calls saved |
| Changes are auditable and reversible | Provenance completeness; successful rollbacks |
| Rules transfer across executors | $\Phi$ on held-out executors with differently named states |
| **Cost:** some improvements are inexpressible | Report how often the creator requested an unsupported capability |

### ❓ One deeper question before moving on

📘 Suppose our creator receives the following executor:

➕ *The original showed an executor diagram here. Reconstructed from the surrounding text: the executor already contains an IssueAnalysis state before its FileLocalization state, for example:*

```mermaid
flowchart LR
    I["Intake"] --> S["Search"] --> A["InvestigateRootCause<br/>cap = IssueAnalysis"] --> P["SelectSourceFile<br/>cap = FileLocalization"] --> R["ReadContext"] --> W["WritePatch"] --> D["Deliver"]
    style A fill:#d6f5d6,stroke:#090
```

📘 The creator has already learned this transformation:

> Insert an IssueAnalysis state before any FileLocalization state.

But this executor already contains the required IssueAnalysis state.

If we apply the learned transformation blindly, we may introduce redundant operations, increasing execution cost without improving behaviour.

**How can we formally specify that a transformation must not be applied when the desired capability is already present?**

This motivates Step 5, where we will study model-to-model transformations, particularly pattern matching, negative application conditions (NACs), guards, transformation actions, and postconditions.

For now, complete the quiz to ensure that the modelling foundation is clear before we begin transforming our executor models. *(➕ A self-assessment quiz is provided in [Appendix D](#appendix-d--self-assessment-quiz-for-step-4).)*

➕ **What blind application would produce.**

```mermaid
flowchart LR
    I["Intake"] --> S["Search"] --> A["InvestigateRootCause<br/>IssueAnalysis"] --> A2["AnalyzeIssue<br/>IssueAnalysis (redundant)"] --> P["SelectSourceFile"] --> R["..."]
    style A2 fill:#ffd6d6,stroke:#c00,stroke-dasharray: 4 4
```

One more LLM call per task, no new information, and a duplicate `analysis` write to σ.

> **Step 4 summary (➕)**
> - The creator edits an explicit executor **model** (M1), never arbitrary code.
> - The **metamodel** $MM_E$ (M2, built in Ecore at M3) defines what a valid executor can look like; $E_j \models MM_E$ means it conforms.
> - **Capabilities** decouple a state's role from its name, so rules transfer across executors.
> - **Typed slots** and the **runtime store** σ enable static data-flow checks that reject invalid candidates before any LLM call.
> - Structural validity ⇏ behavioural effectiveness, so static checks *and* empirical contracts are both needed.
> - Models execute via an **interpreter** or **code generation**; specification, implementation, execution and evolution are separated.
> - The deliberate restriction trades expressiveness for governability; that trade-off must be evaluated.

---
# Step 5 — Model-to-model transformations (M2M)

> **Course progress (original header):** Course progressLesson 5 of 15 · Step 1: Agents and harnesses · Step 2: Creator–executor architecture · Step 3: Recursive harness improvement and Phi · Step 4: Executor metamodels and capability-based representation · Step 5: Model-to-model transformations

> **Step 5 at a glance (➕)**
> - **Question:** how does the creator's natural-language diagnosis become a precise, checkable edit of the executor model?
> - **Answer:** a *transformation rule* $R=\langle P_R,N_R,g_R,A_R,Q_R,I_R,D_R\rangle$, which a trusted engine matches, checks and applies to an isolated copy of the model.
> - **Key distinctions:** generic vs. specific rule · rule vs. transformation application (TA) · applicability vs. structural validity vs. behavioural acceptance · transformation guard vs. transition guard.
> - **Running example:** $R_1$ = IntroduceIssueAnalysis turns $E_0$ into $E_1$.

```mermaid
flowchart LR
    D["Creator diagnosis<br/>(natural language)"] --> B["Rule + parameter bindings<br/>(structured proposal)"]
    B --> M{"Applicable?<br/>pattern · NAC · guard"}
    M -->|no| X1["Not applied"]
    M -->|yes| A["Trusted actions on a copy<br/>create / delete / reconnect"]
    A --> V{"Valid?<br/>postconditions · invariants · E′ ⊨ MM_E"}
    V -->|no| X2["Candidate discarded"]
    V -->|yes| C["Candidate E₁<br/>(still needs behavioural acceptance, Step 8)"]
```

In Step 4, we learned how to represent an executor's harness as an explicit model conforming to a metamodel.

However, representing the executor as a model is only half of the solution. We now need a systematic mechanism through which the creator can modify that model.

The fundamental question for today's lesson is:

**How can the creator translate its reasoning about an executor's failures into a reusable, executable, and verifiable modification of the executor's harness?**

Our answer is rule-based model-to-model transformation.

By the end of this lesson, you will understand the entire process of transforming $E_0$ into $E_1$, from the creator's diagnosis to the concrete modification of model elements.

## 5.1. What is a model-to-model transformation?

A model-to-model transformation takes a source model as input and produces a target model.

$$
\mathcal{T}:M_{\mathrm{source}} \longrightarrow M_{\mathrm{target}}
$$

There are two common categories of model-to-model transformations.

**Endogenous transformation**

Both source and target models conform to the same metamodel. For example, modifying an existing executor workflow.

**Exogenous transformation**

Source and target models conform to different metamodels. For example, transforming a UML class model into a relational database model.

In our research, executor evolution is primarily an **endogenous model transformation**.

➕ **Where each kind of transformation appears in MD-RHE**

| Transformation | Source → target | Kind | Introduced in |
| --- | --- | --- | --- |
| Executor evolution ($E_0 \to E_1$) | $MM_E$ model → $MM_E$ model | Endogenous M2M | Step 5 |
| Code generation (executor model → LangGraph) | $MM_E$ model → Python code | Model-to-text (exogenous) | Step 4 §4.14 |
| Creator evolution ($C_0 \to C_1$) | $MM_C$ model → $MM_C$ model | Endogenous, and *higher-order* when it rewrites rules | Steps 9–10 |
| Evidence extraction (trace → evidence model) | Raw trace → $MM_{Ev}$ model | Exogenous (text-to-model) | Step 7 |

We transform one executor model into another without changing the modelling language.

$$
\mathcal{T}:E_0\longrightarrow E_1
$$

Where:

$$
E_0\models MM_E
$$

And an acceptable transformation must ensure:

$$
E_1\models MM_E
$$

The executor metamodel remains fixed. The underlying LLM remains fixed. The executor model evolves.

## 5.2. Returning to our running example

Recall our original executor $E_0$.

#### Original executor E₀

> 🖱️ **Original figure/widget content:** **Intake** · Intake · **Search** · CodeSearch · **PickFile** · FileLocalization · **ReadContext** · ContextRetrieval · **WritePatch** · PatchGeneration · **Deliver** · Deliver

When this executor receives the following issue:

```text
parse_date("2024-02-30")
```

It selects `api.py` and repairs the public wrapper instead of the defective shared helper `_normalize_day()`.

The creator examines the execution evidence and produces a diagnostic hypothesis:

> The executor may benefit from investigating the underlying cause of the reported behaviour before selecting a source file.

This is useful reasoning, but it is still natural language.

How does the system translate this reasoning into an executable modification?

We introduce a transformation rule.

## 5.3. What is a transformation rule?

A transformation rule specifies how a model should change under certain conditions.

Rather than telling the creator:

> Rewrite this executor however you think is appropriate.

We provide a controlled mechanism through which it can propose modifications.

A transformation rule in MD-RHE contains the following components.

### Anatomy of a transformation rule

1

**Pattern**\
Where can this transformation be applied?

Find a FileLocalization state.

2

**Negative application condition (NAC)**\
What must not already exist?

No equivalent IssueAnalysis before the target.

3

**Guard**\
When is this transformation relevant?

A localization problem has been diagnosed.

4

**Actions**\
How should the model change?

Insert IssueAnalysis and reconnect transitions.

5

**Postconditions**\
What must be true after the change?

IssueAnalysis precedes FileLocalization.

6

**Invariants**\
What properties must remain satisfied?

Preserve typing, connectivity, and execution constraints.

7

**Failure types**\
Which problems is the rule intended to address?

WrongFileLocalization.

Formally, our revised manuscript represents a transformation rule as:

$$
R=\langle P_R,N_R,g_R,A_R,Q_R,I_R,D_R\rangle
$$

Do not worry about memorizing this notation yet. We will understand each component individually.

➕ **The seven components at a glance**

| Symbol | Component | Question it answers | $R_1$ example | Checked when | Kind of check |
| --- | --- | --- | --- | --- | --- |
| $P_R$ | Pattern | Where can it apply? | A state with capability FileLocalization | Before application | Static (model) |
| $N_R$ | NAC | What must *not* exist? | No equivalent IssueAnalysis already precedes it | Before application | Static (model) |
| $g_R$ | Guard | Is it relevant now? | Diagnosed failure = WrongFileLocalization | Before application | Context (diagnosis) |
| $A_R$ | Actions | How does the model change? | Create state, delete edge, add two edges, configure | During application | Trusted primitives |
| $Q_R$ | Postconditions | Did the intended effect happen? | IssueAnalysis precedes FileLocalization | After application | Static (model) |
| $I_R$ | Invariants | What must stay true? | Conformance, input availability, validation kept | Across application | Static + behavioural |
| $D_R$ | Failure types | Which problems does it target? | WrongFileLocalization | Rule retrieval | Index for search |

## 5.4. Generic rules versus specific rules

This distinction is extremely important because it explains how our creator discovers new improvements without being allowed to generate arbitrary executable code.

#### Generic transformation rule

A generic rule defines a reusable modification mechanism with configurable parameters.

Consider a generic rule named:

```text
InsertWorkflowStep
```

Its purpose is to insert a new workflow state before an existing state.

But it does not yet specify which capability to insert or where to insert it.

#### Generic rule: InsertWorkflowStep

X and Y are configurable capability parameters.

We could represent this generic rule as:

```text
InsertWorkflowStep(
    new_capability = X,
    target_capability = Y,
    position = BEFORE
)
```

It is comparable to a parameterized function in conventional programming.

#### Specific transformation rule

A specific rule is obtained by assigning concrete values to the generic rule's parameters.

For our running example:

```text
InsertWorkflowStep(
    new_capability = IssueAnalysis,
    target_capability = FileLocalization,
    position = BEFORE
)
```

We can name this specific rule:

```text
R1: IntroduceIssueAnalysis
```

The relationship is:

$$
\text{Generic rule}+\text{parameter bindings} \longrightarrow\text{Specific rule}
$$

#### Interactive example: instantiate a generic transformation

#### Generic rule instantiation

InsertWorkflowStepCapability to introduceIssueAnalysisTarget capabilityFileLocalizationInsertion position

> 🖱️ **Original figure/widget content:** BeforeAfter · InsertWorkflowStep(\ · new_capability = IssueAnalysis,\ · target_capability = FileLocalization,\ · position = BEFORE\ · ) · **IssueAnalysis** · Inserted capability · **FileLocalization** · Existing capability

You have instantiated a specific transformation. This does not mean it is applicable, structurally valid, or behaviourally beneficial.

Different parameter values produce different candidate improvements.

| Generic rule         | Specific instantiation                             |
| -------------------- | -------------------------------------------------- |
| InsertWorkflowStep   | Insert IssueAnalysis before FileLocalization       |
| InsertWorkflowStep   | Insert ElementLocalization before ContextRetrieval |
| InsertWorkflowStep   | Insert PatchValidation before Deliver              |
| UpdateParameter      | Increase the number of candidate files from 1 to 3 |
| AddGuardedTransition | Retry patch generation after failed validation     |

These are illustrative rule types. Our transformation engine must implement and constrain the operations it supports.

#### Who defines what?

There is an important division of responsibility in our architecture:

| Component              | Responsibility                                                            |
| ---------------------- | ------------------------------------------------------------------------- |
| Software engineer      | Defines the generic transformation language and its permitted operations. |
| Creator LLM            | Reasons about failures, selects rules, and proposes parameter bindings.   |
| Transformation engine  | Matches and applies the resulting transformation.                         |
| Trusted infrastructure | Determines whether the candidate is valid and acceptable.                 |

The LLM does not need to produce arbitrary Python code to modify the harness.

It produces a structured transformation proposal.

This is how we combine the reasoning flexibility of LLMs with the discipline of model-driven engineering.

➕ **Who does what, in sequence**

```mermaid
sequenceDiagram
    participant LLM as Creator LLM
    participant Eng as Transformation engine (trusted)
    participant Val as Validators (trusted)
    LLM->>Eng: InsertWorkflowStep(new=IssueAnalysis, target=FileLocalization, BEFORE)
    Eng->>Eng: instantiate template, find matches, check NAC and guard
    Eng->>Eng: apply primitives to a deep copy of E0
    Eng->>Val: candidate E1
    Val-->>Eng: postconditions, invariants, conformance verdict
    Note over LLM,Val: The LLM never edits the model or the engine directly
```

## 5.5. Component 1 — Pattern matching

A transformation must first determine where it can be applied.

In graph transformation terminology, the source model is a **host graph**, and the rule defines a pattern to be matched within that graph.

For our rule $R_1$, the pattern is:

```text
Find a state l such that:

    l.capability = FileLocalization
```

Mathematically:

$$
P_{R_1}: \exists l\in S: \mathit{cap}(l)=\text{FileLocalization}
$$

Here, $l$ is a pattern variable representing a state in the executor.

When we apply this pattern to $E_0$, it matches `PickFile`.

The resulting match is:

$$
m=\{l\mapsto\text{PickFile}\}
$$

This means that the pattern variable $l$ is bound to the actual `PickFile` model element.

If another executor contains a state named `SelectSourceFile` with the same capability, we obtain:

$$
m'=\{l\mapsto\text{SelectSourceFile}\}
$$

The same transformation can identify a different target without being rewritten.

#### Matching is not necessarily unique

Suppose an executor has two states with the FileLocalization capability.

There are now two possible matches.

The creator's selection mechanism or additional pattern constraints must determine which match to consider.

It would be incorrect to assume that matching a capability always identifies exactly one state.

This is another reason to keep transformation matching explicit.

➕ **Example: two matches.** Suppose an executor has a fast path and a careful path, each with its own localization state:

```mermaid
flowchart LR
    S["Search"] -->|"few results"| F["QuickPick<br/>cap = FileLocalization"]
    S -->|"many results"| P["DeepPick<br/>cap = FileLocalization"]
    F --> R["ReadContext"]
    P --> R
```

$R_1$'s pattern yields $m_1=\{l\mapsto\text{QuickPick}\}$ and $m_2=\{l\mapsto\text{DeepPick}\}$. Options: apply to one match (chosen by policy), apply to both (two TAs or one composite), or add a pattern constraint such as "on the path taken by multi-file issues". Whatever the choice, it must be **deterministic and recorded**, or replay and provenance (Steps 12–13) become ambiguous.

## 5.6. Component 2 — Negative application conditions (NACs)

Pattern matching tells us that a required structure exists.

A negative application condition tells us that a forbidden structure must not exist.

Consider the following executor.

> 🖱️ **Original figure/widget content:** **Search** · CodeSearch · **AnalyzeIssue** · IssueAnalysis · **PickFile** · FileLocalization

This executor already performs issue analysis before file localization.

Our pattern still matches `PickFile`.

Without a NAC, the transformation might produce:

➕ *(The original figure is reconstructed here.)*

```mermaid
flowchart LR
    S["Search"] --> A1["AnalyzeIssue<br/>(existing)"] --> A2["NewAnalysis<br/>(redundant duplicate)"] --> P["PickFile"]
    style A2 fill:#ffd6d6,stroke:#c00,stroke-dasharray: 4 4
```

The creator unnecessarily adds another issue analysis operation.

This can increase execution cost, generate redundant context, or introduce conflicting analysis.

We therefore introduce a NAC:

```text
Do not apply R1 if an equivalent IssueAnalysis
operation already precedes the matched
FileLocalization state.
```

Formally, a simplified version is:

$$
\begin{aligned} N_{R_1}(E,l)=\neg\exists a\in S:\quad& \mathit{cap}(a)=\text{IssueAnalysis}\\ &\land\mathit{Precedes}(a,l) \end{aligned}
$$

The exact definition of `Precedes` and equivalence matters. In a branching workflow, an existing analysis state on only one incoming path may not be sufficient.

For a stronger rule, we could require the existing analysis to execute on every relevant path to the matched localization state and produce a compatible analysis report.

➕ **Why "precedes on every path" matters.** In the executor below, analysis precedes PickFile on only one path. A naive NAC ("some IssueAnalysis precedes PickFile") would block $R_1$, yet issues routed through FastPath never get analysed. The all-paths version is a **dominance** condition, which Step 6 (C6) treats formally.

```mermaid
flowchart LR
    S["Search"] --> A["AnalyzeIssue"] --> P["PickFile"]
    S --> Q["FastPath"] --> P
    style Q fill:#fff3cd
```

#### Pattern versus NAC

| Condition                      | Question                                         |
| ------------------------------ | ------------------------------------------------ |
| Positive pattern               | Does the executor contain FileLocalization?      |
| Negative application condition | Is an equivalent preceding IssueAnalysis absent? |

Both must be satisfied.

#### Interactive example: test negative application conditions

> 🖱️ **Original figure/widget content:** Source executor · Issue analysis is missing · Issue analysis already precedes localization · Issue analysis occurs after localization · Enforce negative application condition · Before · Search · PickFile · After · Search · NewAnalysis · PickFile · **Transformation not blocked by NAC**

No equivalent preceding analysis exists.

Try disabling the NAC when issue analysis is already present.

You will see why negative application conditions are essential for controlling harness growth.

➕ **The NAC widget in a table**

| Source executor | NAC enforced | Result |
| --- | --- | --- |
| Issue analysis missing | Yes | Applied: Search → NewAnalysis → PickFile |
| Issue analysis missing | No | Applied (same result) |
| Issue analysis already precedes localization | Yes | **Blocked**: equivalent analysis exists |
| Issue analysis already precedes localization | No | Applied: **duplicate analysis** (extra cost, conflicting reports) |
| Issue analysis occurs *after* localization | Yes | Applied: the existing analysis does not precede the target, so the NAC does not block |
| Issue analysis occurs after localization | No | Applied |

Row 5 shows a subtle point: the NAC is about *preceding* analysis. The resulting executor has two analysis states, one of them useless, so a separate maintenance step (or a NAC variant) might remove or move the late one.

## 5.7. Component 3 — Guards

Pattern matching and NACs examine the structure of the executor.

However, just because a transformation can be structurally applied does not mean it should be applied in the current situation.

Imagine that our executor has no IssueAnalysis capability, but its current failure is caused by malformed patches rather than incorrect file localization.

Introducing issue analysis might not solve the relevant problem.

We need a condition that examines the current task and diagnostic context.

We call this an **applicability guard**.

For example:

```text
Apply R1 when:

    diagnosed_failure = WrongFileLocalization

    AND

    the reported symptom may involve
    an underlying shared component.
```

Formally:

$$
g_{R_1}(x)= \begin{cases} \text{true},&\text{if the context is relevant}\\ \text{false},&\text{otherwise} \end{cases}
$$

Where $x$ represents the available task and diagnostic context.

#### Three different applicability checks

The three checks answer different questions:

| Mechanism | Examines                    | Example                                              |
| --------- | --------------------------- | ---------------------------------------------------- |
| Pattern   | Required model structure    | FileLocalization exists                              |
| NAC       | Forbidden model structure   | Equivalent IssueAnalysis does not already precede it |
| Guard     | Task and diagnostic context | Current failure concerns localization                |

#### Do not confuse transformation guards with transition guards

Both use the word *guard*, but they operate at different levels.

|                | Transformation guard                | Transition guard                   |
| -------------- | ----------------------------------- | ---------------------------------- |
| Evaluated when | Considering a harness modification  | Executing the harness              |
| Operates on    | Adaptation context                  | Runtime store                      |
| Controls       | Whether a rule can modify the model | Which state executes next          |
| Example        | WrongFileLocalization diagnosed     | patch_invalid AND budget_available |

A transformation guard determines whether we should modify the workflow.

A transition guard determines how an existing workflow executes.

This distinction will become particularly important when we study adaptive evolution.

➕ **Two levels, two guards**

```mermaid
flowchart TB
    subgraph Evolution["Harness evolution (creator time)"]
        TG{"Transformation guard<br/>WrongFileLocalization diagnosed?"} -->|yes| MOD["Modify the model E0 → E1"]
    end
    subgraph Runtime["Harness execution (task time)"]
        V["Validate"] -->|"transition guard:<br/>patch_invalid ∧ budget_available"| W["WritePatch"]
    end
    MOD -.produces the workflow that.-> Runtime
```

#### Interactive applicability evaluator

#### Can transformation R₁ be applied?

> 🖱️ **Original figure/widget content:** Executor contains FileLocalization · Equivalent IssueAnalysis already precedes it · Diagnosed failureWrongFileLocalization · Positive pattern · Pass · Negative application condition · Pass · Applicability guard · Pass · **Applicable**

All three applicability conditions hold in this simplified example.

Importantly, a guard is not proof that a transformation will improve performance. It only expresses a condition under which trying that transformation is justified.

## 5.8. Component 4 — Transformation actions

Once a rule is applicable, the transformation engine can perform its actions.

These actions explicitly specify how the source model changes.

For our running example, the creator wants to insert `AnalyzeIssue` between `Search` and `PickFile`.

Initially, we have:

$$
\text{Search}\rightarrow\text{PickFile}
$$

The desired result is:

$$
\text{Search}\rightarrow \text{AnalyzeIssue}\rightarrow \text{PickFile}
$$

But what does this mean at the model level?

It means that we must create and delete specific model elements.

#### Action 1 — Create a new state

Create a state $a$ with the IssueAnalysis capability.

$$
S'=S\cup\{a\}
$$

$$
\mathit{cap}(a)=\text{IssueAnalysis}
$$

#### Action 2 — Remove the original transition

Remove the transition connecting `Search` to `PickFile`.

$$
T'=T\setminus \{(\text{Search},\text{true},\text{PickFile})\}
$$

#### Action 3 — Create replacement transitions

Add:

$$
(\text{Search},\text{true},a)
$$

And:

$$
(a,\text{true},\text{PickFile})
$$

#### Action 4 — Configure the new state

Assign its instruction, parameters, tool access, and any required data bindings.

For example:

```text
Analyze the reported issue, inspect relevant
function dependencies, and identify potential
root causes before file selection.
```

If the target localization state already supports an optional analysis input, the newly produced report becomes available to its implementation.

Otherwise, a compatible data binding or a permitted configuration change may also be necessary.

#### Interactive graph transformation

#### Execute the transformation

4 / 5

**Connect AnalyzeIssue to PickFile**

The second replacement transition completes the insertion.

> 🖱️ **Original figure/widget content:** Local states · **3** · Local transitions · **2** · PreviousNext action

Intermediate states are shown for teaching. The transformation should be atomic with respect to the deployed executor: an incomplete intermediate model is not deployed.

This is the actual meaning of a model transformation.

➕ **The five-step graph transformation widget, step by step** (the widget was captured at step 4/5)

| Step | Action | Local states (Search, PickFile, new) | Local transitions |
| --- | --- | --- | --- |
| 0 | Start | 2 (Search, PickFile) | 1 (Search → PickFile) |
| 1 | Create AnalyzeIssue | 3 | 1 |
| 2 | Remove Search → PickFile | 3 | 0 |
| 3 | Add Search → AnalyzeIssue | 3 | 1 |
| 4 | **Add AnalyzeIssue → PickFile** | **3** | **2** |
| 5 | Configure instruction, tools, bindings | 3 | 2 |

Steps 1–3 are invalid intermediate models: after step 2, PickFile is unreachable. This is why the original insists the transformation is **atomic** with respect to the deployed executor.

We are not merely asking the LLM to produce another diagram. We are creating, deleting, and reconnecting typed model elements according to controlled operations.

## 5.9. Understanding graph transformation: LHS, RHS, and NAC

In traditional graph transformation approaches such as Henshin, transformation rules are often expressed using a left-hand side and a right-hand side.

- **LHS (Left-Hand Side):** The graph structure that must be matched before transformation.
- **RHS (Right-Hand Side):** The graph structure that should exist after transformation.
- **NAC:** A graph pattern that must not be present for the rule to apply.

Our insertion transformation can be represented as follows.

➕ *(Reconstruction of the LHS/RHS figure.)*

```mermaid
flowchart LR
    subgraph LHS["LHS (must match)"]
        p1["p : State"] -->|"e : Transition (deleted)"| l1["l : State<br/>cap = FileLocalization"]
    end
    subgraph RHS["RHS (after rewriting)"]
        p2["p (preserved)"] -->|"new"| a2["a : State (created)<br/>cap = IssueAnalysis"] -->|"new"| l2["l (preserved)"]
    end
    LHS ==> RHS
    style a2 fill:#d6f5d6,stroke:#090
```

| Element | In LHS | In RHS | Effect |
| --- | --- | --- | --- |
| $p$ (Search), $l$ (PickFile) | ✓ | ✓ | Preserved |
| Edge $p \to l$ | ✓ | – | Deleted |
| State $a$, edges $p \to a$, $a \to l$ | – | ✓ | Created |

> 🖱️ **Original figure/widget content:** Preserved · Created · Deleted

**NAC:** An equivalent IssueAnalysis state already occurs in the required position before $l$.

In this representation:

- Elements shared between the LHS and RHS are preserved.
- Elements appearing only in the LHS are deleted.
- Elements appearing only in the RHS are created.

Our manuscript uses explicit patterns and action sequences. These can express the same kinds of graph rewrites without necessarily requiring a particular graph transformation engine.

#### Relevant MDE technologies

| Technology  | How it relates to our research                                                                  |
| ----------- | ----------------------------------------------------------------------------------------------- |
| Henshin     | Rule-based graph transformation over EMF models, including patterns and application conditions. |
| ATL         | Declarative and imperative model-to-model transformation language.                              |
| QVT         | OMG family of languages for model transformation.                                               |
| Epsilon ETL | Rule-based transformation between models.                                                       |
| PyEcore     | Python-based infrastructure for representing and manipulating Ecore models.                     |

For our research, a restricted Python transformation engine operating over typed models is a reasonable design choice.

The contribution is not inventing graph transformation. It is using disciplined model transformations to represent, execute, preserve, and evolve the improvement knowledge of AI creators.

## 5.10. Component 5 — Postconditions

After applying a transformation, we need to verify that it actually produced the intended structural effect.

This is the purpose of postconditions.

For $R_1$, we might require:

```text
After applying the transformation:

1. A new IssueAnalysis state exists.
2. The original FileLocalization state still exists.
3. IssueAnalysis executes before the target
   FileLocalization state on every relevant path.
4. The new operation produces a compatible analysis slot.
5. The original workflow remains connected.
```

Formally, a simplified postcondition is:

$$
Q_{R_1}(E,E')= \mathit{ExistsAnalysis}(E') \land \mathit{Precedes}(a,l) \land \mathit{Preserved}(l)
$$

Postconditions are important because an incorrectly implemented transformation could perform the wrong modification.

For example:

> 🖱️ **Original figure/widget content:** Correct result · Search · AnalyzeIssue · PickFile · ReadContext · Postcondition satisfied · Incorrect result · Search · PickFile · AnalyzeIssue · ReadContext · Postcondition violated

Both workflows may satisfy basic metamodel conformance.

Both may have valid data dependencies.

However, the second workflow violates the transformation's intended postcondition because issue analysis occurs after file localization.

This illustrates the distinction between **metamodel conformance and transformation-specific correctness**.

➕ **Three levels of "correct"**

| Check | Correct result (Search → AnalyzeIssue → PickFile) | Incorrect result (Search → PickFile → AnalyzeIssue) |
| --- | --- | --- |
| Metamodel conformance ($E' \models MM_E$) | ✅ | ✅ |
| Data flow (inputs available) | ✅ | ✅ (AnalyzeIssue still gets issue and search results) |
| Transformation postcondition $Q_{R_1}$ | ✅ | ❌ (analysis after localization) |
| Useful behaviour | To be measured | Almost certainly useless |

## 5.11. Component 6 — Invariants

An invariant is a property that must remain satisfied across transformations.

For example, introducing IssueAnalysis should not accidentally remove the executor's initial state, introduce an unreachable state, or create an unbounded loop.

Invariants can exist at different levels.

| Scope                   | Example                                                    |
| ----------------------- | ---------------------------------------------------------- |
| Metamodel invariant     | Every transition references existing states.               |
| Data-flow invariant     | Every required input is available before a state executes. |
| Execution invariant     | Iteration is constrained by an enforced budget.            |
| Rule-specific invariant | Existing patch validation requirements remain preserved.   |
| Behavioural constraint  | Execution cost remains within the permitted bound.         |

The first several properties can potentially be checked statically.

The last requires resource measurement or runtime enforcement, depending on how the bound is defined.

We therefore distinguish:

$$
I_R^{\mathrm{static}}
$$

From:

$$
I_R^{\mathrm{behavioural}}
$$

A static invariant can be checked against the model structure without solving domain tasks.

A behavioural constraint may require executing the candidate executor.

#### Preconditions, postconditions, and invariants

| Concept             | When checked              | Example                                            |
| ------------------- | ------------------------- | -------------------------------------------------- |
| Pattern, NAC, guard | Before application        | Target localization exists and analysis is missing |
| Postcondition       | After application         | Analysis precedes localization                     |
| Invariant           | Across the transformation | Required workflow properties remain satisfied      |

In the next lesson, we will study these structural constraints in much greater depth.

## 5.12. Component 7 — Failure types

The final component connects transformation rules to the problems they are intended to address.

For example:

```yaml
R1: IntroduceIssueAnalysis

Addresses:
    WrongFileLocalization
```

This allows the creator to search its rule library based on the problems diagnosed from execution evidence.

Suppose the creator contains the following rules.

| Rule                         | Intended failure type       |
| ---------------------------- | --------------------------- |
| IntroduceIssueAnalysis       | WrongFileLocalization       |
| IntroduceElementLocalization | WrongFunctionLocalization   |
| IntroducePatchValidation     | InvalidPatch                |
| IntroduceBoundedRetry        | UnresolvedValidationFailure |
| ReduceRetrievedContext       | ExcessiveContext            |

The creator receives a diagnosed failure and identifies potentially relevant transformations.

However, associating a rule with a failure type does not prove that the rule resolves that failure.

It is a mechanism for narrowing the search space.

Several rules may address the same diagnosed failure, and the creator may evaluate competing alternatives.

## 5.13. Putting everything together: our complete rule R₁

Now we can express the entire transformation rule in a structured representation.

The following YAML is an illustrative rule language for our approach.

```text
id: IntroduceIssueAnalysis

generic_rule: InsertWorkflowStep

status: proposed

pattern:
  variable: l
  type: State
  capability: FileLocalization

negative_application_conditions:
  - type: EquivalentPrecedingCapability
    capability: IssueAnalysis
    target: l

guard:
  diagnosed_failure: WrongFileLocalization

actions:
  - operation: CreateState
    variable: a
    capability: IssueAnalysis

  - operation: InsertBefore
    new_state: a
    target: l

  - operation: SetInstruction
    target: a
    instruction: >
      Investigate the reported behaviour,
      inspect relevant function dependencies,
      and identify potential root causes
      before file localization.

postconditions:
  - type: StateExists
    state: a

  - type: StatePreserved
    state: l

  - type: PrecedesOnAllRelevantPaths
    source: a
    target: l

invariants:
  - ExecutorMetamodelConformance
  - RequiredInputAvailability
  - PreserveValidationRequirements

addresses:
  - WrongFileLocalization
```

This representation can be generated, parsed, and inspected programmatically.

The operation `InsertBefore` is a trusted transformation primitive whose implementation performs the appropriate graph rewiring.

The creator cannot invent an arbitrary Python function and execute it as part of this rule.

#### Where does the rule come from?

Initially, $C_0$ may only contain the generic `InsertWorkflowStep` transformation.

Based on execution evidence, its LLM proposes the bindings:

```yaml
generic_rule: InsertWorkflowStep

bindings:
  new_capability: IssueAnalysis
  target_capability: FileLocalization
  position: BEFORE
```

The transformation engine resolves these bindings using the predefined rule template.

Once the resulting transformation application is validated, a later creator-level transformation can store it as reusable improvement knowledge.

That later process is called **reification**, and we will study it when we reach higher-order transformations.

## 5.14. Complete concrete transformation: E₀ to E₁

We are now ready to perform the complete transformation using a simplified representation of the executor.

The following code is a teaching implementation of the model transformation mechanism, not a verified extract from your existing repository.

#### Step A — Define the source executor model

```python
E0 = {
    "id": "E0",
    "initial_state": "Intake",
    "final_states": ["Deliver"],
    "states": [
        {
            "id": "Intake",
            "capability": "Intake"
        },
        {
            "id": "Search",
            "capability": "CodeSearch"
        },
        {
            "id": "PickFile",
            "capability": "FileLocalization"
        },
        {
            "id": "ReadContext",
            "capability": "ContextRetrieval"
        },
        {
            "id": "WritePatch",
            "capability": "PatchGeneration"
        },
        {
            "id": "Deliver",
            "capability": "Deliver"
        }
    ],
    "transitions": [
        {"source": "Intake", "target": "Search"},
    # ... [code truncated in the original lesson export]
```

This is our source model.

For simplicity, we are representing transitions as unconditional and using dictionaries instead of PyEcore objects. The conceptual transformation is the same.

#### Step B — Define a specific rule

```python
R1 = {
    "id": "IntroduceIssueAnalysis",
    "new_capability": "IssueAnalysis",
    "target_capability": "FileLocalization",
    "new_state_id": "AnalyzeIssue",
    "failure_type": "WrongFileLocalization",
    "instruction": (
        "Investigate the reported symptom and "
        "identify potential underlying causes."
    )}
```

#### Step C — Find matching states

```python
def find_matches(model, rule):
    return [
        state
        for state in model["states"]
        if state["capability"] ==
           rule["target_capability"]
    ]
```

Execute the matcher:

```text
matches = find_matches(E0, R1)print(matches)
```

Expected output:

```python
[
    {
        "id": "PickFile",
        "capability": "FileLocalization"
    }]
```

We have found the target based on its capability.

#### Step D — Evaluate the NAC

For this teaching implementation, we restrict the insertion primitive to a target state with exactly one unconditional incoming transition. This makes the rewiring and NAC easy to understand.

```python
def satisfies_nac(model, rule, target):
    states_by_id = {
        state["id"]: state
        for state in model["states"]
    }
    incoming = [
        transition
        for transition in model["transitions"]
        if transition["target"] == target["id"]
    ]
    for transition in incoming:
        predecessor = states_by_id[
            transition["source"]
        ]
        if predecessor["capability"] == \
                rule["new_capability"]:
            return False
    return True
```

For $E_0$:

```text
target = matches[0]print(satisfies_nac(E0, R1, target))
```

Expected output:

```text
True
```

The predecessor of `PickFile` is `Search`, not `AnalyzeIssue`.

This simple NAC checks immediate predecessors. A production implementation should account for equivalent analysis occurring earlier on all relevant paths.

#### Step E — Evaluate the applicability guard

```python
def satisfies_guard(rule, evidence):
    return (
        evidence["failure_type"]
        == rule["failure_type"]
    )
```

Our execution evidence might contain:

```python
evidence = {
    "failure_type": "WrongFileLocalization",
    "selected_file": "api.py",
    "test_parse_date": "PASS",
    "test_from_parts": "FAIL"}
```

Then:

```text
print(satisfies_guard(R1, evidence))
```

Expected output:

```text
True
```

Notice that the failure type is a diagnostic hypothesis supplied to the transformation process.

The transformation engine does not need to independently solve the original software defect.

#### Step F — Implement the generic transformation primitive

```python
from copy import deepcopy
def insert_before(model, target_id, new_state):
    candidate = deepcopy(model)
    existing_ids = {
        state["id"]
        for state in candidate["states"]
    }
    if new_state["id"] in existing_ids:
        raise ValueError(
            "State identifier already exists"
        )
    incoming = [
        transition
        for transition in candidate["transitions"]
        if transition["target"] == target_id
    ]
    # This simplified primitive supports a
    # single unconditional incoming transition.
    if len(incoming) != 1:
        raise ValueError(
            "Unsupported incoming transition structure"
        )
    old_transition = incoming[0]
    if old_transition.get("guard", "true") != "true":
    # ... [code truncated in the original lesson export]
```

The use of `deepcopy` is important.

We modify a candidate copy rather than directly modifying the deployed executor.

If a later check fails, we can discard the candidate and retain the original model.

#### Step G — Check the transformation-specific postcondition

```python
def check_postcondition(original, candidate,
                        target_id, new_state_id):
    original_ids = {
        state["id"]
        for state in original["states"]
    }
    candidate_ids = {
        state["id"]
        for state in candidate["states"]
    }
    # All original states must be preserved.
    if not original_ids.issubset(candidate_ids):
        return False
    # The new state must exist.
    if new_state_id not in candidate_ids:
        return False
    # The target must still exist.
    if target_id not in candidate_ids:
        return False
    incoming = [
        transition
        for transition in candidate["transitions"]
        if transition["target"] == target_id
    ]
    # All incoming edges to the target must
    # now originate from the inserted state.
    return (
        len(incoming) == 1
        and incoming[0]["source"] == new_state_id
    # ... [code truncated in the original lesson export]
```

For our simple linear workflow, this ensures that the inserted state directly precedes the target.

For general workflows with branching and loops, stronger path-based checks would be needed.

#### Step H — Apply the specific rule

```python
def apply_rule(model, rule, evidence):
    matches = find_matches(model, rule)
    if not satisfies_guard(rule, evidence):
        return None
    for target in matches:
        if not satisfies_nac(model, rule, target):
            continue
        new_state = {
            "id": rule["new_state_id"],
            "capability": rule["new_capability"],
            "instruction": rule["instruction"]
        }
        candidate = insert_before(
            model,
            target["id"],
            new_state
        )
        if not check_postcondition(
            model,
            candidate,
            target["id"],
            new_state["id"]
        ):
            continue
        return candidate
    return None
```

Now we execute the transformation:

```text
candidate = apply_rule(E0, R1, evidence)if candidate is not None:    candidate["id"] = "E1_candidate"
```

At this point, we have created a candidate target model.

We have not yet committed it as the new executor.

It still requires complete metamodel validation and behavioural acceptance.

➕ **Consolidated, runnable version of Steps A–H.** Steps A, F, G and H were truncated in the lesson export. The version below fills the gaps consistently with the shown fragments. It was executed as written.

```python
from copy import deepcopy

E0 = {
    "id": "E0", "initial_state": "Intake", "final_states": ["Deliver"],
    "states": [{"id": s, "capability": c} for s, c in [
        ("Intake", "Intake"), ("Search", "CodeSearch"), ("PickFile", "FileLocalization"),
        ("ReadContext", "ContextRetrieval"), ("WritePatch", "PatchGeneration"), ("Deliver", "Deliver")]],
    "transitions": [{"source": a, "target": b} for a, b in [
        ("Intake", "Search"), ("Search", "PickFile"), ("PickFile", "ReadContext"),
        ("ReadContext", "WritePatch"), ("WritePatch", "Deliver")]],
}
R1 = {"id": "IntroduceIssueAnalysis", "new_capability": "IssueAnalysis",
      "target_capability": "FileLocalization", "new_state_id": "AnalyzeIssue",
      "failure_type": "WrongFileLocalization",
      "instruction": "Investigate the reported symptom and identify potential underlying causes."}

def find_matches(model, rule):
    return [s for s in model["states"] if s["capability"] == rule["target_capability"]]

def satisfies_nac(model, rule, target):
    by_id = {s["id"]: s for s in model["states"]}
    incoming = [t for t in model["transitions"] if t["target"] == target["id"]]
    return all(by_id[t["source"]]["capability"] != rule["new_capability"] for t in incoming)

def satisfies_guard(rule, evidence):
    return evidence["failure_type"] == rule["failure_type"]

def insert_before(model, target_id, new_state):
    candidate = deepcopy(model)
    if new_state["id"] in {s["id"] for s in candidate["states"]}:
        raise ValueError("State identifier already exists")
    incoming = [t for t in candidate["transitions"] if t["target"] == target_id]
    if len(incoming) != 1 or incoming[0].get("guard", "true") != "true":
        raise ValueError("Unsupported incoming transition structure")
    old = incoming[0]
    candidate["states"].append(new_state)
    candidate["transitions"].remove(old)
    candidate["transitions"] += [{"source": old["source"], "target": new_state["id"]},
                                 {"source": new_state["id"], "target": target_id}]
    return candidate

def check_postcondition(original, candidate, target_id, new_state_id):
    o = {s["id"] for s in original["states"]}
    c = {s["id"] for s in candidate["states"]}
    if not o <= c or new_state_id not in c or target_id not in c:
        return False
    incoming = [t for t in candidate["transitions"] if t["target"] == target_id]
    return len(incoming) == 1 and incoming[0]["source"] == new_state_id

def apply_rule(model, rule, evidence):
    if not satisfies_guard(rule, evidence):
        return None
    for target in find_matches(model, rule):
        if not satisfies_nac(model, rule, target):
            continue
        new_state = {"id": rule["new_state_id"], "capability": rule["new_capability"],
                     "instruction": rule["instruction"]}
        candidate = insert_before(model, target["id"], new_state)
        if check_postcondition(model, candidate, target["id"], new_state["id"]):
            return candidate
    return None

evidence = {"failure_type": "WrongFileLocalization", "selected_file": "api.py",
            "test_parse_date": "PASS", "test_from_parts": "FAIL"}
E1 = apply_rule(E0, R1, evidence)
E1["id"] = "E1_candidate"
print([t["source"] + "->" + t["target"] for t in E1["transitions"]])
print(apply_rule(E1, R1, evidence))                          # NAC blocks a second insertion
print(apply_rule(E0, R1, {"failure_type": "InvalidPatch"}))  # guard blocks
print(len(E0["states"]), len(E1["states"]))                  # E0 untouched
```

Output:

```text
['Intake->Search', 'PickFile->ReadContext', 'ReadContext->WritePatch', 'WritePatch->Deliver', 'Search->AnalyzeIssue', 'AnalyzeIssue->PickFile']
None
None
6 7
```

Line 2 shows the NAC blocking a second insertion. Line 3 shows the guard blocking the rule for an `InvalidPatch` diagnosis. Line 4 shows that $E_0$ was not modified, because of `deepcopy`.

## 5.15. What exactly changed in the model?

Let's compare the source model and target model.

### Transformation result

> 🖱️ **Original figure/widget content:** WorkflowModel changesSummary · Source E₀ · Intake · Search · No state · PickFile · ReadContext · WritePatch · Deliver · Candidate E₁ · Intake · Search · AnalyzeIssue · PickFile · ReadContext · WritePatch · Deliver

At the mathematical level, the difference can be represented as:

$$
S_1=S_0\cup\{a\}
$$

And:

$$
\begin{aligned} T_1={}&T_0 \setminus\{(p,\text{true},l)\}\\ &\cup\{(p,\text{true},a), (a,\text{true},l)\} \end{aligned}
$$

Where:

$$
\begin{aligned} p&=\text{Search}\\ l&=\text{PickFile}\\ a&=\text{AnalyzeIssue} \end{aligned}
$$

This is a precise description of the structural change introduced by the transformation.

➕ **The same change as a model diff**

| Set | $E_0$ | $E_1$ | Change |
| --- | --- | --- | --- |
| $S$ | 6 states | 7 states | $+\{a\}$ = AnalyzeIssue |
| $T$ | 5 transitions | 6 transitions | $-(p,\text{true},l)$; $+(p,\text{true},a)$, $+(a,\text{true},l)$ |
| $\mathit{cap}$ | – | – | $+\,a \mapsto \text{IssueAnalysis}$ |
| $\Theta$ | – | – | $+$ instruction for $a$ |
| $s_0$, $F$, $U$, $B_E$ | unchanged | unchanged | – |

## 5.16. What happens when we use PyEcore instead?

Recall that in Step 4, we defined Ecore classes such as `Executor`, `State`, `Transition`, and `Capability`.

Instead of modifying Python dictionaries, the transformation engine can directly manipulate instances of those metaclasses.

Conceptually:

```python
# Find the localization state.
target = next(
    state
    for state in executor.states
    if state.capability.name == "FileLocalization")
# Find its incoming transition.
old_transition = next(
    transition
    for transition in executor.transitions
    if transition.target == target)
predecessor = old_transition.source
```

We then create a new model element.

```python
new_state = State()
new_state.name = "AnalyzeIssue"
new_state.capability = issue_analysis_capability
new_state.prompt = (
    "Investigate possible root causes "
    "before selecting a source file.")
```

And update the candidate executor model.

```python
executor.states.append(new_state)
executor.transitions.remove(old_transition)
executor.transitions.append(
    connect(predecessor, new_state))
executor.transitions.append(
    connect(new_state, target))
```

This abbreviated example assumes that the necessary cloning, capability lookup, applicability checks, and validation have already been arranged.

We are manipulating Ecore model objects and references rather than modifying the agent's generated executable source code.

After successful transformation, the model interpreter or LangGraph generator can execute the modified harness.

## 5.17. Applicability, validity, and acceptance are different

This is probably the most important theoretical point in today's lesson.

Suppose a rule satisfies the pattern, NAC, and guard.

Does this mean the rule is valid?

Not necessarily.

Suppose the resulting model also conforms to the metamodel.

Does this mean it improves the executor?

Again, not necessarily.

Our approach therefore distinguishes three levels.

1

**Applicability**

Can the rule be applied in this context?

Pattern matching, negative application conditions, and guards.

2

**Structural validity**

Did the rule produce a structurally acceptable model?

Postconditions, static invariants, and metamodel conformance.

3

**Behavioural acceptance**

Does the modified executor provide sufficient benefit?

Task performance, regression tolerance, and resource bounds.

**Commit the new executor E₁**

#### Formal definition of applicability

$$
\begin{aligned} \mathit{Applicable}(R,E,m,x) ={}&\mathit{Match}(P_R,E,m)\\ &\land\mathit{SatisfyNAC}(N_R,E,m)\\ &\land g_R(x) \end{aligned}
$$

#### Formal definition of structural validity

After applying the rule:

$$
E'=\mathit{Apply}(R,E,m)
$$

We require:

$$
\begin{aligned} \mathit{Valid}(R,E,E') ={}&(E'\models MM_E)\\ &\land Q_R(E,E')\\ &\land I_R^{\mathrm{static}}(E,E') \end{aligned}
$$

#### Formal definition of acceptance

Finally:

$$
\mathit{Acc}_{\Omega}(E',E)
$$

Evaluates whether the candidate satisfies our behavioural contract.

Only when the applicable checks pass do we commit the candidate as a new executor version.

➕ **The three gates as a funnel**

```mermaid
flowchart TD
    P["Proposed (rule, match, context)"] --> G1{"1 · Applicable?<br/>Match ∧ NAC ∧ guard"}
    G1 -->|no| R1["Not applied<br/>(no candidate built)"]
    G1 -->|yes| G2{"2 · Valid?<br/>E′ ⊨ MM_E ∧ Q_R ∧ I_R(static)"}
    G2 -->|no| R2["Rejected statically<br/>(no LLM/benchmark cost)"]
    G2 -->|yes| G3{"3 · Accepted?<br/>Acc_Ω(E′, E)"}
    G3 -->|no| R3["Rejected after evaluation"]
    G3 -->|yes| OK["Commit E₁ and record TA₁"]
```

We will study the behavioural contract in Step 8.

## 5.18. Why might a valid transformation still be rejected?

Imagine that the creator proposes three candidate transformations.

| Candidate | Modification                          | Applicability   | Structural validity               |
| --------- | ------------------------------------- | --------------- | --------------------------------- |
| A         | Insert IssueAnalysis before Search    | Depends on rule | Fails required input availability |
| B         | Insert IssueAnalysis before PickFile  | Pass            | Pass                              |
| C         | Increase the number of selected files | Pass            | Pass                              |

Candidate A is rejected before execution because IssueAnalysis requires search results that are not yet available.

Candidates B and C are structurally valid and can be evaluated.

Suppose we obtain the following hypothetical development results:

#### Candidate evaluation

> 🖱️ **Original figure/widget content:** Original E₀ · **30%** · Candidate B: IssueAnalysis · **45%** · Candidate C: More files · **34%** · **Candidate A**

Rejected without executing development tasks.

**Candidate B**

Highest development score; selected if all contract conditions hold.

**Candidate C**

May be acceptable but is not the highest-scoring candidate.

Illustrative scores, not experimental results.

Notice that static checking can save expensive LLM calls and benchmark executions by eliminating structurally invalid candidates first.

This is one of the potential efficiency benefits we should evaluate in our research.

🧪 **Worked example.** If each candidate costs 100 development task executions, evaluating A, B and C naively costs 300 runs. Static rejection of A saves 100 runs (33%) before any LLM call. Among the evaluated candidates, B (+15 pp) beats C (+4 pp), so B is selected *if* it also satisfies the rest of the behavioural contract.

## 5.19. Transformation rule versus transformation application (TA)

We must now distinguish two concepts that are frequently used throughout our manuscript.

A **transformation rule** describes a reusable modification.

A **transformation application** records a particular execution of that rule on a particular model.

For example:

$$
R_1=\text{IntroduceIssueAnalysis}
$$

We apply $R_1$ to executor $E_0$.

$$
E_0\xrightarrow{\mathrm{TA}_1}E_1
$$

Later, we apply exactly the same rule to a payment-processing executor.

$$
\widetilde{E}_0 \xrightarrow{\mathrm{TA}_7} \widetilde{E}_1
$$

These are two different transformation applications of the same reusable rule.

The relationship is similar to a function definition and its invocations.

| Transformation rule           | Transformation application          |
| ----------------------------- | ----------------------------------- |
| Reusable specification        | Concrete execution record           |
| Defines possible modification | Records actual modification         |
| Contains pattern variables    | Contains actual matched elements    |
| May be used repeatedly        | Identifies a particular application |
| Part of creator knowledge     | Part of evolution provenance        |

For our running example, the TA record might look like this:

```yaml
transformation_application: TA1

rule: IntroduceIssueAnalysis

creator: C0

source_executor: E0

target_executor: E1

match:
  l: PickFile

created_states:
  - AnalyzeIssue

deleted_transitions:
  - Search -> PickFile

created_transitions:
  - Search -> AnalyzeIssue
  - AnalyzeIssue -> PickFile

checks:
  pattern: PASS
  nac: PASS
  guard: PASS
  postconditions: PASS
  conformance: PASS

evaluation:
  original_resolve_rate: 0.30
  candidate_resolve_rate: 0.45
  contract: PASS

status: validated
```

The evaluation values are illustrative.

Why do we retain this record?

Because several generations later, we may need to determine which transformation introduced `AnalyzeIssue`, why it was introduced, what evidence justified it, and whether other transformations depend on it.

This motivates our provenance mechanism, which we will study in Step 13.

➕ *Editorial note:* in the lessons actually delivered, provenance and cross-generation rollback are taught in **Step 12** (Step 13 became "Trust boundaries"). The original roadmap numbering is kept in the text above.

## 5.20. How this addresses the original RHI challenges

We can now begin connecting our technical solution to the research problems identified in Step 3.

| RHI challenge                                 | Model transformation mechanism              |
| --------------------------------------------- | ------------------------------------------- |
| Improvements must be rediscovered             | Reusable specific rules                     |
| Improvements do not transfer                  | Capability-based patterns                   |
| New modifications introduce structural errors | Metamodel constraints and static invariants |
| Existing functionality is duplicated          | Negative application conditions             |
| Rules are applied in unsuitable contexts      | Applicability guards                        |
| Changes have unintended structural effects    | Postconditions                              |
| Harmful modifications cannot be traced        | Transformation application records          |
| Unrestricted harness rewriting                | Controlled transformation primitives        |

These mechanisms do not guarantee that the creator becomes a better improver.

However, they provide an explicit representation of improvement knowledge that we can later preserve, evaluate, generalize, specialize, and transform.

That is the foundation needed for recursive harness engineering.

## 5.21. The complete executor evolution process

To consolidate everything we learned today, use the following interactive simulation of a creator proposing a transformation.

### MD-RHE transformation simulator

> 🖱️ **Original figure/widget content:** Diagnosed failureWrongFileLocalizationProposed transformation · Insert IssueAnalysis before PickFile · Insert IssueAnalysis before Search · Increase candidate file count · Equivalent preceding IssueAnalysis already exists · Hypothetical overall quality gain · **+15 pp** · Worst task-specific regression · **−4 pp**

Evaluate transformationThis is a simplified teaching simulation. Unmodelled checks, including tool availability, remaining budgets, and other contract conditions, are assumed satisfied.

Try these four experiments:

1. Insert IssueAnalysis before Search.
2. Insert IssueAnalysis before PickFile when equivalent analysis already exists.
3. Propose a valid transformation but set its performance gain to one percentage point.
4. Propose a valid transformation with a large gain but a regression of 15 percentage points.

Observe that the four situations lead to rejection at different stages.

➕ **The four simulator experiments and where each one stops**

| Experiment | Stage that rejects | Reason |
| --- | --- | --- |
| Insert IssueAnalysis before Search | 2 · Structural validity | `search_results` not available (data flow) |
| Insert before PickFile when analysis exists | 1 · Applicability | NAC blocks the redundant insertion |
| Valid transformation, +1 pp gain | 3 · Behavioural acceptance | Below the minimum gain δ = 2 pp |
| Valid transformation, large gain, −15 pp regression | 3 · Behavioural acceptance | Worst task regression exceeds ε = 10 pp |

This is precisely why our architecture separates applicability, structural validity, and behavioural acceptance.

## Check your understanding

### Step 5 quiz

- 10 questions

**1. What type of model transformation occurs when E₀ becomes E₁ and both conform to the same executor metamodel?**

- Exogenous transformation
- Model-to-text transformation
- Endogenous transformation
- Meta-metamodel transformation

  > ✅ **Correct — explanation (original):** An endogenous transformation operates between models conforming to the same modelling language.

**2. What is the difference between a generic and a specific transformation rule?**

- A generic rule has configurable parameters; a specific rule binds them to concrete values.
- A generic rule can only be applied once.
- A specific rule must modify the metamodel.
- A specific rule cannot be reused.

  > ✅ **Correct — explanation (original):** Generic transformations define parameterized modification mechanisms. Specific transformations instantiate those parameters.

**3. A rule must find FileLocalization but must not introduce redundant IssueAnalysis. Which mechanisms express these requirements?**

- Two transition guards
- Two behavioural contracts
- A postcondition and an execution budget
- A positive pattern and a negative application condition

  > ✅ **Correct — explanation (original):** The pattern identifies required structure, while the NAC forbids an existing equivalent structure.

**4. A rule matches the executor structurally, but the diagnosed failure is InvalidPatch rather than WrongFileLocalization. Which rule component should prevent application?**

- The model-to-code generator
- The applicability guard
- The output slot type
- The transformation application identifier

  > ✅ **Correct — explanation (original):** The guard evaluates whether the current diagnostic context is relevant to the rule.

**5. When inserting AnalyzeIssue between Search and PickFile, which graph modification is required?**

- Create one state and preserve the direct Search → PickFile edge as an unconditional bypass.
- Delete PickFile and replace it with AnalyzeIssue.
- Create one state, remove the original edge, and create two replacement edges.
- Create a new executor metamodel.

  > ✅ **Correct — explanation (original):** The original transition is replaced by two transitions that pass through the inserted state.

**6. A transformation inserts IssueAnalysis after PickFile. The resulting model conforms, but the rule requires analysis before localization. Which check fails?**

- The transformation-specific postcondition
- The underlying LLM configuration
- The Ecore metaclass definition
- The creator capability metric

  > ✅ **Correct — explanation (original):** A conforming model can still violate the intended structural effect of a particular transformation.

**7. A candidate passes applicability checks, postconditions, and metamodel conformance. Is it necessarily accepted?**

- Yes, structural conformance guarantees better performance.
- Yes, if it contains more capabilities.
- No, because all transformations must change the creator.
- No, it must also satisfy the behavioural contract.

  > ✅ **Correct — explanation (original):** Structural validity does not guarantee an empirical performance improvement or acceptable resource consumption.

**8. The same transformation rule is successfully applied to three different executor models. How many rule definitions and transformation application records are involved?**

- Three rule definitions and one application
- One rule definition and three applications
- Three rule definitions and no applications
- One rule definition and one application

  > ✅ **Correct — explanation (original):** A rule is reusable; each concrete application has its own provenance record.

**9. Why does the transformation engine create a candidate copy rather than immediately editing the deployed executor?**

- To prevent matching by capability
- To avoid recording transformation provenance
- To retain the original executor if the modification fails validation
- To modify the underlying LLM

  > ✅ **Correct — explanation (original):** Candidate isolation allows invalid or ineffective modifications to be discarded without damaging the deployed executor.

**10. What does the association between R₁ and WrongFileLocalization establish?**

- R₁ is intended to address that failure type, but its effectiveness still needs evaluation.
- R₁ always resolves the failure.
- R₁ is valid for every possible executor.
- The diagnosis is necessarily causally correct.

  > ✅ **Correct — explanation (original):** Failure associations guide rule selection. They are not guarantees of behavioural success or diagnostic correctness.

**10 / 10 correct**

You understand generic and specific transformations, graph rewriting, pattern matching, NACs, applicability guards, actions, postconditions, invariants, and transformation applications.

Continue to Step 6

### One deeper question before moving on

Consider the following executor model with two possible execution paths.

On Path A, `AnalyzeIssue` produces the `analysis` slot.

On Path B, the workflow bypasses issue analysis.

Both paths eventually reach `PickFile`, which now requires the analysis report.

A simple validator might examine the model and conclude that the `analysis` slot has a producer somewhere in the workflow.

But is that sufficient?

**How can we formally ensure that a required input is available on every possible incoming execution path, rather than merely being produced somewhere in the model?**

This question motivates Step 6, where we will learn structural conformance, graph analysis, definite data availability, OCL-style constraints, and the execution semantics that make our model-driven approach verifiable.

> **Step 5 summary (➕)**
> - A rule has seven parts: pattern, NAC, guard, actions, postconditions, invariants, failure types.
> - Generic rules plus bindings give specific rules. The LLM proposes bindings; trusted primitives perform the edit.
> - Applicability ⇏ validity ⇏ acceptance.
> - A rule is reusable knowledge; a TA is one recorded use of it, and TAs are what provenance and rollback work with.
> - ➕ The deeper question is answered in Step 6 §6.9–6.11: definite (must) data-flow analysis, $IN(s)=\bigcap_{p\in Pred(s)} OUT(p)$.


---

# Step 6 — Structural conformance and execution semantics (first version)

> **Course progress (original header):** Course progressLesson 6 of 15 · Step 1: Agents and harnesses · Step 2: Creator–executor architecture · Step 3: Recursive harness improvement and Phi · Step 4: Executor metamodels · Step 5: Model-to-model transformations · Step 6: Structural conformance and execution semantics

> **About the two Step 6 versions (➕).** The source contains Step 6 twice: a longer first version and a shorter revised version. Both are kept in full. The first version goes deeper into formal detail (fixed points, ranking functions, OCL, guarantees). The revised version adds the architecture placement, guarded-transition priority code, an explicit trust-boundary figure and the link to the motivating RHI study.

> **Step 6 at a glance (➕)**
> - **Question:** can we reject a bad candidate executor *before* paying for LLM calls?
> - **Answer:** six structural conditions C1–C6 checked by deterministic algorithms, plus trusted execution semantics.
> - **Toolbox:** type checking (C1), default transitions (C2), BFS/DFS (C3), must data-flow analysis with fixed points (C4), SCC/ranking functions (C5), dominators and freshness (C6), OCL for declarative constraints.
> - **Limit:** conformance ⇏ behavioural improvement.

In Step 5, we learned how the creator proposes and applies model-to-model transformations to improve an executor's harness.

However, even a seemingly reasonable transformation can produce a defective executor.

Today's fundamental question is:

**How can we determine whether a modified executor is structurally valid and safe to execute before spending expensive LLM calls and computational resources evaluating it?**

This is where formal software engineering techniques, including metamodel conformance, graph analysis, data-flow analysis, and execution semantics, become particularly valuable.

We will retain the six conformance conditions from our manuscript, C1–C6. Where the original conditions are insufficient, I will explain the stronger requirements we should consider for the research. The code and examples are illustrative, not verified extracts from the implementation.

## 6.1. Why do we need structural verification?

Recall our transformation from the previous lesson:

$$
E_0\xrightarrow{\mathrm{TA}_1}E_1
$$

The creator introduced `AnalyzeIssue` before `PickFile`.

> 🖱️ **Original figure/widget content:** Original E₀ · Intake · Search · PickFile · ReadContext · WritePatch · Deliver · Candidate E₁ · Intake · Search · AnalyzeIssue · PickFile · ReadContext · WritePatch · Deliver

The transformation appears reasonable.

But imagine that the creator instead produces one of the following modifications.

| Modification                             | Potential problem                                        |
| ---------------------------------------- | -------------------------------------------------------- |
| Insert an unsupported capability         | The interpreter cannot execute it.                       |
| Delete a necessary transition            | The executor becomes stuck.                              |
| Insert analysis before repository search | Required information is unavailable.                     |
| Introduce an unconditional retry loop    | The executor may never finish without an external limit. |
| Allow delivery after failed validation   | An invalid patch may be submitted.                       |
| Create a disconnected state              | Part of the harness can never execute.                   |

None of these problems necessarily requires executing an LLM to discover.

We can detect them by inspecting the executor model itself, assuming its operations and constraints are represented explicitly.

This is called **static verification**.

#### Static verification versus behavioural evaluation

| Static verification                  | Behavioural evaluation                  |
| ------------------------------------ | --------------------------------------- |
| Inspects the harness model           | Executes the harness on tasks           |
| Checks structural properties         | Measures actual task performance        |
| Generally does not require LLM calls | Usually requires LLM calls              |
| Detects invalid workflows            | Detects ineffective workflows           |
| Performed before task execution      | Performed after structural verification |

Our architecture deliberately performs structural verification first.

```mermaid
flowchart LR
    C["Candidate E′"] --> SV{"Static verification<br/>C1–C6 (ms, no LLM)"}
    SV -->|fail| X["Reject + diagnostic report"]
    SV -->|pass| BE["Behavioural evaluation<br/>(minutes–hours, LLM calls)"]
    BE --> D["Accept / reject (Step 8)"]
```

## 6.2. What is metamodel conformance?

In Step 4, we defined our executor metamodel:

$$
MM_E
$$

And represented an executor as:

$$
E=\langle S,T,s_0,F,cap,\Theta,U,B_E\rangle
$$

An executor conforms to its metamodel when its structure satisfies the modelling language and its associated well-formedness constraints.

We write:

$$
E\models MM_E
$$

However, there are two levels of validity that we must distinguish.

#### Level A — Basic metamodel typing

Ecore allows us to specify constraints such as:

- A transition must reference State objects.
- A state must reference a Capability.
- A budget must contain integer values.
- An executor contains workflow states and transitions.

#### Level B — Additional well-formedness constraints

Ecore declarations alone are insufficient to ensure that:

- Every state is reachable.
- Required information is available before use.
- Every loop is appropriately bounded.
- Successful delivery requires validation.

These properties require additional analysis.

Our research therefore uses six principal conformance conditions.

## 6.3. The six conformance conditions: C1–C6

**C1 — Structural validity and typing**

Are all model elements correctly defined?

**C2 — Control-flow completeness**

Does every nonterminal state have a default continuation?

**C3 — Graph reachability**

Can every state be reached and reach a terminal state?

**C4 — Data-flow compatibility**

Is required information available on every incoming path?

**C5 — Bounded iteration**

Are loops constrained by enforced execution budgets?

**C6 — Validation ordering and delivery**

Does delivery respect the required validation policy?

Conceptually:

$$
\mathit{Conforms}(E) = \bigwedge_{i=1}^{6}C_i(E)
$$

The executor must satisfy every applicable condition.

➕ **C1–C6 summary**

| Condition | Typical algorithm | Cost | Example violation in the running example |
| --- | --- | --- | --- |
| C1 Structural typing | Reference and registry lookups | $O(\lvert S\rvert+\lvert T\rvert)$ | `PickFile` uses `AutomaticMagicRepair` |
| C2 Control-flow completeness | Count default edges per non-final state | $O(\lvert T\rvert)$ | `Validate` has only a `patch_valid` edge |
| C3 Reachability | BFS forward from $s_0$, backward from $F$ | $O(\lvert S\rvert+\lvert T\rvert)$ | `AnalyzeIssue` never connected |
| C4 Data flow | Must-analysis to a fixed point | $O(\lvert S\rvert\cdot\lvert T\rvert\cdot\lvert\text{slots}\rvert)$ worst case | `AnalyzeIssue` before `Search` |
| C5 Bounded iteration | SCC / remove budget edges, then check acyclicity | $O(\lvert S\rvert+\lvert T\rvert)$ | `Validate → WritePatch` without a decreasing budget |
| C6 Validation ordering | Remove validators, test reachability of Deliver; freshness at runtime | $O(\lvert S\rvert+\lvert T\rvert)$ | Bypass edge `WritePatch → Deliver` |

Let's examine each condition individually.

## 6.4. C1 — Structural validity and typing

C1 ensures that the executor contains correctly defined and well-typed model elements.

Consider our `PickFile` state.

```json
{
  "id": "PickFile",
  "capability": "FileLocalization"
}
```

This is valid if `FileLocalization` exists in our trusted capability vocabulary.

Now suppose the creator proposes:

```json
{
  "id": "PickFile",
  "capability": "AutomaticMagicRepair"
}
```

If `AutomaticMagicRepair` is not a supported capability, the model is invalid.

The interpreter would not know which implementation to execute.

> 🖱️ **Original figure/widget content:** Valid model element · PickFile · FileLocalization · Registered capability · Invalid model element · PickFile · AutomaticMagicRepair · Unknown capability

C1 also checks reference integrity.

For example:

```json
{
  "source": "Search",
  "target": "UnknownState"
}
```

If `UnknownState` does not exist in the executor, the transition is invalid.

#### Formal representation

Every state must reference a registered capability:

$$
\forall s\in S: cap(s)\in\mathsf{Cap}
$$

Every transition must reference existing states:

$$
\forall(u,g,v)\in T: u\in S\land v\in S
$$

The initial state must exist and have the Intake capability:

$$
s_0\in S \land cap(s_0)=\text{Intake}
$$

Terminal states must belong to the executor:

$$
F\subseteq S
$$

Additional constraints can require unique identifiers, valid parameters, registered tools, and positive resource budgets.

#### Concrete implementation

```python
def check_C1(model, capability_registry):
    states = model["states"]
    state_ids = {s["id"] for s in states}
    if len(state_ids) != len(states):
        return False, "Duplicate state identifiers"
    if model["initial_state"] not in state_ids:
        return False, "Invalid initial state"
    initial = next(
        s for s in states
        if s["id"] == model["initial_state"]
    )
    if initial["capability"] != "Intake":
        return False, "Initial state must be Intake"
    for state in states:
        if state["capability"] not in capability_registry:
            return False, "Unsupported capability"
    for transition in model["transitions"]:
        if transition["source"] not in state_ids:
            return False, "Invalid source"
        if transition["target"] not in state_ids:
            return False, "Invalid target"
    if not set(model["final_states"]).issubset(state_ids):
        return False, "Invalid terminal state"
    return True, "Structural typing passed"
```

This is a partial teaching implementation of C1. A production validator would additionally check parameter types, tools, slot bindings, and resource bounds.

The important point is that we can reject unsupported model elements without executing the agent.

## 6.5. C2 — Control-flow completeness

C2 ensures that every nonterminal state has a default continuation.

Consider the following executor:

`PickFile` is not a terminal state, but it has no outgoing transition.

➕ *(Reconstruction of the missing figure.)*

```mermaid
flowchart LR
    I["Intake"] --> S["Search"] --> P["PickFile<br/>(non-final, no outgoing edge)"]
    R["ReadContext"] --> W["WritePatch"] --> D["Deliver"]
    style P fill:#ffd6d6,stroke:#c00
```

What happens after localization?

The interpreter cannot continue.

This is a control-flow defect.

However, having an outgoing transition is not necessarily sufficient.

Consider a validation state with only one outgoing transition:

$$
\text{Validate} \xrightarrow{\text{patch\_valid}} \text{Deliver}
$$

What happens if `patch_valid` is false?

There is no enabled continuation.

Our manuscript therefore requires a default transition for every nonterminal state.

### Understanding guarded transitions

A guarded transition is a transition associated with a Boolean condition.

We represent it as:

$$
(s,g,s')
$$

Where $s$ is the source state, $g$ is the guard, and $s'$ is the destination state.

For example:

$$
\begin{aligned} (&\text{Validate},\\ &\text{patch\_invalid} \land\text{budget\_available},\\ &\text{WritePatch}) \end{aligned}
$$

This transition allows patch regeneration when validation fails and sufficient resources remain.

#### Default transitions

A default transition is selected when no higher-priority guarded transition is enabled.

For example:

➕ *(Reconstruction: Validate with prioritised guards and a default continuation.)*

```mermaid
flowchart LR
    V{"Validate"} -->|"1: patch_valid"| D["Deliver"]
    V -->|"2: patch_invalid ∧ budget_available"| W["WritePatch"]
    V -->|"default"| A["Abort (unsuccessful termination)"]
```

This is the stronger workflow design recommended for our approach.

#### Transition priority

Suppose multiple guards are simultaneously true.

Which transition should execute?

We need an explicit selection policy.

| Priority | Guard                                | Destination |
| -------- | ------------------------------------ | ----------- |
| 1        | `patch_valid`                        | Deliver     |
| 2        | `patch_invalid AND budget_available` | WritePatch  |
| Default  | Otherwise                            | Abort       |

The interpreter considers guarded transitions in priority order and uses the default only when no ordinary guard succeeds.

#### Interactive transition simulator

> 🖱️ **Original figure/widget content:** Validation result · Valid patch · Invalid patch · Unknown or unavailable verdict · Remaining retry budget · **2** · patch_valid · Not selected · patch_invalid AND budget_available · Selected · Default · Not selected · **Next state: WritePatch**

Validation failed, but another repair attempt is permitted.

Try selecting an invalid patch with zero remaining retry budget.

You will see why the default continuation must be chosen carefully.

➕ **The transition simulator, all cases**

| Verdict | Retry budget | patch_valid | invalid ∧ budget | Default | Next state |
| --- | --- | --- | --- | --- | --- |
| Valid | any | ✅ selected | – | – | Deliver |
| Invalid | 2 (shown) | – | ✅ selected | – | WritePatch |
| Invalid | 0 | – | ✗ | ✅ | Abort |
| Unknown / unavailable | any | ✗ | ✗ | ✅ | Abort |

If the default pointed to **Deliver** instead of Abort, an unknown verdict would ship an unvalidated patch. The executor would satisfy C2 and still violate C6. This is why "a default exists" is not the same as "the default is safe".

**C2 prevents missing control-flow continuations, but it does not independently guarantee that the continuation is appropriate.** That is why we also need C5 and C6.

## 6.6. C3 — Graph reachability

We represent the executor as a directed graph:

$$
G_E=(S,T)
$$

The workflow states are graph vertices, and transitions are directed edges.

C3 requires two different reachability properties.

#### Forward reachability

Every state must be reachable from the initial state.

#### Backward reachability

Every state must have a structural path to at least one terminal state.

These properties are related but not identical.

**Example A — Unreachable state**

The creator created `AnalyzeIssue` but forgot to connect it.

```mermaid
flowchart LR
    I["Intake"] --> S["Search"] --> P["PickFile"] --> R["ReadContext"] --> W["WritePatch"] --> D["Deliver"]
    A["AnalyzeIssue<br/>(unreachable)"]
    style A fill:#ffd6d6,stroke:#c00
```

**Example B — State cannot reach a terminal state**

`WritePatch` is reachable, but once execution enters this part of the graph, it cannot structurally reach a terminal state.

```mermaid
flowchart LR
    I["Intake"] --> S["Search"] --> P["PickFile"] --> R["ReadContext"] --> W["WritePatch"]
    W --> V["Validate"] --> W
    R -.->|"only route to Deliver"| D["Deliver"]
    style W fill:#fff3cd
    style V fill:#fff3cd
```

Both executors violate C3.

### Formal definition of reachability

Let:

$$
\mathit{Reach}(s)
$$

denote the collection of states reachable from state $s$, including $s$ itself.

Forward reachability requires:

$$
\mathit{Reach}(s_0)=S
$$

Backward reachability requires:

$$
\forall s\in S: \mathit{Reach}(s)\cap F\neq\emptyset
$$

The second condition means that every state can reach at least one terminal state.

### How can we check this computationally?

We can use standard graph traversal algorithms, such as breadth-first search (BFS) or depth-first search (DFS).

#### Interactive breadth-first search

#### Forward reachability checker

> 🖱️ **Original figure/widget content:** Disconnect AnalyzeIssue from the workflow · Visited states: 0 / 6 · **Visited set** · Empty · ResetVisit next state

➕ **BFS trace for the forward-reachability widget** (AnalyzeIssue disconnected, 6 connected states)

| Step | Dequeued | Visited set | Queue after |
| --- | --- | --- | --- |
| 1 | Intake | {Intake} | [Search] |
| 2 | Search | {…, Search} | [PickFile] |
| 3 | PickFile | {…, PickFile} | [ReadContext] |
| 4 | ReadContext | {…, ReadContext} | [WritePatch] |
| 5 | WritePatch | {…, WritePatch} | [Deliver] |
| 6 | Deliver | {…, Deliver} — 6 states | [] |

Result: $\mathit{Reach}(s_0)=S\setminus\{\text{AnalyzeIssue}\}\neq S$, so C3 fails.

#### Python implementation

```python
from collections import deque
def reachable(start, adjacency):
    visited = set()
    queue = deque([start])
    while queue:
        current = queue.popleft()
        if current in visited:
            continue
        visited.add(current)
        for successor in adjacency[current]:
            if successor not in visited:
                queue.append(successor)
    return visited
```

Checking forward reachability is straightforward:

```python
visited = reachable(initial_state, adjacency)
if visited != all_states:
    print("Unreachable states:", all_states - visited)
```

For backward reachability, we reverse every graph edge and perform a traversal starting from the terminal states.

This determines which states can reach a terminal state in the original graph.

➕ **Runnable C3 + C4 + C5 checks (executed)**

```python
from collections import deque

def reachable(start, adj):
    seen, q = set(), deque([start])
    while q:
        s = q.popleft()
        if s in seen:
            continue
        seen.add(s)
        q.extend(t for t in adj.get(s, []) if t not in seen)
    return seen

def check_c3(states, edges, initial, finals):
    fwd = {s: [] for s in states}
    rev = {s: [] for s in states}
    for a, b in edges:
        fwd[a].append(b); rev[b].append(a)
    unreachable = set(states) - reachable(initial, fwd)
    can_finish = set()
    for f in finals:
        can_finish |= reachable(f, rev)
    dead_ends = set(states) - can_finish
    return sorted(unreachable), sorted(dead_ends)

S = ["Intake", "Search", "AnalyzeIssue", "PickFile", "ReadContext", "WritePatch", "Deliver"]
# Example A: AnalyzeIssue created but never connected
A = [("Intake","Search"),("Search","PickFile"),("PickFile","ReadContext"),
     ("ReadContext","WritePatch"),("WritePatch","Deliver")]
print("A:", check_c3(S, A, "Intake", ["Deliver"]))
# Example B: WritePatch loops with Validate and never reaches Deliver
S2 = ["Intake","Search","PickFile","ReadContext","WritePatch","Validate","Deliver"]
B = [("Intake","Search"),("Search","PickFile"),("PickFile","ReadContext"),
     ("ReadContext","WritePatch"),("WritePatch","Validate"),("Validate","WritePatch"),
     ("ReadContext","Deliver")]
print("B:", check_c3(S2, B, "Intake", ["Deliver"]))

# Must (definite-availability) analysis with fixed point
def must_analysis(states, edges, initial, init_slots, gen, kill=None):
    kill = kill or {}
    universe = set(init_slots).union(*gen.values())
    preds = {s: [a for a, b in edges if b == s] for s in states}
    IN = {s: set(universe) for s in states}
    OUT = {s: set(universe) for s in states}
    IN[initial] = set(init_slots)
    changed, rounds = True, 0
    while changed:
        changed, rounds = False, rounds + 1
        for s in states:
            new_in = set(init_slots) if s == initial else (
                set.intersection(*(OUT[p] for p in preds[s])) if preds[s] else set())
            new_out = (new_in - kill.get(s, set())) | gen.get(s, set())
            if new_in != IN[s] or new_out != OUT[s]:
                IN[s], OUT[s], changed = new_in, new_out, True
    return IN, rounds

S3 = ["Intake","Search","AnalyzeIssue","FastSearch","PickFile"]
E3 = [("Intake","Search"),("Search","AnalyzeIssue"),("Search","FastSearch"),
      ("AnalyzeIssue","PickFile"),("FastSearch","PickFile")]
gen = {"Intake":{"issue"},"Search":{"search_results"},"AnalyzeIssue":{"analysis"},"FastSearch":set(),"PickFile":{"selected_file"}}
IN, r = must_analysis(S3, E3, "Intake", set(), gen)
print("IN(PickFile) =", sorted(IN["PickFile"]), "rounds:", r)
print("C4 violated for required {analysis}:", not {"analysis"} <= IN["PickFile"])

# loop: validation_result at WritePatch
S4 = ["ReadContext","WritePatch","Validate","Deliver","Abort"]
E4 = [("ReadContext","WritePatch"),("WritePatch","Validate"),("Validate","WritePatch"),
      ("Validate","Deliver"),("Validate","Abort")]
gen4 = {"ReadContext":{"context"},"WritePatch":{"patch"},"Validate":{"validation_result"}}
IN4, r4 = must_analysis(S4, E4, "ReadContext", {"issue"}, gen4)
print("IN(WritePatch) =", sorted(IN4["WritePatch"]), "rounds:", r4)

# C5: remove budget-consuming edges, check acyclicity
def acyclic(states, edges):
    indeg = {s: 0 for s in states}
    for a, b in edges: indeg[b] += 1
    q = [s for s in states if indeg[s] == 0]; seen = 0
    while q:
        s = q.pop(); seen += 1
        for a, b in edges:
            if a == s:
                indeg[b] -= 1
                if indeg[b] == 0: q.append(b)
    return seen == len(states)
budget_edges = {("Validate","WritePatch")}
print("C5 ok:", acyclic(S4, [e for e in E4 if e not in budget_edges]))
```

Output:

```text
A: (['AnalyzeIssue'], ['AnalyzeIssue'])
B: ([], ['Validate', 'WritePatch'])
IN(PickFile) = ['issue', 'search_results'] rounds: 2
C4 violated for required {analysis}: True
IN(WritePatch) = ['context', 'issue'] rounds: 2
C5 ok: True
```

`validation_result` is absent from $IN(\text{WritePatch})$ even though Validate produces it on the loop. This is exactly the §6.11 argument.

Both checks can be implemented with time complexity:

$$
O(|S|+|T|)
$$

This is generally inexpensive compared with executing an LLM-based software repair task.

### Important limitation: structural reachability is not runtime reachability

Suppose the graph contains:

$$
\text{Search} \xrightarrow{\text{false}} \text{AnalyzeIssue}
$$

Structurally, a transition exists.

But at runtime, its guard is never satisfied.

A graph traversal that ignores guards may classify `AnalyzeIssue` as reachable even though it can never execute.

Therefore, we must distinguish:

| Property                | Meaning                                                 |
| ----------------------- | ------------------------------------------------------- |
| Structural reachability | A directed path exists.                                 |
| Feasible reachability   | There exists an execution satisfying the path's guards. |
| Guaranteed termination  | Every permitted execution eventually terminates.        |

C3 primarily checks structural reachability.

It does not, by itself, establish feasible reachability or guaranteed termination.

This distinction is important when presenting our formal guarantees to reviewers.

## 6.7. C4 — Data-flow analysis

This is one of the most technically important conditions in our approach.

Recall that every capability declares typed input and output slots.

For example:

| State        | Required inputs       | Outputs        |
| ------------ | --------------------- | -------------- |
| Intake       | External task         | issue          |
| Search       | issue                 | search_results |
| AnalyzeIssue | issue, search_results | analysis       |
| PickFile     | issue, search_results | selected_file  |
| ReadContext  | selected_file         | context        |
| WritePatch   | issue, context        | patch          |
| Deliver      | patch                 | submission     |

A state can execute correctly only when its required inputs are available with compatible types.

#### A simple invalid transformation

Suppose the creator inserts `AnalyzeIssue` before `Search`.

We can easily detect that `search_results` is unavailable when `AnalyzeIssue` executes.

But linear workflows are relatively simple.

The problem becomes more interesting when the executor contains branching and loops.

## 6.8. Why checking all execution paths matters

Consider the example at the end of our previous lesson.

```mermaid
flowchart LR
    S["Search"] -->|"Path A"| A["AnalyzeIssue<br/>gen: analysis"] --> P["PickFile<br/>requires: analysis"]
    S -->|"Path B"| F["FastSearch<br/>(no analysis)"] --> P
    style F fill:#fff3cd
```

The `analysis` slot is produced somewhere in the workflow.

However, it is not necessarily available when `PickFile` executes.

Let's examine both paths.

| Execution path                   | Is analysis available? |
| -------------------------------- | ---------------------- |
| Search → AnalyzeIssue → PickFile | Yes                    |
| Search → FastSearch → PickFile   | No                     |

If the `analysis` input is mandatory, the executor is invalid.

A naive validator might simply check whether any state produces `analysis`.

That validator would incorrectly accept this executor.

We need a stronger analysis called **definite data availability**, or must-analysis.

## 6.9. Understanding must-analysis versus may-analysis

Imagine two paths arriving at a common workflow state.

Path A provides:

$$
A=\{issue,search\_results,analysis\}
$$

Path B provides:

$$
B=\{issue,search\_results\}
$$

If we take the union:

$$
A\cup B= \{issue,search\_results,analysis\}
$$

This tells us what information **may be available**.

But we need to know what information **must be available** regardless of the selected path.

We therefore take the intersection:

$$
A\cap B= \{issue,search\_results\}
$$

Notice that `analysis` is absent from the intersection.

We cannot guarantee its availability.

#### Interactive data-flow analysis

> 🖱️ **Original figure/widget content:** Path A produces analysis · Path B produces analysis · PickFile requires analysis · Must-analysis (∩)May-analysis (∪) · **Path A** · issue · search_results · analysis · **Path B** · issue · search_results · **∩** · **Information at PickFile** · issue · search_results · Required input is missing

Analysis is not guaranteed on the incoming paths.

Try switching between may-analysis and must-analysis when only Path A produces `analysis`.

This demonstrates exactly why the intersection is necessary for validating mandatory inputs.

## 6.10. Formal data-flow equations

For each state $s$, we define two sets.

$$
IN(s)
$$

The information definitely available before executing $s$.

$$
OUT(s)
$$

The information definitely available after successfully executing $s$.

Let:

$$
Pred(s)
$$

denote the predecessor states of $s$.

The incoming information is:

$$
\boxed{ IN(s)= \bigcap_{p\in Pred(s)}OUT(p) }
$$

For a simple workflow where slots are never deleted and outputs are guaranteed upon successful execution:

$$
\boxed{ OUT(s)=IN(s)\cup Gen(s) }
$$

Where $Gen(s)$ denotes the slots produced by the state.

If a state can invalidate existing information, the equation becomes:

$$
OUT(s)= (IN(s)\setminus Kill(s)) \cup Gen(s)
$$

Where $Kill(s)$ represents slots invalidated by the operation.

The initial state's incoming information is determined by the external task environment:

$$
IN(s_0)=\sigma_{\mathrm{initial}}
$$

Here, we treat $\sigma_{\mathrm{initial}}$ as the set of initially available typed slots.

#### The actual C4 condition

Let $Req(s)$ denote the mandatory inputs of state $s$.

Then:

$$
\boxed{ \forall s\in S: Req(s)\subseteq IN(s) }
$$

We must additionally check that the available slot types are compatible with the required types.

For example, a `List<FilePath>` is not automatically compatible with an input expecting a single `FilePath`.

### Complete calculation for our executor E₁

Consider our linear executor with the newly introduced analysis capability.

| State        | IN — available before execution | Newly generated slot |
| ------------ | ------------------------------- | -------------------- |
| Intake       | External task                   | issue                |
| Search       | issue                           | search_results       |
| AnalyzeIssue | issue, search_results           | analysis             |
| PickFile     | issue, search_results, analysis | selected_file        |
| ReadContext  | Previous slots, selected_file   | context              |
| WritePatch   | Previous slots, context         | patch                |
| Deliver      | Previous slots, patch           | submission           |

Every required input is available.

Therefore, the candidate passes this simplified C4 analysis.

#### But what about loops?

When the workflow contains loops, the available data at a state may depend on information computed by other states that themselves depend on the first state.

We cannot always calculate the result in a single forward traversal.

We use a **fixed-point computation**.

## 6.11. Fixed-point data-flow analysis

A fixed point is reached when repeating an analysis no longer changes its results.

Suppose our executor contains a repair loop:

```mermaid
flowchart LR
    R["ReadContext"] --> W["WritePatch"] --> V{"Validate<br/>gen: validation_result"}
    V -->|valid| D["Deliver"]
    V -->|"invalid ∧ budget"| W
    V -->|otherwise| A["Abort"]
```

Now consider whether `validation_result` can be a mandatory input to `WritePatch`.

During the first execution of `WritePatch`, validation has not happened yet.

During a retry, a validation result may be available.

Therefore, `validation_result` cannot be required on every entry to `WritePatch` unless the workflow provides an initial value or uses a different retry-specific state.

It can, however, be an optional input.

This is a subtle but important property.

A fixed-point algorithm accounts for both the initial execution path and subsequent loop paths.

#### Simplified algorithm

For a finite vocabulary of typed slots:

1. Initialize the entry state's incoming information with the available external inputs. Initialize other states using the full slot universe for must-analysis.
2. Compute each state's incoming set by intersecting its predecessors' outgoing sets.
3. Compute its outgoing set using generated and invalidated slots.
4. Repeat until no incoming or outgoing set changes.
5. Check required inputs against the final incoming sets.

The analysis terminates because the abstract information domain is finite and the transfer functions are monotone.

🧪 **Fixed-point iteration for the branching example** (universe $U$ = {issue, search_results, analysis, selected_file})

| Round | IN(AnalyzeIssue) | IN(FastSearch) | IN(PickFile) = OUT(AnalyzeIssue) ∩ OUT(FastSearch) |
| --- | --- | --- | --- |
| 0 (init) | $U$ | $U$ | $U$ |
| 1 | {issue, search_results} | {issue, search_results} | {issue, search_results, analysis} ∩ {issue, search_results} = {issue, search_results} |
| 2 | unchanged | unchanged | unchanged → fixed point |

The sets only shrink (monotone, finite lattice), so the iteration must stop. Here it stops after 2 rounds.

#### Why this is useful in our research

The creator can propose a sophisticated branching or iterative harness.

The validator can then reject missing data dependencies without executing the complete harness.

However, our analysis must accurately represent the capability interfaces. If an operation claims it always produces a slot but sometimes returns nothing, static analysis alone cannot detect that inaccurate declaration.

Runtime type and output checks remain necessary.

## 6.12. C5 — Bounded iteration and termination

Suppose our creator introduces a patch validation operation and a retry loop.

The motivation is reasonable: if the generated patch fails, ask the executor to try again.

However, what happens if every generated patch fails?

Consider:

$$
\text{WritePatch}\rightarrow\text{Validate}
$$

And:

$$
\text{Validate} \xrightarrow{\text{patch\_invalid}} \text{WritePatch}
$$

There is no limit on how many times the agent may repeat this process.

This can consume excessive resources.

Our manuscript requires loops to be constrained by a budget guard:

$$
g= \text{patch\_invalid} \land \text{budget\_available}
$$

But is the presence of this guard sufficient to guarantee termination?

**No.**

Imagine that `budget_available` always evaluates to true because the remaining budget is never decreased.

The workflow can still execute indefinitely.

This is an important formal issue that we should explicitly address in the paper.

### Three components of bounded execution

**Structural constraint**\
Cyclic execution must be controlled by the permitted budget mechanism.

**Budget semantics**\
Every relevant iteration consumes resources, and the creator cannot reset or bypass the trusted budget.

**Runtime enforcement**\
The interpreter enforces a global step limit, LLM-call limits, and appropriate timeouts.

The third component is particularly important because a single tool call could become stuck even if the number of workflow steps is bounded.

## 6.13. Ranking functions and termination

A conventional technique for reasoning about termination is to identify a quantity that decreases whenever a loop repeats.

This is called a **ranking function**.

Suppose the executor has a maximum of three repair retries.

Let:

$$
b\in\mathbb{N}
$$

represent the remaining retry budget.

Every retry performs:

$$
b'=b-1
$$

The retry is allowed only when:

$$
b>0
$$

Therefore:

$$
3\rightarrow2\rightarrow1\rightarrow0
$$

Because the budget is a nonnegative integer that strictly decreases, the loop cannot repeat indefinitely.

#### Interactive bounded repair execution

> 🖱️ **Original figure/widget content:** Maximum repair retries · 135 · Patch attempts · **1** · Remaining retries · **3**

Choose the result of the current patch validation.

Patch invalidPatch valid

Reset execution

Try repeatedly selecting invalid patches.

The executor eventually stops, even when the LLM cannot produce a successful repair.

With three permitted retries, there can be at most four patch attempts: one initial attempt plus three retries.

🧪 **Ranking-function trace (max retries = 3, every patch invalid)**

| Attempt | $b$ before | Verdict | Guard `invalid ∧ b > 0` | Next |
| --- | --- | --- | --- | --- |
| 1 | 3 | invalid | true | WritePatch, $b=2$ |
| 2 | 2 | invalid | true | WritePatch, $b=1$ |
| 3 | 1 | invalid | true | WritePatch, $b=0$ |
| 4 | 0 | invalid | **false** | Abort |

That gives 4 attempts = 1 + 3 retries. In general the number of attempts is at most $b_0+1$.

#### Detecting cycles statically

We can use graph algorithms to identify cyclic portions of the workflow.

One particularly useful technique is identifying **strongly connected components (SCCs)**.

A strongly connected component is a maximal group of states in which each state can reach every other state.

For example:

```mermaid
flowchart LR
    subgraph SCC["SCC {WritePatch, Validate}"]
        W["WritePatch"] --> V["Validate"]
        V -->|"budget-consuming edge<br/>b := b − 1"| W
    end
    R["ReadContext"] --> W
    V --> D["Deliver"]
```

`WritePatch` and `Validate` form an SCC containing a cycle.

We can inspect this component for bounded iteration.

However, simply finding one budget-guarded edge inside a large SCC is not sufficient. Other cycles in that component might bypass the guarded edge.

One conservative approach is to remove all edges whose traversal provably consumes a bounded iteration budget, and then check whether the remaining graph is acyclic.

If it is acyclic, every original cycle must cross at least one budget-consuming edge.

Combined with trustworthy budget semantics, this provides stronger evidence of termination.

Alternatively, an independently enforced global step counter can directly bound the number of executed states, even if the structural cycle analysis is incomplete.

**Our manuscript should distinguish these guarantees rather than claiming that a guard label alone proves termination.**

## 6.14. C6 — Validation ordering and successful delivery

C6 is particularly important for automated program repair.

The original manuscript requires patch validation to precede delivery whenever validation is required.

Consider two workflows.

> 🖱️ **Original figure/widget content:** Validation before delivery · WritePatch · Validate · Deliver · Passes basic ordering check · Validation after delivery · WritePatch · Deliver · Validate · Fails validation ordering

The first workflow appears valid.

But now consider a more complex executor.

The executor contains a validation operation before delivery on one path.

But another path bypasses it.

```mermaid
flowchart LR
    W["WritePatch"] --> V["Validate"] --> D["Deliver"]
    W -->|"bypass"| D
    style D fill:#ffd6d6,stroke:#c00
```

🧪 **Bypass check:** remove Validate and ask whether Deliver is still reachable from Intake. Yes, through the bypass edge, so C6 fails. Equivalently, Validate does not dominate Deliver.

If validation is required, this model violates C6.

### Dominator analysis

A useful concept from compiler engineering is **dominance**.

A state $a$ dominates state $b$ if every path from the initial state to $b$ passes through $a$.

We write:

$$
a\mathrel{\mathrm{dom}} b
$$

For a simple executor containing a single mandatory validation state, we could require:

$$
\text{Validate}\mathrel{\mathrm{dom}}\text{Deliver}
$$

This means that every structural path to `Deliver` includes `Validate`.

However, if different branches perform validation through different states, requiring one particular validation state to dominate delivery would be unnecessarily restrictive.

The more general property is that every relevant path to successful delivery contains an appropriate validation operation.

We can check this conservatively by removing the qualifying validation states and testing whether delivery remains reachable.

If delivery remains reachable, a structural bypass exists.

## 6.15. Why validation dominance is still insufficient

Consider this workflow:

$$
\text{WritePatch} \rightarrow \text{Validate} \rightarrow \text{ModifyPatch} \rightarrow \text{Deliver}
$$

`Validate` dominates `Deliver`.

However, the patch was modified after validation.

The validation result belongs to the previous patch, not the delivered patch.

This is a freshness problem.

For our strengthened C6, successful delivery must depend on a successful validation verdict for the **current version of the patch**.

One way to implement this is through content hashes.

Suppose the runtime store contains:

```python
store = {
    "patch": current_patch,
    "validation": {
        "patch_hash": validated_patch_hash,
        "status": "PASS"
    }}
```

The interpreter can enforce:

```python
def can_deliver(store):
    verdict = store.get("validation")
    if verdict is None:
        return False
    if verdict["status"] != "PASS":
        return False
    return (
        hash_patch(store["patch"])
        == verdict["patch_hash"]
    )
```

If the patch changes after validation, its content hash changes, and the previous validation verdict is no longer sufficient.

#### Interactive validation freshness checker

> 🖱️ **Original figure/widget content:** Current patch version · P₁P₂P₃ · Version covered by validation · P₁P₂P₃ · Validation verdict · PASSFAILUnknown · Successful validation verdict · Verdict covers current patch

### Successful delivery permitted

The current patch has a matching successful validation verdict.

This is a stronger requirement than simple validation ordering.

➕ **The freshness widget, all combinations**

| Current patch | Verdict covers | Verdict | Delivery |
| --- | --- | --- | --- |
| P₁ | P₁ | PASS | ✅ permitted |
| P₂ | P₁ | PASS | ❌ stale: hash mismatch |
| P₂ | P₂ | FAIL | ❌ failed validation |
| P₃ | P₃ | Unknown | ❌ no successful verdict |

It also illustrates a potentially valuable contribution to our research: making validation evidence an explicit part of execution semantics.

However, content hashes and validation freshness are proposed strengthening mechanisms here. We should verify implementation support before claiming them as existing features.

Even successful validation does not establish that the patch is completely correct. Tests themselves can be incomplete.

What we can guarantee is that the delivered patch satisfied the specified validation procedure, assuming the procedure and interpreter are trustworthy.

## 6.16. What is OCL, and why is it relevant?

OCL stands for **Object Constraint Language**.

It is used in model-driven engineering to express constraints over models.

Recall that Ecore defines modelling concepts such as:

```text
Executor
State
Transition
Capability
```

OCL can express additional properties that instances of these concepts must satisfy.

For example, Ecore can specify that an Executor contains State objects.

OCL can additionally specify that every State identifier is unique within that Executor.

### Example A — Unique state identifiers

```text
context Executor
inv UniqueStateIdentifiers:
    self.states->isUnique(s | s.id)
```

Let's understand this expression.

| Expression         | Meaning                                       |
| ------------------ | --------------------------------------------- |
| `context Executor` | The constraint applies to Executor instances. |
| `inv`              | Declares an invariant.                        |
| `self`             | The executor being checked.                   |
| `self.states`      | Its collection of workflow states.            |
| `isUnique`         | Requires distinct values.                     |
| `s.id`             | The identifier of each state.                 |

This invariant prevents duplicate state identifiers.

### Example B — Valid initial state

```text
context Executor
inv InitialStateBelongsToExecutor:
    self.states->includes(self.initialState)
```

This ensures that the initial state is actually contained in the executor.

### Example C — Valid transition endpoints

```text
context Executor
inv ValidTransitionEndpoints:
    self.transitions->forAll(t |
        self.states->includes(t.source)
        and
        self.states->includes(t.target)
    )
```

Every transition must connect existing states within the same executor.

### Example D — Exactly one default continuation

```text
context Executor
inv DefaultTransitionForNonFinalStates:

    self.states
        ->reject(s | self.finalStates->includes(s))
        ->forAll(s |

            self.transitions
                ->select(t |
                    t.source = s and t.isDefault
                )
                ->size() = 1
        )
```

This expresses a precise version of C2.

Every nonterminal state must have exactly one default continuation.

### Example E — Positive resource bounds

```text
context Executor
inv PositiveExecutionBudget:

    self.maxSteps > 0

    and

    self.maxLLMCalls >= 0
```

These are illustrative OCL constraints. The exact feature names must match the actual Ecore metamodel.

#### Does our implementation require OCL?

Not necessarily.

We can implement equivalent checks using Python validators.

| OCL expression | Equivalent Python mechanism      |
| -------------- | -------------------------------- |
| `forAll`       | `all()`                          |
| `exists`       | `any()`                          |
| `select`       | Filter or list comprehension     |
| `includes`     | Membership test                  |
| `isUnique`     | Compare collection and set sizes |
| `size()`       | `len()`                          |

For example:

```text
self.states->isUnique(s | s.id)
```

Can be implemented as:

```python
ids = [state.id for state in executor.states]
valid = len(ids) == len(set(ids))
```

OCL provides a declarative specification of the required model property.

Python provides one possible implementation.

For our research, graph algorithms and fixed-point data-flow analysis can be implemented directly in Python, while simpler constraints can be documented using OCL or equivalent mathematical definitions.

The important contribution is the explicit validation semantics, not the choice of a particular constraint evaluation library.

## 6.17. What are execution semantics?

Until now, we have discussed the structure of the executor.

But a model describes only what the executor is supposed to do.

We must also specify how a running system interprets that model.

This is called its **execution semantics**.

For example, when the workflow reaches `PickFile`, we must define:

- How its required inputs are retrieved.
- How its capability implementation is selected.
- How the LLM is invoked.
- How its output is validated.
- How runtime information is updated.
- How the next transition is selected.

Without these semantics, two interpreters could execute the same executor model differently.

### Runtime execution configuration

We represent an execution configuration as:

$$
\gamma=\langle s,\sigma,b\rangle
$$

Where:

| Symbol       | Meaning                    |
| ------------ | -------------------------- |
| $s$      | Current workflow state     |
| $\sigma$ | Runtime data store         |
| $b$      | Remaining execution budget |

For our executor, the initial configuration might be:

$$
\gamma_0= \langle\text{Intake},\sigma_0,20\rangle
$$

Here, 20 is an illustrative global step budget.

When `Intake` executes, it produces the `issue` slot and moves execution to `Search`.

The new configuration becomes:

$$
\gamma_1= \langle\text{Search},\sigma_1,19\rangle
$$

The runtime store is updated:

$$
\sigma_1= \sigma_0\cup\{issue\mapsto v_{\mathrm{issue}}\}
$$

The execution proceeds in this manner until it reaches a terminal state or fails.

We represent one execution step by:

$$
\gamma\rightarrow\gamma'
$$

This notation describes the operational semantics of our model.

➕ **One step of the semantics, written as a rule** (small-step operational semantics):

$$
\frac{\mathit{Req}(s)\subseteq\mathrm{dom}(\sigma)\quad o=\mathrm{impl}_{cap(s)}(\sigma|_{in(s)})\quad \sigma'=\sigma\oplus o\quad (s,g,s')\ \text{first enabled}\quad b>0}{\langle s,\sigma,b\rangle\rightarrow\langle s',\sigma',b-1\rangle}
$$

Read it as: if the inputs are available and budget remains, run the capability, merge its outputs into the store, take the first enabled transition, and consume one step.

## 6.18. Complete runtime execution of the improved executor

Let's execute $E_1$ on our original date-library problem.

Recall:

```text
parse_date("2024-02-30")
```

The intended repair is to modify the shared helper `_normalize_day()` rather than merely fixing the public wrapper.

### Executor E₁ execution

> 🖱️ **Original figure/widget content:** 0 / 7 steps · Current state · **Intake** · Remaining step budget · **20** · Intake · Next · Search · AnalyzeIssue · PickFile · ReadContext · WritePatch · Deliver · **Runtime store σ**\

No workflow-generated slots yet.

ResetExecute Intake

➕ **The full $E_1$ run, configuration by configuration** (illustrative values)

| $\gamma_i$ | State $s$ | New slot in $\sigma$ | $b$ |
| --- | --- | --- | --- |
| $\gamma_0$ | Intake | – | 20 |
| $\gamma_1$ | Search | issue | 19 |
| $\gamma_2$ | AnalyzeIssue | search_results = [api.py, core/calendar.py] | 18 |
| $\gamma_3$ | PickFile | analysis (parse_date → _normalize_day; shared by Date.from_parts) | 17 |
| $\gamma_4$ | ReadContext | selected_file = core/calendar.py | 16 |
| $\gamma_5$ | WritePatch | context = _normalize_day source | 15 |
| $\gamma_6$ | Deliver | patch = return date(year, month, day) | 14 |
| $\gamma_7$ | (terminated) | submission | 13 |

Observe that the executor model remains unchanged throughout this process.

What changes is the runtime configuration:

$$
\gamma_0 \rightarrow\gamma_1 \rightarrow\cdots \rightarrow\gamma_7
$$

This is different from harness evolution:

$$
E_0\rightarrow E_1
$$

| Harness evolution                      | Runtime execution                     |
| -------------------------------------- | ------------------------------------- |
| Changes the workflow model             | Executes the existing workflow        |
| Changes persistent configuration       | Changes transient runtime information |
| Performed through transformation rules | Performed through the interpreter     |
| Produces a new executor version        | Produces a task outcome               |

This distinction should remain explicit throughout our manuscript.

## 6.19. Implementing an executor interpreter

A more complete conceptual interpreter looks like this:

```python
def execute(executor, task, registry):
    store = initialize_store(task)
    current = executor.initial_state
    budget = initialize_budget(executor)
    while True:
        # 1. Enforce the global execution limit.
        if not budget.has_steps():
            return failure("Step budget exhausted")
        budget.consume_step()
        # 2. Resolve the current capability.
        capability = current.capability
        implementation = registry[capability.id]
        # 3. Check required inputs.
        validate_inputs(capability, store)
        # 4. Execute the operation.
        outputs = implementation(
            store=store,
            state=current,
            budget=budget
        )
        # 5. Validate produced outputs.
        validate_outputs(capability, outputs)
        # 6. Update runtime information.
        update_store(store, outputs)
```

A production interpreter would additionally enforce tool permissions, timeouts, validation freshness, and explicit handling of failed or unavailable outputs.

#### Why keep the interpreter outside the creator?

Suppose the creator could modify the interpreter.

It could potentially disable:

```text
validate_inputs(capability, store)
```

Or remove:

```text
budget.consume_step()
```

That would undermine the properties we are trying to enforce.

Therefore, in our architecture, the creator modifies the executor model, not the trusted execution semantics.

This establishes our **trust boundary**.

The guarantees of MD-RHE depend on the trusted infrastructure correctly enforcing these constraints.

## 6.20. Bringing C1–C6 together

After the creator proposes a transformation, we can evaluate the candidate against the six conditions.

Consider the following illustrative candidate modifications.

| Candidate modification                           | Violated condition |
| ------------------------------------------------ | ------------------ |
| Introduce an unregistered capability             | C1                 |
| Leave a nonterminal state without a continuation | C2                 |
| Introduce a disconnected analysis state          | C3                 |
| Consume search results before they exist         | C4                 |
| Introduce an unrestricted cyclic execution       | C5                 |
| Bypass required validation before delivery       | C6                 |
| Properly insert compatible issue analysis        | None of the above  |

Notice that one modification may violate multiple conditions.

For example, deleting a transition may violate both control-flow completeness and graph reachability.

#### Interactive executor model validator

### C1–C6 conformance simulator

Select a proposed harness modificationCorrect IssueAnalysis insertion

Analysis is inserted after Search and before PickFile.

Validate candidate modelIllustrative scenarios with other constraints assumed satisfied. This simulator demonstrates the checks; it is not the production validator.

Try all nine modifications.

➕ **The nine simulator modifications** (reconstructed; the widget's option list was not captured)

| # | Modification | Violated | Why |
| --- | --- | --- | --- |
| 1 | Correct IssueAnalysis insertion | – | Passes C1–C6 |
| 2 | Unregistered capability | C1 | Not in the registry |
| 3 | Transition to a nonexistent state | C1 | Dangling reference |
| 4 | Delete PickFile → ReadContext | C2, C3 | No continuation; downstream unreachable |
| 5 | Disconnected AnalyzeIssue | C3 | Unreachable |
| 6 | AnalyzeIssue before Search | C4 | search_results missing |
| 7 | Unbounded retry (no budget decrement) | C5 | Cycle without a ranking function |
| 8 | Bypass validation | C6 | Deliver reachable without Validate |
| 9 | ModifyPatch after Validate | C6 (strengthened) | Stale verdict |

This exercise demonstrates why the six constraints complement each other.

## 6.21. What exactly can we guarantee?

This is a crucial question for our TSE paper.

We must avoid claiming stronger properties than our verification mechanisms establish.

| Property                                                     | Can we establish it?                | Required mechanism                                          |
| ------------------------------------------------------------ | ----------------------------------- | ----------------------------------------------------------- |
| Transition endpoints exist                                   | Yes                                 | Structural typing                                           |
| States are structurally reachable                            | Yes                                 | Graph traversal                                             |
| Required typed inputs are definitely available               | Within the declared model semantics | Sound data-flow analysis and truthful capability interfaces |
| Number of executed workflow steps is bounded                 | Yes, under enforced limits          | Trusted interpreter                                         |
| Wall-clock execution is bounded                              | Conditional                         | Effective operation timeouts and resource enforcement       |
| Delivered patch has a matching successful validation verdict | Conditional                         | Strengthened C6 and runtime enforcement                     |
| Generated software patch is completely correct               | Not generally                       | Available tests are insufficient for universal correctness  |
| Executor performance improves                                | Not through structural checks       | Behavioural evaluation                                      |
| Creator capability increases                                 | Not through structural checks       | Held-out creator evaluation using Phi                       |

This distinction is one of the strengths of approaching the research as a software engineering problem.

We can establish precise structural properties while acknowledging the limits of those properties.

## 6.22. How this improves the efficiency of harness evolution

Suppose our creator generates 100 candidate harness modifications.

Imagine the following hypothetical results.

#### Static verification efficiency simulator

> 🖱️ **Original figure/widget content:** Proposed candidate harnesses · **100** · Structurally invalid candidates · **35%** · Task executions per candidate · **50** · Without static filtering · **5,000** · Task executions · With static filtering · **3,250** · Task executions · Potential task executions avoided · **1,750**

Hypothetical calculation assuming each unfiltered candidate would receive the same evaluation budget. Actual savings must account for validation overhead and alternative early-stopping mechanisms.

This provides a concrete motivation for one of our potential evaluation questions:

> To what extent does model-based structural verification reduce the cost of harness evolution by rejecting invalid candidate transformations before task execution?

We could compare MD-RHE with and without static filtering, using the same candidate proposals and comparable resource budgets.

That would help isolate the contribution of this mechanism.

🧪 **The simulator's arithmetic, generalised.** With $N$ candidates, invalid fraction $f$ and $k$ task runs per candidate:

$$
\text{saved} = f\,N\,k - N\,c_{\text{check}},\qquad 0.35\times100\times50 = 1750\ \text{runs}
$$

where $c_{\text{check}}$ is the validation cost per candidate in run-equivalents (tiny for graph checks). 🔎 **Reviewer's lens:** the realistic invalid fraction $f$ depends on how constrained the LLM proposals already are. Measure $f$ empirically rather than assuming 35%.

## 6.23. The key distinction to remember

We now have the following pipeline.

> 🖱️ **Original figure/widget content:** **Creator proposes transformation** · LLM reasoning and rule selection · **Applicability checks** · Pattern, NAC, guard · **Structural verification** · C1–C6, postconditions, static invariants · **Execute candidate model** · Trusted interpreter and runtime enforcement · **Behavioural acceptance** · Performance, regressions, resource consumption · **Commit new executor** · Record transformation provenance

A structurally invalid transformation can be rejected early.

A structurally valid transformation can proceed to evaluation.

A structurally valid and behaviourally acceptable transformation can be committed.

Mathematically:

$$
\text{Applicability} \not\Rightarrow \text{Conformance}
$$

$$
\text{Conformance} \not\Rightarrow \text{Behavioural improvement}
$$

This separation is fundamental to MD-RHE.

## Check your understanding

Complete the following quiz before we move to Step 7.

### Step 6 quiz

12 questions

**1. The creator introduces a state whose capability is not registered in the trusted capability vocabulary. Which condition is primarily violated?**

- C4 — Data-flow compatibility
- C1 — Structural validity
- C5 — Bounded iteration
- C6 — Validation ordering

**2. A nonterminal validation state has only a patch_valid transition. If validation fails, no transition is enabled. Which condition addresses this problem?**

- C1
- C3
- C4
- C2

**3. AnalyzeIssue is present in the model but no path from Intake reaches it. Which check detects this?**

- Forward reachability
- Backward reachability only
- Behavioural contract
- Creator capability measurement

**4. A state is reachable from Intake and has a structural path to Deliver. Does this guarantee that execution eventually reaches Deliver?**

- Yes, graph connectivity guarantees termination.
- Yes, if every state has a name.
- No, guards and cycles can prevent execution from reaching Deliver.
- Yes, structural reachability proves all paths are feasible.

**5. Two paths reach PickFile. Path A provides issue, search_results, and analysis. Path B provides issue and search_results. Which slots are definitely available?**

- Only analysis
- issue and search_results
- All three slots
- No slots

**6. WritePatch executes for the first time before Validate, but retries occur after Validate. Can validation_result be a mandatory input to WritePatch without initialization?**

- Yes, because Validate exists in the model.
- Yes, because a loop produces the result eventually.
- Yes, because the input is generated somewhere.
- No, because it is unavailable on the initial execution path.

**7. A retry loop has a budget_available guard, but its budget is never reduced. What can we conclude?**

- The guard alone does not establish bounded iteration.
- The loop is guaranteed to terminate.
- C4 automatically decreases the budget.
- The creator capability must increase.

**8. Validate approves patch P1. Another operation modifies P1 into P2 before delivery. What does strengthened C6 require?**

- Deliver P2 because a validation state exists.
- Deliver P2 because Validate dominates Deliver.
- Validate P2 successfully before successful delivery.
- Remove the validation operation.

**9. What is the principal role of OCL in executor modelling?**

- Train the underlying LLM.
- Express constraints over model instances.
- Generate benchmark ground truth.
- Calculate Phi automatically.

**10. Which quantity changes during normal execution of a fixed executor?**

- The executor metamodel
- The Ecore meta-metamodel
- The creator rule definitions
- The runtime configuration, including state, data store, and budget

**11. A candidate passes C1–C6 and all transformation postconditions. What has been established?**

- The candidate satisfies the checked structural constraints and can proceed to behavioural evaluation.
- The candidate necessarily resolves more GitHub issues.
- The creator necessarily achieves recursive improvement.
- The generated patches are universally correct.

**12. Why must the creator be prevented from modifying the trusted interpreter?**

- Because the interpreter is the underlying LLM.
- Because the creator cannot produce transformation rules.
- Because modifying it could bypass the constraints used to govern harness evolution.
- Because executor models cannot be interpreted.

*[Check my answers]*

> ✅ **Answer key (➕)** — 1: C1 · 2: C2 · 3: Forward reachability · 4: No, guards and cycles can prevent it · 5: issue and search_results · 6: No, unavailable on the first path · 7: The guard alone does not establish bounded iteration · 8: Validate P2 successfully before delivery · 9: Express constraints over model instances · 10: The runtime configuration · 11: It satisfies the checked structural constraints and can proceed to behavioural evaluation · 12: Modifying it could bypass the governing constraints.

### One deeper question before moving on

Suppose our executor passes all six conformance checks.

Its workflow is correctly typed, connected, bounded, and satisfies the required validation policy.

However, when evaluated on 100 GitHub issues, it still produces 70 incorrect repairs.

The creator receives the following evidence:

| Observation                  | Result                                         |
| ---------------------------- | ---------------------------------------------- |
| Executor conformance         | PASS                                           |
| Harness execution errors     | 0                                              |
| Successfully resolved issues | 30                                             |
| Incorrect repairs            | 70                                             |
| Frequent observation         | Correct file selected, wrong function modified |

The executor is structurally valid, yet behaviourally inadequate.

**How can the creator systematically determine which capability should be improved next?**

Should it modify file localization, element localization, context retrieval, patch generation, or validation?

This question motivates Step 7: **execution evidence and failure diagnosis**.

We will learn how to represent execution observations as explicit evidence models, distinguish facts from diagnostic hypotheses, identify recurring failure types, and connect diagnosed problems to candidate transformations without assuming that the LLM's diagnosis is necessarily correct.

> **Step 6 (first version) summary (➕)**
> - C1–C6 are cheap, deterministic and LLM-free, so they act as a filter before evaluation.
> - Must-analysis (∩) and fixed points handle branches and loops. Ranking functions and enforced budgets handle termination. Dominance plus freshness handle validation.
> - The interpreter and budget enforcement sit outside the creator's reach; that is the trust boundary.
> - Structural correctness ⇏ behavioural effectiveness. ➕ The deeper question (70 incorrect repairs despite a valid structure) is exactly what Step 7's evidence and diagnosis answer.


---

# Step 6 — Structural conformance and execution semantics (second, revised version)

> **Course progress (original header):** MD-RHE course progressLesson 6 of 15 · 40% · Step 1: Agents and harnesses · Step 2: Creator–executor architecture · Step 3: Recursive harness improvement and Phi · Step 4: Executor metamodels · Step 5: Model-to-model transformations · Step 6: Structural conformance and execution semantics

> ➕ **What the revised version adds** compared with the first version: §6.2 (where verification sits), the three-outcome guard table with UNKNOWN → Abort, `select_transition` with explicit priorities, an example of a kill set (modifying a patch invalidates its verdict), validation evidence tied to the repository snapshot and configuration, the trust-boundary figure (§6.14), and the link to the motivating RHI paper (§6.16). Shared material is kept as in the source.

In Step 5, we learned how the creator uses model-to-model transformations to modify an executor's harness.

Today, we will learn how to verify those modifications before executing them.

This is particularly important in our MD-RHE research because the creator is an LLM-based agent. It can propose useful modifications, but it can also introduce structural errors, incorrect data dependencies, and uncontrolled loops.

Our objective is to establish a trusted verification mechanism that does not depend on the LLM's judgment.

## 6.1. Understanding the problem

Recall our date-library example.

The original software contains the following defect:

```python
# core/calendar.py
from datetime import date, timedelta
def _normalize_day(year, month, day):
    return date(year, month, 1) + timedelta(days=day - 1)
```

Calling:

```text
parse_date("2024-02-30")
```

incorrectly returns March 1 instead of raising an exception.

Our initial executor $E_0$ incorrectly repairs the public wrapper rather than the shared helper.

In Step 5, the creator proposed introducing an `AnalyzeIssue` state.

> 🖱️ **Original figure/widget content:** Original E₀ · Intake · Search · PickFile · ReadContext · WritePatch · Deliver · Candidate E₁ · Intake · Search · AnalyzeIssue · PickFile · ReadContext · WritePatch · Deliver

The modification appears reasonable. But before accepting it, we must answer several questions.

Does the new state have access to the information it requires? Is its capability supported? Are its transitions correctly connected? Can execution terminate?

We should not ask another LLM to determine properties that conventional software engineering algorithms can verify systematically.

This motivates **structural conformance checking**.

## 6.2. Where does verification fit in our architecture?

> 🖱️ **Original figure/widget content:** **Creator** · Proposes a transformation · **Transformation engine** · Constructs a candidate executor · **Structural conformance checker** · Today's lesson: C1–C6 · Reject · Invalid candidate · Evaluate · Conforming candidate

Notice that passing structural verification does not mean the candidate has been accepted.

It means the candidate is sufficiently well-formed to proceed to behavioural evaluation.

```mermaid
flowchart LR
    C["Creator<br/>proposes"] --> T["Transformation engine<br/>builds candidate"] --> K{"Structural conformance<br/>checker C1–C6"}
    K -->|invalid| R["Reject"]
    K -->|conforming| E["Behavioural evaluation"]
```

## 6.3. The six conformance conditions

Recall the formal representation of an executor:

$$
E=\langle S,T,s_0,F,cap,\Theta,U,B_E\rangle
$$

We define six complementary conditions for checking this model.

| Condition | Responsibility                          |
| --------- | --------------------------------------- |
| C1        | Structural validity and typing          |
| C2        | Control-flow completeness               |
| C3        | Graph reachability                      |
| C4        | Data-flow compatibility                 |
| C5        | Bounded iteration                       |
| C6        | Validation ordering and delivery policy |

An executor conforms when all applicable conditions hold:

$$
\boxed{\operatorname{Conforms}(E)= \bigwedge_{i=1}^{6}C_i(E)}
$$

We will examine each condition using the same running example. I will also distinguish basic structural checks from stronger runtime enforcement mechanisms that we should consider in our research.

## 6.4. C1 — Structural validity and typing

#### What problem does C1 address?

Suppose our creator proposes introducing this state:

```json
{
    "id": "AnalyzeIssue",
    "capability": "IssueAnalysis"
}
```

The transformation engine must first ensure that `IssueAnalysis` is a capability supported by our infrastructure.

Recall from Step 4 that each capability has a trusted implementation and a typed interface.

> 🖱️ **Original figure/widget content:** Valid state · AnalyzeIssue · IssueAnalysis · Registered capability · Invalid state · AnalyzeIssue · UnknownAnalysis · Unregistered capability

If the capability is not registered, the model interpreter cannot execute it.

#### What exactly do we check?

C1 checks unique state identifiers, registered capabilities, valid transition endpoints, initial and terminal states, parameter types, tool references, and applicable metamodel constraints.

For example, every transition must connect two existing states:

$$
\forall(u,g,v)\in T: u\in S\land v\in S
$$

Every state must reference a supported capability:

$$
\forall s\in S: cap(s)\in\mathsf{Cap}
$$

#### How does it work in practice?

```python
def check_C1(executor, capability_registry):
    ids = [s.id for s in executor.states]
    if len(ids) != len(set(ids)):
        return False
    if executor.initial_state not in executor.states:
        return False
    for state in executor.states:
        if state.capability.id not in capability_registry:
            return False
    for transition in executor.transitions:
        if transition.source not in executor.states:
            return False
        if transition.target not in executor.states:
            return False
    return True
```

This is an abbreviated teaching implementation, not the complete validator.

The important observation is that C1 requires no LLM reasoning. It consists of deterministic checks over model elements.

## 6.5. C2 — Control-flow completeness

#### What problem does C2 address?

Imagine that the creator accidentally removes the transition from `PickFile` to `ReadContext`.

The executor selects a file successfully, but it does not know what operation to execute next.

C2 prevents this problem by requiring a default continuation for every nonterminal state.

However, this becomes more complicated when we introduce guarded transitions.

### Understanding guarded transitions

Suppose a later executor contains a patch validation operation.

After validation, we have three possible situations:

| Validation outcome                                          | Next operation |
| ----------------------------------------------------------- | -------------- |
| Patch passes validation                                     | Deliver        |
| Patch fails and retry budget remains                        | WritePatch     |
| Patch fails without remaining budget, or verdict is unknown | Abort          |

We represent these decisions using transition guards.

$$
(\text{Validate},\text{patch\_valid},\text{Deliver})
$$

A guard is evaluated against the runtime store and resource information.

#### Interactive guarded transition simulator

> 🖱️ **Original figure/widget content:** Patch validation result · PASS · FAIL · UNKNOWN · Remaining retries · **2** · Selected next state · **WritePatch**

The executor attempts another repair.

Try selecting FAIL and setting the remaining retries to zero.

The `Abort` state provides a default continuation.

#### Why is transition priority important?

If more than one ordinary guard evaluates to true, the interpreter needs a deterministic selection policy.

For example:

```python
def select_transition(transitions, store):
    ordinary = sorted(
        [t for t in transitions if not t.is_default],
        key=lambda t: t.priority
    )
    for transition in ordinary:
        if evaluate_guard(transition.guard, store):
            return transition.target
    defaults = [
        t for t in transitions if t.is_default
    ]
    if len(defaults) != 1:
        raise RuntimeError("Invalid default continuation")
    return defaults[0].target
```

Here, smaller priority numbers are considered first.

The default is evaluated only when none of the ordinary guards succeeds.

This makes transition selection predictable even when the LLM's outputs are stochastic.

## 6.6. C3 — Graph reachability

C2 ensures that nonterminal states have continuations.

But it does not guarantee that every state can actually be reached from the beginning of the workflow.

We therefore introduce graph reachability analysis.

#### Forward reachability

Suppose our transformation creates `AnalyzeIssue` but fails to connect it.

Although `AnalyzeIssue` exists in the executor model, it can never execute.

The creator has introduced a modification that has no operational effect.

Forward reachability requires:

$$
\operatorname{Reach}(s_0)=S
$$

In simple language, starting from the initial state, we must be able to visit every state through directed graph edges.

#### Backward reachability

Now consider another situation.

`WritePatch` is reachable, but it cannot reach a terminal state.

Backward reachability requires every state to have at least one structural path to a terminal state.

$$
\forall s\in S: \operatorname{Reach}(s)\cap F\neq\varnothing
$$

#### How do we implement C3?

We can use breadth-first search (BFS) or depth-first search (DFS).

```python
from collections import deque
def reachable(start, adjacency):
    visited = set()
    queue = deque([start])
    while queue:
        state = queue.popleft()
        if state in visited:
            continue
        visited.add(state)
        for successor in adjacency[state]:
            if successor not in visited:
                queue.append(successor)
    return visited
```

To check backward reachability efficiently, reverse the edges and traverse from all terminal states.

The combined graph analyses can run in:

$$
O(|S|+|T|)
$$

This is inexpensive compared with running hundreds of software repair tasks using an LLM.

#### Important limitation

Structural reachability ignores whether a transition guard can actually become true.

For example, an edge with an always-false guard exists structurally but can never be taken during execution.

Therefore:

$$
\text{Structural reachability} \not\Rightarrow \text{Runtime reachability}
$$

And neither property independently guarantees termination.

## 6.7. C4 — Data-flow compatibility

This is one of the most important conditions in MD-RHE.

Recall that capabilities have typed input and output slots.

| State        | Required inputs       | Produced outputs |
| ------------ | --------------------- | ---------------- |
| Intake       | External task         | issue            |
| Search       | issue                 | search_results   |
| AnalyzeIssue | issue, search_results | analysis         |
| PickFile     | issue, search_results | selected_file    |
| ReadContext  | selected_file         | context          |
| WritePatch   | issue, context        | patch            |
| Deliver      | patch                 | submission       |

The `analysis` input to `PickFile` can additionally be optional in our original capability interface.

Suppose the creator incorrectly inserts `AnalyzeIssue` before `Search`.

> 🖱️ **Original figure/widget content:** **Intake** · Produces: issue · **AnalyzeIssue** · Requires: issue, search_results

search_results is missing!

**Search**

Produces: search_results

The model may be correctly typed under C1.

Every state may be connected under C2 and C3.

But the executor still cannot execute correctly because an operation consumes information that does not yet exist.

C4 detects this problem.

## 6.8. Data flow in branching workflows

Linear workflows are easy to analyze. Branching workflows require more careful reasoning.

Consider this executor:

In this example, suppose `analysis` has been made a mandatory input to `PickFile`.

```mermaid
flowchart LR
    S["Search"] -->|"Path A"| A["AnalyzeIssue"] --> P["PickFile<br/>requires analysis"]
    S -->|"Path B"| P
```

Path A provides:

$$
A=\{issue,search\_results,analysis\}
$$

Path B provides:

$$
B=\{issue,search\_results\}
$$

If we combine these sets using union, we obtain:

$$
A\cup B=\{issue,search\_results,analysis\}
$$

But this is misleading.

It only tells us that `analysis` is available on some path.

To determine what is available on every path, we must use intersection:

$$
A\cap B=\{issue,search\_results\}
$$

This technique is called **must-data-flow analysis**.

#### Interactive data-flow laboratory

> 🖱️ **Original figure/widget content:** Path A produces analysis · Path B produces analysis · PickFile requires analysis · Intersection (must)Union (may) · **Path A** · issue · search_results · analysis · **Path B** · issue · search_results · **∩** · **Available information at PickFile** · issue · search_results · Required information missing

Analysis cannot be guaranteed on both incoming paths.

Experiment with the two analysis modes.

This is precisely how compiler engineering techniques become useful for verifying AI agent harnesses.

## 6.9. Formal data-flow equations

We define two sets for every workflow state $s$.

- $IN(s)$: Information definitely available before execution.
- $OUT(s)$: Information definitely available after successful execution.

Let $Pred(s)$ represent the predecessors of state $s$.

Then:

$$
\boxed{IN(s)=\bigcap_{p\in Pred(s)}OUT(p)}
$$

If a state produces new information, its outgoing set is:

$$
OUT(s)=IN(s)\cup Gen(s)
$$

Where $Gen(s)$ represents the generated slots.

If executing a state invalidates previously produced information, we also introduce a kill set:

$$
OUT(s)=(IN(s)\setminus Kill(s))\cup Gen(s)
$$

For example, modifying a patch may invalidate its previous validation verdict.

Finally, the required inputs must satisfy:

$$
\boxed{Req(s)\subseteq IN(s)}
$$

We additionally check that each available slot has a compatible data type.

#### What happens when the workflow contains loops?

Consider:

> 🖼️ *Diagram in the original lesson (rendered labels: "ReadContextWritePatchValidateDeliverAbortValidInvalid and budget remainsOtherwise"). Reconstructed below where relevant.*

```mermaid
flowchart LR
    R["ReadContext"] --> W["WritePatch"] --> V{"Validate"}
    V -->|Valid| D["Deliver"]
    V -->|"Invalid and budget remains"| W
    V -->|Otherwise| A["Abort"]
```

On the first execution of `WritePatch`, no validation result exists.

On subsequent executions, a validation result may exist.

Therefore, `validation_result` cannot be a mandatory input to `WritePatch` unless it has been appropriately initialized.

To analyze cyclic workflows, we use fixed-point computation.

The algorithm repeatedly calculates the incoming and outgoing sets until they stop changing. For must-analysis, non-entry states are initially assigned the full finite slot universe, while the entry boundary contains only the actual initial inputs.

The intersection operation then progressively removes information that cannot be guaranteed.

This is a classical static program analysis technique applied to our executor models.

## 6.10. C5 — Bounded iteration and termination

Suppose the creator introduces patch validation and a repair loop.

This is potentially beneficial because an unsuccessful patch can be regenerated.

However, an uncontrolled loop could consume unlimited computational resources.

We introduce a budget condition:

$$
g=\text{patch\_invalid} \land\text{budget\_available}
$$

But simply introducing a budget guard is not enough.

What if the budget always remains unchanged?

We must define its execution semantics.

Let $b$ represent the number of remaining retries.

A retry is permitted only when:

$$
b>0
$$

Every retry must consume one budget unit:

$$
b'=b-1
$$

Because $b$ is a nonnegative integer and decreases on every retry, this particular loop cannot execute indefinitely.

Such a decreasing quantity is called a **ranking function**.

#### Interactive retry simulator

> 🖱️ **Original figure/widget content:** Maximum retries · 135 · Current attempt · **1** · Remaining retries · **3**

Select the current patch validation outcome.

Patch failsPatch passes

Reset execution

Select three retries and repeatedly fail the patch.

You will observe that the executor performs at most four patch-generation attempts: one initial attempt and three retries.

#### How do we detect loops automatically?

We can identify cyclic regions using strongly connected components (SCCs).

For example, `WritePatch` and `Validate` form an SCC because each can reach the other.

However, finding one budget-consuming edge inside an SCC does not prove every cycle is bounded. Some cycles might bypass that edge.

A stronger verification approach removes all edges that provably consume a finite, non-resettable budget and checks whether the remaining graph is acyclic.

An independently enforced global execution-step limit provides another layer of protection.

For actual wall-clock termination, individual LLM calls and tools must also have effective timeouts.

## 6.11. C6 — Validation ordering and delivery

Suppose the creator introduces a validation operation into the executor.

We want to ensure that successful delivery respects the validation policy.

> 🖱️ **Original figure/widget content:** Correct ordering · WritePatch · Validate · Deliver · Validation precedes delivery · Incorrect ordering · WritePatch · Deliver · Validate · Delivery precedes validation

Remember that our original executors $E_0$ and $E_1$ do not yet have mandatory internal patch validation. C6 applies according to the executor's required validation policy.

#### Problem 1 — Bypassing validation

> 🖼️ *Diagram in the original lesson (rendered labels: "WritePatchValidateDeliverBypass"). Reconstructed below where relevant.*

```mermaid
flowchart LR
    W["WritePatch"] --> V["Validate"] --> D["Deliver"]
    W -->|Bypass| D
    style D fill:#ffd6d6,stroke:#c00
```

The executor contains a validation state, but one execution path bypasses it.

To detect this, we can use dominator analysis or a graph-based bypass check.

A state $a$ dominates state $b$ when every structural path from the initial state to $b$ passes through $a$.

For a workflow with a single mandatory validation state, we can require:

$$
\text{Validate}\mathrel{\mathrm{dom}}\text{Deliver}
$$

But there is an even more subtle problem.

#### Problem 2 — Stale validation evidence

> 🖱️ **Original figure/widget content:** **WritePatch** · Produces patch P₁ · **Validate** · P₁ passes validation · **ModifyPatch** · Produces a different patch P₂ · **Deliver** · Attempts to submit P₂

P₂ has never been validated.

Validation dominates delivery, but the delivered patch is different from the validated patch.

Therefore, a stronger C6 condition should require a successful validation verdict that corresponds to the current patch.

We could enforce this using patch content hashes.

```python
def can_deliver(store):
    validation = store.get("validation")
    if validation is None:
        return False
    if validation["status"] != "PASS":
        return False
    current_hash = hash_patch(store["patch"])
    return current_hash == validation["patch_hash"]
```

In production, validation evidence should also be associated with the relevant repository snapshot and validation configuration.

This is a proposed strengthening of our delivery semantics, rather than a confirmed feature of the existing implementation.

Even this stronger mechanism does not guarantee complete software correctness. It guarantees compliance with the specified validation procedure, assuming trustworthy execution.

## 6.12. Using OCL to express constraints

OCL stands for Object Constraint Language.

Recall that Ecore defines the structure of our executor modelling language.

OCL allows us to express additional constraints that models must satisfy.

Think of Ecore as defining Java classes and OCL as defining invariants over instances of those classes.

#### Example 1 — Unique state identifiers

```text
context Executor
inv UniqueStateIdentifiers:
    self.states->isUnique(s | s.id)
```

This means that no two states belonging to the same executor may have identical identifiers.

#### Example 2 — Valid transition endpoints

```text
context Executor
inv ValidTransitionEndpoints:
    self.transitions->forAll(t |
        self.states->includes(t.source)
        and
        self.states->includes(t.target)
    )
```

Every transition must reference states belonging to the same executor.

#### Example 3 — Default transitions

```text
context Executor
inv DefaultContinuation:
    self.states
        ->reject(s | self.finalStates->includes(s))
        ->forAll(s |
            self.transitions
                ->select(t |
                    t.source = s and t.isDefault
                )
                ->size() = 1
        )
```

Every nonterminal state must have exactly one default continuation.

#### OCL versus Python

| OCL operation | Python equivalent            |
| ------------- | ---------------------------- |
| `forAll`      | `all()`                      |
| `exists`      | `any()`                      |
| `includes`    | `in`                         |
| `select`      | List comprehension           |
| `isUnique`    | Compare list and set lengths |
| `size()`      | `len()`                      |

We do not necessarily need an OCL execution engine in our implementation.

We can specify simpler invariants using OCL and implement equivalent checks in Python. Graph reachability and fixed-point data-flow analysis can use specialized algorithms.

The exact OCL feature names must correspond to our implemented Ecore metamodel.

## 6.13. Understanding execution semantics

Until now, we have examined how to verify an executor model.

But how does a valid model actually execute?

Execution semantics defines precisely what happens when the interpreter processes each state.

We represent the current execution configuration as:

$$
\gamma=\langle s,\sigma,b\rangle
$$

Where:

| Symbol       | Meaning                    |
| ------------ | -------------------------- |
| $s$      | Current workflow state     |
| $\sigma$ | Runtime data store         |
| $b$      | Remaining execution budget |

For example, our initial execution configuration might be:

$$
\gamma_0= \langle\text{Intake},\sigma_0,20\rangle
$$

After executing `Intake`, the interpreter records the issue, consumes one step, and selects `Search`.

$$
\gamma_1= \langle\text{Search},\sigma_1,19\rangle
$$

The executor model itself has not changed.

Only its execution configuration has changed.

### Interactive execution of our date-library example

### Executor E₁ runtime simulator

> 🖱️ **Original figure/widget content:** 0/7 steps · Current state · **Intake** · Remaining steps · **20** · Intake · Next · Search · AnalyzeIssue · PickFile · ReadContext · WritePatch · Deliver · **Runtime store σ**\

No workflow-produced information yet.

ResetExecute Intake

Notice how each state consumes information already available in the runtime store and produces new information.

The creator's transformation changed the persistent executor model. The interpreter is now executing that model.

These are two different processes.

$$
\underbrace{E_0\rightarrow E_1}_{\text{Harness evolution}}
$$

$$
\underbrace{\gamma_0\rightarrow\gamma_1 \rightarrow\cdots\rightarrow\gamma_7}_{\text{Runtime execution}}
$$

## 6.14. How the trusted interpreter works

A simplified interpreter for our executor models could be implemented as follows:

```python
def execute(executor, task, registry):
    current = executor.initial_state
    store = initialize_store(task)
    budget = initialize_budget(executor)
    while True:
        # Enforce the execution budget.
        if not budget.has_steps():
            return failure("Budget exhausted")
        budget.consume_step()
        # Resolve the capability implementation.
        capability = current.capability
        operation = registry[capability.id]
        # Check required input slots.
        validate_inputs(capability, store)
        # Execute the operation.
        outputs = operation(
            store, current, budget
        )
        # Check produced output slots.
        validate_outputs(capability, outputs)
        # Update the runtime information.
        update_store(store, outputs)
        # Handle termination.
    # ... [code truncated in the original lesson export]
```

This implementation is illustrative. The production interpreter must additionally handle operation failures, timeouts, resource limits, tool permissions, and validation policies.

#### Why must the interpreter be trusted?

Suppose the creator can modify the interpreter itself.

It could remove the budget enforcement, disable input checking, or bypass mandatory validation.

That would undermine the guarantees of our approach.

> 🖱️ **Original figure/widget content:** **Creator** · LLM-based improvement decisions · **Mutable executor model** · States, transitions, instructions and parameters · **Trust boundary** · Trusted infrastructure · Metamodel validator · Transformation primitives · Capability registry · Model interpreter · Budget enforcement · Behavioural evaluator

The creator can modify permitted model elements but cannot rewrite the mechanisms that enforce their constraints.

```mermaid
flowchart TB
    C["Creator<br/>LLM-based improvement decisions"] --> M["Mutable executor model<br/>states · transitions · instructions · parameters"]
    subgraph T["Trusted infrastructure (outside the trust boundary)"]
        V1["Metamodel validator"]
        V2["Transformation primitives"]
        V3["Capability registry"]
        V4["Model interpreter"]
        V5["Budget enforcement"]
        V6["Behavioural evaluator"]
    end
    M --> T
    C -. "cannot modify" .-x T
```

This separation is an important architectural principle of MD-RHE.

## 6.15. Complete structural verification laboratory

You now understand all six conditions.

Use the following interactive laboratory to examine different modifications proposed by the creator.

### Executor conformance checker

Proposed modificationCorrect issue analysis insertion

AnalyzeIssue is inserted after Search and before PickFile, with compatible typed interfaces.

Verify candidateTeaching simulation with other constraints assumed satisfied; not an actual Ecore validation engine.

Try every modification and identify which constraints are violated.

➕ See the nine-modification table in the first version (§6.20 enrichment). It applies unchanged to this laboratory.

A single modification may violate several conditions simultaneously.

## 6.16. Why this matters for recursive harness improvement

Recall the central problem identified in *Improving the Improver: Does Recursive Harness Improvement Emerge in Web Search Agents?*

Autonomous creator evolution can accumulate modifications without accumulating improvement capability. Even effective creators may struggle to identify the effects of modifications across multiple generations.

Structural verification addresses one part of this larger problem.

It allows our system to eliminate certain classes of defective modifications without relying on the creator to discover them through expensive execution.

#### Potential computational savings

#### Static verification cost simulator

> 🖱️ **Original figure/widget content:** Candidate harnesses · **100** · Structurally invalid candidates · **35%** · Evaluation tasks per candidate · **50** · Without static verification · **5,000** · With static verification · **3,250** · Potential task executions avoided · **1,750**

Hypothetical calculation assuming identical evaluation budgets and no other early-rejection mechanism. Actual savings require empirical measurement.

This suggests a concrete research question for our paper:

> To what extent does model-based structural verification reduce the computational cost of recursive harness evolution by identifying invalid modifications before task execution?

We could investigate this through an ablation study comparing MD-RHE with and without structural filtering.

However, structural verification alone cannot guarantee increasing creator capability $\Phi$.

That remains an empirical question.

## 6.17. What you must remember from this lesson

| Concept             | What it establishes                                                |
| ------------------- | ------------------------------------------------------------------ |
| C1                  | Model elements are correctly typed and defined.                    |
| C2                  | Nonterminal states have default continuations.                     |
| C3                  | States are structurally reachable and have paths to terminals.     |
| C4                  | Required typed information is available before consumption.        |
| C5                  | Iteration is constrained by trusted resource enforcement.          |
| C6                  | Successful delivery respects applicable validation requirements.   |
| OCL                 | Provides declarative specifications of model constraints.          |
| Execution semantics | Defines how the interpreter executes model states and transitions. |

The most important distinction is:

$$
\boxed{ \text{Structural correctness} \not\Rightarrow \text{Behavioural effectiveness} }
$$

A structurally valid agent can still produce incorrect software repairs.

## Check your understanding

Complete this quiz before moving to Step 7.

### Step 6 quiz

12 questions

**1. The creator introduces an unregistered capability. Which condition primarily detects it?**

- C1 — Structural typing
- C3 — Reachability
- C4 — Data flow
- C6 — Validation

**2. Validate has only one outgoing transition, enabled when a patch passes. What is missing when the patch fails?**

- A capability identifier
- A default continuation
- A model transformation
- A new LLM

**3. AnalyzeIssue exists but cannot be reached from Intake. Which technique detects this?**

- Behavioural evaluation
- Creator capability measurement
- Forward graph reachability
- Patch validation

**4. Every state has a structural path to a terminal state. Does this guarantee runtime termination?**

- Yes, for every possible guard
- Yes, if the executor is correctly typed
- Yes, if validation exists
- No, cycles and guard semantics may prevent termination

**5. Path A produces issue, results and analysis. Path B produces issue and results. What is definitely available at their join?**

- All three slots
- issue and results
- Only analysis
- Only results

**6. WritePatch executes before Validate on its first attempt. Can validation_result be required without an initial value?**

- No, because the first execution cannot obtain it
- Yes, because Validate exists in the graph
- Yes, because retries produce it
- Yes, because the LLM can infer it

**7. A loop has a budget guard, but the budget never decreases. What can we conclude?**

- The loop is bounded by the guard alone
- The executor necessarily terminates
- The guard does not establish termination
- The model necessarily fails C1

**8. A patch P1 passes validation and is then modified into P2. What does strengthened C6 require?**

- Deliver P2 using P1's verdict
- Deliver P2 if Validate is reachable
- Ignore validation because P1 passed
- Obtain successful validation evidence for P2

**9. What is the primary purpose of OCL?**

- Train LLMs
- Express constraints over models
- Execute software repair benchmarks
- Measure creator capability

**10. During ordinary execution of a fixed executor, which artifact changes?**

- The runtime configuration
- The executor metamodel
- The Ecore meta-metamodel
- The creator's transformation library

**11. Why should the creator not be allowed to rewrite the trusted interpreter?**

- Because models cannot be interpreted
- Because the creator must use another LLM
- Because it could bypass verification and resource constraints
- Because transformations cannot modify models

**12. A candidate passes C1–C6. What should happen next?**

- Automatically commit the candidate
- Declare recursive improvement established
- Assume every generated patch is correct
- Proceed to behavioural evaluation

*[Check my understanding]*

> ✅ **Answer key (➕)** — 1: C1 · 2: A default continuation · 3: Forward graph reachability · 4: No, cycles and guard semantics may prevent termination · 5: issue and results · 6: No, the first execution cannot obtain it · 7: The guard does not establish termination · 8: Obtain successful validation evidence for P2 · 9: Express constraints over models · 10: The runtime configuration · 11: It could bypass verification and resource constraints · 12: Proceed to behavioural evaluation.

### One deeper question before moving forward

Suppose our executor passes all six conformance conditions, but we obtain the following hypothetical evaluation results:

| Observation                              | Result |
| ---------------------------------------- | ------ |
| Structural conformance                   | PASS   |
| Harness execution errors                 | 0      |
| Evaluated GitHub issues                  | 100    |
| Successfully resolved                    | 30     |
| Correct file but wrong function selected | 45     |
| Other failures                           | 25     |

The executor is structurally correct, but its repair performance is poor.

How should the creator discover that the next useful improvement might be introducing `ElementLocalization`, rather than adding more issue analysis or increasing the patch-generation budget?

This is the subject of **Step 7 — Execution evidence and failure diagnosis**.

We will learn how the creator converts raw execution traces into structured evidence, identifies recurring failure patterns, formulates diagnostic hypotheses, and selects potentially useful transformations.


---

# Step 7 — Execution evidence and failure diagnosis

> **Course progress (original header):** MD-RHE course progressLesson 7 of 15 · 46.7% · Step 1: Agents and harnesses · Step 2: Creator–executor architecture · Step 3: Recursive harness improvement and Phi · Step 4: Executor metamodels · Step 5: Model-to-model transformations · Step 6: Structural conformance and execution semantics · Step 7: Execution evidence and failure diagnosis

> **Step 7 at a glance (➕)**
> - **Question:** a valid executor still fails 70% of tasks. *Which* capability should change?
> - **Pipeline:** trace → evidence → diagnosis → transformation proposal.
> - **Discipline:** facts (evidence) ≠ hypotheses (diagnoses) ≠ validated improvements.
> - **Methodology risks:** oracle leakage, survivorship in reference patches, single-failure overreaction.

In Step 6, we learned how to determine whether an executor is structurally valid. We introduced C1–C6, graph reachability, data-flow analysis, guarded transitions, and bounded execution.

However, a structurally valid executor can still perform poorly.

Today's fundamental question is:

**How does the creator determine what is wrong with an executor's harness and identify which transformation could improve it?**

This lesson connects runtime execution, failure diagnosis, model-driven engineering, and automated harness improvement.

We will continue using our Python date-library example. The concrete evidence schemas, diagnostic predicates, and numerical examples are teaching realizations of the research design, not verified production implementation details or experimental findings.

## 7.1. Why do we need execution evidence?

Imagine that our initial executor $E_0$ has been evaluated on 100 software repair tasks.

We receive the following hypothetical results.

#### Initial executor evaluation

> 🖱️ **Original figure/widget content:** Resolved issues · **30** · Unresolved issues · **70**

Resolve rate: 30% — hypothetical teaching data.

> 🖱️ **Original figure/widget content:** Structural conformance · PASS · Harness execution errors · **0**

We know that our executor is performing poorly. But we do not know why.

Several explanations are possible:

- The search operation retrieves irrelevant files.
- File localization selects the wrong file.
- The executor identifies the correct file but modifies the wrong function.
- Context retrieval provides insufficient source code.
- Patch generation produces incorrect changes.
- The executor delivers patches without adequate validation.

If we give the creator only the resolve rate of 30%, it cannot reliably distinguish these problems.

It may randomly modify prompts, add workflow steps, or increase the number of LLM calls.

We want a more systematic approach.

#### Three levels of information

| Information           | Example                                                                | What it tells us                  |
| --------------------- | ---------------------------------------------------------------------- | --------------------------------- |
| Outcome               | The repair failed                                                      | Whether the task succeeded        |
| Execution evidence    | The executor selected `api.py` and modified `parse_date()`             | What happened during execution    |
| Diagnostic hypothesis | File localization may have focused on the symptom instead of its cause | Why the execution may have failed |

These three levels must remain separate throughout our approach.

An observed failure is a fact. An explanation of its cause is a hypothesis that requires further investigation.

```mermaid
flowchart LR
    O["Outcome<br/>repair failed"] --> E["Execution evidence<br/>selected api.py, modified parse_date()"] --> H["Diagnostic hypothesis<br/>localization focused on the symptom?"]
    style O fill:#e3f2fd
    style E fill:#e8f5e9
    style H fill:#fff3cd
```

## 7.2. Where does evidence fit into MD-RHE?

Until now, we have concentrated on the creator and executor models.

We now introduce another important artifact: the execution evidence model.

Execution evidence connects executor behaviour to creator decisions.

The creator should not modify the executor based exclusively on abstract reasoning about its workflow.

It should examine how the workflow actually behaves on representative development tasks.

This establishes an evidence-driven feedback loop.

The executor model describes what the agent is designed to do. The evidence model describes what the agent actually did. The creator uses the difference between intended and observed behaviour to formulate improvements.

```mermaid
flowchart LR
    EM["Executor model<br/>(intended behaviour)"] --> RUN["Trusted interpreter<br/>+ instrumentation"]
    RUN --> TR["Raw trace"] --> EX["Evidence extractor"] --> EV["Evidence model"]
    EV --> DG["Diagnostic rules"] --> HY["Hypotheses"]
    HY --> CR["Creator: select / synthesize rule"]
    EM --> CR
    CR --> TA["Transformation proposal"]
```

## 7.3. Returning to our date-library example

Recall the original defective implementation.

```python
# core/calendar.py
from datetime import date, timedelta
def _normalize_day(year, month, day):
    return date(year, month, 1) + timedelta(days=day - 1)
class Date:
    @staticmethod
    def from_parts(year, month, day):
        return _normalize_day(year, month, day)
```

Another file provides a public API.

```python
# api.py
from core.calendar import _normalize_day
def parse_date(text):
    year, month, day = map(int, text.split("-"))
    return _normalize_day(year, month, day)
```

The GitHub issue reports:

> Calling `parse_date("2024-02-30")` returns March 1 instead of raising a ValueError.

The problem resides in `_normalize_day()` because its date arithmetic permits overflowing days.

However, $E_0$ modifies the wrapper.

```python
def parse_date(text):
    year, month, day = map(int, text.split("-"))
    # Validate the date inside the wrapper.
    date(year, month, day)
    return _normalize_day(year, month, day)
```

Assuming the necessary `date` import is added, this patch fixes the reported public API.

But it does not repair the shared helper.

Consider the following tests:

```python
import pytest
def test_parse_date_invalid():
    with pytest.raises(ValueError):
        parse_date("2024-02-30")
def test_from_parts_invalid():
    with pytest.raises(ValueError):
        Date.from_parts(2024, 2, 30)
def test_valid_date():
    assert parse_date("2024-02-29") == date(2024, 2, 29)
```

The expected illustrative evaluation is:

#### Evaluating the incomplete repair

**test_parse_date_invalid**

The modified wrapper rejects invalid dates.

PASS

**test_from_parts_invalid**

The shared helper remains defective.

FAIL

**test_valid_date**

Valid date behaviour is preserved.

PASS

The executor has failed to resolve the issue completely.

But how should the creator discover the relevant harness weakness?

We begin by collecting an execution trace.

## 7.4. What is an execution trace?

An execution trace is an ordered record of events that occurred while the executor processed a task.

In Step 6, we introduced the runtime configuration:

$$
\gamma=\langle s,\sigma,b\rangle
$$

During execution, the runtime configuration changes:

$$
\gamma_0\rightarrow\gamma_1 \rightarrow\cdots\rightarrow\gamma_n
$$

An execution trace records selected information about these changes.

For example:

$$
\tau=\langle e_0,e_1,\ldots,e_n\rangle
$$

Each $e_i$ represents an execution event.

#### Interactive trace inspector

Select each execution event below to examine what our executor did during the failed date-library repair.

### Execution trace — Run 001

1Intake2Search3PickFile4ReadContext5WritePatch6Deliver7External evaluation

> 🖱️ **Original figure/widget content:** **PickFile** · FileLocalizationInput · Issue and ranked search results · Output · api.py · Recorded observation

The executor selects the file containing the reported public API.

Previous eventNext event

Notice that this trace records much more information than a final PASS or FAIL result.

➕ **Run 001, all seven events** (the widget showed event 3)

| # | Event | Capability | Input | Output / observation |
| --- | --- | --- | --- | --- |
| 1 | Intake | Intake | GitHub issue | issue text |
| 2 | Search | CodeSearch | issue | [api.py, core/calendar.py] |
| 3 | PickFile | FileLocalization | issue, ranked results | **api.py** (file naming the public API) |
| 4 | ReadContext | ContextRetrieval | api.py | parse_date() source |
| 5 | WritePatch | PatchGeneration | issue, context | validation added in parse_date() |
| 6 | Deliver | Deliver | patch | submission |
| 7 | External evaluation | (trusted evaluator) | submission | 2 PASS, 1 FAIL (test_from_parts_invalid) |

We can examine where the executor searched, what it selected, which information it retrieved, what it modified, and how it terminated.

This provides the foundation for failure diagnosis.

## 7.5. How do we collect execution traces?

We do not want the executor's LLM to describe its own execution from memory.

For example, asking the LLM:

> Please tell us which files you searched and why your patch failed.

could produce an incomplete or inaccurate account.

Instead, we instrument the trusted interpreter.

#### What is instrumentation?

Instrumentation means adding recording mechanisms to a running system so that its actions and outcomes can be observed.

Recall our interpreter from Step 6.

```text
outputs = operation(store, current, budget)
```

We can extend it to record an event before and after executing each operation.

```python
from time import monotonic
def execute_state(state, store, registry, trace, budget):
    operation = registry[state.capability.id]
    inputs = extract_input_slots(state, store)
    event = {
        "state_id": state.id,
        "capability": state.capability.id,
        "inputs": summarize(inputs),
        "budget_before": budget.snapshot()
    }
    start = monotonic()
    try:
        outputs = operation(
            store, state, budget
        )
        validate_outputs(state.capability, outputs)
        event["outputs"] = summarize(outputs)
        event["status"] = "SUCCESS"
        return outputs
    except Exception as error:
        event["status"] = "ERROR"
        event["error_type"] = type(error).__name__
        raise
    finally:
        event["duration"] = monotonic() - start
        event["budget_after"] = budget.snapshot()
        trace.append(event)
```

This is a simplified instrumentation mechanism. A complete implementation would also record transition selection, LLM usage, tool invocations, artifact identifiers, and run termination status.

#### What should we record?

| Evidence category     | Example                                             |
| --------------------- | --------------------------------------------------- |
| Execution identity    | Run ID, task ID, executor version                   |
| Control flow          | Executed states and transitions                     |
| Data flow             | Available inputs and produced outputs               |
| Repository operations | Files searched, read, or modified                   |
| LLM interactions      | Request identifiers, output references, token usage |
| Tool operations       | Search results, test execution outcomes             |
| Resources             | Execution time, tokens, retries                     |
| Errors                | Exceptions, missing outputs, timeouts               |
| Final outcome         | Resolved, unresolved, unknown                       |

We should not necessarily retain every raw prompt or source-code fragment indefinitely. Large artifacts can be referenced through identifiers, with appropriate storage limits and privacy controls.

The essential requirement is that evidence remains sufficiently detailed and traceable to its source.

➕ **One recorded event, as the instrumentation above would emit it** (illustrative)

```json
{
  "state_id": "PickFile",
  "capability": "FileLocalization",
  "inputs": {"issue": "parse_date accepts 2024-02-30", "search_results": ["api.py", "core/calendar.py"]},
  "budget_before": {"steps": 17, "llm_calls": 18},
  "outputs": {"selected_file": "api.py"},
  "status": "SUCCESS",
  "duration": 2.41,
  "budget_after": {"steps": 16, "llm_calls": 17}
}
```

The `finally` clause guarantees that an event is recorded even when the operation raises. Without it, the most diagnostic runs (the crashing ones) would be missing from the evidence.

## 7.6. Execution trace versus evidence model

This distinction is central to our model-driven approach.

A raw execution trace may contain thousands of events.

For example:

```json
{
    "event": "tool_execution",
    "tool": "repository_search",
    "query": "parse_date invalid February",
    "results": [
        "api.py",
        "core/calendar.py"
    ]
}
```

This is useful, but the creator needs information organized around meaningful concepts.

We therefore introduce an **evidence extraction mechanism**.

**Raw execution trace**

Repository searches, file reads, LLM requests, transitions and test logs.

**Evidence extractor**

Parses, normalizes, aggregates and links recorded observations.

> 🖱️ **Original figure/widget content:** **Structured evidence model** · Candidate files: api.py, core/calendar.py · Selected file: api.py · Modified file: api.py · Failed tests: test_from_parts_invalid · **Diagnostic mechanism**

Identifies possible failure types and relevant harness weaknesses.

The extractor does not need to explain why the task failed.

Its primary responsibility is to convert raw execution events into structured observations.

For example:

```python
def extract_modified_files(trace):
    files = set()
    for event in trace:
        if event["capability"] == "PatchGeneration":
            files.update(
                event["outputs"].get(
                    "modified_files", []
                )
            )
    return files
```

Where possible, modified files should be obtained directly by parsing the actual patch rather than trusting a self-reported LLM field.

Evidence extraction and failure diagnosis are two separate operations.

| Evidence extraction            | Failure diagnosis                       |
| ------------------------------ | --------------------------------------- |
| Determines what happened       | Explores why it happened                |
| Primarily deterministic        | May involve heuristic or LLM reasoning  |
| Produces observations          | Produces hypotheses                     |
| Based on execution artifacts   | Based on evidence and domain knowledge  |
| Example: `api.py` was modified | Example: localization may be inadequate |

This separation improves transparency and helps prevent unsupported diagnostic conclusions.

## 7.7. Designing an evidence metamodel

In Step 4, we introduced the executor metamodel $MM_E$.

We can apply the same MDE principles to execution evidence.

Let us call a possible evidence metamodel:

$$
MM_{\mathrm{Ev}}
$$

This notation introduces a teaching abstraction for representing execution evidence explicitly.

The metamodel defines the kinds of evidence objects that can exist and how they relate to each other.

Diagnostic hypotheses reference observations but remain distinct from observed facts. Hypotheses may also be maintained in a separate diagnostic model.

➕ *(Reconstruction of the evidence metamodel $MM_{Ev}$.)*

```mermaid
classDiagram
    class ExecutionRun { id; executorVersion; taskId; terminationStatus }
    class StateEvent { stateId; capability; status; duration }
    class Observation { kind; value }
    class SearchObservation { candidateFiles }
    class LocalizationObservation { selectedFiles }
    class PatchObservation { modifiedFiles; modifiedFunctions }
    class EvaluationOutcome { resolved; passedTests; failedTests }
    class DiagnosticHypothesis { failureType; suspectedCapability; confidence }
    ExecutionRun "1" *-- "*" StateEvent
    StateEvent "1" *-- "*" Observation
    Observation <|-- SearchObservation
    Observation <|-- LocalizationObservation
    Observation <|-- PatchObservation
    ExecutionRun "1" *-- "1" EvaluationOutcome
    DiagnosticHypothesis "*" --> "1..*" Observation : supportedBy
```

The `supportedBy` reference is what makes every hypothesis traceable to facts.

#### Why use a metamodel instead of arbitrary log files?

An explicit evidence metamodel allows us to:

- Query execution information consistently across different executors.
- Associate observations with capability types rather than implementation names.
- Define reusable diagnostic predicates.
- Trace a diagnostic hypothesis back to the events supporting it.
- Compare execution behaviour across executor generations.
- Preserve evidence required for later transformation provenance and rollback.

This is another instance of applying conventional model-driven engineering to recursive harness improvement.

## 7.8. A concrete evidence model instance

Here is a simplified evidence model for our failed date-library execution.

```yaml
execution_run:
  id: Run001
  executor_version: E0
  task_id: DateLibrary-InvalidDate

  termination:
    status: COMPLETED

  search:
    capability: CodeSearch
    candidate_files:
      - api.py
      - core/calendar.py

  localization:
    capability: FileLocalization
    selected_files:
      - api.py

  context_retrieval:
    retrieved_files:
      - api.py
    retrieved_functions:
      - parse_date

  patch:
    modified_files:
      - api.py
    modified_functions:
      - parse_date

  internal_validation:
    status: NOT_EXECUTED

  external_evaluation:
    resolved: false
    passed_tests:
      - test_parse_date_invalid
      - test_valid_date
    failed_tests:
      - test_from_parts_invalid
```

Notice that the execution status is `COMPLETED`, even though the repair failed.

The executor successfully completed its workflow without crashing.

It simply produced an inadequate solution.

This gives us another important distinction.

| Outcome          | Meaning                                                             |
| ---------------- | ------------------------------------------------------------------- |
| Harness failure  | The agent cannot complete its execution correctly.                  |
| Task failure     | The agent completes its execution but produces an incorrect result. |
| Resource failure | Execution terminates because its resource limit is reached.         |
| Unknown outcome  | The evaluator cannot reliably determine success or failure.         |

Our diagnostic mechanism must handle these different outcomes differently.

For example, an unknown evaluation result caused by a broken test environment should not automatically be diagnosed as a patch-generation failure.

## 7.9. What is a failure type?

A failure type is a category describing a particular kind of unsuccessful behaviour.

Rather than allowing the creator to generate arbitrary explanations with inconsistent terminology, we can provide a controlled vocabulary of failure types.

For automated software repair, an illustrative vocabulary is:

SearchMiss

Relevant source code was not retrieved.Potentially relevant capability: CodeSearch

WrongFileLocalization

The executor selected an inappropriate source file.Potentially relevant capability: FileLocalization

WrongElementLocalization

The selected file was appropriate, but the modified program element was not.Potentially relevant capability: ElementLocalization

InsufficientContext

Important information was absent from the context provided for repair.Potentially relevant capability: ContextRetrieval

InvalidPatch

The patch was malformed, inapplicable or failed required checks.Potentially relevant capability: PatchGeneration

ValidationGap

An inadequate validation procedure failed to identify a problem.Potentially relevant capability: PatchValidation

BudgetExhaustion

The executor exhausted its permitted resources before completing the task.Potentially relevant capability: Resource management

UnclassifiedFailure

Available evidence is insufficient for a more specific diagnosis.Potentially relevant capability: Unknown

These names illustrate a diagnostic vocabulary; the exact enumeration should be aligned with the implemented creator metamodel.

➕ **The failure vocabulary as a table**

| Failure type | Meaning | Potentially relevant capability |
| --- | --- | --- |
| SearchMiss | Relevant source code was not retrieved | CodeSearch |
| WrongFileLocalization | An inappropriate source file was selected | FileLocalization |
| WrongElementLocalization | Right file, wrong program element | ElementLocalization |
| InsufficientContext | Important information missing from the repair context | ContextRetrieval |
| InvalidPatch | Malformed, inapplicable, or failed required checks | PatchGeneration |
| ValidationGap | Validation failed to catch a problem | PatchValidation |
| BudgetExhaustion | Resources ran out before completion | Resource management |
| UnclassifiedFailure | Evidence insufficient for a specific diagnosis | Unknown |

#### Why is a controlled failure vocabulary useful?

Suppose one LLM describes a problem as:

> The agent cannot locate the actual source of the defect.

Another says:

> The model focuses excessively on the reported file.

A third says:

> The executor chooses the wrong module.

These explanations might refer to the same underlying category:

```text
WrongFileLocalization
```

A controlled vocabulary allows us to aggregate failures, query their frequencies, associate them with transformation rules, and compare results across generations.

However, a failure type does not necessarily identify a proven root cause. It can represent an observable failure pattern or a diagnostic hypothesis.

## 7.10. What is a diagnostic rule?

In Step 5, we studied transformation rules.

A transformation rule answers:

> How should we modify the executor?

A diagnostic rule answers a different question:

> What kind of failure might explain the observed behaviour?

We can represent a diagnostic rule as:

$$
D=\langle P_D,f_D,c_D\rangle
$$

Where:

| Symbol    | Meaning                                  |
| --------- | ---------------------------------------- |
| $P_D$ | Predicate evaluated against evidence     |
| $f_D$ | Inferred failure type                    |
| $c_D$ | Suspected capability or harness weakness |

When the evidence satisfies the diagnostic predicate, the rule produces a diagnostic hypothesis.

$$
P_D(\mathrm{Ev})=\text{true}
$$

$$
D(\mathrm{Ev})\longrightarrow \text{DiagnosticHypothesis}
$$

Unlike a transformation rule, the diagnostic rule does not modify the executor.

#### Diagnostic rule versus transformation rule

> 🖱️ **Original figure/widget content:** Diagnostic rule · Execution evidence · Diagnostic predicate · Failure hypothesis · Identifies a possible problem · Transformation rule · Executor model · Transformation actions · Candidate executor · Proposes a possible solution

This distinction will become especially important in Step 10, where the creator can evolve both its diagnostic rules and its transformation rules.

## 7.11. Developing a concrete diagnostic rule

Let us develop a diagnostic rule for `WrongFileLocalization`.

Suppose our development benchmark provides a reference patch indicating which source files were modified by a known repair.

Define three sets:

$$
F_{\mathrm{search}}
$$

Files retrieved during repository search.

$$
F_{\mathrm{selected}}
$$

Files selected by the executor for repair.

$$
F_{\mathrm{reference}}
$$

Files modified by the benchmark's reference patch.

For our running example:

$$
F_{\mathrm{search}}= \{\text{api.py},\text{core/calendar.py}\}
$$

$$
F_{\mathrm{selected}}= \{\text{api.py}\}
$$

$$
F_{\mathrm{reference}}= \{\text{core/calendar.py}\}
$$

We observe:

$$
F_{\mathrm{search}}\cap F_{\mathrm{reference}} \neq\varnothing
$$

But:

$$
F_{\mathrm{selected}}\cap F_{\mathrm{reference}} =\varnothing
$$

The search operation retrieved the reference-repair file, but the localization operation did not select it.

If the submitted patch also failed the task, this pattern supports a possible localization failure.

#### Diagnosing the date-library failure

#### Concrete diagnostic predicate

```python
def diagnose_wrong_file_localization(evidence):
    if evidence["resolved"] is not False:
        return None
    reference = evidence.get("reference_files")
    if not reference:
        return None
    reference = set(reference)
    searched = set(evidence["search_results"])
    selected = set(evidence["selected_files"])
    reference_retrieved = bool(
        searched.intersection(reference)
    )
    reference_selected = bool(
        selected.intersection(reference)
    )
    if reference_retrieved and not reference_selected:
        return {
            "failure_type": "WrongFileLocalization",
            "suspected_capability": "FileLocalization",
            "basis": "Reference file retrieved but not selected"
        }
    return None
```

#### An important research limitation

Reference patches are not necessarily the only valid repairs.

An executor could successfully repair a defect by modifying different files.

Therefore, disagreement with the reference patch is not sufficient to prove incorrect localization. Our predicate also requires an unsuccessful task outcome, and its output remains a hypothesis.

This distinction prevents us from treating reference-patch agreement as equivalent to software correctness.

🧪 **Running the predicate (executed)**

```python
run001 = {"resolved": False, "search_results": ["api.py", "core/calendar.py"],
          "selected_files": ["api.py"], "reference_files": ["core/calendar.py"]}
print(diagnose_wrong_file_localization(run001))
print(diagnose_wrong_file_localization({**run001, "search_results": ["api.py", "utils.py"]}))
```

```text
{'failure_type': 'WrongFileLocalization', 'suspected_capability': 'FileLocalization', 'basis': 'Reference file retrieved but not selected'}
None
```

The second call returns `None` because the reference file was never retrieved, so that run belongs to SearchMiss, not WrongFileLocalization.

## 7.12. Distinguishing search failure from localization failure

This is one of the most useful practical applications of structured evidence.

Imagine two unsuccessful executors.

> 🖱️ **Original figure/widget content:** **Executor A** · Search results · api.py · utils.py · Reference file not retrieved · Possible diagnosis · **SearchMiss**

Investigate CodeSearch.

> 🖱️ **Original figure/widget content:** **Executor B** · Search results · api.py — selected · core/calendar.py · Reference file not selected · Possible diagnosis · **WrongFileLocalization**

Investigate FileLocalization.

Both executors may ultimately modify `api.py`.

Both may fail exactly the same tests.

However, their execution traces reveal different possible problems.

Executor A did not retrieve the relevant file. Executor B retrieved it but did not select it.

Consequently, the creator should consider different transformations.

| Failure hypothesis       | Potential transformation                                      |
| ------------------------ | ------------------------------------------------------------- |
| SearchMiss               | Increase search coverage or introduce another search strategy |
| WrongFileLocalization    | Introduce issue analysis or improve localization instructions |
| WrongElementLocalization | Introduce element localization                                |
| InsufficientContext      | Retrieve related definitions or expand context                |
| InvalidPatch             | Introduce validation and bounded regeneration                 |

The important principle is to identify the earliest supported point of failure rather than automatically modifying the final patch-generation operation.

➕ **"Earliest supported point of failure" as a decision tree**

```mermaid
flowchart TD
    U{"Task unresolved?"} -->|no| OK["No diagnosis"]
    U -->|"unknown"| UNK["Unknown outcome: do not blame the harness"]
    U -->|yes| S{"Reference file retrieved?"}
    S -->|no| SM["SearchMiss → CodeSearch"]
    S -->|yes| F{"Reference file selected?"}
    F -->|no| WF["WrongFileLocalization → FileLocalization"]
    F -->|yes| E{"Reference element identified?"}
    E -->|no| WE["WrongElementLocalization → ElementLocalization"]
    E -->|yes| C{"Required context observed?"}
    C -->|no| IC["InsufficientContext → ContextRetrieval"]
    C -->|yes| IP["InvalidPatch / ValidationGap → PatchGeneration / Validation"]
```

## 7.13. Interactive failure diagnosis laboratory

Change the following execution observations and examine how different diagnostic rules respond.

### Diagnostic rule simulator

> 🖱️ **Original figure/widget content:** External task outcome · FailedResolvedUnknown · Reference repair file retrieved during search · Reference repair file selected · Reference program element identified · Required source context observed · Primary diagnostic hypothesis

### WrongFileLocalization

Potential transformation

**Insert IssueAnalysis before FileLocalization**

This simulator uses a simplified priority-ordered diagnostic strategy. It assumes reference information is available only for permitted development analysis.

Try the following sequence:

1. Remove the reference file from the search results.
2. Restore it but leave it unselected.
3. Select the file but not the relevant function.
4. Identify the function but omit required context.
5. Provide all relevant information while leaving the task unresolved.

You will observe that different execution observations suggest different harness improvements.

In a real system, multiple hypotheses can coexist. The first matching diagnostic rule should not automatically be treated as the definitive root cause.

➕ **The five suggested simulator experiments**

| # | Observation change | Primary hypothesis | Suggested transformation |
| --- | --- | --- | --- |
| 1 | Reference file not retrieved | SearchMiss | Increase search coverage / another search strategy |
| 2 | Retrieved but not selected | WrongFileLocalization | Insert IssueAnalysis before FileLocalization |
| 3 | File selected, element missed | WrongElementLocalization | Introduce element localization |
| 4 | Element found, context missing | InsufficientContext | Retrieve related definitions |
| 5 | Everything observed, still unresolved | InvalidPatch (or unclassified) | Validation + bounded regeneration |

## 7.14. Why diagnosis is not the same as causal explanation

Suppose our creator detects `WrongFileLocalization`.

Can we conclude that poor file localization caused the repair failure?

Not necessarily.

Consider three possible explanations.

| Hypothesis | Possible underlying problem                                                                          |
| ---------- | ---------------------------------------------------------------------------------------------------- |
| H1         | The file-localization instruction focuses too heavily on the reported public API.                    |
| H2         | The executor lacks a step for investigating function dependencies before localization.               |
| H3         | The search results do not provide enough information for distinguishing the wrapper from its helper. |

All three hypotheses are compatible with the observed outcome.

Even though `core/calendar.py` was included in the search results, the executor may not have received enough information about its contents.

Therefore, the creator must distinguish:

$$
\text{Observed behaviour}
$$

from:

$$
\text{Suspected cause}
$$

from:

$$
\text{Validated improvement}
$$

#### How do we investigate competing hypotheses?

We can introduce competing transformations.

> 🖱️ **Original figure/widget content:** **Observed failure** · Relevant source file retrieved but not selected · **H1** · Weak prompt · **H2** · Missing analysis · **H3** · Weak search evidence · Update prompt · Insert IssueAnalysis · Enrich search results · **Controlled behavioural evaluation**

Compare candidate executors under the same conditions.

Suppose we obtain the following hypothetical results:

Search enrichment

Development resolve rate38%

> 📊 *Chart in the original lesson (axis/legend text: "0%15%30%45%60%OriginalPrompt updateIssue analysisSearch enrichment"). See the reconstructed chart nearby.*

The issue-analysis transformation produces the largest observed improvement in this example.

```mermaid
xychart-beta
    title "Competing hypotheses: development resolve rate (hypothetical)"
    x-axis ["Original", "Prompt update", "Issue analysis", "Search enrichment"]
    y-axis "Resolve rate (%)" 0 --> 60
    bar [30, 35, 45, 38]
```

*(➕ Only the 38% value appeared in the captured widget. The other values are taken from the matching candidate table in Step 8 §8.15: E₀ 30%, B 35%, A 45%, C 38%.)*

This supports the usefulness of introducing issue analysis.

It does not prove that the absence of issue analysis was the unique cause of every earlier failure.

Our scientific claims must preserve this distinction.

## 7.15. Understanding task features

Not all software repair tasks have the same characteristics.

Our date-library example has a particular structure:

- The reported symptom occurs in a public API.
- The underlying defective behaviour resides in a shared helper.
- The expected repair concerns one source location.
- Multiple public operations depend on that location.

We can represent such characteristics explicitly as task features.

For example:

```yaml
task_features:
  task_type: SoftwareRepair

  symptom_names_public_api: true

  shared_helper_suspected: true

  dependency_depth: 1

  repair_scope: SingleLocation
```

However, we need to distinguish features observable before repair from features derived from benchmark answers.

| Feature                                | Availability                                        |
| -------------------------------------- | --------------------------------------------------- |
| Programming language                   | Available from repository                           |
| Function named in issue                | Available from issue description                    |
| Number of search results               | Available during execution                          |
| Observed function dependencies         | Available through source inspection                 |
| True defective function                | Generally unknown before repair                     |
| Number of locations in reference patch | Available only through benchmark oracle information |

This distinction is essential for avoiding information leakage.

### Single-location versus multi-location repair

Later in our running example, the executor encounters more difficult defects.

**Single-location task**

Fixing the shared helper can address both affected public APIs.

**Multi-location task**

Fixing only one defective implementation may leave the other defect unresolved.

These two task types may require different executor capabilities.

For single-location defects, issue analysis and element localization may be sufficient.

For multi-location defects, searching for similar implementations, identifying multiple repair sites, and checking repair completeness may become valuable.

This motivates task-aware transformation selection.

## 7.16. The oracle problem and information leakage

This is a particularly important methodological issue for our eventual research paper.

In software testing, an oracle is a mechanism that determines whether an observed result is correct.

Our benchmark may contain information that a normal software repair agent would not have access to:

- Reference patches.
- Hidden regression tests.
- Reference defective files or functions.
- Gold-standard task outcomes.

Such information is valuable for offline analysis.

But using it improperly can invalidate our experimental conclusions.

#### Example of leakage

Suppose we give the executor this prompt:

```text
Repair the invalid-date bug.

The benchmark reference patch modifies:

    core/calendar.py
    _normalize_day()
```

The executor no longer has to discover the defective location independently.

Its apparent localization performance may become artificially high.

The problem is not limited to directly revealing answers to the executor. A creator could also encode benchmark-specific answers into the executor's prompts or transformation rules.

#### Three information boundaries

**Executor**

Permitted task information

Issue description, repository, authorized tools and visible tests.

**Creator**

Permitted development feedback

Execution traces, diagnostic observations and explicitly authorized development evaluation results.

**Trusted evaluator**

Protected evaluation information

Hidden tests, reference repairs and held-out evaluation outcomes.

A reasonable research design can permit reference-based diagnostic analysis on development tasks, provided that this access is disclosed and comparators receive equivalent feedback.

However, held-out evaluation answers must not influence creator evolution, transformation synthesis, or executor prompts.

We should also investigate an oracle-free diagnostic variant that uses only information available during ordinary deployment.

| Diagnostic mode             | Evidence source                                                |
| --------------------------- | -------------------------------------------------------------- |
| Oracle-assisted development | Reference patches and authorized development evaluation        |
| Oracle-free development     | Execution traces, accessible tests and repository observations |
| Held-out evaluation         | Protected evaluation artifacts used to score final performance |

Comparing these modes would reveal whether MD-RHE depends excessively on privileged benchmark information.

## 7.17. From individual failures to recurring failure patterns

So far, we have diagnosed one failed execution.

However, we do not want the creator to modify the entire executor every time a single task fails.

LLM executions are stochastic. An individual failure may be accidental.

Instead, the creator should examine recurring failure patterns across a development task portfolio.

Suppose $E_0$ resolves 30 of 100 tasks.

For teaching purposes, assume each of the 70 unresolved tasks receives exactly one primary diagnostic category.

08162432Wrong fileWrong elementInvalid patchSearch missInsufficient contextUnclassified

Hypothetical distribution of 70 unresolved development tasks.

The most common diagnosed failure is `WrongFileLocalization`.

Its proportion among unresolved tasks is:

$$
\frac{28}{70}=0.40=40\%
$$

Its proportion among all evaluated tasks is:

$$
\frac{28}{100}=28\%
$$

Both values are useful, but they describe different denominators.

```mermaid
xychart-beta
    title "Primary diagnosis of 70 unresolved tasks (hypothetical)"
    x-axis ["Wrong file", "Wrong element", "Invalid patch", "Search miss", "Insuff. context", "Unclassified"]
    y-axis "Tasks" 0 --> 32
    bar [28, 16, 12, 8, 4, 2]
```

*(➕ Counts taken from the §7.18 totals table; they sum to 70.)*

#### Why aggregate failures?

Imagine that introducing issue analysis adds one additional LLM call per execution.

If only one task exhibited a localization failure, the extra cost might not be justified.

If localization failures are frequent, the transformation becomes a stronger candidate for evaluation.

We are moving from reactive optimization of individual failures to evidence-driven improvement across a task population.

## 7.18. Representing failure groups

A failure group collects execution runs sharing relevant diagnostic properties.

A simplified representation is:

$$
G_f=\{r\in\mathcal R:f\in D(r)\}
$$

Where:

- $\mathcal R$ is the collection of execution runs.
- $D(r)$ is the collection of diagnostic hypotheses for run $r$.
- $f$ is a particular failure type.
- $G_f$ is the group of runs associated with that failure.

For example:

$$
G_{\mathrm{WrongFileLocalization}}
$$

contains the runs exhibiting evidence of a possible file-localization problem.

We can represent a group as:

```yaml
failure_group:
  failure_type: WrongFileLocalization

  number_of_runs: 28

  suspected_capability: FileLocalization

  recurring_observations:
    - relevant helper file retrieved
    - public API file selected
    - shared implementation not examined

  proposed_improvements:
    - IntroduceIssueAnalysis
    - RefineLocalizationPrompt
    - EnrichSearchResults
```

If runs receive multiple diagnostic labels, failure-group sizes may overlap. Their sum may therefore exceed the number of unresolved tasks.

Our preceding numerical example used mutually exclusive primary labels simply to make the calculation easier.

#### Grouping by task type

We can further divide a failure group according to task characteristics.

| Failure type               | Single-location tasks | Multi-location tasks |
| -------------------------- | --------------------- | -------------------- |
| Wrong file localization    | 22                    | 6                    |
| Wrong element localization | 10                    | 6                    |
| Invalid patch              | 8                     | 4                    |
| Search miss                | 3                     | 5                    |
| Insufficient context       | 2                     | 2                    |
| Unclassified               | 1                     | 1                    |
| Total                      | 46                    | 24                   |

These are illustrative counts.

We can now investigate whether a proposed improvement primarily benefits one task type.

For example, more extensive similar-code search may help multi-location tasks but add unnecessary cost to single-location tasks.

This relationship between failure groups, task features, and rule applicability will become important when we introduce task-specific creator rules.

## 7.19. How should the creator prioritize failures?

The most frequent failure type is not necessarily the most important one to address.

Suppose there are 28 file-localization failures and 12 invalid-patch failures.

Introducing issue analysis may be expensive, whereas improving patch validation might be comparatively inexpensive.

A useful prioritization strategy could consider frequency, expected benefit, and estimated improvement cost.

For teaching purposes, consider the heuristic:

$$
\operatorname{Priority}(f) = \frac{n_f\times\widehat p_f}{\widehat c_f}
$$

Where:

| Symbol             | Meaning                                                       |
| ------------------ | ------------------------------------------------------------- |
| $n_f$          | Number of failures associated with type $f$               |
| $\widehat p_f$ | Estimated fraction that a candidate improvement could address |
| $\widehat c_f$ | Estimated improvement effort in comparable units              |

This is an illustrative selection heuristic, not the formal creator capability metric Phi or a verified formula from the manuscript.

#### Interactive failure-priority calculator

> 🖱️ **Original figure/widget content:** **Wrong file localization** · Failure frequency · **28** · Estimated addressable fraction · **50%** · Estimated improvement effort · **4** · **Wrong element localization** · Failure frequency · **16** · Estimated addressable fraction · **60%** · Estimated improvement effort · **3** · **Invalid patch** · Failure frequency · **12** · Estimated addressable fraction · **75%** · Estimated improvement effort · **2** · **Suggested prioritization**

1\.

Invalid patch

4.50

2\.

Wrong file localization

3.50

3\.

Wrong element localization

3.20

Scores guide candidate selection; they do not establish actual improvement. Inputs are hypothetical estimates.

With the default values, invalid patches receive a higher priority score despite being less frequent.

🧪 **Checking the scores**

| Failure | $n_f$ | $\hat p_f$ | $\hat c_f$ | $n_f\hat p_f/\hat c_f$ |
| --- | --- | --- | --- | --- |
| Invalid patch | 12 | 0.75 | 2 | 12·0.75/2 = **4.50** |
| Wrong file localization | 28 | 0.50 | 4 | 28·0.50/4 = **3.50** |
| Wrong element localization | 16 | 0.60 | 3 | 16·0.60/3 = **3.20** |

🔎 **Reviewer's lens:** $\hat p_f$ and $\hat c_f$ are themselves estimates, often guesses early on. A sensitivity check (does the ranking flip under ±50% changes in the estimates?) shows how fragile the prioritisation is.

Why?

Because their estimated addressable fraction is higher and their estimated improvement effort is lower.

In the actual research, we should evaluate whether such a selection strategy is better than simple frequency-based selection, random selection, or unrestricted LLM-based selection.

## 7.20. Connecting diagnostic rules to transformation rules

Now we have all the necessary information to understand the creator's decision-making process.

Recall the transformation rule from Step 5:

```yaml
rule: IntroduceIssueAnalysis

pattern:
  capability: FileLocalization

action:
  insert_capability: IssueAnalysis
  position: BEFORE

addresses:
  - WrongFileLocalization
```

The diagnostic mechanism produces a failure type.

The creator queries its transformation library for rules associated with that type.

A simplified rule query can be implemented as follows:

```python
def find_relevant_rules(creator, diagnosis):
    return [
        rule
        for rule in creator.specific_rules
        if diagnosis.failure_type in rule.addresses
    ]
```

However, relevance alone does not establish applicability.

The creator must still check the pattern, negative application conditions, and guards.

```python
def select_candidates(creator, executor, diagnosis):
    relevant_rules = find_relevant_rules(
        creator, diagnosis
    )
    candidates = []
    for rule in relevant_rules:
        matches = find_matches(rule, executor)
        for match in matches:
            if satisfies_nac(rule, executor, match):
                if satisfies_guard(rule, diagnosis):
                    candidates.append((rule, match))
    return candidates
```

This demonstrates how the concepts from Step 5 and Step 7 interact.

Failure diagnosis narrows the set of potentially relevant transformations. Applicability checking determines which transformations can be attempted on the particular executor model.

```mermaid
flowchart LR
    D["Diagnosis<br/>WrongFileLocalization"] --> L["Rule library<br/>filter by 'addresses'"] --> M["Matches in executor<br/>(pattern)"] --> N["NAC"] --> G["Guard"] --> C["Candidate (rule, match) pairs"]
```

## 7.21. What happens when no specific rule exists?

This is where the creator's LLM becomes particularly useful.

Suppose the initial creator $C_0$ has detected `WrongFileLocalization` but has not yet learned the specific rule `IntroduceIssueAnalysis`.

It still has access to generic transformations.

For example:

```text
InsertWorkflowStep

UpdateParameter

UpdateInstruction

AddGuardedTransition
```

The creator LLM can examine the structured evidence, executor model, available capabilities, and permitted transformations.

Its instruction could be:

```text
You are improving an executor harness.

Observed failure group:
WrongFileLocalization.

Observed behaviour:
- Shared-helper files frequently appear in search results.
- The executor selects files containing reported symptoms.
- Dependency analysis is not explicitly performed.

Current workflow:
Intake -> Search -> PickFile -> ReadContext
       -> WritePatch -> Deliver

Available capabilities:
IssueAnalysis, FileLocalization, ContextRetrieval.

Available generic transformation:
InsertWorkflowStep(new_capability,
                   target_capability,
                   position)

Propose a structured transformation that could
address the observed weakness.

Do not modify application source code.
Do not invent unsupported capabilities.
```

The creator might return:

```json
{
    "generic_rule": "InsertWorkflowStep",

    "parameters": {
        "new_capability": "IssueAnalysis",
        "target_capability": "FileLocalization",
        "position": "BEFORE"
    },

    "addressed_failure": "WrongFileLocalization",

    "rationale": "Investigate dependencies and distinguish symptoms from possible causes before selecting a file."
}
```

The transformation engine can parse this response and attempt to instantiate the generic rule.

The LLM supplies reasoning and parameter selection.

The trusted transformation engine controls how model elements are actually modified.

This division is fundamental to our architecture.

## 7.22. Learned-rule reuse versus discovering a new rule

We now have two possible improvement paths.

This diagram illustrates a learned-rule-first strategy.

A creator could also consider both paths within the same improvement round, depending on its resource budget and selection policy.

#### Initial creator $C_0$

The initial creator diagnoses the failure but must discover the appropriate transformation by combining generic rules and capability knowledge.

#### Evolved creator $C_1$

The evolved creator may already contain the specific rule `IntroduceIssueAnalysis`.

It can consider that rule immediately when a similar failure is diagnosed.

This creates an opportunity for reducing the cost of discovering improvements.

But we must still evaluate every new application. A previously successful rule can be ineffective in a different executor or task context.

## 7.23. Complete worked example: from execution evidence to transformation

Let us now walk through the complete process using the date-library issue.

### Complete diagnosis walkthrough

1/10

Executor

### Execute the original harness

E0 receives the invalid-date issue and searches the repository.

> 🖱️ **Original figure/widget content:** Artifact produced or inspected · Executor: E0\ · Task: DateLibrary-InvalidDate · PreviousNext step

Notice exactly where this process ends.

➕ **The 10-step walkthrough** (the widget showed step 1/10; reconstructed from this lesson's content)

| # | Actor | Step | Artifact |
| --- | --- | --- | --- |
| 1 | Executor | Execute $E_0$ on DateLibrary-InvalidDate | Run001 |
| 2 | Interpreter | Record instrumented trace | Raw trace |
| 3 | Evaluator | Run tests | 2 PASS / 1 FAIL |
| 4 | Extractor | Build evidence model | Run001 evidence |
| 5 | Diagnostic rule D1 | Evaluate predicate | WrongFileLocalization hypothesis |
| 6 | Creator | Aggregate failures | Failure group FG001 (28 runs) |
| 7 | Creator | Retrieve rules / fall back to generic rules | InsertWorkflowStep bindings |
| 8 | Engine | Apply transformation to a copy | Candidate $E_1'$ |
| 9 | Validators | Check applicability, postconditions, C1–C6 | PASS |
| 10 | — | Stop: behavioural acceptance pending | Hand-off to Step 8 |

We have diagnosed a failure, identified a potentially useful improvement, constructed a candidate executor, and verified its structural validity.

We have not yet established that the candidate improves the executor.

This is the subject of our next lesson.

## 7.24. A more complete diagnostic algorithm

We can now express the evidence-driven diagnostic process algorithmically.

```python
def diagnose_executor(creator, executor, tasks):
    all_evidence = []
    all_hypotheses = []
    # Phase 1: Execute development tasks.
    for task in tasks:
        trace, outcome = execute_with_tracing(
            executor, task
        )
        evidence = extract_evidence(
            trace=trace,
            outcome=outcome
        )
        all_evidence.append(evidence)
        # Phase 2: Apply diagnostic rules.
        if outcome.resolved is False:
            hypotheses = []
            for rule in creator.diagnostic_rules:
                hypothesis = rule.evaluate(evidence)
                if hypothesis is not None:
                    hypotheses.append(hypothesis)
            if not hypotheses:
                hypotheses.append(
                    unclassified_failure(evidence)
                )
```

The creator can then propose transformations using these groups.

```python
def propose_improvements(
    creator, executor, failure_groups):
    proposals = []
    for group in failure_groups:
        learned_rules = find_relevant_rules(
            creator, group
        )
        applicable_rules = filter_applicable(
            learned_rules,
            executor,
            group
        )
        if applicable_rules:
            proposals.extend(applicable_rules)
        else:
            proposal = synthesize_candidate(
                executor=executor,
                evidence=group,
                generic_rules=creator.generic_rules,
                capabilities=creator.capabilities
            )
            if proposal is not None:
                proposals.append(proposal)
    return proposals
```

These algorithms illustrate how the mechanisms fit together. They omit production details such as repeated executions, timeouts, uncertainty representation, candidate limits, and resource accounting.

A production implementation should maintain explicit links from every diagnostic hypothesis and proposed transformation to its supporting evidence.

➕ The `diagnose_executor` listing was truncated after Phase 2. Phase 3 (grouping) would naturally be:

```python
    # Phase 3: Group hypotheses into recurring failure patterns.
    groups = {}
    for hypothesis in all_hypotheses:
        groups.setdefault(hypothesis["failure_type"], []).append(hypothesis)
    return all_evidence, groups
```

(This assumes the per-run `hypotheses` were appended to `all_hypotheses` inside the loop.)

## 7.25. What happens when the creator makes an incorrect diagnosis?

This is a critical question.

Imagine that the creator repeatedly diagnoses failures as `WrongFileLocalization`.

It therefore introduces issue analysis into several executors.

However, their actual performance does not improve.

What should happen?

There are two levels of response.

#### Immediate response: reject ineffective executor changes

If a transformation does not satisfy the behavioural acceptance conditions, the candidate executor is rejected.

The original executor remains unchanged.

#### Longer-term response: reconsider the creator's diagnostic knowledge

Repeated unsuccessful transformations may suggest that:

- The diagnostic predicate is too broad.
- The failure vocabulary is insufficient.
- The association between failure types and transformations is weak.
- The selection policy prioritizes inappropriate rules.

At this point, we may need to improve the creator itself.

> 🖱️ **Original figure/widget content:** Repeated diagnostic hypothesis · Repeated transformation proposals · **Repeated behavioural rejection** · **Reconsider creator configuration**

Diagnostic rules, transformation rules or selection policy.

This is where execution evidence begins to support recursive improvement rather than just executor improvement.

```mermaid
flowchart LR
    H["Repeated hypothesis"] --> P["Repeated proposals"] --> R["Repeated rejections"]
    R --> Q{"Executor problem<br/>or creator problem?"}
    Q -->|creator| CK["Revise creator knowledge:<br/>MineDiagnostic · RefineGuard · TuneSelectionPolicy"]
```

The system can learn not only better ways to repair software but potentially better ways to identify and select harness improvements.

In later lessons, we will investigate creator-level transformations such as `MineDiagnostic`, `RefineGuard`, and `TuneSelectionPolicy`.

## 7.26. Connecting this lesson to established software engineering research

The concepts in this lesson have strong connections to existing software engineering disciplines.

| Established research area         | Connection to MD-RHE                                            |
| --------------------------------- | --------------------------------------------------------------- |
| Program tracing                   | Recording the operations performed during execution             |
| Fault localization                | Using observations to identify potentially defective components |
| Runtime models                    | Maintaining structured representations of running systems       |
| Automated program repair          | Generating and evaluating candidate modifications               |
| Execution diagnostics             | Using test failures and runtime information to guide repair     |
| Self-adaptive systems             | Monitoring behaviour and identifying adaptation opportunities   |
| Root-cause analysis               | Distinguishing failure symptoms from possible causes            |
| Search-based software engineering | Prioritizing candidate modifications under resource constraints |

For example, the work on spectrum-based fault localization demonstrates how execution observations can help prioritize suspicious program elements. Automated program repair research uses test outcomes to guide candidate generation and evaluation.

Our approach applies related ideas at a different level.

Traditional debugging investigates why application software fails. MD-RHE additionally investigates why the **agent responsible for repairing that software fails to perform its task effectively**.

> 🖱️ **Original figure/widget content:** **Application debugging** · Object of diagnosis · Application source code · Evidence · Failing tests and program traces · Proposed change · Software patch · **Harness diagnosis** · Object of diagnosis · Agent workflow model · Evidence · Agent execution traces and task outcomes · Proposed change · Harness transformation

The mechanisms are related, but their objects of diagnosis and improvement differ.

This is one useful way of positioning MD-RHE within software engineering research.

## 7.27. What should we evaluate scientifically?

We should not assume that structured evidence automatically produces better improvement decisions.

That is another empirical hypothesis.

Possible research questions include:

| Research question                                              | Potential evaluation                                                                                                          |
| -------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| Does structured evidence improve creator decisions?            | Compare structured evidence against raw execution logs and outcome-only feedback.                                             |
| Do diagnostic rules identify useful improvement opportunities? | Evaluate diagnostic accuracy where independently labeled failures are available, and usefulness of resulting transformations. |
| Does failure grouping improve resource efficiency?             | Compare aggregated failure diagnosis with per-task reactive improvement.                                                      |
| Does learned diagnostic knowledge transfer?                    | Evaluate creator generations on unfamiliar executor harnesses.                                                                |
| Does diagnosis depend on reference patches?                    | Compare oracle-assisted and oracle-free diagnostic modes.                                                                     |
| Does evidence-driven rule selection improve Phi?               | Compare creator capability under matched improvement budgets.                                                                 |

For example, we might conduct the following ablation experiment.

#### Proposed evidence ablation

> 🖱️ **Original figure/widget content:** A · **Variant A** · Outcome-only feedback · B · **Variant B** · Raw execution traces · C · **Variant C** · Structured evidence models · D · **Variant D** · Structured evidence and diagnostic rules · E · **Variant E** · Full evidence-driven creator with failure grouping

All variants should use the same starting executors, underlying LLMs, development tasks, transformation permissions, and comparable resource budgets.

This would help us determine whether the evidence representation and diagnostic mechanisms contribute to improved harness evolution.

🔎 **Reviewer's lens — leakage audit checklist.**
1. List every artefact the creator can read (traces, test names, test outputs, reference patches).
2. For each, classify it as deployment-available or oracle-only.
3. Run the oracle-free variant as a mandatory ablation.
4. Grep the final executor prompts and rules for identifiers from held-out repositories.

## 7.28. What you must remember from this lesson

| Concept             | Responsibility                                            |
| ------------------- | --------------------------------------------------------- |
| Execution trace     | Records what occurred during an executor run.             |
| Instrumentation     | Collects execution events through trusted infrastructure. |
| Evidence extractor  | Converts raw events into structured observations.         |
| Evidence metamodel  | Defines the structure of execution evidence.              |
| Failure type        | Categorizes an observed or suspected failure pattern.     |
| Diagnostic rule     | Maps evidence to a diagnostic hypothesis.                 |
| Task feature        | Describes relevant characteristics of a task.             |
| Failure group       | Aggregates runs sharing diagnostic properties.            |
| Transformation rule | Defines a candidate modification to the harness.          |
| Oracle              | Provides information used to evaluate correctness.        |

The complete relationship is:

$$
\boxed{ \text{Trace} \rightarrow \text{Evidence} \rightarrow \text{Diagnosis} \rightarrow \text{Transformation proposal} }
$$

But remember:

$$
\text{Diagnostic hypothesis} \not\Rightarrow \text{Proven cause}
$$

And:

$$
\text{Relevant transformation} \not\Rightarrow \text{Effective transformation}
$$

The creator uses evidence to decide what to investigate and improve. Behavioural evaluation determines whether the proposed improvement is acceptable.

## Check your understanding

Complete the following quiz before we move to Step 8.

### Step 7 quiz

12 questions

**1. An executor resolves 30% of its tasks. Is this outcome sufficient to identify which harness capability should be improved?**

- Yes, it identifies patch generation as the problem.
- No, we need execution evidence to distinguish possible causes.
- Yes, it establishes poor file localization.
- Yes, it means the executor requires more states.

**2. What is the primary difference between execution evidence and a diagnostic hypothesis?**

- Evidence is generated only by the creator.
- A hypothesis is always more reliable than evidence.
- Evidence records observed behaviour; a hypothesis proposes an explanation.
- There is no difference.

**3. The reference repair file is absent from the search results of an unsuccessful run. Which failure type should we investigate first?**

- SearchMiss
- WrongElementLocalization
- ValidationGap
- BudgetExhaustion

**4. The reference repair file appears in the search results, but the executor selects another file and fails the task. Which hypothesis is directly supported?**

- Successful repair
- Unbounded iteration
- Metamodel conformance failure
- WrongFileLocalization

**5. What is the principal responsibility of the evidence extractor?**

- Generate arbitrary transformation rules.
- Normalize and organize recorded execution observations.
- Prove the unique cause of every failure.
- Modify the executor model directly.

**6. Why should execution traces be collected by trusted instrumentation rather than relying only on the executor LLM's description?**

- To guarantee every repair is correct.
- To prevent the LLM from generating patches.
- To obtain more reliable records of actual executed operations.
- To eliminate the need for task evaluation.

**7. Does a diagnostic rule directly modify the executor?**

- No, it produces a failure hypothesis that can guide transformation selection.
- Yes, every diagnostic rule inserts a state.
- Yes, but only for single-location tasks.
- Yes, it modifies the underlying LLM.

**8. Why should the creator aggregate recurring failures across development tasks?**

- To guarantee the same transformation solves every task.
- To eliminate diagnostic uncertainty.
- To avoid storing any execution traces.
- To identify systematic improvement opportunities rather than reacting to every isolated failure.

**9. An executor modifies files different from those in the reference patch but passes all evaluation requirements. Does reference disagreement alone establish incorrect localization?**

- Yes, every valid repair must match the reference patch.
- No, alternative valid repairs may modify different locations.
- Yes, if the creator uses a fixed LLM.
- Yes, because reference overlap determines correctness.

**10. Which practice would create held-out evaluation leakage?**

- Recording executor runtime and token usage.
- Extracting file names from permitted repository searches.
- Providing held-out reference repair locations to the creator during harness optimization.
- Applying structural checks before evaluation.

**11. The creator diagnoses WrongFileLocalization, but no applicable specific transformation exists. What can it do?**

- Use the LLM to propose parameter bindings for permitted generic transformations.
- Disable structural verification.
- Automatically change the benchmark's reference patch.
- Commit an arbitrary executable modification.

**12. A proposed transformation passes applicability and structural checks after evidence-driven diagnosis. Has improvement been established?**

- Yes, because the diagnosis was evidence-based.
- Yes, because the transformation conforms to the metamodel.
- Yes, because the creator selected a relevant rule.
- No, behavioural acceptance is still required.

*[Check my understanding]*

> ✅ **Answer key (➕)** — 1: No, execution evidence is needed · 2: Evidence records behaviour; a hypothesis proposes an explanation · 3: SearchMiss · 4: WrongFileLocalization · 5: Normalize and organize observations · 6: More reliable records of actually executed operations · 7: No, it produces a hypothesis · 8: To identify systematic opportunities · 9: No, alternative valid repairs exist · 10: Providing held-out reference locations to the creator · 11: Use the LLM to propose bindings for permitted generic transformations · 12: No, behavioural acceptance is still required.

### One deeper question before moving forward

Suppose our creator has diagnosed a localization weakness and introduced issue analysis into the executor.

The candidate passes every structural conformance condition.

However, we obtain the following hypothetical development results.

#### Should we accept the candidate?

| Metric                | Original E₀ | Candidate E₁ |
| --------------------- | ----------- | ------------ |
| Overall resolve rate  | 40%         | 48%          |
| Single-location tasks | 50%         | 65%          |
| Multi-location tasks  | 30%         | 31%          |
| Mean LLM calls        | 10          | 24           |
| Harness errors        | 0           | 0            |

> 🖱️ **Original figure/widget content:** Overall improvement · **+8 pp** · Increase in LLM calls · **+140%**

The candidate resolves more issues, but it also requires considerably more computational resources.

Should we accept it?

What if a different candidate improves overall performance but causes a substantial regression on multi-location tasks?

How do we prevent the creator from accepting transformations that appear beneficial according to one metric but are harmful according to another?

This motivates **Step 8 — Behavioural contracts and executor evolution**, where we will define an explicit, measurable acceptance mechanism that determines when a structurally valid transformation deserves to become a permanent executor improvement.

🧪 **Working the deeper question with Step 8's contract** (δ = 2 pp, ε = 10 pp, max 20 mean LLM calls):

| Check | Value | Verdict |
| --- | --- | --- |
| B2 overall gain | 48 − 40 = +8 pp ≥ 2 | ✅ |
| B3 worst category change | multi-location +1 pp | ✅ |
| B4 mean calls | 24 > 20 | ❌ |

Under that contract the candidate is **rejected** despite +8 pp. With a relative-cost rule ($\lambda = 0.5$ allows 15 calls) it would also fail. The decision depends on a contract fixed *before* the results are seen.

> **Step 7 summary (➕)** Instrument, don't ask the LLM to remember. Extract facts, diagnose hypotheses, aggregate across tasks, prioritise, and map failure types to rules. The diagnosis guides the search; Step 8's contract decides.


---

# Step 8 — Behavioural contracts and executor evolution

> **Course progress (original header):** MD-RHE course progressLesson 8 of 15 · 53.3% · Step 1: Agents and harnesses · Step 2: Creator–executor architecture · Step 3: Recursive harness improvement and Phi · Step 4: Executor metamodels · Step 5: Model-to-model transformations · Step 6: Structural conformance and execution semantics · Step 7: Execution evidence and failure diagnosis · Step 8: Behavioural contracts and executor evolution

> **Step 8 at a glance (➕)**
> - **Question:** when does a valid, well-motivated candidate executor earn a permanent place?
> - **Answer:** a behavioural contract $\operatorname{Acc}_\Omega=B_1\wedge B_2\wedge B_3\wedge B_4\wedge B_5$: reliability, sufficient gain (overall or targeted), bounded regression, resources, admissible metrics.
> - **Parameters:** $\delta=0.02$ (min gain), $\epsilon=0.10$ (max per-step loss), $\rho=0.15$ (cumulative-loss trigger, used later).
> - **Big caveat:** local acceptance ⇏ long-term preservation, and an operational threshold is not a significance test.

In Step 7, we learned how the creator collects execution evidence, diagnoses recurring failures, and proposes potentially useful transformations.

In Step 6, we learned how to verify the structural correctness of those transformations.

However, neither mechanism establishes that a transformation actually improves the executor.

Today's fundamental question is:

Under what conditions should we accept a modified executor and permanently incorporate its changes into the next generation of the harness?

This is the purpose of behavioural contracts.

By the end of this lesson, you should understand how to design, implement, and evaluate these contracts, including minimum improvement thresholds, regression tolerance, task-specific improvement, resource constraints, and the selection of competing candidate executors.

We will continue using the same date-library example. All numerical evaluation results in this lesson are hypothetical teaching examples.

## 8.1. Why do we need behavioural contracts?

Recall our original executor $E_0$.

The creator identified a possible localization weakness and proposed introducing an AnalyzeIssue state before PickFile.

> 🖱️ **Original figure/widget content:** Original E₀ · Intake · Search · PickFile · ReadContext · WritePatch · Deliver · Candidate E₁ · Intake · Search · AnalyzeIssue · PickFile · ReadContext · WritePatch · Deliver

The candidate passes all six structural conformance conditions.

We now execute it on the original date-library task.

The original executor repairs parse_date() in api.py. The modified executor investigates the dependency and potentially discovers that _normalize_day() is the actual defective function.

It produces the following patch:

```diff
 def _normalize_day(year, month, day):
-    return date(year, month, 1) + timedelta(days=day - 1)
+    return date(year, month, day)
```

Assuming strict date validation is the intended behaviour of all callers, the new patch addresses the shared defect.

#### Date-library evaluation

| Test | E₀ | Candidate E₁ |
|---|---|---|
| Invalid parse_date | PASS | PASS |
| Invalid Date.from_parts | FAIL | PASS |
| Valid leap-year date | PASS | PASS |

#### Should we immediately accept $E_1$?

No. We have demonstrated that the candidate can help with one particular issue.

But the purpose of harness engineering is to improve the agent across a population of tasks, rather than optimize it exclusively for one example.

Consider what might happen when we evaluate the same candidate on additional issues.

| Possible result | Concern |
|---|---|
| Better localization on date-library tasks | Positive improvement |
| Worse performance on other repositories | Limited transferability |
| More unnecessary LLM calls | Increased execution cost |
| Excessive analysis for simple bugs | Reduced efficiency |
| New execution failures | Harness reliability regression |

We therefore need explicit acceptance criteria covering more than a single performance metric.

## 8.2. What is a behavioural contract?

In conventional software engineering, a contract specifies the conditions that a software component must satisfy.

Design by Contract, for example, uses preconditions, postconditions, and invariants to describe expected software behaviour.

Our behavioural contract applies a related principle at the level of executor evolution.

It specifies the empirical and operational requirements that a candidate executor must satisfy before replacing its predecessor.

We represent this concept as:

$$
\operatorname{Acc}_{\Omega}(E',E)
$$

Where:

| Symbol | Meaning |
|---|---|
| $E$ | Current accepted executor |
| $E'$ | Candidate executor |
| $\Omega$ | Behavioural acceptance contract |
| $\operatorname{Acc}_{\Omega}$ | Acceptance decision |

The result is a Boolean decision:

$$
\operatorname{Acc}_{\Omega}(E',E)
\in\{\text{true},\text{false}\}
$$

If the contract is satisfied, the system may commit the candidate.

Otherwise, it retains the original executor.

Unlike a conventional deterministic software postcondition, our behavioural contract often relies on empirical measurements from stochastic LLM executions.

Consequently, satisfying the contract provides evidence of improvement under specified evaluation conditions. It does not constitute a mathematical proof of improvement on every possible future task.

## 8.3. Three different types of contracts

It is important not to confuse today's behavioural contract with the other constraints we have studied.

| Contract or constraint | Object being evaluated | Example |
|---|---|---|
| Capability interface | Individual workflow operation | FileLocalization must produce a FilePath. |
| Transformation postcondition | Structural model modification | IssueAnalysis must precede FileLocalization. |
| Behavioural contract | Complete candidate executor | Improve resolve rate without unacceptable regressions or cost. |

Suppose the creator inserts AnalyzeIssue.

The capability interface checks that the new operation receives the issue and search results.

The transformation postcondition checks that it is placed before localization.

The behavioural contract checks whether the modified executor actually provides sufficient benefit.

All three mechanisms are necessary, and none replaces the others.

```mermaid
flowchart TB
    CI["Capability interface<br/>one operation: FileLocalization → FilePath"] --> TP["Transformation postcondition<br/>one edit: IssueAnalysis precedes FileLocalization"] --> BC["Behavioural contract<br/>whole executor: better, no harmful regression, affordable"]
```

## 8.4. Defining the development task portfolio

Before we can measure improvement, we must define the tasks on which the executor is evaluated.

Let:

$$
\mathcal{D}_{dev}
$$

represent the development task portfolio.

For our running example, suppose it contains 100 software repair issues.

We divide these tasks into two categories.

50

Single-location tasks

Defects that can be addressed by modifying one program location.

```text
50
Multi-location tasks
Defects requiring coordinated modifications across multiple locations.
```

Our original date-library issue belongs to the single-location category because repairing _normalize_day() can address both affected public APIs.

A more complex date-library issue involving duplicated defective logic in the calendar parser and ISO-week parser may belong to the multi-location category.

#### Why do we need task categories?

Suppose an improvement helps simple software repair tasks but harms complex ones.

If we measure only overall resolve rate, the positive performance on simple tasks might conceal the regression on complex tasks.

Task categories allow the behavioural contract to detect these hidden problems.

We represent the development portfolio as:

$$
\mathcal{D}_{dev}
=
\mathcal{D}_{SL}\cup\mathcal{D}_{ML}
$$

Where:

- $\mathcal{D}_{SL}$ contains single-location tasks.
- $\mathcal{D}_{ML}$ contains multi-location tasks.

In this example, the categories are disjoint.

As discussed in Step 7, if task categories are derived from reference patches, they should be treated as offline evaluation labels. A deployed executor or transformation guard cannot assume that the true repair scope is already known.

## 8.5. Defining executor quality

Our contract needs a measurable definition of executor quality.

For automated software repair, the primary metric is the issue resolution rate.

For each task $t$, define:

$$
r(E,t)=
\begin{cases}
1,&\text{if }E\text{ successfully resolves }t\\
0,&\text{otherwise}
\end{cases}
$$

Then executor quality on a task portfolio is:

$$
\boxed{
Q(E,\mathcal D)=
\frac{1}{|\mathcal D|}
\sum_{t\in\mathcal D}r(E,t)
}
$$

For example, suppose $E_0$ resolves 30 of 100 issues.

$$
Q(E_0,\mathcal D_{dev})
=
\frac{30}{100}
=
0.30
$$

We can also calculate quality for individual task categories.

Suppose the initial executor resolves:

| Task type | Resolved | Total | Quality |
|---|---|---|---|
| Single-location | 20 | 50 | 40% |
| Multi-location | 10 | 50 | 20% |
| Overall | 30 | 100 | 30% |

Then:

$$
Q_{SL}(E_0)=0.40
$$

$$
Q_{ML}(E_0)=0.20
$$

$$
Q(E_0)=0.30
$$

Overall quality is the weighted average of the task-specific qualities.

$$
Q(E)=
\sum_{k=1}^{K}
w_k Q_k(E)
$$

Where:

$$
w_k=\frac{|\mathcal D_k|}{|\mathcal D|}
$$

The weights matter when the task categories have different numbers of tasks.

🧪 **Unequal categories.** With 30 single-location tasks (40% resolved) and 70 multi-location tasks (20% resolved):

$$
Q = \tfrac{30}{100}\cdot0.40+\tfrac{70}{100}\cdot0.20 = 0.12+0.14 = 0.26
$$

The simple average of the two rates would wrongly give 30%. If a candidate is evaluated on a differently composed portfolio, its overall score changes even if nothing about the executor changed. That is why the portfolio must stay fixed across comparisons.

> 🖱️ **Original figure/widget content:** Interactive executor quality calculator · Calculate executor quality · Single-location tasks50

```text
Resolved single-location tasks20

Multi-location tasks50

Resolved multi-location tasks10

Single-location quality

40.0%
```

#### Multi-location quality

```text
20.0%
```

#### Overall quality

```text
30.0%
```

Overall quality = 30 resolved tasks divided by 100 evaluated tasks.

Try increasing the number of multi-location tasks while keeping their resolution rate relatively low.

You will see why the composition of the development portfolio influences overall performance.

For fair comparisons between executor versions, the portfolio and its weighting policy must remain consistent.

## 8.6. The five conditions of our behavioural contract

We can now introduce the central acceptance mechanism.

Our behavioural contract checks five complementary conditions.

#### B1 — Execution reliability

The candidate must not introduce harness-level execution failures.

#### B2 — Sufficient improvement

The candidate must improve overall quality or the motivating task category.

#### B3 — Regression tolerance

No task category may suffer an unacceptable performance loss.

#### B4 — Resource constraints

The candidate must operate within permitted computational limits.

#### B5 — Metric admissibility

Evaluation metrics must satisfy their declared bounds and reporting requirements.

The labels B1–B5 are introduced here to make the manuscript's behavioural acceptance conditions easier to study.

Formally:

$$
\boxed{
\operatorname{Acc}_{\Omega}(E',E)=
\bigwedge_{i=1}^{5}B_i(E',E)
}
$$

The candidate must satisfy all five conditions.

A high performance gain cannot automatically compensate for violating a mandatory resource constraint.

```mermaid
flowchart LR
    C["Candidate results"] --> B5{"B5 metrics admissible?"} -->|yes| B1{"B1 0 harness errors?"} -->|yes| B2{"B2 gain ≥ δ<br/>or targeted gain"} -->|yes| B3{"B3 every Δq_k ≥ −ε"} -->|yes| B4{"B4 resources OK"} -->|yes| A["Admissible"]
    B5 -->|no| R["Reject"]
    B1 -->|no| R
    B2 -->|no| R
    B3 -->|no| R
    B4 -->|no| R
```

The contract is a conjunction: no trade-offs between conditions.

Let us examine each condition in detail.

## 8.7. B1 — Execution reliability

Recall that a task failure and a harness failure are different.

Suppose an executor successfully executes its entire workflow but produces an incorrect software patch.

This is a task failure.

Now suppose an executor crashes because AnalyzeIssue produces an output that cannot be interpreted by PickFile.

This is a harness-level execution failure.

> 🖱️ **Original figure/widget content:** Task failure · Execute workflow · Submit patch · Tests fail

The harness completed, but the repair was incorrect.

> 🖱️ **Original figure/widget content:** Harness failure · Execute workflow · Runtime exception

The harness itself could not execute correctly.

Our structural conformance checker attempts to prevent harness-level errors before execution.

However, it cannot detect every possible runtime problem.

For example, the LLM might produce malformed structured output despite the capability's declared interface.

We therefore measure the number of harness execution errors:

$$
H(E,\mathcal D)
=
\sum_{t\in\mathcal D}
\mathbf{1}[\operatorname{HarnessError}(E,t)]
$$

Our strict teaching contract requires:

$$
\boxed{B_1(E'):\ H(E',\mathcal D_{dev})=0}
$$

Example

| Executor | Resolved tasks | Harness errors | B1 |
|---|---|---|---|
| Original $E_0$ | 30 | 0 | Pass |
| Candidate A | 45 | 0 | Pass |
| Candidate B | 60 | 3 | Fail |

Candidate B achieves the highest resolution rate, but it violates the reliability requirement.

It is therefore rejected under this strict contract.

In an actual experiment, infrastructure failures unrelated to the candidate must be distinguished from harness errors. Otherwise, a candidate might be incorrectly rejected because of an unavailable evaluation container or an external service outage.

## 8.8. B2 — Minimum quality improvement

Suppose the candidate executor improves overall resolve rate from 30% to 31%.

Is that sufficient to justify a permanent modification?

Not necessarily.

Introducing new states increases harness complexity. A very small observed improvement might result from stochastic LLM behaviour rather than a genuinely useful change.

We therefore introduce a minimum improvement threshold:

$$
\delta>0
$$

For our running contract, we use:

$$
\delta=0.02
$$

This corresponds to an absolute improvement of two percentage points.

Define overall quality gain as:

$$
\Delta Q=
Q(E')-Q(E)
$$

A straightforward improvement condition is:

$$
\boxed{\Delta Q\geq\delta}
$$

Interactive minimum improvement checker

Original executor quality30%

```text
Candidate quality45%

Minimum improvement δ2 pp

Original executor

30%
```

#### Candidate executor

```text
45%
```

#### Actual quality gain+15 pp

```text
Required gain2 pp
```

#### Overall improvement condition satisfied

This checks the overall-gain condition only. Task-specific acceptance and the other contract requirements are considered separately.

#### Absolute versus relative improvement

These two measurements must not be confused.

Suppose quality increases from 30% to 45%.

Absolute improvement:

$$
45\%-30\%=15\text{ percentage points}
$$

Relative improvement:

$$
\frac{45-30}{30}\times100=50\%
$$

Our threshold $\delta=0.02$ uses absolute improvement, not relative improvement.

This makes the required gain directly interpretable.

## 8.9. Task-specific improvement

The manuscript's contract is more flexible than simply requiring overall improvement.

A transformation may be introduced to address a particular task category.

For example, suppose the creator discovers that the executor performs poorly on multi-location software defects.

It introduces a specialized similar-code search capability.

Consider the following evaluation.

| Task type | Current executor | Candidate executor | Difference |
|---|---|---|---|
| Single-location | 60% | 56% | −4 pp |
| Multi-location | 30% | 36% | +6 pp |
| Overall | 45% | 46% | +1 pp |

The overall improvement is only one percentage point.

Therefore:

$$
\Delta Q=0.01<0.02
$$

The candidate fails the ordinary overall improvement condition.

However, it improves the motivating task category by six percentage points:

$$
\Delta Q_{ML}=0.06
$$

#### Should we reject it automatically?

Our behavioural contract permits a task-specific acceptance route, provided that overall quality does not decrease.

Let $k^*$ represent the task category that motivated the transformation.

Then the complete improvement condition becomes:

$$
\boxed{
B_2(E',E)=
\begin{aligned}
&[\Delta Q\geq\delta]\\
&\lor\\
&[\Delta Q_{k^*}\geq\delta
\land\Delta Q\geq0]
\end{aligned}
}
$$

In simple language, a candidate satisfies B2 if it provides sufficient overall improvement, or sufficient improvement on the intended task category without reducing overall quality.

This mechanism enables targeted adaptation.

🧪 **B2 on the example:** overall route $0.01\ge0.02$? ✗. Targeted route ($k^*$ = multi-location): $0.06\ge0.02$ ✓ and $\Delta Q=0.01\ge0$ ✓, so B2 passes. B3 must still hold: single-location $-0.04\ge-0.10$ ✓.

However, the motivating category must be identified before inspecting candidate evaluation results. Otherwise, the creator could retrospectively select whichever category improved most, making acceptance artificially easy.

## 8.10. B3 — Regression tolerance

Now consider a different candidate.

| Task type | Current executor | Candidate executor |
|---|---|---|
| Single-location | 50% | 80% |
| Multi-location | 40% | 20% |
| Overall | 45% | 50% |

Overall quality improves by five percentage points.

Therefore, B2 passes.

But performance on multi-location tasks decreases by twenty percentage points.

#### Current executor

```text
Candidate executor
```

> 📊 *Chart in the original lesson (axis/legend text: "0%25%50%75%100%Single-locationMulti-locationOverall"). See the reconstructed chart nearby.*

Should we accept the candidate?

Under our contract, no.

The aggregate improvement conceals a significant regression on one category.

```mermaid
xychart-beta
    title "Hidden regression (current vs candidate, %)"
    x-axis ["Single-location", "Multi-location", "Overall"]
    y-axis "Resolve rate (%)" 0 --> 100
    bar [50, 40, 45]
    bar [80, 20, 50]
```

*(➕ First series: current executor. Second series: candidate.)*

We introduce a maximum tolerated task-specific regression:

$$
\epsilon=0.10
$$

This means that no task category may lose more than ten percentage points relative to the current accepted executor.

For each task category $k$:

$$
\Delta Q_k=
Q_k(E')-Q_k(E)
$$

The regression condition is:

$$
\boxed{
B_3(E',E):
\forall k,\quad\Delta Q_k\geq-\epsilon
}
$$

We can alternatively express it as:

$$
\max_k
\left[
Q_k(E)-Q_k(E')
\right]
\leq\epsilon
$$

In our example:

$$
\Delta Q_{ML}=0.20-0.40=-0.20
$$

Because:

$$
-0.20<-0.10
$$

```text
The candidate violates B3.
Interactive regression laboratory
Single-location tasks
Original quality50%

Candidate quality80%
```

Multi-location tasks

Original quality40%

```text
Candidate quality20%
```

> 🖱️ **Original figure/widget content:** Maximum tolerated regression ε10 pp · Overall improvement · +5 pp · Worst task regression · 20 pp · Regression condition violated

Equal-sized task groups are assumed. The orange dashed line represents the maximum permitted loss.

Try reducing multi-location regression to exactly ten percentage points.

The regression condition will pass because the threshold is inclusive.

However, passing B3 does not automatically establish acceptance. We must still evaluate all other conditions.

## 8.11. B4 — Resource constraints

LLM-based agents consume computational resources.

Every additional workflow operation can increase token usage, latency, tool calls, and execution costs.

Recall that our issue-analysis transformation introduces a new LLM-assisted operation.

Suppose we obtain these results:

> 🖱️ **Original figure/widget content:** Original E₀ · Resolve rate30% · Average LLM calls10

```text
Average tokens12,000
```

> 🖱️ **Original figure/widget content:** Candidate E₁ · Resolve rate45% · Average LLM calls14 · Average tokens18,000

The candidate improves quality by fifteen percentage points.

But its average token usage increases by 50%.

Whether this is acceptable depends on our contract.

#### Absolute resource constraints

We may define maximum resource consumption for each task execution:

$$
\operatorname{LLMCalls}(E',t)\leq B_{calls}
$$

$$
\operatorname{Tokens}(E',t)\leq B_{tokens}
$$

$$
\operatorname{Time}(E',t)\leq B_{time}
$$

These limits can be enforced by the trusted interpreter.

#### Aggregate resource constraints

We may also define permitted average resource consumption over the development portfolio.

For example:

$$
\overline{C}(E')
=
\frac{1}{|\mathcal D_{dev}|}
\sum_{t\in\mathcal D_{dev}}C(E',t)
$$

Where $C(E',t)$ represents the cost of executing the candidate on task $t$.

An illustrative contract could require:

$$
\overline{C}(E')\leq20{,}000
\text{ tokens per task}
$$

#### Relative resource constraints

Alternatively, we may restrict how much more expensive the candidate can become relative to its predecessor.

$$
\overline C(E')
\leq
(1+\lambda)\overline C(E)
$$

Where $\lambda$ represents the maximum permitted proportional cost increase.

For example:

$$
\lambda=0.50
$$

allows a 50% increase in average cost.

Absolute and relative constraints can be combined.

The exact numerical resource thresholds must be specified as part of the experimental protocol rather than selected after seeing the results.

Interactive resource contract

Original executor: 10 average LLM calls and 12,000 average tokens.Candidate average LLM calls14

> 🖱️ **Original figure/widget content:** Candidate average tokens18,000 · Maximum average calls20 · Maximum relative token increase50% · Average LLM calls · 14 / 20 · PASS · Absolute token limit · 18,000 / 20,000 · PASS · Relative token limit · 18,000 / 18,000 · PASS · Resource contract satisfied

These are illustrative aggregate resource limits. Individual execution budgets must be enforced separately.

#### An important distinction: two kinds of budgets

MD-RHE operates at two different levels, so we must distinguish two kinds of computational cost.

| Budget | Purpose |
|---|---|
| Executor budget $B_E$ | Limits resources consumed while solving an individual task. |
| Improvement budget $B$ | Limits resources consumed by the creator while searching for better executor harnesses. |

The behavioural contract primarily evaluates whether the candidate executor respects its execution constraints.

The improvement budget is relevant when measuring the creator's efficiency and capability $\Phi_B(C)$, as discussed in Step 3.

A candidate may be inexpensive to execute but extremely expensive to discover. Both costs matter, but they measure different aspects of the system.

```mermaid
flowchart LR
    subgraph Improve["Improvement budget B (creator side)"]
        P["proposals · candidate evaluations · tokens to search"]
    end
    subgraph Execute["Executor budget B_E (per task)"]
        X["steps · LLM calls · tokens · time per repair"]
    end
    Improve -->|"measured by"| PHI["Φ_B(C) (Step 3)"]
    Execute -->|"checked by"| B4["B4 (this step) + interpreter limits"]
```

## 8.12. B5 — Metric admissibility

Our acceptance conditions depend on evaluation metrics.

What happens if those metrics are incomplete, malformed, or inconsistent?

Suppose the candidate evaluator returns:

```json
{
    "resolve_rate": 1.25,
    "resolved_tasks": 125,
    "evaluated_tasks": 100
}
```

This is impossible under our resolution-rate definition.

Or suppose a candidate times out on 20 difficult tasks, and the evaluator simply excludes them from the denominator.

The reported performance could become artificially high.

We therefore need metric admissibility conditions.

For resolution rates:

$$
0\leq Q(E)\leq1
$$

For counts:

$$
0\leq N_{\mathrm{resolved}}
\leq N_{\mathrm{evaluated}}
$$

For resource metrics:

$$
C(E,t)\geq0
$$

The evaluation must also follow a consistent policy concerning missing, failed, and unknown outcomes.

#### Example: misleading evaluation

| Outcome | Original executor | Candidate executor |
|---|---|---|
| Resolved | 40 | 45 |
| Unresolved | 60 | 35 |
| Unknown | 0 | 20 |
| Assigned tasks | 100 | 100 |

If we exclude the unknown outcomes, the candidate's reported rate becomes:

$$
\frac{45}{80}=56.25\%
$$

But using the complete assigned task portfolio and treating unknown outcomes conservatively as not resolved gives:

$$
\frac{45}{100}=45\%
$$

The apparent improvement changes from 16.25 percentage points to five percentage points.

This illustrates why the evaluation policy must be defined before optimization.

➕ **Three scoring policies on the same data**

| Policy | Original | Candidate | Apparent gain |
| --- | --- | --- | --- |
| Exclude unknown | 40/100 = 40% | 45/80 = 56.25% | +16.25 pp |
| Unknown = unresolved (conservative) | 40% | 45/100 = 45% | +5 pp |
| Optimistic (unknown = resolved), as sensitivity bound only | 40% | 65/100 = 65% | +25 pp |

Reporting the conservative score plus the bounds is honest and makes the 20 unknowns visible.

Unknown outcomes should remain explicitly recorded. Depending on their cause, we can use a predefined retry protocol, conservative scoring, or sensitivity analysis.

The creator must not be allowed to redefine the metric or selectively remove difficult tasks to satisfy its contract.

## 8.13. Complete behavioural contract

We now have all the components needed to define our acceptance mechanism.

Let:

$$
q=Q(E),\qquad q'=Q(E')
$$

Let $q_k$ and $q'_k$ denote task-specific quality values.

Let $k^*$ denote the task category that motivated the transformation.

Our contract is:

$$
\boxed{
\begin{aligned}
\operatorname{Acc}_{\Omega}(E',E)
={}&B_1\land B_2\land B_3\\
&\land B_4\land B_5
\end{aligned}
}
$$

Where:

$$
B_1:\quad H(E')=0
$$

$$
\begin{aligned}
B_2:\quad
&[q'-q\geq\delta]\\
&\lor[(q'_{k^*}-q_{k^*}\geq\delta)
\land(q'\geq q)]
\end{aligned}
$$

$$
B_3:\quad
\forall k,\ q'_k-q_k\geq-\epsilon
$$

$$
B_4:\quad
\operatorname{ResourceBoundsSatisfied}(E')
$$

$$
B_5:\quad
\operatorname{MetricsAdmissible}(E,E')
$$

The teaching configuration is:

| Contract parameter | Value |
|---|---|
| Minimum improvement $\delta$ | 0.02 |
| Maximum task regression $\epsilon$ | 0.10 |
| Permitted harness errors | 0 |
| Resource bounds | Predefined |
| Metric ranges | Predefined |

The resource values in the numerical exercises are illustrative choices, not confirmed implementation defaults.

## 8.14. Complete worked example: accepting E₁

Let us return to our original transformation.

$$
E_0\xrightarrow{\mathrm{TA}_1}E'_1
$$

The creator inserts AnalyzeIssue before PickFile.

The candidate passes applicability checks, transformation postconditions, and C1–C6.

We now evaluate it on the development portfolio.

Suppose we obtain the following results.

| Metric | Original $E_0$ | Candidate $E'_1$ |
|---|---|---|
| Single-location resolved | 20/50 | 30/50 |
| Multi-location resolved | 10/50 | 15/50 |
| Total resolved | 30/100 | 45/100 |
| Harness errors | 0 | 0 |
| Mean LLM calls | 10 | 14 |
| Mean tokens | 12,000 | 18,000 |

#### Original E₀

```text
Candidate E₁
```

> 📊 *Chart in the original lesson (axis/legend text: "0%25%50%75%100%Single-locationMulti-locationOverall"). See the reconstructed chart nearby.*

```mermaid
xychart-beta
    title "E₀ vs candidate E′₁ (development set, %)"
    x-axis ["Single-location", "Multi-location", "Overall"]
    y-axis "Resolve rate (%)" 0 --> 100
    bar [40, 20, 30]
    bar [60, 30, 45]
```

Step A — Check reliability

$$
H(E'_1)=0
$$

B1 passes.

#### Step B — Check minimum improvement

$$
\Delta Q=0.45-0.30=0.15
$$

Because:

$$
0.15\geq0.02
$$

B2 passes through the overall improvement route.

Step C — Check regression

For single-location tasks:

$$
\Delta Q_{SL}=0.60-0.40=0.20
$$

For multi-location tasks:

$$
\Delta Q_{ML}=0.30-0.20=0.10
$$

Both exceed the permitted lower bound of $-0.10$.

B3 passes.

#### Step D — Check resources

Assume the contract permits at most 20 average LLM calls and 20,000 average tokens, with no more than a 50% increase in average token usage.

$$
14\leq20
$$

$$
18{,}000\leq20{,}000
$$

$$
\frac{18{,}000-12{,}000}{12{,}000}=0.50
$$

B4 passes, assuming all individual execution budgets were also respected.

#### Step E — Check metric admissibility

All assigned tasks have known outcomes. Resolution rates are within $[0,1]$, counts are consistent, and resource metrics are valid.

B5 passes.

> 🖱️ **Original figure/widget content:** Final acceptance report · B1 — Execution reliability · 0 harness errors · PASS · B2 — Minimum improvement · +15 percentage points · PASS · B3 — Regression tolerance · No task-category regressions · PASS · B4 — Resource constraints · Within declared limits · PASS · B5 — Metric admissibility · Valid evaluation results · PASS · E₀ · 30% quality · E₁ · 45% quality

Candidate accepted and committed as E₁.

Only now can we consider the transformation application validated under the specified contract.

This is the complete journey from execution evidence to an accepted executor improvement.

## 8.15. Comparing competing candidate transformations

In practice, the creator may propose several modifications for the same diagnosed failure.

Recall the three hypotheses from Step 7.

| Candidate | Proposed transformation |
|---|---|
| A | Introduce IssueAnalysis |
| B | Refine FileLocalization prompt |
| C | Increase search coverage |
| D | Introduce extensive dependency analysis |

All candidates must be independently constructed from the same accepted executor $E_0$.

They should not be evaluated sequentially on top of one another unless the experiment explicitly intends to study cumulative transformations.

Suppose we obtain:

| Metric | E₀ | A | B | C | D |
|---|---|---|---|---|---|
| Overall quality | 30% | 45% | 35% | 38% | 52% |
| Single-location | 40% | 60% | 48% | 60% | 70% |
| Multi-location | 20% | 30% | 22% | 16% | 34% |
| Mean LLM calls | 10 | 14 | 10 | 12 | 28 |
| Harness errors | 0 | 0 | 0 | 0 | 0 |

Assuming a maximum of 20 average LLM calls and all other constraints are satisfied, the contract decisions are:

A — Issue analysis

> 45% resolve rate · 14 average LLM callsAdmissible

B — Prompt refinement

> 35% resolve rate · 10 average LLM callsAdmissible

C — Wider search

> 38% resolve rate · 12 average LLM callsAdmissible

D — Extensive dependency analysis

> 52% resolve rate · 28 average LLM callsCost violation

Selected candidate under a quality-first policy: A

Candidate D has the highest raw performance but violates a mandatory resource constraint.

This gives us two separate mechanisms.

Acceptance determines whether a candidate is admissible.

Selection determines which admissible candidate should be committed.

Our selection policy could maximize overall quality:

$$
E^*=
\arg\max_{E'\in\mathcal A}Q(E')
$$

Where:

$$
\mathcal A=
\{E'\mid\operatorname{Acc}_{\Omega}(E',E)=true\}
$$

Alternatively, it could prioritize improvement efficiency, resource cost, or another predefined criterion.

The important principle is that selection happens among acceptable candidates, not among all proposed candidates indiscriminately.

🧪 $\mathcal A=\{A,B,C\}$ (D violates B4). Quality-first selection gives $\arg\max Q = A$ (45%). A cost-first policy would pick B (10 calls). A gain-per-call policy: A $15/4=3.75$ pp per extra call, C $8/2=4.0$, B $5/0$ (no extra cost, infinite ratio). This shows why the selection policy must be fixed in the protocol.

## 8.16. Understanding multi-objective optimization

This is where our approach connects to search-based software engineering.

Suppose Candidate A achieves 45% quality with 14 LLM calls.

Candidate B achieves 35% quality with 10 LLM calls.

Which candidate is better?

Candidate A has better quality.

Candidate B has lower cost.

Neither is necessarily superior under every possible objective.

This introduces the concept of Pareto dominance.

A candidate dominates another candidate if it is at least as good on every considered objective and strictly better on at least one objective.

For our example, we maximize quality and minimize cost.

#### Quality–cost trade-off

A, B and C represent different non-dominated quality–cost trade-offs in this example. D exceeds the resource limit.

Our existing contract represents a constraint-based optimization strategy: it requires sufficient quality improvement while placing hard limits on regressions and resource consumption.

A Pareto-based candidate selection mechanism would be a possible research extension. It is not necessary to establish the core MD-RHE architecture.

```mermaid
quadrantChart
    title Quality vs cost (normalised; D exceeds the call limit)
    x-axis Low cost --> High cost
    y-axis Low quality --> High quality
    quadrant-1 Good but expensive
    quadrant-2 Ideal
    quadrant-3 Cheap but weak
    quadrant-4 Dominated region
    A: [0.47, 0.75]
    B: [0.33, 0.58]
    C: [0.40, 0.63]
    D: [0.93, 0.87]
    E0: [0.33, 0.50]
```

*(➕ x = mean LLM calls / 30, y = quality / 0.6.)* A, B and C are mutually non-dominated. E₀ is dominated by B, which matches it on cost and beats it on quality.

## 8.17. Implementing the behavioural contract

Now let us translate the mathematical conditions into Python.

First, define the evaluation report.

```python
from dataclasses import dataclass
@dataclass
class EvaluationReport:
    total_tasks: int
    resolved_tasks: int
    task_quality: dict[str, float]
    harness_errors: int
    mean_llm_calls: float
    mean_tokens: float
    unknown_outcomes: int
    resource_violations: int = 0
    @property
    def quality(self):
        return (
            self.resolved_tasks
            / self.total_tasks
        )
```

The report contains the observed results for a particular executor.

Next, define the contract configuration.

```python
@dataclass(frozen=True)
class BehaviouralContract:
    delta: float = 0.02
    epsilon: float = 0.10
    max_mean_calls: float = 20
    max_mean_tokens: float = 20000
    max_token_increase: float = 0.50
    max_harness_errors: int = 0
```

Using an immutable contract configuration helps prevent accidental modifications during candidate evaluation. Actual protection also requires enforcing the trust boundary; a frozen Python dataclass alone is not a security mechanism.

#### Implementing metric validation

```python
from math import isfinite
def valid_metrics(report):
    if report.total_tasks <= 0:
        return False
    if not (
        0 <= report.resolved_tasks
        <= report.total_tasks
    ):
        return False
    if not (
        0 <= report.unknown_outcomes
        <= report.total_tasks
        - report.resolved_tasks
    ):
        return False
    if report.harness_errors < 0:
        return False
    if report.resource_violations < 0:
        return False
    if not all(
        isfinite(q) and 0 <= q <= 1
        for q in report.task_quality.values()
    ):
        return False
    costs = [
        report.mean_llm_calls,
        report.mean_tokens
    # ... [code truncated in the original lesson export]
```

A production implementation should additionally verify task identities, category counts, evaluation configurations, and consistent treatment of repeated runs.

#### Implementing the complete acceptance decision

```python
def evaluate_contract(
    baseline,
    candidate,
    contract,
    target_task_type=None):
    # B5: Check metric validity first.
    metrics_ok = (
        valid_metrics(baseline)
        and valid_metrics(candidate)
        and baseline.total_tasks
            == candidate.total_tasks
        and baseline.task_quality.keys()
            == candidate.task_quality.keys()
    )
    if not metrics_ok:
        return {
            "accepted": False,
            "reason": "Invalid evaluation metrics"
        }
    # Calculate quality changes.
    gain = (
        candidate.quality
        - baseline.quality
    )
    task_gains = {
        task_type:
            candidate.task_quality[task_type]
            - baseline.task_quality[task_type]
        for task_type in baseline.task_quality
    }
```

The small numerical tolerance avoids rejecting an exact threshold because of floating-point representation errors.

#### Executing our running example

```python
baseline = EvaluationReport(
    total_tasks=100,
    resolved_tasks=30,
    task_quality={
        "SingleLocation": 0.40,
        "MultiLocation": 0.20
    },
    harness_errors=0,
    mean_llm_calls=10,
    mean_tokens=12000,
    unknown_outcomes=0)
candidate = EvaluationReport(
    total_tasks=100,
    resolved_tasks=45,
    task_quality={
        "SingleLocation": 0.60,
        "MultiLocation": 0.30
    },
    harness_errors=0,
    mean_llm_calls=14,
    mean_tokens=18000,
    unknown_outcomes=0)
contract = BehaviouralContract()
decision = evaluate_contract(
    baseline,
    # ... [code truncated in the original lesson export]
```

Expected output, with rounded numerical values:

```yaml
accepted: True

quality_gain: 0.15

task_gains:
    SingleLocation: 0.20
    MultiLocation: 0.10

checks:
    B1_reliability: True
    B2_improvement: True
    B3_regression: True
    B4_resources: True
    B5_metrics: True
```

This code illustrates the acceptance logic. It is not a complete benchmark evaluator or a tested extract from your production repository. In particular, comparing equal task counts is insufficient to establish that two evaluations used identical tasks; the trusted evaluation infrastructure must verify that separately.

➕ **Complete, runnable contract implementation** (the source listing was truncated in three places; this completion was executed):

```python
from dataclasses import dataclass
from math import isfinite

@dataclass
class EvaluationReport:
    total_tasks: int
    resolved_tasks: int
    task_quality: dict
    harness_errors: int
    mean_llm_calls: float
    mean_tokens: float
    unknown_outcomes: int
    resource_violations: int = 0
    @property
    def quality(self):
        return self.resolved_tasks / self.total_tasks

@dataclass(frozen=True)
class BehaviouralContract:
    delta: float = 0.02
    epsilon: float = 0.10
    max_mean_calls: float = 20
    max_mean_tokens: float = 20000
    max_token_increase: float = 0.50
    max_harness_errors: int = 0

def valid_metrics(r):
    if r.total_tasks <= 0 or not 0 <= r.resolved_tasks <= r.total_tasks:
        return False
    if not 0 <= r.unknown_outcomes <= r.total_tasks - r.resolved_tasks:
        return False
    if r.harness_errors < 0 or r.resource_violations < 0:
        return False
    if not all(isfinite(q) and 0 <= q <= 1 for q in r.task_quality.values()):
        return False
    return all(isfinite(c) and c >= 0 for c in (r.mean_llm_calls, r.mean_tokens))

TOL = 1e-9

def evaluate_contract(baseline, candidate, contract, target_task_type=None):
    metrics_ok = (valid_metrics(baseline) and valid_metrics(candidate)
                  and baseline.total_tasks == candidate.total_tasks
                  and baseline.task_quality.keys() == candidate.task_quality.keys())
    if not metrics_ok:
        return {"accepted": False, "reason": "Invalid evaluation metrics"}
    gain = candidate.quality - baseline.quality
    task_gains = {k: candidate.task_quality[k] - baseline.task_quality[k] for k in baseline.task_quality}
    b1 = candidate.harness_errors <= contract.max_harness_errors
    overall = gain >= contract.delta - TOL
    targeted = (target_task_type is not None
                and task_gains[target_task_type] >= contract.delta - TOL and gain >= -TOL)
    b2 = overall or targeted
    b3 = all(g >= -contract.epsilon - TOL for g in task_gains.values())
    b4 = (candidate.resource_violations == 0
          and candidate.mean_llm_calls <= contract.max_mean_calls + TOL
          and candidate.mean_tokens <= contract.max_mean_tokens + TOL
          and candidate.mean_tokens <= (1 + contract.max_token_increase) * baseline.mean_tokens + TOL)
    checks = {"B1_reliability": b1, "B2_improvement": b2, "B3_regression": b3,
              "B4_resources": b4, "B5_metrics": True}
    return {"accepted": all(checks.values()), "quality_gain": round(gain, 4),
            "task_gains": {k: round(v, 4) for k, v in task_gains.items()}, "checks": checks}

baseline = EvaluationReport(100, 30, {"SingleLocation": 0.40, "MultiLocation": 0.20}, 0, 10, 12000, 0)
candidate = EvaluationReport(100, 45, {"SingleLocation": 0.60, "MultiLocation": 0.30}, 0, 14, 18000, 0)
c = BehaviouralContract()
print(evaluate_contract(baseline, candidate, c))
# lab scenarios (equal-sized groups of 50)
def rep(sl, ml, calls=14, err=0):
    return EvaluationReport(100, round(50*sl+50*ml), {"SingleLocation": sl, "MultiLocation": ml}, err, calls, 18000, 0)
for name, cand, tgt in [("Clear", rep(.6,.3), None), ("HighCost", rep(.6,.3,24), None),
                        ("Hidden", rep(.8,.08), None), ("NoImpr", rep(.4,.2), None),
                        ("Targeted", rep(.36,.24), "MultiLocation"), ("RuntimeFail", rep(.6,.3,14,1), None)]:
    print(name, evaluate_contract(baseline, cand, c, tgt)["accepted"])
```

Output:

```text
{'accepted': True, 'quality_gain': 0.15, 'task_gains': {'SingleLocation': 0.2, 'MultiLocation': 0.1}, 'checks': {'B1_reliability': True, 'B2_improvement': True, 'B3_regression': True, 'B4_resources': True, 'B5_metrics': True}}
Clear True
HighCost False
Hidden False
NoImpr False
Targeted True
RuntimeFail False
```

The six lab scenarios in §8.18 produce exactly the expected decisions. Note that "Hidden regression" fails two conditions: B3 (−12 pp) and B2 (overall 44% < 45%).

## 8.18. Complete interactive behavioural contract laboratory

You can now experiment with the entire contract.

The original executor resolves 40% of single-location tasks and 20% of multi-location tasks. Its overall quality is 30%, assuming equal-sized groups.

Adjust the candidate's performance and contract parameters to see whether it is accepted.

MD-RHE acceptance simulator

Current executor quality30%

```text
Candidate quality45%
```

Candidate performance

Single-location resolve rate60%

```text
Multi-location resolve rate30%

Mean LLM calls14

Harness execution errors0

Contract configuration
Minimum improvement δ2 pp

Maximum regression ε10 pp

Motivating task categorySingle-location repair
Multi-location repair

[x] Evaluation metrics are admissible
Overall gain+15 pp

Single-location+20 pp

Multi-location+10 pp
```

Evaluate behavioural contractReset laboratoryTeaching simulator assuming structural conformance, individual resource bounds, and unmodelled resource checks have already passed.

#### Recommended experiments

Try reproducing the following situations in the simulator.

| Scenario | Single-location | Multi-location | Other change | Expected decision |
|---|---|---|---|---|
| Clear improvement | 60% | 30% | Default settings | Accept |
| High cost | 60% | 30% | 24 LLM calls | Reject |
| Hidden regression | 80% | 8% | Default settings | Reject |
| No improvement | 40% | 20% | Default settings | Reject |
| Targeted improvement | 36% | 24% | Target multi-location | Accept |
| Runtime failure | 60% | 30% | 1 harness error | Reject |

The fifth scenario is particularly interesting.

Overall quality remains unchanged:

$$
\frac{36+24}{2}=30\%
$$

But multi-location performance improves by four percentage points, while the single-location regression remains within tolerance.

The candidate can therefore satisfy the targeted improvement route.

## 8.19. What about statistical uncertainty?

This is particularly important if we intend to publish our research in IEEE TSE, ACM TOSEM, or Empirical Software Engineering.

LLM-based executors are stochastic.

Even when we execute exactly the same harness, LLM, repository, and issue, we may obtain different patches.

Consider the following hypothetical repeated evaluations.

#### Original executor

```text
Candidate executor
```

> 📊 *Chart in the original lesson (axis/legend text: "0%15%30%45%60%Run 1Run 2Run 3Run 4Run 5"). See the reconstructed chart nearby.*

| Metric | Original | Candidate |
|---|---|---|
| Average resolve rate | 31.4% | 33.4% |
| Average improvement | — | +2 pp |

The average improvement reaches our contract threshold.

#### But is the candidate genuinely better?

These five aggregate results alone are insufficient to establish a statistically reliable improvement.

This brings us to an important distinction.

| Concept | Purpose |
|---|---|
| Operational threshold $\delta$ | Determines whether an observed improvement is large enough for the engineering acceptance policy. |
| Statistical significance | Assesses whether evidence is inconsistent with a specified null hypothesis. |
| Confidence interval | Quantifies uncertainty around the estimated improvement. |
| Practical significance | Assesses whether the improvement is valuable in practice. |

A two-percentage-point threshold is not a statistical significance test.

On a portfolio of 50 tasks, two percentage points represent only one additional resolved task.

Consequently, we should avoid claiming that passing the behavioural contract proves a statistically reliable improvement.

#### Paired task-level evaluation

Rather than examining only aggregate resolution rates, we should compare the outcomes of each task.

For example, suppose $E_0$ resolves 30 tasks and $E_1$ resolves 45 tasks.

A possible paired outcome table is:

#### Paired outcomes on 100 tasks

|  | E₁ resolves | E₁ fails |
|---|---|---|
| E₀ resolves | 25 Preserved successes | 5 Regressions |
| E₀ fails | 20 New successes | 50 Persistent failures |

> 🖱️ **Original figure/widget content:** New successes20 · Lost successes5 · Net gain15

This provides substantially more information than the aggregate quality improvement alone.

We now know that the transformation helped 20 tasks but harmed five previously successful tasks.

🧪 **McNemar on the paired table.** Discordant pairs: $b=5$ (lost), $c=20$ (gained).

$$
\chi^2_{cc}=\frac{(\lvert c-b\rvert-1)^2}{b+c}=\frac{14^2}{25}=7.84\quad(p\approx0.005),\qquad \text{exact binomial: } p=2\,P(X\le5\mid n=25,\tfrac12)\approx0.004
$$

Only the 25 discordant tasks carry information. The 75 concordant tasks don't affect the test. This assumes one run per task; with repeated runs, use cluster-aware methods.

For paired binary outcomes with suitable independence assumptions, we can use McNemar's test. Paired bootstrap confidence intervals can also help estimate uncertainty in the resolution-rate difference.

With repeated stochastic runs, the analysis should account for observations from the same task being dependent.

A stronger future contract could require both an observed minimum gain and sufficient evidence concerning uncertainty or non-inferiority.

However, that would be a statistical extension to our operational acceptance policy, and its consequences should be evaluated empirically.

## 8.20. A fundamental limitation: cumulative regression

This is one of the most important concepts in today's lesson because it motivates our later rollback mechanism.

Our behavioural contract compares a candidate executor against its immediate predecessor.

Suppose:

$$
E_0\rightarrow E_1\rightarrow E_2
\rightarrow E_3\rightarrow E_4
$$

Each individual transformation respects the maximum regression tolerance:

$$
\epsilon=0.10
$$

Does this guarantee that the final executor preserves the performance of the original executor across all task categories?

No.

Consider the following hypothetical evolution history.

| Executor | Single-location | Multi-location | Overall |
|---|---|---|---|
| $E_0$ | 70% | 10% | 40% |
| $E_1$ | 66% | 20% | 43% |
| $E_2$ | 60% | 32% | 46% |
| $E_3$ | 54% | 46% | 50% |
| $E_4$ | 48% | 60% | 54% |

Single-locationMulti-locationOverall

> 📊 *Chart in the original lesson (axis/legend text: "0%25%50%75%100%E₀E₁E₂E₃E₄"). See the reconstructed chart nearby.*

Each individual transformation increases overall quality.

Each individual single-location regression is smaller than ten percentage points.

Therefore, assuming the other contract conditions pass, every transformation can be accepted.

However, the cumulative single-location regression is:

$$
0.48-0.70=-0.22
$$

We have lost twenty-two percentage points of performance on single-location tasks.

```mermaid
xychart-beta
    title "Cumulative regression across accepted steps (%)"
    x-axis ["E0", "E1", "E2", "E3", "E4"]
    y-axis "Resolve rate (%)" 0 --> 100
    line [70, 66, 60, 54, 48]
    line [10, 20, 32, 46, 60]
    line [40, 43, 46, 50, 54]
```

*(➕ Series: single-location, multi-location, overall.)* Per-step SL losses are 4, 6, 6, 6 pp, all ≤ ε, but the total is 22 pp.

Overall improvement+14 pp

```text
40% → 54%

Cumulative regression−22 pp
70% → 48% on single-location tasks
```

This demonstrates an important theoretical property.

$$
\boxed{
\text{Local contract satisfaction}
\not\Rightarrow
\text{Long-term capability preservation}
}
$$

The phenomenon is familiar in software evolution: a sequence of individually acceptable changes can collectively produce undesirable behaviour.

## 8.21. Interactive cumulative regression simulator

Suppose every transformation reduces single-location performance by four percentage points and increases multi-location performance by ten percentage points.

With an equal-sized task portfolio, overall quality increases by three percentage points every generation.

Every local regression is within our ten-percentage-point tolerance.

Explore what happens across generations.

#### Number of transformations4

```text
Single-location loss per step4 pp

Multi-location gain per step10 pp

Cumulative regression threshold ρ15 pp

Single-location
Multi-location
Overall

Final overall gain+12 pp

Cumulative SL loss−16 pp
```

Every step passes the overall-gain and local-regression checks

Cumulative regression threshold exceeded

➕ **Simulator values per generation** (−4 pp SL, +10 pp ML, equal groups; ρ = 15 pp)

| Generation | Cumulative SL loss | Cumulative ML gain | Overall gain | Local checks | Cumulative check |
| --- | --- | --- | --- | --- | --- |
| 1 | −4 | +10 | +3 | ✅ | ✅ |
| 2 | −8 | +20 | +6 | ✅ | ✅ |
| 3 | −12 | +30 | +9 | ✅ | ✅ |
| 4 | **−16** | +40 | +12 | ✅ | ❌ (16 > 15) |

This simulation assumes other contract conditions pass. If a local transformation is rejected, the displayed trajectory represents hypothetical changes rather than committed executor versions.

Our manuscript introduces a cumulative regression threshold, represented by:

$$
\rho=0.15
$$

When the performance of a task category decreases sufficiently relative to its previous best comparable performance, the system can investigate earlier transformation applications.

That investigation requires provenance information and counterfactual reconstruction.

We will study this mechanism in Step 13.

For now, remember the distinction:

| Parameter | Responsibility |
|---|---|
| $\delta$ | Minimum required improvement |
| $\epsilon$ | Maximum tolerated regression in one evolution step |
| $\rho$ | Threshold for investigating accumulated regressions across generations |

## 8.22. How executor evolution works as a complete algorithm

We can now connect the previous eight lessons.

The system performs an executor improvement round as follows.

1. Execute the current executor

Collect traces and evaluation outcomes.

2. Diagnose recurring failures

Construct structured evidence and diagnostic hypotheses.

3. Select or instantiate rules

Reuse specific rules or bind generic transformations.

4. Construct candidate models

Apply model-to-model transformations.

5. Verify structural conformance

Evaluate applicability, postconditions and C1–C6.

6. Execute surviving candidates

Use matched development tasks and budgets.

7. Evaluate behavioural contracts

Check B1–B5 and retain admissible candidates.

8. Select and commit

Choose an admissible candidate according to the selection policy.

9. Record transformation provenance

Preserve model changes, evidence and evaluation results.

If no candidate satisfies the contract, the current executor remains unchanged.

```mermaid
flowchart TD
    A["1 Execute E_j"] --> B["2 Diagnose"] --> C["3 Select / instantiate rules"] --> D["4 Build candidates"] --> E{"5 C1–C6"}
    E -->|fail| X["record rejection"]
    E -->|pass| F["6 Evaluate"] --> G{"7 B1–B5"}
    G -->|fail| X
    G -->|pass| H["8 Select best admissible"] --> I["9 Commit E_(j+1) + provenance"]
    X --> J{"any admissible?"}
    J -->|no| K["keep E_j"]
```

We can express the complete process using simplified pseudocode.

```python
def improve_executor(
    creator,
    executor,
    development_tasks,
    contract):
    # Evaluate the current executor.
    baseline = evaluate_executor(
        executor,
        development_tasks
    )
    # Diagnose recurring failure patterns.
    evidence = extract_evidence(baseline)
    diagnoses = diagnose(
        creator,
        evidence
    )
    # Generate transformation proposals.
    proposals = propose_transformations(
        creator,
        executor,
        diagnoses
    )
    accepted_candidates = []
    for proposal in proposals:
        # Apply the transformation.
        candidate = apply_transformation(
            executor,
            proposal
    # ... [code truncated in the original lesson export]
```

This teaching algorithm illustrates the central executor evolution mechanism of MD-RHE.

A complete implementation also needs an enforced creator improvement budget, explicit rejection records, reproducible task execution, stochastic evaluation policies, and atomic version commitment.

The important point is that the creator proposes modifications, while the trusted infrastructure controls transformation execution and contract enforcement.

➕ The `improve_executor` listing stops inside the loop. Its natural continuation:

```python
        if candidate is None or not check_conformance(candidate).valid:
            record_rejection(proposal, reason="structural")
            continue
        result = evaluate_executor(candidate, development_tasks)
        decision = evaluate_contract(baseline, result, contract,
                                     target_task_type=proposal.target_task_type)
        if decision["accepted"]:
            accepted_candidates.append((candidate, result, proposal))
        else:
            record_rejection(proposal, reason=decision)
    if not accepted_candidates:
        return executor
    best = max(accepted_candidates, key=lambda c: c[1].quality)
    return commit_with_provenance(executor, best)
```

## 8.23. What exactly should we preserve after acceptance?

Suppose the transformation application $\mathrm{TA}_1$ has been accepted.

We should not retain only the resulting executor model.

We should also record why the transformation was performed, how it was applied, and what evidence justified its acceptance.

```yaml
For example:
transformation_application:
  id: TA1

  creator_version: C0

  source_executor: E0
  target_executor: E1

  generic_rule: InsertWorkflowStep

  parameters:
    new_capability: IssueAnalysis
    target_capability: FileLocalization
    position: BEFORE

  motivation:
    failure_type: WrongFileLocalization
    evidence_group: FG001

  structural_checks:
    applicability: PASS
    postconditions: PASS
    conformance: PASS

  behavioural_contract:
    version: Contract001
    delta: 0.02
    epsilon: 0.10

  evaluation:
    baseline_quality: 0.30
    candidate_quality: 0.45

    task_gains:
      SingleLocation: 0.20
      MultiLocation: 0.10

    baseline_mean_tokens: 12000
    candidate_mean_tokens: 18000

    harness_errors: 0

  contract_status: PASS

  application_status: VALIDATED
```

This record has two future purposes.

First, it provides provenance information that allows us to investigate the effects of the transformation across generations.

Second, it provides reusable knowledge for improving the creator itself.

For example, the creator can learn:

Introducing IssueAnalysis before FileLocalization was a validated modification under a particular evidence, executor, and evaluation context.

Later, a creator-level transformation can convert that experience into an explicit reusable rule.

This is called reification, which we will study in Step 10.

## 8.24. Does executor acceptance improve the creator?

Recall the creator capability metric from Step 3:

$$
\Phi_B(C)=
\frac{1}{|\mathcal E_{\mathrm{held}}|}
\sum_{E\in\mathcal E_{\mathrm{held}}}
\mathbb E[\Delta_B(C,E)]
$$

Suppose the fixed creator $C_0$ performs several successful transformations.

> 📊 *Chart in the original lesson (axis/legend text: "0%25%50%75%100%E₀E₁E₂E₃"). See the reconstructed chart nearby.*

Every transformation satisfies the behavioural contract.

Have we established recursive harness improvement?

No.

The creator might still remain unchanged.

$$
E_0\xrightarrow{C_0}E_1
\xrightarrow{C_0}E_2
\xrightarrow{C_0}E_3
$$

We have established a sequence of behaviourally accepted executor modifications.

But we have not established that the creator itself becomes better at producing those modifications.

This requires another level of evolution and a separate evaluation mechanism.

| Executor-level acceptance | Creator-level evaluation |
|---|---|
| Evaluates candidate executors | Evaluates creator configurations |
| Uses executor development tasks | Uses portfolios of executor harnesses |
| Measures task quality and resource use | Measures improvement capability and efficiency |
| Accepts executor transformations | Evaluates whether creator evolution is useful |
| Compares $E'$ against $E$ | Compares creator generations using $\Phi_B$ |

This distinction is crucial to the entire research approach.

```mermaid
flowchart LR
    subgraph EL["Executor-level acceptance"]
        E["E′ vs E on development tasks → Acc_Ω"]
    end
    subgraph CL["Creator-level evaluation"]
        C["C_k on held-out executors under budget B → Φ_B"]
    end
    EL -. "necessary input, not sufficient evidence" .-> CL
```

## 8.25. Research implications and experimental evaluation

Our behavioural contract has connections to several established software engineering research areas.

| Research area | Connection to MD-RHE |
|---|---|
| Design by Contract | Explicit acceptance conditions |
| Automated program repair | Generate-and-validate improvement |
| Regression testing | Detecting losses in previously supported behaviour |
| Search-based software engineering | Constrained candidate selection |
| Self-adaptive systems | Quality- and resource-aware adaptation |
| Empirical software engineering | Controlled measurements and statistical uncertainty |
| Software evolution | Local versus cumulative degradation |

Our contribution is not the invention of these individual techniques.

The research opportunity is to integrate them into a governed mechanism for recursive evolution of agent harnesses.

#### How should we evaluate the behavioural contract?

A useful experiment would compare the following variants while keeping the starting executors, LLMs, candidate-generation mechanisms, and computational budgets comparable.

A

Unrestricted evolution

Commit structurally executable proposals without performance gating.

B

Quality-only acceptance

Require a minimum improvement in overall quality.

C

Quality and regression acceptance

Add task-specific regression protection.

D

Full behavioural contract

Apply reliability, improvement, regression, resource and metric requirements.

```text
E
Contract and cumulative monitoring
Add historical regression monitoring and recovery mechanisms.
```

We should measure final executor quality, worst task-specific regression, computational cost, frequency of rejected transformations, cumulative degradation, and creator capability across generations.

We should also investigate whether the contract becomes too restrictive.

For example, a promising transformation might temporarily reduce performance but enable a later combination of transformations that yields substantial improvement.

A strict greedy acceptance policy could reject that intermediate step.

This is a genuine trade-off:

| Strict acceptance | More exploratory acceptance |
|---|---|
| Reduces immediate risk of regression | Explores a wider transformation space |
| Preserves stable accepted versions | May discover improvements requiring multiple steps |
| Can reject useful intermediate modifications | May spend more resources on ineffective paths |

One possible extension would be to explore sequences of transformations inside isolated candidate branches and evaluate the resulting combined change before committing it.

This retains a trusted accepted executor while allowing deeper exploration.

🔎 **Reviewer's lens — greedy acceptance.** A reviewer may point out that hill-climbing with a hard gate can get stuck in local optima. Two defensible answers are: (i) isolated candidate branches that combine 2–3 transformations before gating (bounded lookahead); (ii) an ablation measuring how often a rejected step would have enabled a later accepted combination.

## 8.26. What you must remember from this lesson

We now have a complete mechanism for evaluating executor modifications.

| Mechanism | Responsibility |
|---|---|
| Structural conformance | Rejects structurally invalid candidates |
| Execution evidence | Records actual executor behaviour |
| Diagnostic rules | Identify possible harness weaknesses |
| Transformation rules | Propose controlled modifications |
| Minimum gain $\delta$ | Requires sufficient improvement |
| Regression tolerance $\epsilon$ | Limits individual task-category degradation |
| Resource bounds | Control computational consumption |
| Behavioural contract | Determines candidate admissibility |
| Selection policy | Chooses among admissible candidates |
| Cumulative threshold $\rho$ | Detects degradation across generations |
| Provenance | Records accepted transformations and supporting evidence |

The complete executor evolution process can be summarized as:

$$
\boxed{
E_j
\xrightarrow{\text{Transformation}}
E'
\xrightarrow{\text{Verification}}
\xrightarrow{\text{Evaluation}}
E_{j+1}
}
$$

The final transition occurs only when the behavioural contract is satisfied and the candidate is selected for commitment.

But remember the two fundamental limitations:

$$
\text{Structural conformance}
\not\Rightarrow
\text{Behavioural improvement}
$$

$$
\text{Local behavioural acceptance}
\not\Rightarrow
\text{Cumulative preservation}
$$

These limitations motivate the remaining mechanisms in MD-RHE.

#### Check your understanding

Complete this quiz before moving to Step 9.

### Step 8 quiz

12 questions

**1. A candidate executor passes all six structural conformance conditions. What should happen next?**

- Immediately commit the candidate.
- Modify the creator's underlying LLM.
- Evaluate the candidate using the behavioural contract.
- Declare recursive improvement established.

**2. An executor improves from a 30% resolve rate to 45%. What is its absolute quality gain?**

```text
15 percentage points
50 percentage points
45 percentage points
30 percentage points
```

**3. The minimum improvement threshold δ is 0.02. A candidate improves overall quality from 40% to 41%. Does it satisfy the overall improvement route?**

- Yes, because every positive gain is accepted.
- Yes, because the candidate exceeds 40%.
- Yes, because the relative improvement exceeds 2%.
- No, because the absolute gain is only one percentage point.

**4. A candidate improves the motivating task category by 6 pp, improves overall quality by 1 pp, and satisfies all other constraints. Can it be accepted?**

- No, because overall improvement is below 2 pp.
- Yes, through the task-specific improvement route.
- No, because task-specific performance is irrelevant.
- Yes, but only if the creator is modified simultaneously.

**5. A candidate improves overall quality by 12 pp but reduces one task category by 15 pp. The regression tolerance ε is 10 pp. What happens?**

- Reject the candidate because it violates regression tolerance.
- Accept because overall improvement is positive.
- Accept because 12 pp is larger than δ.
- Automatically change ε to 15 pp.

**6. What is the difference between a task failure and a harness failure?**

- They are identical.
- A task failure always means a missing transition.
- A task failure produces an unsuccessful result; a harness failure prevents correct workflow execution.
- A harness failure means the reference patch is incorrect.

**7. A candidate achieves the highest resolve rate but exceeds the mandatory resource budget. Should it be selected?**

- Yes, because quality is the only important metric.
- Yes, if it uses more workflow states.
- Yes, because resource constraints are optional.
- No, because it is not an admissible candidate.

**8. Why should the creator not be allowed to modify its own behavioural acceptance criteria?**

- Because contracts are part of the underlying LLM.
- Because it could weaken the evaluation requirements to make ineffective changes appear successful.
- Because contracts cannot contain numerical thresholds.
- Because the creator cannot inspect execution evidence.

**9. Does passing the 2 pp operational improvement threshold establish statistical significance?**

- No, statistical uncertainty requires separate analysis.
- Yes, always.
- Yes, whenever 100 tasks are used.
- Yes, because the transformation is structurally valid.

**10. Four successive transformations each reduce one task category by 4 pp while passing the local contract. What is the cumulative loss?**

```text
4 pp
8 pp
16 pp
0 pp
```

**11. What is the principal purpose of the cumulative regression threshold ρ?**

- Determine the initial number of workflow states.
- Measure the LLM's parameter count.
- Replace the minimum improvement threshold δ.
- Trigger investigation of historical degradation across executor generations.

**12. A fixed creator improves three executor versions, and all pass their behavioural contracts. Has the creator's improvement capability necessarily increased?**

- Yes, because all candidates were accepted.
- No, creator improvement requires separate evolution and evaluation using measures such as Phi.
- Yes, because the executor models became larger.
- Yes, because structural verification was performed.

*[Check my understanding]*

> ✅ **Answer key (➕)** — 1: Evaluate it with the behavioural contract · 2: 15 pp · 3: No, only 1 pp absolute · 4: Yes, through the task-specific route · 5: Reject (regression tolerance) · 6: A task failure produces a wrong result; a harness failure prevents correct workflow execution · 7: No, it is not admissible · 8: It could weaken requirements to make bad changes look good · 9: No · 10: 16 pp · 11: Trigger investigation of historical degradation · 12: No, creator improvement needs separate evaluation (Φ).

One deeper question before moving forward

Suppose our creator $C_0$ has produced three validated transformation applications.

> 🖱️ **Original figure/widget content:** TA₁ — Introduce IssueAnalysis · Observed quality change: 30% → 45% · TA₂ — Introduce ElementLocalization · Observed quality change: 45% → 55% · TA₃ — Introduce PatchValidation · Observed quality change: 55% → 70% · Creator C₀

Still contains its initial diagnostic rules, generic transformations and selection strategy.

The system possesses valuable experience about which transformations were successful.

#### But where should that experience be stored?

Should we place it in an unstructured memory file? Should we rewrite the creator's prompt? Should we represent the creator itself as an explicit model, just as we represented the executor?

This motivates Step 9 — The creator metamodel.

In the next lesson, we will begin modelling the improver itself. We will examine its internal components, how it represents improvement knowledge, and how its configuration can evolve independently of the executor.

That is the point at which our approach starts moving beyond ordinary harness optimization toward model-driven recursive harness engineering.

> **Step 8 summary (➕)** Contract = conjunction of B1–B5 with pre-registered δ, ε and resource bounds. Selection happens only among admissible candidates. Report paired per-task outcomes and uncertainty. Local acceptance cannot prevent drift, so ρ, provenance and rollback come later. Accepted TAs are recorded with full evidence, which is the raw material for creator learning (Step 9).


---

# Step 9 — The creator metamodel

> **Course progress (original header):** MD-RHE course progressLesson 9 of 15 · 60% · Step 1: Agents and harnesses · Step 2: Creator–executor architecture · Step 3: Recursive harness improvement and Phi · Step 4: Executor metamodels · Step 5: Model-to-model transformations · Step 6: Structural conformance and execution semantics · Step 7: Execution evidence and failure diagnosis · Step 8: Behavioural contracts and executor evolution · Step 9: The creator metamodel

> **Step 9 at a glance (➕)**
> - **Question:** where does successful improvement experience live so it isn't rediscovered?
> - **Answer:** an explicit creator model $C_i=\langle D_i,G_i,R_i,\Pi_i,\mathcal H_i,f_i\rangle$ conforming to $MM_C$, with runtime knowledge $K_i=\langle U_i,V_i,P_i\rangle$ kept separate.
> - **Key ideas:** generic vs. specific rules, selection policy (exploit vs. explore), usage statistics, frozen flag, creator validation, creator regression.
> - **Caveat:** more rules ⇏ higher Φ.

Until now, we have concentrated primarily on improving the executor. We have learned how to represent its harness, diagnose its weaknesses, apply model transformations, and determine whether those transformations improve its behaviour.

Today, we move to the most important part of our research: **engineering the improver itself**.

Our fundamental question is:

**How can we represent the creator as an explicit, evolvable software model so that successful improvement knowledge can accumulate across generations rather than being repeatedly rediscovered?**

By the end of this lesson, you should understand the creator's internal architecture, its metamodel, its diagnostic and transformation libraries, its selection strategy, and how creator versions $C_0$ and $C_1$ differ.

We will continue using our date-library running example. The concrete schemas, Python implementations, and numerical examples are illustrative realizations of MD-RHE, rather than verified production implementation details.

## 9.1. Why improving the executor is not enough

Recall the evolution sequence from our previous lessons.

#### Executor evolution

Illustrative executor improvements produced by an unchanged creator.

```mermaid
xychart-beta
    title "Executor evolution under fixed C0 (illustrative)"
    x-axis ["E0", "E1", "E2", "E3"]
    y-axis "Resolve rate (%)" 0 --> 100
    bar [30, 45, 55, 70]
```

We have increased executor performance from 30% to 70%.

This appears impressive. However, imagine that tomorrow we introduce another executor for a completely different software repository.

The new executor suffers from the same localization problem.

Will our creator remember how to improve it?

If the creator's configuration has never changed, it may have to rediscover the issue-analysis transformation from scratch.

It may spend several LLM calls examining evidence, generating proposals, and evaluating unsuccessful alternatives before discovering the same improvement.

This is inefficient.

More importantly, it means that our system has accumulated improvements in the executor but has not necessarily accumulated improvement capability in the creator.

| What improved?                          | Ordinary harness improvement | Recursive harness improvement |
| --------------------------------------- | ---------------------------- | ----------------------------- |
| Executor harness                        | Yes                          | Yes                           |
| Creator harness                         | Not necessarily              | Yes, subject to evaluation    |
| Reusable improvement knowledge          | May be absent                | Explicitly accumulated        |
| Ability to improve unfamiliar executors | Not necessarily increased    | Intended to increase          |
| Main evaluation                         | Executor quality             | Creator capability $\Phi$ |

Our approach aims to make successful improvement experience a persistent, structured, and evolvable part of the creator.

## 9.2. An analogy: teaching a junior software engineer

Imagine a junior software engineer who repeatedly encounters performance problems in Java applications.

The first time, the engineer spends several hours discovering that repeatedly querying a database inside a loop causes unnecessary overhead.

Eventually, the engineer develops a solution: retrieve the necessary data in a batch.

Now there are two possibilities.

In the first scenario, the engineer fixes the application but never develops reusable knowledge from the experience. The next time a similar problem occurs, the engineer repeats the entire investigation.

In the second scenario, the engineer learns a reusable principle:

> When repeated database queries occur inside a loop and equivalent batch retrieval is supported, consider replacing individual queries with a batch operation.

The engineer can now recognize the pattern in unfamiliar applications.

This knowledge contains several components:

| Knowledge component     | Example                                       |
| ----------------------- | --------------------------------------------- |
| Diagnostic pattern      | Repeated database access inside a loop        |
| Applicability condition | Batch retrieval is supported                  |
| Modification            | Replace repeated queries with batch retrieval |
| Expected benefit        | Reduced query overhead                        |
| Previous evidence       | Successful performance measurements           |
| Limitation              | Batch retrieval may consume more memory       |

The engineer has learned how to improve software, not simply how to fix one application.

Our creator should accumulate knowledge in a similar way, but using explicit models and executable transformation rules.

## 9.3. What exactly is a creator?

Recall our original definition of an LLM-based agent:

$$
A=(M,H)
$$

Where $M$ is the underlying language model and $H$ is its harness.

We can apply the same definition to both agents in our architecture.

$$
E_j=(M_E,H_E^j)
$$

$$
C_i=(M_C,H_C^i)
$$

The executor and creator have different responsibilities.

### Executor Eⱼ

> 🖱️ **Original figure/widget content:** Input · Software repair task · Internal knowledge · Workflow, capabilities, prompts and tools · Responsibility · Solve application-level problems · Output · Candidate software patch

### Creator Cᵢ

> 🖱️ **Original figure/widget content:** Input · Executor model and execution evidence · Internal knowledge · Diagnostic rules, transformation rules and selection policies · Responsibility · Improve the executor's harness · Output · Candidate harness transformation

The creator is itself an LLM-based agent.

Its harness determines how it investigates executor failures, which improvement knowledge it can access, how it proposes modifications, and how it prioritizes competing improvements.

Therefore, we can potentially improve the creator by modifying its harness, just as we improve the executor by modifying its harness.

The underlying creator LLM does not need to be retrained.

$$
C_0=(M_C,H_C^0)
$$

$$
C_1=(M_C,H_C^1)
$$

The language model remains fixed.

The creator harness changes.

This is the foundation of model-driven recursive harness engineering.

## 9.4. Why do we need a creator metamodel?

Suppose we implement the creator using a large system prompt.

```text
You are an intelligent harness optimizer.

Examine the executor's failures and suggest improvements.

Remember that issue analysis helped date-library tasks.

Remember that patch validation can improve repair quality.

Avoid repeating unnecessary workflow steps.

Prefer efficient transformations.
```

We could continuously append successful experiences to this prompt.

However, this approach introduces problems similar to those we discussed when modelling the executor.

| Problem                      | Consequence                                                              |
| ---------------------------- | ------------------------------------------------------------------------ |
| Unstructured knowledge       | Difficult to identify individual learned rules                           |
| Ambiguous instructions       | The creator may interpret the same knowledge differently                 |
| Knowledge duplication        | Similar experiences accumulate unnecessarily                             |
| Conflicting instructions     | Newly added knowledge may contradict earlier knowledge                   |
| Difficult regression testing | Hard to determine whether a previous improvement can still be reproduced |
| Uncontrolled growth          | The prompt becomes increasingly large                                    |
| Limited traceability         | Difficult to identify which experience influenced a decision             |
| Difficult rollback           | Removing one learned behaviour may unintentionally remove others         |

Instead, we propose representing the creator's configuration as an explicit model.

We define a creator metamodel:

$$
MM_C
$$

A particular creator model conforms to this metamodel:

$$
C_i\models MM_C
$$

Just as our executor models conform to the executor metamodel:

$$
E_j\models MM_E
$$

The executor metamodel describes the permitted structures of task-solving agents.

The creator metamodel describes the permitted structures of agents that improve those task-solving agents.

This gives us two distinct modelling languages, each designed for a different responsibility.

## 9.5. The internal architecture of the creator

Our creator must perform several different operations during an improvement round.

It receives execution evidence, diagnoses failures, searches its existing knowledge, proposes transformations, and considers previous evaluation outcomes.

A creator model therefore needs several internal components.

Conceptual creator architecture. A learned rule can sometimes be selected without requiring an additional LLM synthesis step.

➕ *(Reconstruction of the creator architecture figure.)*

```mermaid
flowchart LR
    EV["Execution evidence"] --> D["Diagnostic rules D_i"] --> G["Failure groups"]
    G --> SP["Selection policy Π_i"]
    SP --> R["Specific rules R_i<br/>(learned)"]
    SP --> GR["Generic rules G_i<br/>+ creator LLM bindings"]
    R --> PR["Transformation proposals"]
    GR --> PR
    ST["Rule statistics U_i"] -.-> SP
    H["HOT operators 𝓗_i"] -. "modify (Step 10)" .-> R
    F["frozen flag f_i"] -. "gates" .-> H
```

We can describe the principal model components as follows.

| Component                             | Responsibility                                               |
| ------------------------------------- | ------------------------------------------------------------ |
| Diagnostic rules                      | Convert execution observations into possible failure types   |
| Generic transformation rules          | Define permitted modification mechanisms                     |
| Specific transformation rules         | Store reusable, instantiated improvement knowledge           |
| Selection policy                      | Determines how improvement opportunities are prioritized     |
| Higher-order transformation operators | Define permitted mechanisms for modifying creator models     |
| Rule statistics                       | Record observed applications, outcomes and costs             |
| Frozen flag                           | Controls whether creator configuration changes are permitted |

Some of these components represent the creator's persistent configuration. Others, such as application statistics, may belong to associated runtime knowledge.

This distinction becomes important when evaluating a supposedly fixed creator.

## 9.6. Designing the creator metamodel

Let us construct a simplified conceptual metamodel.

Simplified creator metamodel showing the major concepts. Some containment relationships, types, and constraints are omitted for readability.

➕ *(Reconstruction of the creator metamodel.)*

```mermaid
classDiagram
    class Creator { version; frozen : Boolean }
    class DiagnosticRule { id; predicate; failureType; suspectedCapability }
    class GenericRule { id; implementationId; parameters }
    class SpecificRule { id; pattern; nacs; guard; actions; postconditions; status }
    class SelectionPolicy { strategy; maxCandidates; explorationRate; fallback }
    class HOTOperator { name; category }
    class RuleStatistics { evaluations; accepted; meanGain; meanCost }
    class TransformationApplication { id; sourceExecutor; targetExecutor }
    Creator "1" *-- "*" DiagnosticRule
    Creator "1" *-- "*" GenericRule
    Creator "1" *-- "*" SpecificRule
    Creator "1" *-- "1" SelectionPolicy
    Creator "1" --> "*" HOTOperator : permits
    SpecificRule "*" --> "1" GenericRule : derivedFrom
    SpecificRule "*" --> "*" TransformationApplication : validatedBy
    RuleStatistics "*" --> "1" SpecificRule : describes
```

`RuleStatistics` and `TransformationApplication` sit outside the containment tree. That reflects §9.7's split between configuration $C_i$ and knowledge $K_i$.

The important distinction is that this metamodel does not describe how to repair a date library.

It describes how to construct an agent that can discover, reuse, and maintain knowledge about improving repair agents.

For example, a specific transformation rule is a model element inside the creator model.

We can add, modify, specialize, compose, or retire such elements using controlled operations.

These operations are the higher-order transformations that we will examine in Step 10.

## 9.7. Formal representation of the creator

A useful teaching representation is:

$$
\boxed{ C_i= \langle D_i,G_i,R_i,\Pi_i,\mathcal H_i,f_i \rangle }
$$

Where:

| Symbol             | Meaning                                         |
| ------------------ | ----------------------------------------------- |
| $D_i$          | Diagnostic rule library                         |
| $G_i$          | Generic transformation rule library             |
| $R_i$          | Specific transformation rule library            |
| $\Pi_i$        | Rule selection policy                           |
| $\mathcal H_i$ | Available higher-order transformation operators |
| $f_i$          | Frozen configuration flag                       |

We can additionally associate runtime knowledge with the creator:

$$
K_i=\langle U_i,V_i,P_i\rangle
$$

Where $U_i$ contains rule usage statistics, $V_i$ contains validated improvement experiences, and $P_i$ contains provenance references.

This separation between creator configuration and associated knowledge is useful when defining freezing and controlled evaluation.

It allows us to distinguish changing the creator's persistent improvement logic from recording ordinary execution observations.

Let's understand each component in detail.

| Tuple element | Part of | Changed by | Survives freezing? |
| --- | --- | --- | --- |
| $D_i$ diagnostic rules | Configuration | MineDiagnostic | Fixed |
| $G_i$ generic rules | Configuration | Trusted engineering only | Fixed |
| $R_i$ specific rules | Configuration | Reify, Compose, Generalize, Refine, Specialize, Deprecate… | Fixed (except trusted rollback marking *suspect*) |
| $\Pi_i$ selection policy | Configuration | TuneSelectionPolicy | Fixed |
| $\mathcal H_i$ operators | Configuration | Trusted engineering only | Fixed |
| $f_i$ frozen flag | Configuration | Controller (Freeze / Resume) | – |
| $U_i,V_i,P_i$ statistics, experiences, provenance | Knowledge | Recorded continuously | May change |

## 9.8. Component 1 — Diagnostic rule library

In Step 7, we learned how diagnostic rules convert execution evidence into possible explanations of failure.

The creator stores these rules as part of its configuration.

For teaching purposes, suppose our initial creator contains three diagnostic rules.

| Rule | Diagnostic condition                                                        | Failure hypothesis    |
| ---- | --------------------------------------------------------------------------- | --------------------- |
| D1   | Reference repair file was retrieved but not selected in an unsuccessful run | WrongFileLocalization |
| D2   | Reference repair file was not retrieved in an unsuccessful run              | SearchMiss            |
| D3   | Generated patch cannot be applied or fails relevant validation checks       | InvalidPatch          |

These are illustrative initial rules. Their exact predicates and vocabulary should be aligned with the research implementation.

### Representing a diagnostic rule concretely

```yaml
id: D1

name: DiagnoseWrongFileLocalization

inputs:
  - ExecutionEvidence

predicate:
  task_resolved: false
  reference_file_retrieved: true
  reference_file_selected: false

output:
  failure_type: WrongFileLocalization
  suspected_capability: FileLocalization

evidence_requirements:
  - SearchResults
  - SelectedFiles
  - DevelopmentReferenceInformation
```

The rule provides a structured diagnostic mechanism.

When the creator receives evidence from a failed date-library run, the diagnostic engine evaluates the predicate.

If it succeeds, the rule emits a hypothesis.

#### How the diagnostic library evolves

Suppose the creator later encounters an unfamiliar failure:

The executor selects the correct source file, but repairs the wrong function inside that file.

None of the initial diagnostic rules describes this problem adequately.

The creator might propose a new diagnostic rule:

```yaml
id: D4

name: DiagnoseWrongElementLocalization

predicate:
  task_resolved: false
  reference_file_selected: true
  reference_element_identified: false

output:
  failure_type: WrongElementLocalization
  suspected_capability: ElementLocalization
```

This would modify the creator's diagnostic library:

$$
D_1=D_0\cup\{D_4\}
$$

Consequently, the creator can recognize an additional failure pattern.

However, introducing a new diagnostic rule does not prove that its diagnosis is reliable. We must verify its structure, investigate its behaviour, and ensure its evidence requirements are appropriate.

This is a potential application of the higher-order operator `MineDiagnostic`.

## 9.9. Component 2 — Generic transformation rule library

Recall that generic rules define the fundamental modification mechanisms available to the creator.

Suppose our initial creator contains five generic transformations.

G₁

**InsertWorkflowStep**

Introduce a state with a supported capability.

G₂

**RemoveWorkflowStep**

Remove a state and reconnect its workflow safely.

G₃

**UpdateInstruction**

Modify the instruction associated with a capability.

G₄

**UpdateParameter**

Change a permitted configuration parameter.

G₅

**AddGuardedTransition**

Introduce conditional control flow between states.

This is an illustrative five-rule vocabulary.

A generic rule does not necessarily contain knowledge about which modification is useful in a particular failure context.

Consider:

```text
InsertWorkflowStep(
    new_capability,
    target_capability,
    position
)
```

The rule defines how to insert a workflow state.

It does not independently know:

- Whether issue analysis should be introduced.
- Whether file localization should be its target.
- Whether the modification addresses a diagnosed failure.
- Whether the modification has previously improved an executor.
- Whether the modification will transfer successfully.

The creator must supply this information.

#### Generic rules define the search space

Suppose the executor metamodel supports ten capabilities.

The creator could potentially instantiate `InsertWorkflowStep` using many combinations of new capabilities, target capabilities, positions, and parameters.

Many combinations will be invalid or ineffective.

The generic transformation library defines what the creator is permitted to explore. It does not determine which exploration choices are good.

This motivates specific transformation rules.

## 9.10. Component 3 — Specific transformation rule library

This is perhaps the most important part of today's lesson.

A specific transformation rule represents a concrete, reusable improvement mechanism.

Consider the transformation discovered in our date-library example:

$$
\mathrm{TA}_1: E_0\rightarrow E_1
$$

The creator instantiated a generic rule:

```text
InsertWorkflowStep(
    new_capability = IssueAnalysis,
    target_capability = FileLocalization,
    position = BEFORE
)
```

The candidate passed structural and behavioural checks.

The system now has evidence that this modification was beneficial in the evaluated context.

Instead of forgetting the experience, we can convert it into a reusable specific rule.

$$
R_1=\text{IntroduceIssueAnalysis}
$$

Generic transformation

**InsertWorkflowStep(X, Y, position)**

Defines an insertion mechanism.

Concrete transformation application TA₁

**Insert IssueAnalysis before FileLocalization**

Applied to E₀ and accepted under the behavioural contract.

> 🖱️ **Original figure/widget content:** Reification · Reusable specific transformation R₁ · **IntroduceIssueAnalysis**

Persistent creator knowledge containing an executable pattern, applicability conditions, and provenance.

The operation that converts an accepted application into reusable creator knowledge is called reification.

We will examine its complete semantics in Step 10.

For now, understand that the resulting rule becomes a first-class model element rather than an unstructured memory of an earlier conversation.

### Concrete representation of R₁

```yaml
id: R1

name: IntroduceIssueAnalysis

derived_from:
  application: TA1
  generic_rule: InsertWorkflowStep

pattern:
  target_capability: FileLocalization

negative_application_conditions:
  - EquivalentIssueAnalysisAlreadyPrecedesTarget

guard:
  diagnosed_failure: WrongFileLocalization

actions:
  - InsertWorkflowStep:
      new_capability: IssueAnalysis
      target_capability: FileLocalization
      position: BEFORE

postconditions:
  - IssueAnalysisPrecedesFileLocalization
  - CompatibleAnalysisOutputAvailable

addresses:
  - WrongFileLocalization

status: ACTIVE

validation_history:
  - application: TA1
    source_executor: E0
    target_executor: E1
    baseline_quality: 0.30
    candidate_quality: 0.45
    contract: PASS
```

The rule does not contain the instruction:

> Always repair `core/calendar.py`.

Such an instruction would be tied to the original date-library task and would not generalize.

Instead, the rule refers to capabilities and failure types.

This allows it to match other executors that exhibit similar structural and diagnostic properties.

## 9.11. Generic rules, specific rules, and applications

These three concepts are closely related but must remain distinct.

| Artifact             | Example                             | Role                                               |
| -------------------- | ----------------------------------- | -------------------------------------------------- |
| Generic rule         | `InsertWorkflowStep`                | Defines a parameterized modification mechanism     |
| Concrete application | $\mathrm{TA}_1$ on $E_0$   | Records one actual modification and its evaluation |
| Specific rule        | $R_1$: `IntroduceIssueAnalysis` | Represents reusable improvement knowledge          |

A single learned rule can produce many future transformation applications.

Each application must be evaluated in its own context.

A rule's previous success is evidence supporting its reuse, not permission to bypass evaluation.

## 9.12. Component 4 — Rule selection policy

Imagine that our creator eventually accumulates 100 specific transformation rules.

When an executor fails, should it try every rule?

That would be computationally expensive.

We therefore need a mechanism for deciding which rules to consider and in which order.

We call this the creator's selection policy:

$$
\Pi_i
$$

A selection policy might consider the diagnosed failure type, applicability, previous success rate, estimated improvement, evaluation cost, and remaining improvement budget.

### Selection takes place at several levels

> 🖱️ **Original figure/widget content:** **All available rules** · For example, 100 rules · **Failure-type filtering** · 12 rules address the diagnosed failure · **Structural applicability** · 5 rules satisfy patterns, NACs and guards · **Ranking and budgeting** · Select the 3 most promising candidates · **Behavioural evaluation** · Determine which candidates satisfy the contract · **Commitment** · Select an acceptable executor improvement

Illustrative candidate filtering and selection process.

```mermaid
flowchart TD
    A["100 available rules"] -->|"addresses diagnosed failure?"| B["12 relevant"]
    B -->|"pattern · NAC · guard"| C["5 applicable"]
    C -->|"rank + budget"| D["3 evaluated"]
    D -->|"behavioural contract"| E["admissible"]
    E -->|"selection"| F["1 committed"]
```

Notice that the creator's selection policy does not replace behavioural acceptance.

It determines which candidates deserve computational resources.

The behavioural contract determines which evaluated candidates can be accepted.

#### A concrete selection policy

```yaml
selection_policy:
  strategy: LearnedRuleFirst

  prefer_specific_rules: true

  ranking:
    primary: HistoricalSuccessRate
    secondary: MeanObservedQualityGain

  maximum_candidates: 3

  fallback:
    method: LLMGenericRuleInstantiation
```

This policy prioritizes previously learned rules and uses LLM-based discovery as a fallback.

However, learned-rule-first selection is not necessarily optimal.

A creator that always reuses existing rules might stop discovering useful new modifications.

We must balance knowledge exploitation against exploration.

## 9.13. Exploration versus exploitation

This concept is fundamental in optimization and reinforcement learning.

**Exploitation** means using improvement knowledge that has already demonstrated some value.

**Exploration** means investigating new candidate transformations whose effectiveness is uncertain.

Consider our date-library example.

The creator has already learned `IntroduceIssueAnalysis`.

When another file-localization failure occurs, the creator has several options.

**Exploitation**\
Reuse IntroduceIssueAnalysis.

Potential benefit

Lower discovery cost and previous supporting evidence.

Risk

The learned rule may be ineffective in the new context.

**Exploration**\
Discover a different localization improvement.

Potential benefit

Discover more effective or efficient transformations.

Risk

More unsuccessful experiments and higher improvement cost.

A reasonable creator selection policy can reserve some of its improvement budget for exploration.

For example, consider a teaching policy that allocates 80% of its candidate-generation opportunities to learned rules and 20% to exploring new rules.

This is a possible design extension, not a confirmed requirement of MD-RHE.

#### Interactive exploration–exploitation laboratory

> 🖱️ **Original figure/widget content:** Candidate evaluation opportunities · **20** · Exploration allocation · **20%** · Learned-rule applications · **16** · New-rule investigations · **4** · Assumed learned-rule acceptance rate · **60%** · Assumed new-rule acceptance rate · **25%** · Expected acceptable reuse applications · **9.6** · Expected acceptable novel applications · **1.0**

Simplified expectation model assuming fixed acceptance probabilities. An accepted novel application is only a potential source of new reusable knowledge, not automatically a new learned rule.

Try allocating the entire budget to exploitation.

The creator may produce many acceptable applications, but this policy offers no opportunities to investigate novel transformations.

Now allocate everything to exploration.

The creator stops taking advantage of existing knowledge.

The challenge is finding an effective balance.

🧪 **Expected acceptable applications for different allocations** (20 opportunities, 60% vs 25% acceptance):

| Exploration share | Learned-rule trials | Novel trials | Expected accepted reuse | Expected accepted novel |
| --- | --- | --- | --- | --- |
| 0% | 20 | 0 | 12.0 | 0.0 |
| 20% (widget) | 16 | 4 | 9.6 | 1.0 |
| 50% | 10 | 10 | 6.0 | 2.5 |
| 100% | 0 | 20 | 0.0 | 5.0 |

➕ This is a multi-armed bandit trade-off. Standard policies (ε-greedy, UCB, Thompson sampling) give principled alternatives to a fixed 80/20 split, and could be targets for TuneSelectionPolicy.

Later, `TuneSelectionPolicy` can potentially modify this strategy as part of creator evolution.

## 9.14. Component 5 — Rule usage statistics

A creator should not treat every learned rule as equally useful forever.

Suppose it has learned three specific rules.

| Rule                              | Evaluated applications | Accepted applications | Acceptance rate |
| --------------------------------- | ---------------------- | --------------------- | --------------- |
| R₁ — IntroduceIssueAnalysis       | 10                     | 8                     | 80%             |
| R₂ — IntroduceElementLocalization | 10                     | 6                     | 60%             |
| R₃ — IntroducePatchValidation     | 10                     | 9                     | 90%             |

> 📊 *Chart in the original lesson (axis/legend text: "0%25%50%75%100%IssueAnalysisElementLocalizationPatchValidation"). See the reconstructed chart nearby.*

These hypothetical statistics provide useful information about previous applications.

```mermaid
xychart-beta
    title "Historical acceptance rate per learned rule (hypothetical)"
    x-axis ["R1 IssueAnalysis", "R2 ElementLocalization", "R3 PatchValidation"]
    y-axis "Acceptance (%)" 0 --> 100
    bar [80, 60, 90]
```

However, acceptance rate alone is insufficient.

A rule might frequently produce small improvements, while another rule produces fewer but larger improvements.

We could also record:

$$
\operatorname{SuccessRate}(R)= \frac{N_{\mathrm{accepted}}(R)} {N_{\mathrm{evaluated}}(R)}
$$

And:

$$
\overline{\Delta Q}(R)= \frac{1}{N_{\mathrm{accepted}}(R)} \sum_{a\in A_{\mathrm{accepted}}(R)} \Delta Q_a
$$

The second metric measures average observed quality gain among accepted applications.

For an unused rule, these metrics are undefined rather than automatically zero.

➕ A common engineering choice is a smoothed estimate such as $\hat p=\frac{N_{acc}+1}{N_{eval}+2}$ (Laplace / Beta(1,1) prior). It is defined for unused rules (0.5) and shrinks small samples toward 0.5, so a rule with one lucky success (1/1) does not outrank a rule with 8/10.

It is also useful to record gains across all evaluated applications, including rejected ones, to avoid survivor bias.

#### Concrete rule statistics

```yaml
rule_statistics:
  rule: R1

  evaluations: 10

  accepted_applications: 8

  rejected_applications: 2

  historical_acceptance_rate: 0.80

  mean_accepted_quality_gain: 0.09

  mean_evaluation_cost: 15

  last_evaluation_context:
    task_type: SingleLocation
    executor_family: SoftwareRepair
```

These values can guide future selection.

They do not constitute a guarantee that the rule will remain effective on another executor.

## 9.15. How statistics influence creator decisions

Suppose two learned rules address the same diagnosed localization problem.

| Metric                     | R₁: Issue analysis | R₄: Prompt refinement |
| -------------------------- | ------------------ | --------------------- |
| Historical acceptance rate | 80%                | 90%                   |
| Mean gain when accepted    | 10 pp              | 4 pp                  |
| Mean evaluation cost       | 20 units           | 5 units               |

Which rule should the creator prioritize?

The answer depends on its selection policy.

One possible ranking heuristic is:

$$
\operatorname{Score}(R)= \frac{ \widehat p_{\mathrm{accept}}(R) \times \widehat{\Delta Q}_{\mathrm{accepted}}(R) }{ \widehat c(R) }
$$

This estimates expected committed gain per evaluation-cost unit, assuming rejection leaves the executor unchanged.

For R₁:

$$
\frac{0.80\times0.10}{20} =0.004
$$

For R₄:

$$
\frac{0.90\times0.04}{5} =0.0072
$$

Under this heuristic, the prompt-refinement rule receives higher priority because it is less expensive to evaluate.

However, a quality-first strategy might prioritize R₁.

#### Interactive rule selection laboratory

> 🖱️ **Original figure/widget content:** Selection strategy · Highest historical acceptance rate · Highest mean accepted quality gain · Highest expected gain per cost unit · **R₁ — Issue analysis** · Historical acceptance rate · **80%** · Mean accepted quality gain · **10 pp** · Estimated evaluation cost · **20 units** · **R₄ — Prompt refinement** · Historical acceptance rate · **90%** · Mean accepted quality gain · **4 pp** · Estimated evaluation cost · **5 units**

#### Rule ranking

1\.

R₄ — Prompt refinement

0.720

2\.

R₁ — Issue analysis

0.400

All candidates are assumed relevant and applicable. Historical estimates support ranking but may be unreliable in unfamiliar contexts.

Try changing the selection strategy without modifying the underlying rule library.

Notice that the creator's improvement behaviour changes.

This is important because we can improve the creator by modifying its selection policy even when its underlying LLM and transformation rules remain unchanged.

➕ **Ranking under each strategy**

| Strategy | R₁ score | R₄ score | First choice |
| --- | --- | --- | --- |
| Historical acceptance rate | 0.80 | 0.90 | R₄ |
| Mean accepted gain | 10 pp | 4 pp | R₁ |
| Expected gain per cost unit | 0.004 (0.400 with gain in pp) | 0.0072 (0.720 with gain in pp) | R₄ |

*Editorial note:* the widget displays 0.720 and 0.400, while the formula in the text gives 0.0072 and 0.004. The widget uses gain in percentage points (10 pp and 4 pp) rather than fractions; the ranking is identical.

## 9.16. Component 6 — Higher-order transformation operators

So far, we have discussed the elements contained in a creator model.

But how do we modify these elements?

In Step 5, we studied model-to-model transformations that operate on executor models.

$$
\mathcal T_E:E\rightarrow E'
$$

Now we introduce transformations that operate on creator models.

$$
\mathcal T_C:C\rightarrow C'
$$

A higher-order transformation is a transformation that manipulates transformations themselves, such as creating or modifying reusable executor transformation rules.

In MD-RHE, creator evolution also encompasses other model changes, including diagnostic rules and selection policies. Strictly speaking, not every creator-level modification must be a higher-order transformation in the classical MDE sense.

For example:

| Creator-level operator | Potential modification                                           |
| ---------------------- | ---------------------------------------------------------------- |
| Reify                  | Add a reusable specific transformation from validated experience |
| ComposeRules           | Combine compatible transformation rules                          |
| GeneralizePattern      | Extend a rule's pattern to additional executor structures        |
| RefineGuard            | Restrict a rule to more suitable contexts                        |
| DeprecateRule          | Retire an unsuitable rule                                        |
| TuneSelectionPolicy    | Modify candidate-ranking behaviour                               |
| MineDiagnostic         | Add a diagnostic predicate                                       |

We will study all eleven proposed operators in detail in Step 10.

For today's lesson, the key idea is that creator evolution is also represented through controlled model modifications.

## 9.17. Complete representation of the initial creator C₀

We are now ready to construct a concrete creator model.

Suppose we begin with the date-library executor $E_0$ and the initial creator $C_0$.

The creator has three diagnostic rules and five generic transformations.

It has not yet accumulated any specific learned transformation rules.

```yaml
creator:
  id: C0

  underlying_llm: FixedCreatorLLM

  diagnostic_rules:

    - DiagnoseWrongFileLocalization

    - DiagnoseSearchMiss

    - DiagnoseInvalidPatch

  generic_rules:

    - InsertWorkflowStep

    - RemoveWorkflowStep

    - UpdateInstruction

    - UpdateParameter

    - AddGuardedTransition

  specific_rules: []

  selection_policy:

    prefer_learned_rules: true

    maximum_candidates: 3

    fallback:
      LLMGenericRuleInstantiation

  higher_order_operators:

    - Reify
    - ComposeRules
    - GeneralizePattern
    - RefineGuard
    - IntroduceValidation
    - ResolveConflict
    - DeprecateRule
    - TuneSelectionPolicy
    - MineDiagnostic
    - SynthesizeRule
    - SpecializeForTask

  frozen: false
```

This is a conceptual creator model instance.

It describes the creator's available improvement knowledge and its permitted operations.

The higher-order operators listed in the model are references to supported operations. Their trusted implementations should remain outside arbitrary creator modification.

## 9.18. How C₀ processes the date-library failure

Let us now execute the initial creator step by step.

The executor $E_0$ receives this task:

```text
parse_date("2024-02-30")
```

It incorrectly repairs `api.py` rather than the shared helper in `core/calendar.py`.

The trusted evaluator reports a failed task.

The creator begins its improvement process.

### Executing creator C₀

1/8

### Receive execution evidence

E₀ selected api.py. The reference repair file appeared in the search results, but was not selected.

> 🖱️ **Original figure/widget content:** Intermediate artifact · Evidence: failed task; retrieved core/calendar.py; selected api.py · PreviousNext step

Notice something extremely important.

At the end of this process, the executor has improved.

$$
E_0\rightarrow E_1
$$

But the creator has not yet changed.

$$
C_0=C_0
$$

The validated transformation application exists in the provenance and experience records, but it has not yet been incorporated into the creator's reusable rule library.

We now have an opportunity to evolve the creator.

➕ **The eight steps of the C₀ walkthrough** (step 1/8 was captured; the rest are reconstructed from §9.17–9.19)

| # | Step | Artifact |
| --- | --- | --- |
| 1 | Receive execution evidence | Failed task; core/calendar.py retrieved, api.py selected |
| 2 | Apply diagnostic rules | D1 fires: WrongFileLocalization |
| 3 | Search specific rules | None (library empty) |
| 4 | Fall back to generic rules + LLM | InsertWorkflowStep bindings proposed |
| 5 | Engine instantiates and applies | Candidate $E_1'$ |
| 6 | Structural verification | C1–C6 pass |
| 7 | Behavioural contract | Accepted (30% → 45%) |
| 8 | Record TA₁ in provenance/experience | Creator still $C_0$ |

## 9.19. From creator C₀ to creator C₁

Suppose the system decides to convert the validated application $\mathrm{TA}_1$ into a reusable specific rule.

The creator-level operation is:

$$
\operatorname{Reify}(C_0,\mathrm{TA}_1)
$$

It produces a candidate creator:

$$
C'_1
$$

The principal model change is:

$$
R_1^{\mathrm{library}} = R_0^{\mathrm{library}}\cup \{\text{IntroduceIssueAnalysis}\}
$$

Here, the superscript distinguishes the specific-rule library from an individual rule named $R_1$.

Assuming creator-level validation and preservation requirements pass, the system commits $C'_1$ as $C_1$.

### Creator C₀

> 🖱️ **Original figure/widget content:** Diagnostic rules · **3** · Generic rules · **5** · Specific learned rules · **0** · Knowledge · Generic transformation mechanisms only

### Creator C₁

> 🖱️ **Original figure/widget content:** Diagnostic rules · **3** · Generic rules · **5** · Specific learned rules · **1** · Knowledge · \+ IntroduceIssueAnalysis

The underlying creator LLM remains unchanged.

The initial diagnostic rules remain unchanged.

The generic transformation language remains unchanged.

What changes is the creator's explicit improvement knowledge.

### Concrete representation of C₁

```yaml
creator:
  id: C1

  parent: C0

  underlying_llm: FixedCreatorLLM

  diagnostic_rules:
    - DiagnoseWrongFileLocalization
    - DiagnoseSearchMiss
    - DiagnoseInvalidPatch

  generic_rules:
    - InsertWorkflowStep
    - RemoveWorkflowStep
    - UpdateInstruction
    - UpdateParameter
    - AddGuardedTransition

  specific_rules:

    - id: R1

      name: IntroduceIssueAnalysis

      addresses:
        - WrongFileLocalization

      target_capability:
        FileLocalization

      inserted_capability:
        IssueAnalysis

      position: BEFORE

      provenance:
        learned_from: TA1

  selection_policy:
    prefer_learned_rules: true
    maximum_candidates: 3

  frozen: false
```

The complete rule would also include its NAC, guard, postconditions, and validation history.

This abbreviated representation emphasizes what changed between creator versions.

## 9.20. How C₁ can improve another unfamiliar executor

This is where we begin examining the potential benefit of recursive improvement.

Suppose tomorrow we receive a new software repair executor for a payment-processing library.

Its workflow uses different state names.

#### Unfamiliar payment executor F₀

> 🖱️ **Original figure/widget content:** **ReceiveTicket** · Intake · **RetrieveFiles** · CodeSearch · **SelectSourceFile** · FileLocalization · **LoadImplementation** · ContextRetrieval · **GenerateFix** · PatchGeneration · **SubmitFix** · Deliver

This executor has never encountered the date-library task.

Nevertheless, suppose execution evidence identifies the same general failure pattern: a shared-helper file was retrieved but not selected.

The creator now has two possible configurations.

#### What happens with C₀?

The creator diagnoses the failure.

It searches its specific transformation library and finds no matching rule.

It must inspect its generic rule library, invoke its LLM, and discover a suitable combination of capability parameters.

#### What happens with C₁?

The creator diagnoses the same failure.

It searches its specific transformation library and retrieves `IntroduceIssueAnalysis`.

The pattern matches:

$$
cap(\text{SelectSourceFile}) = \text{FileLocalization}
$$

The state name differs from `PickFile`, but its capability is the same.

If the other applicability conditions pass, the creator can immediately propose the learned transformation.

> 🖱️ **Original figure/widget content:** C₀: Discovery · Diagnose failure · Inspect generic rules · Invoke creator LLM · Discover parameter bindings · Verify and evaluate · C₁: Reuse · Diagnose failure · Retrieve learned R₁ · Check applicability · Verify and evaluate

C₁ may avoid rediscovering a previously validated transformation.

This is one potential source of increased creator efficiency.

```mermaid
flowchart LR
    subgraph C0["C₀: discovery"]
        a1["Diagnose"] --> a2["Inspect generic rules"] --> a3["Invoke LLM"] --> a4["Discover bindings"] --> a5["Verify + evaluate"]
    end
    subgraph C1["C₁: reuse"]
        b1["Diagnose"] --> b2["Retrieve R₁"] --> b3["Check applicability<br/>cap(SelectSourceFile)=FileLocalization"] --> b4["Verify + evaluate"]
    end
```

However, we cannot assume that the learned rule is beneficial simply because it matches the new executor.

The new application must still pass structural verification and behavioural acceptance.

## 9.21. Interactive creator model inspector

Use the following inspector to compare different creator generations.

The model represents an illustrative sequence of accumulated improvement knowledge.

### Creator model inspector

C₀C₁C₂C₃

Reified knowledge from the validated issue-analysis transformation.

> 🖱️ **Original figure/widget content:** Diagnostic rules · **3** · Generic rules · **5** · Specific rules · **1** · **Specific transformation library** · R₁ — IntroduceIssueAnalysis · Selected rule

#### IntroduceIssueAnalysis

> 🖱️ **Original figure/widget content:** Addressed failure · WrongFileLocalization · Capability pattern · FileLocalization · Transformation action · Insert IssueAnalysis before FileLocalization · Learned from · **TA₁** · +15 pp

Illustrative gain on the original validated application, not a guaranteed future improvement.

Underlying creator LLM

**Unchanged**

Switch between $C_0,C_1,C_2,C_3$.

The number of reusable transformations increases.

But does increasing the number of rules guarantee that creator capability increases?

Absolutely not.

A larger library may contain irrelevant, redundant, conflicting, or overly specialized rules.

The goal is not to maximize the size of the creator model.

The goal is to improve the creator's ability to discover and select effective harness modifications.

➕ **Inspector values per generation**

| Creator | Diagnostic | Generic | Specific | New knowledge | Learned from |
| --- | --- | --- | --- | --- | --- |
| C₀ | 3 | 5 | 0 | – | – |
| C₁ | 3 | 5 | 1 | R₁ IntroduceIssueAnalysis (+15 pp on TA₁) | TA₁ |
| C₂ | 3 | 5 | 2 | R₂ IntroduceElementLocalization | TA₂ |
| C₃ | 3 | 5 | 3 | R₃ IntroducePatchValidation | TA₃ |

## 9.22. Representing the creator using Ecore and PyEcore

Recall that in Step 4, we represented executor concepts using Ecore.

We can follow the same approach for creator models.

The following teaching implementation illustrates the principal classes.

```python
from pyecore.ecore import (
    EObject,
    EMetaclass,
    EAttribute,
    EReference,
    EString,
    EBoolean,
    EInt,
    EDouble)
@EMetaclass
class DiagnosticRule(EObject):
    name = EAttribute(eType=EString)
    predicate = EAttribute(eType=EString)
    failure_type = EAttribute(eType=EString)
@EMetaclass
class GenericRule(EObject):
    name = EAttribute(eType=EString)
    implementation_id = EAttribute(
        eType=EString
    )
@EMetaclass
class SpecificRule(EObject):
    name = EAttribute(eType=EString)
```

This simplified metamodel is designed for teaching. A complete implementation would additionally represent typed rule parameters, patterns, guards, NACs, postconditions, HOT references, and provenance relationships.

In particular, diagnostic predicates should use a restricted and validated expression language rather than allowing arbitrary executable Python expressions.

➕ **Completed creator metamodel (executed with PyEcore).** The source listing stops at `SpecificRule`. The completion below adds the attributes used by the following code.

```python
from pyecore.ecore import EObject, EMetaclass, EAttribute, EReference, EString, EBoolean, EInt, EDouble

@EMetaclass
class DiagnosticRule(EObject):
    name = EAttribute(eType=EString)
    predicate = EAttribute(eType=EString)
    failure_type = EAttribute(eType=EString)

@EMetaclass
class GenericRule(EObject):
    name = EAttribute(eType=EString)
    implementation_id = EAttribute(eType=EString)

@EMetaclass
class SpecificRule(EObject):
    name = EAttribute(eType=EString)
    # --- completion of the truncated listing ---
    generic_rule = EReference(eType=GenericRule, lower=1)
    new_capability = EAttribute(eType=EString)
    target_capability = EAttribute(eType=EString)
    position = EAttribute(eType=EString)
    failure_type = EAttribute(eType=EString)
    source_application = EAttribute(eType=EString)
    status = EAttribute(eType=EString, default_value="PROPOSED")

@EMetaclass
class SelectionPolicy(EObject):
    prefer_learned_rules = EAttribute(eType=EBoolean, default_value=True)
    maximum_candidates = EAttribute(eType=EInt, default_value=3)
    ranking_strategy = EAttribute(eType=EString)
    exploration_rate = EAttribute(eType=EDouble, default_value=0.0)

@EMetaclass
class Creator(EObject):
    version = EAttribute(eType=EString)
    frozen = EAttribute(eType=EBoolean, default_value=False)
    diagnostic_rules = EReference(eType=DiagnosticRule, upper=-1, containment=True)
    generic_rules = EReference(eType=GenericRule, upper=-1, containment=True)
    specific_rules = EReference(eType=SpecificRule, upper=-1, containment=True)
    selection_policy = EReference(eType=SelectionPolicy, containment=True)

creator = Creator(); creator.version = "C0"
insert_rule = GenericRule(); insert_rule.name = "InsertWorkflowStep"; insert_rule.implementation_id = "insert_step"
creator.generic_rules.append(insert_rule)
policy = SelectionPolicy(); policy.ranking_strategy = "HistoricalSuccess"; creator.selection_policy = policy
learned = SpecificRule(); learned.name = "IntroduceIssueAnalysis"; learned.generic_rule = insert_rule
learned.new_capability = "IssueAnalysis"; learned.target_capability = "FileLocalization"
learned.position = "BEFORE"; learned.failure_type = "WrongFileLocalization"; learned.source_application = "TA1"
creator.specific_rules.append(learned)
print(creator.version, len(creator.generic_rules), len(creator.specific_rules),
      creator.specific_rules[0].generic_rule.name, creator.specific_rules[0].status, creator.frozen)
```

Output: `C0 1 1 InsertWorkflowStep PROPOSED False`

### Creating the initial creator

```python
creator = Creator()
creator.version = "C0"
insert_rule = GenericRule()
insert_rule.name = "InsertWorkflowStep"
insert_rule.implementation_id = "insert_step"
creator.generic_rules.append(insert_rule)
diagnostic = DiagnosticRule()
diagnostic.name = (
    "DiagnoseWrongFileLocalization")
diagnostic.failure_type = (
    "WrongFileLocalization")
diagnostic.predicate = (
    "unresolved AND "
    "reference_retrieved AND "
    "NOT reference_selected")
creator.diagnostic_rules.append(diagnostic)
policy = SelectionPolicy()
policy.prefer_learned_rules = True
policy.maximum_candidates = 3
policy.ranking_strategy = "HistoricalSuccess"
creator.selection_policy = policy
```

At this point, we have an initial creator model containing one diagnostic rule and one generic rule for simplicity.

Its specific rule library is empty.

### Constructing a learned rule

```python
learned_rule = SpecificRule()
learned_rule.name = "IntroduceIssueAnalysis"
learned_rule.generic_rule = insert_rule
learned_rule.new_capability = "IssueAnalysis"
learned_rule.target_capability = (
    "FileLocalization")
learned_rule.position = "BEFORE"
learned_rule.failure_type = (
    "WrongFileLocalization")
learned_rule.source_application = "TA1"
```

This is an in-memory model element representing improvement knowledge.

In a real creator transformation, we would clone the creator into an isolated candidate model, add the learned rule with references resolved within that candidate, validate it, perform preservation tests, and commit the new version only if the required checks pass.

## 9.23. How the creator model becomes an executable agent

As with the executor, defining a creator model is not enough.

We need an interpreter that understands the creator's configuration.

Recall that the executor interpreter maps capabilities to trusted implementations.

The creator interpreter similarly maps diagnostic predicates, transformation definitions, and selection policies to supported execution mechanisms.

> 🖱️ **Original figure/widget content:** **Creator model** · Diagnostics · Rules · Policy · Parameters · **Trusted creator interpreter** · Evaluates predicates and executes selection logic · **Rule retrieval** · Reuse existing improvement knowledge · **Creator LLM** · Propose new rule bindings when needed · **Structured transformation proposal** · Submitted to the trusted transformation engine

A simplified creator interpreter could work as follows.

```python
def execute_creator(
    creator,
    executor,
    evidence,
    improvement_budget):
    # 1. Diagnose executor failures.
    diagnoses = apply_diagnostic_rules(
        creator.diagnostic_rules,
        evidence
    )
    # 2. Prioritize improvement opportunities.
    groups = group_diagnoses(diagnoses)
    groups = prioritize_groups(
        groups,
        creator.selection_policy
    )
    proposals = []
    # 3. Investigate prioritized failures.
    for group in groups:
        if improvement_budget.exhausted():
            break
        # Retrieve relevant learned rules.
        specific_rules = find_relevant_rules(
            creator.specific_rules,
            group
        )
        applicable = filter_applicable(
    # ... [code truncated in the original lesson export]
```

The creator interpreter returns proposals.

The transformation engine applies those proposals, while the structural validator and behavioural evaluator determine whether the resulting executor candidates are acceptable.

This separation prevents the creator from independently declaring its own modifications successful.

## 9.24. Understanding the frozen flag

One of the more interesting concepts in MD-RHE is that the creator does not need to evolve continuously.

Suppose our creator has already learned several useful improvement rules.

Repeatedly modifying its diagnostic rules, transformation library, and selection policy may introduce unnecessary instability.

We can therefore temporarily freeze creator evolution.

$$
f_i=\text{true}
$$

But what exactly does freezing mean?

It does not mean that the creator stops working.

It means that the creator's permitted persistent configuration remains unchanged while it continues producing executor improvements.

> 🖱️ **Original figure/widget content:** **Active creator evolution** · Diagnose executor failures · Apply learned rules · Propose executor improvements · Permit creator model evolution · **Frozen creator** · Diagnose executor failures · Apply learned rules · Propose executor improvements · Block creator model evolution

This is an essential distinction.

A frozen creator can still invoke its LLM, instantiate generic executor transformations, and evaluate improvement opportunities, subject to its fixed policy and budget.

It simply cannot commit modifications to its own frozen configuration.

#### Interactive creator freezing laboratory

> 🖱️ **Original figure/widget content:** Freeze creator configuration · **Creator evolution enabled** · Requested operationApply existing rule R₁ to an executor · Modifies persistent creator configuration · **No** · Permitted by freeze policy

Other applicability and acceptance conditions may still be required.

Try freezing the creator and selecting different operations.

Observe that executor evolution can continue while creator evolution remains suspended.

➕ **Freeze lab, all operations**

| Requested operation | Modifies creator configuration? | Unfrozen | Frozen |
| --- | --- | --- | --- |
| Apply existing rule R₁ to an executor | No | ✅ | ✅ |
| Instantiate a generic rule via the LLM | No | ✅ | ✅ |
| Record rule statistics | No (knowledge) | ✅ | ✅ |
| Reify TA₂ into R₂ | Yes | ✅ | ❌ |
| Refine a guard / tune the selection policy | Yes | ✅ | ❌ |
| Trusted rollback marks a rule suspect | Yes (controlled exception) | ✅ | ✅ |

We will examine when and why the system should freeze or resume the creator in Step 12.

## 9.25. Does recording statistics violate creator freezing?

This is a subtle but important research issue.

Suppose $C_3$ is frozen.

It continues applying learned rules, and the system records their outcomes.

The historical acceptance rate of R₁ changes from 80% to 82%.

Has the creator changed?

The answer depends on how we define creator state.

If the statistics are recorded only for monitoring, its decision-making configuration can remain fixed.

However, if those changing statistics directly influence rule selection, the creator's effective behaviour can evolve even though the rule library remains unchanged.

We must therefore distinguish two freezing policies.

| Policy                     | What remains fixed?                                                                         |
| -------------------------- | ------------------------------------------------------------------------------------------- |
| Configuration freezing     | Diagnostic rules, transformation rules and policy definitions                               |
| Strict evaluation freezing | Configuration and decision-relevant persistent knowledge across independent evaluation runs |

Under configuration freezing, ordinary statistics may continue to accumulate.

Under strict evaluation freezing, we should use controlled knowledge snapshots and predefined runtime-update semantics.

This distinction matters particularly when measuring:

$$
\Phi_B(C_i)
$$

If we allow $C_i$ to accumulate persistent improvement knowledge during its evaluation on held-out executors, later evaluations may no longer measure the same creator configuration under independent conditions.

A fair comparison should specify what knowledge is initialized, what may change during an individual improvement episode, and what is reset between evaluation episodes.

## 9.26. Creator evolution and executor evolution are independent

This is another major architectural principle of MD-RHE.

Suppose our system progresses through several rounds.

Illustrative progression with independent creator and executor version histories.

| Round | Action | Creator | Executor |
| --- | --- | --- | --- |
| 1 | Executor evolves | C₀ | E₀ → E₁ |
| 2 | Creator evolves (Reify TA₁) | C₀ → C₁ | E₁ |
| 3 | Both evolve | C₁ → C₂ | E₁ → E₂ |
| 4 | Executor evolves (creator frozen) | C₂ | E₂ → E₃ |

$\langle C_i,E_j,K_t\rangle$: the indices $i$, $j$, $t$ advance independently.

Notice that the creator and executor version numbers are not necessarily synchronized.

In one round, the executor may improve while the creator remains unchanged.

In another round, the creator may acquire new improvement knowledge while the executor remains unchanged.

In yet another round, both may evolve.

We can represent the complete system state as:

$$
\mathcal S_t= \langle C_i,E_j,K_t\rangle
$$

Where $K_t$ represents the associated system knowledge at evolution round $t$.

A transition might change only the executor:

$$
\langle C_i,E_j,K_t\rangle \rightarrow \langle C_i,E_{j+1},K_{t+1}\rangle
$$

Or only the creator:

$$
\langle C_i,E_j,K_t\rangle \rightarrow \langle C_{i+1},E_j,K_{t+1}\rangle
$$

Or both.

This separation allows the adaptive controller to decide which component should evolve at a particular point.

## 9.27. How do we verify creator models?

Recall that executor candidates must satisfy structural conformance conditions C1–C6.

Creator candidates also require their own well-formedness checks.

For example, consider the following possible defects.

| Invalid creator modification                      | Potential consequence              |
| ------------------------------------------------- | ---------------------------------- |
| Duplicate diagnostic rule identifiers             | Ambiguous diagnostic references    |
| Specific rule references nonexistent generic rule | Transformation cannot execute      |
| Rule introduces unsupported capability            | Invalid executor proposal          |
| Rule has malformed applicability expression       | Diagnostic or transformation error |
| Selection policy has a negative candidate limit   | Invalid resource configuration     |
| Rule loses required postconditions                | Unintended model modifications     |
| Frozen creator is modified without authorization  | Violation of the adaptation policy |

A creator validator should check these properties before accepting the model.

#### Illustrative OCL constraints

Unique specific rule identifiers:

```text
context Creator
inv UniqueSpecificRuleIdentifiers:
    self.specificRules->isUnique(r | r.id)
```

Valid generic rule references:

```text
context Creator
inv ValidGenericRuleReferences:
    self.specificRules->forAll(r |
        self.genericRules->includes(r.genericRule)
    )
```

Positive candidate limit:

```text
context Creator
inv PositiveCandidateLimit:
    self.selectionPolicy.maximumCandidates > 0
```

These illustrative constraints require feature names consistent with the actual metamodel.

However, creator structural validity is insufficient.

A well-formed creator might lose its ability to reproduce improvements learned in previous generations.

That introduces a new type of regression problem.

## 9.28. What happens when creator knowledge is lost?

Suppose our creator contains three validated learned rules.

$$
R(C_3)=\{R_1,R_2,R_3\}
$$

A proposed creator-level transformation removes R₁ because the creator estimates that its recent usefulness is low.

The candidate becomes:

$$
R(C'_4)=\{R_2,R_3\}
$$

This creator may still be structurally valid.

Every remaining rule has valid references and applicable patterns.

But consider what happens when we return to our initial date-library executor.

Will $C'_4$ still reproduce the previously validated issue-analysis improvement?

Perhaps it can rediscover the improvement through its generic rules. Perhaps another learned rule can produce an equivalent transformation. Perhaps it cannot reproduce it efficiently.

We cannot determine this simply by inspecting the number of rules.

> 🖱️ **Original figure/widget content:** **Original creator C₃** · R₁ — Issue analysis · R₂ — Element localization · R₃ — Patch validation · **Candidate creator C′₄** · ~~R₁ — Issue analysis~~ · R₂ — Element localization · R₃ — Patch validation · **Potential loss of improvement knowledge**

Structural validity does not establish that previous validated improvements remain reproducible.

We therefore need regression testing at the creator level.

Unlike ordinary regression testing, which checks whether application behaviour remains correct, creator regression testing checks whether previously validated improvement transformations remain reproducible.

We will examine the complete preservation mechanism in Step 11.

## 9.29. Does adding a learned rule improve Phi?

Let us reconnect today's lesson to the creator capability metric.

In Step 3, we defined creator capability by measuring how effectively a creator improves unfamiliar executors under a fixed improvement budget.

A simplified representation is:

$$
\Phi_B(C)= \frac{1}{N} \sum_{j=1}^{N} \mathbb E[ Q(I_B(C,E_j))-Q(E_j) ]
$$

Where $I_B(C,E_j)$ represents the executor obtained after applying creator $C$ under budget $B$.

Suppose we compare $C_0$ and $C_1$ using five unfamiliar starting executors.

| Held-out executor         | Gain using C₀ | Gain using C₁ |
| ------------------------- | ------------- | ------------- |
| Calendar library          | +4 pp         | +10 pp        |
| Payment library           | +2 pp         | +8 pp         |
| Web framework             | +6 pp         | +8 pp         |
| Data processing           | +3 pp         | +5 pp         |
| Authentication            | +5 pp         | +9 pp         |
| Average gain $\Phi_B$ | 4.0 pp        | 8.0 pp        |

Creator C₀

Creator C₁

> 📊 *Chart in the original lesson (axis/legend text: "0 pp3 pp6 pp9 pp12 ppCalendarPaymentWebDataAuth"). See the reconstructed chart nearby.*

If these results were obtained under comparable conditions, they would provide evidence that $C_1$ has greater improvement capability than $C_0$.

```mermaid
xychart-beta
    title "Held-out gains: C0 vs C1 (pp, hypothetical)"
    x-axis ["Calendar", "Payment", "Web", "Data", "Auth"]
    y-axis "Gain (pp)" 0 --> 12
    bar [4, 2, 6, 3, 5]
    bar [10, 8, 8, 5, 9]
```

🧪 $\Phi(C_0)=(4+2+6+3+5)/5=4.0$, $\Phi(C_1)=(10+8+8+5+9)/5=8.0$. Paired differences: +6, +6, +2, +2, +4, with mean +4.0. All five are positive, but five executors is still a small sample (Step 14 §15).

The numerical values here are hypothetical.

#### Interactive creator capability experiment

#### Compare improvement capability

Assume the same five starting executors, fixed LLMs and matched improvement budgets.

> 🖱️ **Original figure/widget content:** **Calendar** · C₀ quality gain · **4 pp** · C₁ quality gain · **10 pp** · **Payment** · C₀ quality gain · **2 pp** · C₁ quality gain · **8 pp** · **Web framework** · C₀ quality gain · **6 pp** · C₁ quality gain · **8 pp** · **Data processing** · C₀ quality gain · **3 pp** · C₁ quality gain · **5 pp** · **Authentication** · C₀ quality gain · **5 pp** · C₁ quality gain · **9 pp** · Phi of C₀ · **4.0 pp** · Phi of C₁ · **8.0 pp** · Observed creator capability difference · **+4.0 pp**

Illustrative observed gains. Negative values can represent losses on protected evaluation tasks even when development acceptance prevents measured development regressions in overall quality. Statistical uncertainty and repeated evaluations are not modelled here.

Try decreasing the performance of $C_1$ on unfamiliar executors.

Even though C₁ contains more learned knowledge, its observed Phi can become lower than C₀'s.

This demonstrates a fundamental limitation:

$$
\boxed{ \text{More learned rules} \not\Rightarrow \text{Higher creator capability} }
$$

Our research must evaluate the usefulness of accumulated knowledge rather than simply count it.

## 9.30. What should the creator metamodel contribute scientifically?

The creator metamodel is not merely an implementation convenience.

It provides a foundation for investigating several important research hypotheses.

| Research hypothesis                                              | Proposed mechanism                            |
| ---------------------------------------------------------------- | --------------------------------------------- |
| Learned improvements can transfer between executor architectures | Capability-based specific rules               |
| Creators can accumulate reusable improvement knowledge           | Explicit transformation libraries             |
| Improvement knowledge can be systematically maintained           | Creator-level model transformations           |
| Previously learned improvements can be protected                 | Creator regression testing                    |
| Improvement-search efficiency can increase                       | Learned-rule retrieval and selection policies |
| Creator instability can be reduced                               | Controlled freeze and resume                  |
| Harmful learned knowledge can be identified                      | Rule statistics and provenance                |

These are hypotheses rather than established experimental findings.

### Potential comparative evaluation

Suppose we compare five approaches under matched improvement budgets.

| Variant                       | Creator knowledge representation                           |
| ----------------------------- | ---------------------------------------------------------- |
| A — Stateless creator         | Rediscovers improvements independently                     |
| B — Prompt-memory creator     | Stores past experiences as natural language                |
| C — Retrieval-memory creator  | Retrieves relevant previous improvement experiences        |
| D — Static rule-based creator | Uses a fixed library of structured transformations         |
| E — MD-RHE                    | Evolves structured transformation and diagnostic knowledge |

We should compare them using held-out executor portfolios.

Useful measurements include:

- Creator capability across generations.
- Time and resources required to discover improvements.
- Successful reuse of previously validated knowledge.
- Transfer across differently structured executors.
- Frequency of ineffective or redundant proposals.
- Ability to reproduce previous validated improvements.
- Size and complexity of accumulated creator knowledge.

The most scientifically informative comparison would isolate structured knowledge representation from performance gating, model access, and available computational resources.

Otherwise, we may not know which mechanism accounts for an observed advantage.

🔎 **Reviewer's lens.** Variant C (retrieval memory) is the strongest natural competitor to MD-RHE's structured rules. Make sure C retrieves from the *same* validated experiences, so the comparison isolates representation (structured rule vs. retrieved text) rather than data access.

## 9.31. Bringing everything together

We now have two explicit model-driven engineering layers.

The executor solves tasks. The creator improves the executor. Controlled creator-level transformations can improve the improver.

We have now established the conceptual infrastructure needed for recursive harness improvement.

The executor metamodel allows us to represent task-solving harnesses.

The creator metamodel allows us to represent improvement knowledge.

Model-to-model transformations evolve executor models.

Higher-order transformations can evolve the transformation knowledge contained in creator models.

Structural checks, behavioural contracts, and preservation mechanisms govern these changes.

The remaining challenge is understanding exactly how the creator evolves.

## 9.32. What you must remember from this lesson

| Concept                         | Responsibility                                          |
| ------------------------------- | ------------------------------------------------------- |
| Creator metamodel $MM_C$    | Defines the structure of an evolvable creator           |
| Diagnostic library $D_i$    | Identifies possible executor weaknesses                 |
| Generic rule library $G_i$  | Defines permitted executor modification mechanisms      |
| Specific rule library $R_i$ | Stores reusable improvement knowledge                   |
| Selection policy $\Pi_i$    | Prioritizes and selects candidate transformations       |
| Usage statistics                | Record previous application outcomes                    |
| Higher-order operators          | Enable controlled evolution of transformation knowledge |
| Frozen flag                     | Temporarily prevents creator configuration evolution    |
| Creator interpreter             | Executes the creator model's decision-making mechanisms |
| Creator validation              | Checks creator model well-formedness                    |
| Creator regression testing      | Protects previously validated improvement capability    |
| Phi                             | Measures creator improvement capability empirically     |

The most important conceptual distinction is:

$$
\boxed{ \begin{aligned} E_j\rightarrow E_{j+1} &:\text{ Improve the task solver}\\ C_i\rightarrow C_{i+1} &:\text{ Improve the improver} \end{aligned} }
$$

This distinction separates ordinary harness optimization from recursive harness engineering.

## Check your understanding

Complete the following quiz before moving to Step 10.

### Step 9 quiz

12 questions

**1. Why is improving an executor from 30% to 70% insufficient to establish recursive harness improvement?**

- Because executor quality is irrelevant.
- Because the creator may remain unchanged throughout the improvement process.
- Because the executor must use a different LLM.
- Because all executor transformations are invalid.

**2. What does the creator metamodel define?**

- The defective application source code.
- The benchmark's reference patches.
- The parameters of the underlying language model.
- The permitted structure of creator knowledge, rules and selection mechanisms.

**3. What is the main difference between a generic and a specific transformation rule?**

- A generic rule defines a parameterized mechanism; a specific rule contains concrete reusable improvement knowledge.
- A generic rule can never be executed.
- A specific rule changes the LLM's weights.
- A specific rule is applicable to every executor.

**4. A validated application TA₁ inserted IssueAnalysis into E₀. What operation can convert this experience into reusable creator knowledge?**

- CodeSearch
- PatchValidation
- Reify
- FileLocalization

**5. A new executor contains SelectSourceFile instead of PickFile, but both declare FileLocalization. Why can the learned rule transfer?**

- The two state names are identical.
- The transformation pattern matches capabilities rather than relying on state names.
- The source repositories must be identical.
- All learned rules bypass applicability checks.

**6. What is the principal role of the creator's selection policy?**

- Define benchmark ground truth.
- Guarantee every proposed transformation improves quality.
- Modify the underlying LLM.
- Prioritize candidate improvement opportunities under available resources.

**7. What is exploitation in the context of creator rule selection?**

- Reusing previously learned improvement knowledge.
- Discovering only unfamiliar capabilities.
- Disabling the structural validator.
- Removing all specific rules.

**8. A learned rule previously succeeded on eight of ten evaluated applications. What can we conclude?**

- It is guaranteed to succeed on its next application.
- It should automatically bypass behavioural evaluation.
- Its history provides useful selection evidence, but effectiveness in a new context remains uncertain.
- It must be applied to every diagnosed failure.

**9. What can a frozen creator still do?**

- Nothing; it cannot execute.
- Diagnose failures and propose executor transformations using its fixed configuration.
- Freely modify its own rule library.
- Disable all acceptance contracts.

**10. Why might changing rule usage statistics complicate strict creator evaluation?**

- Because statistics always modify LLM weights.
- Because statistics cannot be represented as data.
- Because every statistics update violates Ecore typing.
- Because decision-relevant statistics can change the creator's effective selection behaviour.

**11. A creator modification removes a previously learned rule but remains structurally valid. What additional concern must we investigate?**

- Whether previously validated improvements remain reproducible.
- Whether the executor's programming language changes automatically.
- Whether the creator contains more workflow states than the executor.
- Whether the underlying LLM must be retrained.

**12. Creator C₁ contains more specific rules than C₀. Does this establish higher Phi?**

- Yes, because rule count determines creator capability.
- Yes, if all rules conform to the metamodel.
- No, improvement capability must be evaluated on held-out executors under comparable budgets.
- No, because creator models cannot evolve.

*[Check my understanding]*

> ✅ **Answer key (➕)** — 1: The creator may remain unchanged · 2: The permitted structure of creator knowledge, rules and selection · 3: Generic = parameterised mechanism; specific = concrete reusable knowledge · 4: Reify · 5: Patterns match capabilities, not names · 6: Prioritise candidates under available resources · 7: Reusing learned knowledge · 8: History is useful selection evidence; effectiveness in a new context stays uncertain · 9: Diagnose and propose with its fixed configuration · 10: Decision-relevant statistics change effective selection behaviour · 11: Whether validated improvements remain reproducible · 12: No, evaluate on held-out executors under comparable budgets.

### One deeper question before moving forward

Suppose our creator has learned two specific rules.

**R₁ — IntroduceIssueAnalysis**

Investigate the underlying problem before selecting a source file.

**R₂ — IntroduceElementLocalization**

Identify the relevant program element before retrieving repair context.

Both rules have been independently validated.

The creator observes that they are frequently used together.

Could we compose them into a new reusable transformation that improves both file and element localization in a single application?

Could we generalize their patterns, specialize them for multi-location defects, or refine their guards when they produce unnecessary overhead?

How can we modify these transformation rules without introducing conflicts or losing earlier improvement knowledge?

This motivates **Step 10 — Higher-order transformations**, one of the central technical contributions of MD-RHE.

In that lesson, we will investigate all eleven proposed creator evolution operators individually, with detailed model transformations and concrete before-and-after examples.

> **Step 9 summary (➕)** The creator is a model: diagnostics, generic and specific rules, a policy, operators and a freeze flag, with statistics, experiences and provenance kept as separate knowledge. Learned rules make reuse cheap, but they must be validated, maintained and protected against loss, and their value is judged only by Φ.


---

# Step 10 — Higher-Order Transformations and Creator Evolution

> **Course progress (original header):** Model-Driven Recursive Harness Engineering · 9 lessons completed · Lesson 10 of 15 · Improving the improver1. Background · 2. Creator–executor architecture · 3. Recursive improvement and Φ · 4. Executor metamodel · 5. Model-to-model transformations · 6. Conformance and execution semantics · 7. Lesson 7 · 8. Lesson 8 · 9. Creator representation · 10. Higher-order transformations

> **Step 10 at a glance (➕)**
> - **Question:** how does the creator itself get better, safely?
> - **Answer:** eleven creator evolution operators in three families (learning, maintenance, LLM-assisted), each producing a *candidate* creator that is accepted only if $C'\models MM_C$ and $\operatorname{Pass}(C',S)\supseteq\operatorname{Pass}(C,S)$.
> - **Caveat:** preservation ⇏ higher Φ.

This lesson is particularly important because it addresses the central research question of our approach:

How can successive generations of creators systematically become better at improving executors, while preserving previously acquired knowledge?

Until now, we have primarily examined how a creator improves an executor. We will now investigate how the system improves the creator itself in a controlled, verifiable manner.

## 1. Learning objectives

By the end of this lesson, you should understand:

- The difference between ordinary model transformations and higher-order transformations.
- Why improving an executor does not necessarily improve its creator.
- How the creator acquires reusable knowledge from successful transformations.
- The eleven creator evolution operators in MD-RHE.
- How preservation tests prevent the loss of previously acquired transformation capabilities.
- Why creator evolution does not automatically guarantee an increase in $\Phi$.

## 2. Why do we need higher-order transformations?

Recall our date-library running example.

The software contains a defect:

```text
parse_date("2024-02-30")
```

Instead of rejecting February 30 as an invalid date, the library incorrectly returns March 1.

Our original executor $E_0$ has a relatively simple architecture:

Original executor E₀. It generates a patch without explicit issue analysis or patch validation.

```mermaid
flowchart LR
    subgraph E0["E₀"]
        a1["Intake"] --> a2["Search"] --> a3["PickFile"] --> a4["ReadContext"] --> a5["WritePatch"] --> a6["Deliver"]
    end
    subgraph E3["E₃ (after TA₁–TA₃)"]
        b1["Intake"] --> b2["Search"] --> b3["AnalyzeIssue"] --> b4["PickFile"] --> b5["LocateElement"] --> b6["ReadContext"] --> b7["WritePatch"] --> b8["Validate"]
        b8 -->|valid| b9["Deliver"]
        b8 -->|"invalid ∧ budget"| b7
    end
```

Through the previous lessons, our creator discovered three useful improvements:

| Transformation application | Improvement |
|---|---|
| $TA_1$ | Insert issue analysis |
| $TA_2$ | Insert code-element localization |
| $TA_3$ | Insert patch validation and bounded regeneration |

After applying these improvements, the executor becomes $E_3$.

#### Added capabilities

```text
Original capabilities
```

Suppose the executor's resolution rate improves as follows on an illustrative evaluation set:

> 📊 *Chart in the original lesson (axis/legend text: "0%25%50%75%100%E₀E₁E₂E₃"). See the reconstructed chart nearby.*

Hypothetical teaching results, not empirical results from an experiment.

The executor has become more effective.

However, there is an important problem.

Suppose we give the same creator a completely new software repository and a new executor $E'_0$.

Does the creator remember how to reproduce the improvements that it previously discovered?

#### Can it recognize when those improvements are appropriate?

#### Can it avoid improvements that previously caused regressions?

An ordinary LLM-based creator may need to rediscover much of this information again.

Improving an executor is not the same as improving the ability to improve executors.

Our approach addresses this distinction by representing the creator as an explicit, evolvable model.

## 3. Ordinary transformations versus higher-order transformations

### 3.1 Ordinary model-to-model transformation

An ordinary transformation operates on an executor model.

$$
T:E_0\rightarrow E_1
$$

For example, a transformation adds an issue-analysis state to an executor.

The transformation changes the executor's workflow. It does not automatically change the creator's rule library.

### 3.2 Higher-order transformation

A higher-order transformation operates on transformations themselves. It can take a transformation definition as input and produce a new or modified transformation definition.

For example:

$$
H_{\mathrm{generalize}}(R_1)=R'_1
$$

Here:

- $R_1$ is an existing transformation rule.
- $H_{\mathrm{generalize}}$ is a higher-order transformation.
- $R'_1$ is a more general transformation rule.

More broadly, MD-RHE uses creator evolution operators to transform the entire creator model:

$$
C_{i+1}=H(C_i,K_i)
$$

where $K_i$ represents accumulated knowledge and evaluation evidence available at iteration $i$.

There are now two fundamentally different evolution processes.

| Property | Executor transformation | Creator evolution |
|---|---|---|
| Input | Executor model | Creator model and evidence |
| Output | Modified executor | Modified creator |
| Purpose | Improve task execution | Improve future harness optimization |
| Example | Add patch validation | Learn a reusable validation rule |
| Evaluation | Executor performance | Preservation checks and creator capability |

A technical distinction: not every creator evolution operator is a higher-order transformation in the strict MDE sense. Changing a selection policy, for example, modifies the creator model without necessarily transforming a transformation definition. MD-RHE groups both kinds of operations under its creator evolution mechanism.

## 4. The eleven creator evolution operators

MD-RHE organizes creator evolution into three categories.

A. Learning operators

Convert experience into reusable transformation knowledge.

1. Reify
2. ComposeRules
3. GeneralizePattern

B. Maintenance operators

Improve the reliability and management of existing knowledge.

4. RefineGuard
5. IntroduceValidation
6. ResolveConflict
7. DeprecateRule
8. TuneSelectionPolicy

C. LLM-assisted operators

Discover new knowledge when existing rules are insufficient.

9. MineDiagnostic
10. SynthesizeRule
11. SpecializeForTask

We will now study how each operator works using the same date-library example.

```mermaid
mindmap
  root((Creator evolution operators))
    Learning
      Reify
      ComposeRules
      GeneralizePattern
    Maintenance
      RefineGuard
      IntroduceValidation
      ResolveConflict
      DeprecateRule
      TuneSelectionPolicy
    LLM-assisted
      MineDiagnostic
      SynthesizeRule
      SpecializeForTask
```

## 5. Learning operators

### 5.1 Operator 1: Reify

Learning operator

Motivation

Consider the first improvement discovered by the creator:

$$
E_1=TA_1(E_0)
$$

During this improvement, the creator used a generic insertion rule to add issue analysis before file localization.

The creator originally had to determine:

- Which capability was missing.
- Where to insert the new capability.
- Which inputs it required.
- Which outputs it should produce.
- How to reconnect the executor workflow.

Once this transformation has been evaluated successfully, we want the creator to remember the improvement in a reusable form.

#### What does reification mean?

Reification converts a successful concrete transformation application into an explicit transformation rule that can be reused.

For example, our initial generic rule is:

```yaml
GenericRule: InsertState

Parameters:
    targetPosition
    newCapability
    inputSlots
    outputSlots
    transitionBindings
```

The rule is flexible, but every use requires the creator to determine its parameters.

During $TA_1$, the creator finds useful parameter values:

| Parameter | Value |
|---|---|
| New capability | IssueAnalysis |
| Position | Before file localization |
| Input | IssueReport |
| Output | StructuredIssueAnalysis |
| Motivating failure | Insufficient understanding of the issue |

The Reify operator converts this experience into a specific reusable rule, $R_1$.

```text
SpecificRule R1: IntroduceIssueAnalysis

Pattern:
    A FileLocalization state exists.

NegativeApplicationCondition:
    A suitable IssueAnalysis state
    does not already exist.

Guard:
    The diagnostic evidence indicates
    inadequate issue understanding.

Actions:
    Insert an IssueAnalysis state.
    Connect its input to the issue report.
    Connect its output to file localization.
    Reconnect affected transitions.

Postconditions:
    IssueAnalysis precedes FileLocalization.
    Required inputs are available.
    The executor remains structurally valid.
```

The examples use readable pseudocode rather than a particular transformation language.

#### How Reify works internally

1. Retrieve a successfully evaluated transformation application, including its context and before-and-after models.
2. Extract the matched graph elements, transformation parameters, model changes and evaluation evidence.
3. Construct a specific transformation rule with a pattern, applicability conditions, actions and postconditions.
4. Insert the proposed rule into a candidate creator model.
5. Check creator conformance and verify that previously acquired transformation capabilities remain reproducible.
6. Accept the creator modification if the required checks succeed.

What changes in the creator?

> 🖱️ **Original figure/widget content:** Before: C₀ · Generic InsertState · Generic RemoveState · Generic ModifyTransition

No learned specific rule.

> 🖱️ **Original figure/widget content:** After: C₁ · Generic InsertState · Generic RemoveState · Generic ModifyTransition · R₁: IntroduceIssueAnalysis

Notice that we do not need to remove the generic transformation. The creator retains its general-purpose capabilities and acquires a more specialized capability.

#### Why is this beneficial?

When the creator encounters another repository with insufficient issue understanding, it can retrieve and instantiate $R_1$ rather than constructing the improvement from scratch.

The expected benefits are lower search effort, more reproducible transformations, and increased reuse across executors.

These are hypotheses to evaluate, not guaranteed performance gains.

### 5.2 Operator 2: ComposeRules

Learning operator

Motivation

Sometimes two transformations work particularly well together.

Recall that after inserting issue analysis with $R_1$, we may apply a second rule $R_2$ that inserts code-element localization.

The executor first identifies the relevant file and then identifies the relevant function inside that file.

$$
E_1=R_1(E_0)
$$

$$
E_2=R_2(E_1)
$$

If successful applications are consecutive and dependent, the creator can construct a composite rule.

$$
R_{12}=R_2\circ R_1
$$

The mathematical notation means apply $R_1$ first, followed by $R_2$.

#### When should rules be composed?

It is insufficient to observe that two transformations happened one after another.

We need evidence of a meaningful dependency.

For example, suppose the element-localization state introduced by $R_2$ consumes the structured issue analysis introduced by $R_1$.

```text
R1 produces:
    StructuredIssueAnalysis

R2 requires:
    StructuredIssueAnalysis
```

This dependency provides a reasonable basis for composition.

#### What does the composite rule contain?

```text
CompositeRule R12:

Precondition:
    Both transformations must be applicable
    in their required execution order.

Action:
    Apply R1.
    Validate the intermediate model.
    Apply R2 to the intermediate model.

Postcondition:
    IssueAnalysis exists.
    ElementLocalization exists.
    Their required data-flow dependency exists.
    The resulting executor is conformant.
```

If the second constituent transformation fails, the composite candidate should not be committed as a partially successful composite.

```mermaid
flowchart LR
    E["E"] -->|"R₁"| M["intermediate (validated)"] -->|"R₂"| E2["E′"]
    M -.->|"R₂ not applicable / invalid"| X["abort whole composite<br/>(no partial commit)"]
```

Composition is only justified when $R_2$ *consumes* something $R_1$ creates (here StructuredIssueAnalysis). That is the same "uses a created element" test Step 12 uses for provenance dependencies.

Important distinction

Composition does not merge the issue-analysis and element-localization states into one executor state.

It combines the rules used to construct the states.

The resulting executor may still contain two separate states.

### 5.3 Operator 3: GeneralizePattern

Learning operator

Motivation

Suppose the creator first develops $R_1$ against our date-library executor, where the file-localization state is called PickFile.

The transformation pattern is:

Find a state whose name is "PickFile".

Now consider three executors whose states have different names.

| Executor | State name | Capability |
|---|---|---|
| Date-library executor | PickFile | FileLocalization |
| Web application executor | LocateModule | FileLocalization |
| Database executor | IdentifySource | FileLocalization |

The original pattern matches the first executor, but not necessarily the other two.

This limits transferability.

#### Generalization replaces names with semantic capabilities

```text
Before:
state.name = "PickFile"
```

```text
After:
state.capability = FileLocalization
```

> 🖱️ **Original figure/widget content:** Experiment with rule generalization · Name-based ruleCapability-based rule · Matching condition · capability = FileLocalization · PickFile · Capability: FileLocalization · Match · LocateModule · Capability: FileLocalization · Match · IdentifySource · Capability: FileLocalization · Match · Matching executors · 3/3

This example evaluates pattern matching only. All other guards, typed interfaces and applicability conditions must still be checked.

GeneralizePattern transforms the original rule into a more reusable rule.

Why not generalize every condition?

Generalization can introduce inappropriate matches.

For example, a rule that works for insufficient issue understanding should not automatically be applied to every file-localization state.

We should preserve important conditions involving:

- Diagnostic evidence.
- Required input and output types.
- Structural dependencies.
- Negative application conditions.
- Relevant task properties.

Generalization improves the potential scope of reuse. Behavioral evaluation establishes whether the additional matches are actually beneficial.

## 6. Maintenance operators

Learning new rules is only part of creator evolution. We also need to maintain the rule library as more evidence becomes available.

### 6.1 Operator 4: RefineGuard

Maintenance operator

Motivation

Suppose the issue-analysis rule $R_1$ is useful for ambiguous bugs but unnecessary for straightforward bug reports.

Consider the following hypothetical evaluation history:

| Task | Issue ambiguity | Effect of R₁ |
|---|---|---|
| Invalid date normalization | High | Improved |
| Leap-year calculation | High | Improved |
| Incorrect timezone conversion | High | Improved |
| Typographical error | Low | Increased cost |
| Incorrect constant | Low | Increased cost |

The rule itself may be correct. The problem is that it is being applied in situations where it is not useful.

#### Original guard

```yaml
Guard:
    FileLocalization exists.
```

#### Refined guard

```yaml
Guard:
    FileLocalization exists
    AND issueAmbiguity = HIGH.
```

#### How the operator works

1. Collect accepted and unsuccessful applications of an existing rule.
2. Compare their recorded task contexts.
3. Identify a meaningful feature that distinguishes beneficial from unsuccessful applications.
4. Modify the rule guard to restrict inappropriate applications.
5. Replay the preservation tests against the candidate creator.
6. Reject the refinement if it removes a required, previously demonstrated capability.

In practice, issueAmbiguity must be a consistently defined and observable feature. The operator cannot use a feature that becomes available only after evaluating the final executor.

Key idea: RefineGuard improves the conditions under which a rule is considered applicable. It does not necessarily change the rule's transformation actions.

🧪 **What the evidence supports**

| issueAmbiguity | Applications | Improved | Cost-only |
| --- | --- | --- | --- |
| High | 3 | 3 | 0 |
| Low | 2 | 0 | 2 |

The feature separates the outcomes perfectly on 5 observations, which is suggestive but tiny. 🔎 Require a minimum sample per branch and a held-out check before committing a refined guard; otherwise RefineGuard overfits the history.

### 6.2 Operator 5: IntroduceValidation

#### Maintenance operator

This operator is easily confused with the transformations we learned earlier.

Recall that $R_3$ adds a patch-validation capability to an executor.

IntroduceValidation, in contrast, adds an evaluation constraint to a creator transformation rule.

Example

Suppose that adding patch validation improves resolution rates but sometimes consumes excessive tokens because of repeated regeneration.

The creator needs to preserve the beneficial transformation while controlling its evaluation cost.

Consider the following illustrative rule-specific constraint:

$$
\operatorname{TokenCost}(E')
\leq 1.25\operatorname{TokenCost}(E)
$$

This requires the modified executor's measured token cost to be at most 25% greater than the preceding executor's cost under the specified evaluation protocol.

> 🖱️ **Original figure/widget content:** Rule-specific validation simulator · Baseline cost10,000 · tokens · Maximum permitted cost12,500 · tokens · Candidate token cost · 12,500 · 8,000 · 12,500 · 18,000 · Change from baseline+25%

```text
Validation passed
```

The cost condition is one additional acceptance requirement. Passing it alone does not establish that the candidate executor is better.

| Candidate cost | Change vs 10,000 | Bound 12,500 |
| --- | --- | --- |
| 8,000 | −20% | ✅ |
| 12,500 (widget) | +25% | ✅ (inclusive) |
| 18,000 | +80% | ❌ |

The modified creator rule therefore contains:

```text
Rule R3:

Actions:
    Introduce patch validation.
    Introduce bounded patch regeneration.

RuleSpecificValidation:
    Candidate token cost must not exceed
    125% of baseline token cost.
```

The creator evaluates this constraint when the rule produces a candidate executor.

The threshold is an illustrative policy choice. The actual threshold should be justified by observed costs, expected benefits and the evaluation setting.

#### Three different forms of validation

| Validation | Object being checked |
|---|---|
| Executor patch validation | The generated code patch |
| Structural validation | The executor model |
| IntroduceValidation | Rule-specific criteria for accepting an executor transformation |

Do not confuse these three mechanisms.

### 6.3 Operator 6: ResolveConflict

Maintenance operator

Motivation

As creators accumulate more rules, different transformations may modify overlapping parts of the executor model.

Consider two hypothetical rules:

- Rule $R_3$: introduce patch validation and a bounded retry path.
- Rule $R_4'$: simplify the workflow by removing a supposedly unnecessary retry path.

Both rules might be individually applicable to certain executor structures.

However, applying them in sequence could destroy an important property introduced by the first rule.

#### Critical pair analysis

In graph transformation theory, critical pair analysis identifies minimal overlaps between transformations that may cause conflicts.

For example:

- One rule deletes an element required by another rule.
- One rule creates a structure prohibited by another rule's negative application condition.
- Two rules attempt incompatible modifications to the same attribute.

MD-RHE can use an approximate analysis of rule patterns and actions to detect potential conflicts.

#### How ResolveConflict works

The operator may add a negative application condition to the conflicting rule.

```text
For example:
Rule R4':

NegativeApplicationCondition:
    The matched retry transition is required
    by an existing PatchValidation capability.
```

Now the creator cannot use $R'_4$ to remove that protected retry transition.

The rule may still simplify irrelevant retry paths elsewhere.

An approximate conflict analysis is not a proof that all future rule interactions are conflict-free. Conflicts can also depend on guards, application order, attribute values and execution behavior.

```mermaid
flowchart LR
    R3["R₃ creates retry edge<br/>Validate → WritePatch"] -->|"delete–use conflict"| R4["R′₄ deletes 'unnecessary' retry edge"]
    R4 -->|"ResolveConflict adds NAC:<br/>edge required by PatchValidation"| R4b["R′₄ (safe)"]
```

### 6.4 Operator 7: DeprecateRule

Maintenance operator

Motivation

As the creator evolves, its transformation library may contain rules that are no longer useful.

Possible reasons include:

- A rule frequently generates unsuccessful candidates.
- A more effective rule has replaced its functionality.
- Evaluation results suggest the rule causes regressions.
- The rule has been marked suspect following a rollback.

Keeping all such rules indefinitely may increase optimization cost and reduce the quality of candidate selection.

#### Rule lifecycle

The creator metamodel distinguishes several rule statuses.

| Status | Meaning |
|---|---|
| Proposed | Available for consideration but not yet sufficiently supported |
| Validated | Supported by successful evaluation evidence |
| Suspect | Associated with evidence of possible problems |
| Deprecated | Retired from ordinary selection |
| Withdrawn | No longer available for ordinary use |

Deprecating a rule is preferable to deleting its entire history. Historical transformation records remain useful for auditing and understanding previous improvement decisions.

```mermaid
stateDiagram-v2
    [*] --> Proposed
    Proposed --> Validated: successful evaluation
    Validated --> Suspect: rollback implicates it
    Suspect --> Validated: new supporting evidence
    Suspect --> Deprecated: DeprecateRule
    Validated --> Deprecated: superseded (preservation still passes)
    Deprecated --> Withdrawn
```

But can we deprecate any unsuccessful rule?

No.

Suppose $R_1$ is the only usable specific rule that can reproduce the previously accepted issue-analysis improvement.

If we deprecate $R_1$, the creator loses that recorded capability.

#### Before deprecation

```text
Preservation test: issue analysis
Pass via R₁

After proposed deprecation of R₁
Preservation test: issue analysis
Fail

Reject the creator modification.

The creator would lose a previously demonstrated transformation capability.
```

If an alternative usable rule can reproduce the same transformation under the recorded context, deprecating the old rule may be acceptable.

This is one of the ways MD-RHE aims to prevent accidental loss of acquired knowledge.

### 6.5 Operator 8: TuneSelectionPolicy

Maintenance operator

Motivation

Suppose the creator has several applicable specific rules but can evaluate only two candidates per improvement iteration.

The rules have the following hypothetical histories:

| Rule | Improvement | Accepted applications / attempts |
|---|---|---|
| $R_1$ | Issue analysis | 9/10 |
| $R_2$ | Element localization | 7/10 |
| $R_3$ | Patch validation | 3/10 |
| $R_4$ | Similar-code search | 5/10 |

#### Which rules should the creator evaluate first?

The answer depends on its selection policy.

A creator might use a fixed ordering. Alternatively, it might rank applicable rules using their previous acceptance rates, estimated benefits, costs and relevance to the failure being addressed.

> 🖱️ **Original figure/widget content:** Candidate-selection experiment · Fixed priorityHistorical ranking · Candidate evaluation budget: 2. Assume all four rules are applicable.1 · R₁ — Issue analysis · 90% · Evaluate · 2 · R₂ — Element localization · 70% · Evaluate · 3 · R₄ — Similar-code search · 50% · Defer · 4 · R₃ — Patch validation · 30% · Defer

The fixed order is illustrative. Historical success alone may be misleading when tasks differ or the number of observations is small.

#### What changes in the creator model?

```yaml
Before:
SelectionPolicy:
    strategy = FixedPriority
```

```yaml
After:
SelectionPolicy:
    strategy = HistoricalAcceptanceRanking
```

Notice that none of the transformation definitions changed.

We changed how the creator selects among them.

Even if a rule library contains effective rules, an inefficient selection policy may prevent the creator from discovering useful improvements within its evaluation budget.

🧪 With a budget of two candidates, historical ranking evaluates R₁ and R₂: expected acceptances $0.9+0.7=1.6$. A fixed order that put R₃ and R₄ first would yield $0.3+0.5=0.8$, half as many, from the same library.

This matters directly for creator capability metric $\Phi$.

## 7. LLM-assisted operators

The previous eight operators primarily reorganize, reuse or maintain existing transformation knowledge.

However, the creator may encounter new failures that its existing knowledge cannot handle.

For such situations, MD-RHE introduces LLM-assisted creator evolution.

### 7.1 Operator 9: MineDiagnostic

LLM-assisted operator

Motivation

Until now, our date-library example has involved a defect associated with a shared normalization helper.

Suppose we encounter a new group of tasks involving invalid dates across multiple parsing implementations.

```text
core/calendar.py
    _normalize_day()

parsers/iso_week.py
    _normalize_week_day()
```

The executor fixes the first implementation, but another implementation still accepts invalid dates.

The same type of failure appears repeatedly.

> 🖱️ **Original figure/widget content:** Accumulated execution evidence · Iteration 1 · Calendar implementation repaired

```text
Pass

Iteration 2
ISO-week implementation still fails
Fail

Iteration 3
Similar failure remains unresolved
Fail
```

The creator's existing diagnostic rules may classify these failures simply as patch failures.

That classification is too general. The creator cannot distinguish between a syntactically incorrect patch and a patch that repairs only one of multiple relevant locations.

#### What does MineDiagnostic do?

It uses historical failure evidence to propose a new diagnostic rule.

```text
DiagnosticRule D_ML:

Name:
    IncompleteMultiLocationRepair

Condition:
    At least one relevant location was repaired.
    Related required behavior still fails.
    Available evidence indicates another
    relevant code location remains unmodified.

Diagnosis:
    MultiLocationCoverageFailure
```

The diagnostic rule gives a name and a structured description to a recurring failure pattern.

#### How does the LLM participate?

The LLM receives a restricted description of:

- Unresolved failure observations.
- Existing diagnostic rules.
- Relevant execution traces.
- Evaluation results.
- Features available in the diagnostic representation.

It proposes a diagnosis expressed in the supported rule representation, rather than directly modifying the entire creator implementation.

The proposed rule must then be checked for conformance and consistency with the available evidence.

Crucially, the conditions must use evidence that the system can actually obtain. The diagnostic cannot assume that the creator knows the correct patch or every relevant location in advance.

#### What is its output?

MineDiagnostic produces a diagnostic rule, not a transformation rule.

This distinction is important.

$$
\text{MineDiagnostic}:\text{FailureEvidence}
\rightarrow \text{DiagnosticRule}
$$

It improves the creator's ability to recognize a problem, but does not yet provide a solution to that problem.

### 7.2 Operator 10: SynthesizeRule

LLM-assisted operator

Motivation

The creator can now recognize a multi-location repair failure.

However, its current transformation library may not contain any appropriate rule for repairing this deficiency.

We need a new executor capability that searches for related implementations.

#### Proposed transformation

```text
SpecificRule: IntroduceSimilarCodeSearch

Pattern:
    ElementLocalization precedes
    ContextRetrieval.

Guard:
    Diagnosis = MultiLocationCoverageFailure.

NegativeApplicationCondition:
    SimilarCodeSearch is absent from
    the relevant workflow fragment.

Actions:
    Insert SimilarCodeSearch after
    ElementLocalization.
    Bind the localized code elements
    as input.
    Produce candidate related elements.
    Make the search results available
    to subsequent context retrieval.

Postconditions:
    Related elements are available
    to downstream capabilities.
    Data-flow bindings are type-compatible.
    The executor is structurally conformant.
```

#### The role of the restricted transformation language

The LLM does not receive unrestricted authority to rewrite and execute arbitrary creator code.

Instead, it proposes a rule containing recognized elements:

- Patterns.
- Guards.
- Negative application conditions.
- Permitted actions.
- Typed parameters.
- Postconditions.

The transformation engine interprets these elements according to their defined semantics.

If the LLM proposes an unsupported action or references an unknown capability, the candidate should be rejected.

#### Difference between Reify and SynthesizeRule

| Reify | SynthesizeRule |
|---|---|
| Learns from a successful transformation application | Proposes a new rule for an unresolved problem |
| Has concrete before-and-after evidence | May initially have no successful application |
| Captures an existing improvement | Expands the available improvement mechanisms |
| Reduces rediscovery | Supports innovation |

Newly synthesized rules can be represented as proposed rules. They must still undergo structural and behavioral evaluation when used to generate executor candidates.

### 7.3 Operator 11: SpecializeForTask

LLM-assisted operator

Motivation

Suppose the creator already has a rule that introduces patch validation.

The ordinary validation checks whether the generated patch passes the available tests.

For single-location bugs, this may work reasonably well.

But multi-location bugs introduce an additional problem: the patch might repair one implementation and omit another required implementation.

The creator can specialize the existing validation rule for this task category.

#### Original rule

```text
Rule R3: IntroducePatchValidation

Guard:
    Patch validation is missing.

Validation behavior:
    Execute relevant tests.
    Reject unsuccessful patches.
```

#### Specialized rule

```text
Rule R3_ML: IntroduceMultiLocationValidation

DerivedFrom:
    R3

AdditionalGuard:
    TaskType = MultiLocationRepair

Validation behavior:
    Execute relevant tests.
    Check whether required localized
    code elements have been addressed.
    Reject insufficiently supported patches.
```

The coverage check should use the localized elements and other available evidence. It must not assume access to a privileged reference patch or treat every retrieved candidate location as necessarily requiring modification.

The creator retains the original rule and adds a task-specific alternative.

#### RefineGuard versus SpecializeForTask

These two operations may initially look similar.

| RefineGuard | SpecializeForTask |
|---|---|
| Modifies an existing rule's applicability | Creates a specialized variant of an existing rule |
| Generally restricts harmful applications | Adapts a transformation to a particular task category |
| May leave transformation actions unchanged | May adapt transformation actions and validation behavior |
| Maintains existing knowledge | Extends existing knowledge |

This also explains why GeneralizePattern and SpecializeForTask are not contradictory.

A creator needs general rules for broad reuse and specialized rules when particular tasks require different behavior.

## 8. When should these operators be applied?

We should not ask an LLM to redesign the creator during every iteration without a clear motivation.

Ordinary learning and maintenance operators can use recorded transformation and evaluation evidence.

The LLM-assisted operators are particularly useful when a failure type remains unresolved for at least two improvement steps in the proposed design.

Consider the following example:

| Step | Observed failure | Outcome |
|---|---|---|
| 1 | Incomplete issue understanding | Solved through issue analysis |
| 2 | Insufficient code-element localization | Solved through localization |
| 3 | Missing patch validation | Solved through validation |
| Later step A | Incomplete multi-location repair | Unresolved |
| Later step B | Incomplete multi-location repair | Still unresolved |

At the later steps, the system has evidence that its ordinary knowledge is insufficient for a recurring failure type.

It can then invoke MineDiagnostic, SynthesizeRule or SpecializeForTask where appropriate.

The motivation is to use expensive LLM-assisted discovery selectively rather than relying on unrestricted rewriting of the creator.

```mermaid
flowchart LR
    U["Failure type unresolved<br/>≥ 2 improvement steps"] --> MD["MineDiagnostic<br/>name the failure"] --> SR["SynthesizeRule<br/>propose a fix (status: proposed)"] --> SF["SpecializeForTask<br/>adapt existing rules"]
    MD --> V["Every output: MM_C conformance + preservation + later behavioural evaluation"]
    SR --> V
    SF --> V
```

The unresolved streak here is specific to the failure type. It is different from counting improvement iterations in which no candidate is accepted anywhere in the system.

## 9. The most important mechanism: preservation testing

We have now learned how to change the creator.

However, creator evolution has a fundamental risk: a new creator might acquire a new capability while losing a previously acquired one.

This is precisely the kind of instability that MD-RHE aims to address.

### 9.1 What is a preservation test?

A preservation test records a previously acquired transformation capability that the creator should retain.

Suppose that we previously accepted:

$$
TA_1:E_0\rightarrow E_1
$$

We construct a preservation record containing:

| Element | Recorded information |
|---|---|
| Input model | $E_0$ |
| Expected output model | $E_1$ |
| Original transformation | $TA_1$ |
| Context | Insufficient issue understanding |
| Expected model changes | Insertion and binding of IssueAnalysis |

The test passes if at least one usable specific rule in the creator can reproduce the recorded transformation in the recorded context, up to permitted nonsemantic differences such as state renaming.

The creator does not necessarily have to retain the exact original rule.

It must preserve the required transformation capability.

### 9.2 Preservation acceptance condition

Let:

$$
\operatorname{Pass}(C,S)
$$

denote the set of preservation tests in a fixed suite $S$ that creator $C$ passes.

When an evolution operator generates a candidate creator $C'$, the acceptance condition is:

$$
\boxed{
\operatorname{Pass}(C',S)
\supseteq
\operatorname{Pass}(C,S)
}
$$

The candidate must also conform to the creator metamodel.

$$
C'\models MM_C
$$

Together, these yield:

$$
\boxed{
\operatorname{Accept}(C')
=
(C'\models MM_C)
\land
\big(
\operatorname{Pass}(C',S)
\supseteq
\operatorname{Pass}(C,S)
\big)
}
$$

In simple language:

The evolved creator must remain structurally valid and must not lose any previously passing preservation test.

### 9.3 Why compare sets instead of the number of passing tests?

Suppose we have four preservation tests.

| Preservation test | Original creator | Candidate creator |
|---|---|---|
| $P_1$: Issue analysis | Pass | Fail |
| $P_2$: Element localization | Pass | Pass |
| $P_3$: Patch validation | Pass | Pass |
| $P_4$: Similar-code search | Fail | Pass |
| Total | 3/4 | 3/4 |

Both creators pass three tests.

However, the candidate has lost issue-analysis capability and gained similar-code-search capability.

The candidate's set of passing tests is not a superset of the original set.

We must therefore reject it.

The number of passing tests alone cannot detect this type of knowledge loss.

🧪 $\operatorname{Pass}(C)=\{P_1,P_2,P_3\}$, $\operatorname{Pass}(C')=\{P_2,P_3,P_4\}$. $\{P_2,P_3,P_4\}\supseteq\{P_1,P_2,P_3\}$? No, $P_1$ is missing, so reject. The counts (3 = 3) hide this.

### 9.4 Interactive preservation experiment

#### Creator preservation simulator

| Change the candidate creator's results below to see whether it preserves existing knowledge.Capability | Original | Candidate |
|---|---|---|
| Issue analysis | Pass | [x] Pass |
| Element localization | Pass | [x] Pass |
| Patch validation | Pass | [x] Pass |
| Similar-code search | Fail | [x] Pass |

#### Capabilities lost0

```text
Capabilities gained1
```

Preservation passed

All previously demonstrated capabilities are retained.

Reset experimentAssume that the candidate conforms to the creator metamodel. This experiment checks preservation, not behavioral effectiveness.

Try the following three experiments:

1. Disable similar-code search. Does the candidate still pass preservation?
2. Disable issue analysis but enable similar-code search. Is gaining a new capability sufficient?
3. Enable all four capabilities. Has the creator acquired a new capability without losing an old one?

| Experiment | Candidate passes | Lost | Gained | Decision |
| --- | --- | --- | --- | --- |
| 1 Disable similar-code search | P1–P3 | 0 | 0 | ✅ preserved |
| 2 Disable issue analysis, enable similar-code search | P2–P4 | P1 | P4 | ❌ reject |
| 3 Enable all four | P1–P4 | 0 | P4 | ✅ preserved + gain |

## 10. Putting everything together: a complete creator evolution

Let us trace a concrete evolution of the date-library creator.

### 10.1 Initial creator $C_0$

#### Creator C0

```text
Diagnostics:
    D1: InsufficientIssueUnderstanding
    D2: InsufficientLocalization
    D3: UnvalidatedPatch

GenericRules:
    InsertState
    RemoveState
    ModifyTransition

SpecificRules:
    None

SelectionPolicy:
    Generic transformation exploration
```

At this point, the creator primarily relies on generic transformations and LLM-assisted parameter selection.

### 10.2 Evolution history

1. C₀ → C₁
   Reify
   Learn $R_1$ from the successful insertion of issue analysis.
2. C₁ → C₂
   Reify
   Learn $R_2$ from the successful insertion of code-element localization.
3. C₂ → C₃
   ComposeRules
   Construct $R_{12}$ if the recorded applications establish a suitable dependency.
4. C₃ → C₄

   Reify
    IntroduceValidation

   Learn the patch-validation rule $R_3$ and introduce an appropriate rule-specific cost condition.
5. C₄ → C₅
   MineDiagnostic
   After the recurring multi-location failure remains unresolved, introduce a diagnostic that recognizes it.
6. C₅ → C₆
   SynthesizeRule
   Add a proposed rule for introducing similar-code search.
7. C₆ → C₇
   SpecializeForTask
   Derive a specialized patch-validation rule for multi-location repair.

This is an illustrative creator evolution history. The exact sequence depends on the recorded evidence, operator applicability and preservation results.

At every transition, the candidate creator must be checked before being accepted.

```mermaid
timeline
    title Illustrative creator evolution C0 → C7
    C1 : Reify R1
    C2 : Reify R2
    C3 : ComposeRules R12
    C4 : Reify R3 + IntroduceValidation
    C5 : MineDiagnostic D4
    C6 : SynthesizeRule R4
    C7 : SpecializeForTask R3_ML
```

### 10.3 Resulting creator $C_7$

#### Creator C7

```text
Diagnostics:
    D1: InsufficientIssueUnderstanding
    D2: InsufficientLocalization
    D3: UnvalidatedPatch
    D4: MultiLocationCoverageFailure

GenericRules:
    InsertState
    RemoveState
    ModifyTransition

SpecificRules:
    R1: IntroduceIssueAnalysis
    R2: IntroduceElementLocalization
    R12: CompositeLocalizationImprovement
    R3: IntroducePatchValidation
    R4: IntroduceSimilarCodeSearch
    R3_ML: MultiLocationValidation

SelectionPolicy:
    Learned-rule selection followed by
    generic exploration within the budget

Validation:
    Global behavioral contract
    Rule-specific cost constraints
```

Each learned rule has its own status, applicability conditions and supporting evidence. A proposed rule should not be treated as validated merely because it appears in $C_7$.

Compare $C_0$ with $C_7$.

| Property | $C_0$ | $C_7$ |
|---|---|---|
| Diagnostic rules | 3 | 4 |
| Generic rules | 3 | 3 |
| Specific rules | 0 | 6 |
| Composite transformations | None | Available |
| Multi-location diagnosis | No | Yes |
| Task-specific validation | No | Yes |
| Rule-specific validation | Not illustrated | Available |

We have transformed the creator from a system that primarily discovers improvements using generic operations into a system possessing explicit, accumulated transformation knowledge.

That is the intended cumulative learning mechanism of MD-RHE.

## 11. How does the creator evolution engine work internally?

Here is the complete procedure at a conceptual level.

The procedure repeats for subsequent eligible operators. Inapplicable operators are skipped, and failed conformance checks reject the candidate.

The pseudocode implementation is relatively straightforward:

```python
def evolve_creator(creator, knowledge):
    if creator.frozen:
        return creator
    current = creator
    for operator in ordered_operators:
        if not operator.applicable(current, knowledge):
            continue
        candidate = operator.apply(
            current, knowledge
        )
        if not conforms_to_creator_metamodel(candidate):
            continue
        suite = preservation_suite_snapshot(knowledge)
        previous = passed_tests(current, suite)
        proposed = passed_tests(candidate, suite)
        if not previous.issubset(proposed):
            continue
        record_evolution(current, candidate, operator)
        current = candidate
    return current
```

#### Why do we use current instead of the original creator inside the loop?

Because multiple operators may be applied during a creator evolution phase.

Consider:

1. Reify adds $R_1$.
2. GeneralizePattern subsequently generalizes $R_1$.
3. IntroduceValidation introduces an acceptance constraint.

The second operator must receive the creator produced by the first operator. The third operator must receive the creator produced by the second.

➕ Note also that `suite = preservation_suite_snapshot(knowledge)` is taken *inside* the loop but from fixed knowledge. Every operator in one phase is therefore judged against the same obligations, as Step 13's induction argument requires.

Otherwise, their modifications may be lost.

The pseudocode describes ordinary creator evolution. Trusted rollback-related maintenance, such as marking rules suspect, may follow a separate controlled procedure even when the creator is frozen.

## 12. Does creator evolution guarantee an increase in $\Phi$?

This is one of the most important theoretical distinctions in the entire research project.

Recall the creator capability metric from Step 3:

$$
\Phi(C)=
\mathbb{E}_{E\sim\mathcal D}
\left[
\Delta Q(C,E;B)
\right]
$$

In simple language, $\Phi(C)$ measures how effectively creator $C$ improves executors under a fixed improvement budget $B$, using a specified distribution of starting executors and tasks.

### 12.1 Structural preservation is not behavioral improvement

Suppose we have two creators:

| Property | $C_1$ | $C_2$ |
|---|---|---|
| Preservation tests passed | 3 | 4 |
| Specific rules | 3 | 5 |
| Average improvement on unseen executors | 15 pp | 10 pp |

Creator $C_2$ preserves previous transformation capabilities and learns additional rules.

Nevertheless, it produces smaller improvements on unseen executors.

#### Why might this happen?

- Its rule-selection policy prioritizes less effective transformations.
- A generalized rule produces too many unhelpful matches.
- Newly acquired rules consume the limited candidate evaluation budget.
- Its learned rules do not transfer well to the new tasks.

Therefore:

$$
\operatorname{Pass}(C_2,S)
\supseteq
\operatorname{Pass}(C_1,S)
$$

does not imply:

$$
\Phi(C_2)\geq\Phi(C_1)
$$

Two different measurements of creator evolution

Preservation tests passed

```text
3
C₁
4
C₂

Improved

Creator capability Φ
15 pp
C₁
10 pp
C₂

Decreased
```

Illustrative counterexample: preserving structural transformation knowledge is necessary for our preservation objective, but is insufficient to establish increasing creator effectiveness.

### 12.2 Why this matters for a TSE or TOSEM paper

A reviewer may ask:

If the creator continuously acquires more transformation rules, how do you know it becomes a better optimizer?

We cannot answer simply by reporting the number of rules or the number of accepted higher-order transformations.

We need to evaluate successive creator generations against:

- Previously unseen software engineering tasks.
- Different starting executor architectures.
- The same underlying LLM, when isolating the effect of creator evolution.
- Equivalent improvement budgets.
- Independent behavioral evaluations.

For example, we might observe the following hypothetical results.

> 📊 *Chart in the original lesson (axis/legend text: "0 pp5 pp10 pp15 pp20 ppC₀C₁C₂C₃C₄"). See the reconstructed chart nearby.*

Illustrative creator capability measurements on held-out executor improvement tasks under equal budgets.

```mermaid
xychart-beta
    title "Φ per creator generation (illustrative values)"
    x-axis ["C0", "C1", "C2", "C3", "C4"]
    y-axis "Φ (pp)" 0 --> 20
    line [5, 9, 13, 11, 16]
```

*(➕ The original chart carried no values. These are chosen to match the text: an overall increase with a drop between C₂ and C₃.)*

The final creator is better than the initial creator in this example.

However, capability decreases between $C_2$ and $C_3$.

This sequence demonstrates overall improvement, but it does not satisfy weak monotonic recursive improvement because it contains a decrease.

Preservation testing controls a structural form of knowledge loss. Behavioral measurement of $\Phi$ evaluates whether the research approach actually produces more effective creators.

## 13. The scientific contribution of Step 10

The main idea is not that we have introduced eleven arbitrary operations.

It is that we have separated the different responsibilities involved in building an increasingly capable optimizer.

Learning

Acquire reusable transformation knowledge from successful experience.

Maintenance

Refine applicability, manage conflicts, control evaluation costs and improve selection.

Discovery

Use LLM assistance to address previously unexplained or unresolved failures.

Preservation

Check that creator modifications retain recorded transformation capabilities.

The central software engineering principle is to make optimizer evolution explicit, controlled, inspectable and testable.

Instead of treating recursive improvement as unrestricted self-modification, we treat it as the evolution of software models and transformation rules under defined constraints.

## 14. Cheat sheet: All eleven operators

| Operator | Principal modification | Example |
|---|---|---|
| Reify | Create a specific rule from a successful application | Learn issue-analysis insertion |
| ComposeRules | Combine dependent transformations | Combine issue analysis and localization |
| GeneralizePattern | Broaden pattern matching | Match capabilities instead of state names |
| RefineGuard | Improve applicability conditions | Require sufficient issue ambiguity |
| IntroduceValidation | Add rule-specific evaluation constraints | Limit token overhead |
| ResolveConflict | Prevent harmful rule interactions | Protect required retry transitions |
| DeprecateRule | Retire an existing rule safely | Remove an unreliable rule from selection |
| TuneSelectionPolicy | Change candidate ranking or selection | Prefer historically effective rules |
| MineDiagnostic | Discover a diagnostic rule | Recognize multi-location failure |
| SynthesizeRule | Propose a new transformation rule | Introduce similar-code search |
| SpecializeForTask | Derive a task-specific rule | Multi-location patch validation |

The single most important thing to remember: An executor transformation improves the agent that solves the problem. A creator evolution operator changes the system responsible for discovering such improvements.

The pseudocode, thresholds, transformation histories and numerical results used in this lesson are teaching illustrations, not experimentally verified results. Whether these operators produce cumulative behavioral improvements remains a research hypothesis that must be evaluated.

## 15. Step 10 quiz

Complete this quiz before moving to Step 11.

> A creator successfully uses a generic insertion rule to add IssueAnalysis to a date-library executor. Which operator converts this successful application into a reusable specific transformation rule?

1 of 5

- **A.** Reify
- **B.** ComposeRules
- **C.** SynthesizeRule
- **D.** GeneralizePattern

*[Next]*

```text
Give feedback
```

> ✅ **Answer (➕):** A — Reify.

> **Step 10 summary (➕)** Learning operators capture experience. Maintenance operators keep the library useful. LLM-assisted operators extend it when ordinary knowledge stalls. Every change passes conformance and set-inclusion preservation. Φ remains the only evidence of a better improver.

> 🖱️ **Original figure/widget content:** Next lesson · Step 11 · Adaptive coordination of creator and executor evolution

We will examine:

- How the system decides whether to improve the executor or the creator.

- When to freeze and unfreeze creator evolution.

- How to detect performance plateaus.

- How to allocate improvement budgets.

- When recursive improvement should terminate.

- How the adaptive policy operates in the date-library example.

I passed Step 10 — Teach me Step 11


---

# Step 11 — Adaptive Coordination of Creator and Executor Evolution

> **Course progress (original header):** Model-Driven Recursive Harness Engineering · 10 lessons completed · Lesson 11 of 15 · Self-adaptation and evolution control

Congratulations, Majid! You now understand how to represent executors and creators as models, transform them, validate them, and accumulate reusable transformation knowledge.

> **Step 11 at a glance (➕)**
> - **Question:** at each round, should we evolve the executor, the creator, both, or neither?
> - **Answer:** a rule-based MAPE-K controller over the evolution state $\Sigma_t=(\hat q_t,\kappa_t,\nu_t,u_t,z_t,Rg_t,p_t,b_t)$, with eight actions chosen by four prioritised rules (Protect → Consolidate → Frozen → Active).
> - **Why:** the motivating study found no single best schedule across benchmarks.

In this lesson, we will connect all these mechanisms through an adaptive controller.

The fundamental question is:

Given the current state of the system, should we improve the executor, improve the creator, improve both, or temporarily stop their evolution?

I have checked the controller definitions and planning algorithm in your MD-RHE manuscript to keep this lesson consistent with your research design.

## 1. Learning objectives

By the end of Step 11, you should understand:

- Why continuously evolving the creator may be counterproductive.
- The distinction between executor evolution and creator evolution.
- The MAPE-K self-adaptation architecture.
- The evolution state and its quantitative signals.
- The eight controller actions.
- The four prioritized decision rules.
- How freezing, resuming, validation, and suspension work.
- How the controller manages cumulative performance regressions.
- How all these concepts work together in our date-library example.

## 2. Why do we need an adaptive controller?

Recall the two evolution processes from Step 10.

$$
E_{t+1}=\operatorname{EvolveExecutor}(C_t,E_t,K_t)
$$

$$
C_{t+1}=\operatorname{EvolveCreator}(C_t,K_t)
$$

The first improves the executor. The second improves the creator.

However, these equations do not tell us when each process should occur.

Consider three possible strategies.

### 2.1 Strategy A: Fixed creator

The executor evolves, but the creator never changes its configuration.

This strategy offers stability. However, the creator cannot acquire new transformation rules or change its diagnostic knowledge.

### 2.2 Strategy B: Full co-evolution

Both the creator and executor evolve at every improvement opportunity.

This strategy creates opportunities for learning, but may also cause unnecessary creator modifications, library growth, increased costs and unstable optimization behavior.

### 2.3 Strategy C: Adaptive co-evolution

The controller decides which level needs to evolve using observed evidence.

One possible adaptive evolution trajectory.

| Round | A · Fixed creator | B · Full co-evolution | C · Adaptive (one possible trajectory) |
| --- | --- | --- | --- |
| 1 | E | C+E | C+E |
| 2 | E | C+E | C+E |
| 3 | E | C+E | C (consolidate) |
| 4 | E | C+E | Freeze, E only |
| 5 | E | C+E | E |
| 6 (new task type) | E | C+E | Resume, C+E |

Adaptive co-evolution does not assume that changing the creator is always beneficial.

Instead, it attempts to determine whether the current limitation originates from:

- The executor's architecture.
- The creator's available transformation knowledge.
- Insufficient evidence.
- Harmful earlier changes.
- Limited remaining resources.

## 3. Motivation from the original RHI study

Recall the paper Improving the Improver: Does Recursive Harness Improvement Emerge in Web Search Agents?, which motivated our research.

The study compared fixed-creator, partial co-evolution and full co-evolution strategies.

> 🖱️ **Original figure/widget content:** BrowseComp-Plus · Reported final accuracy — higher is betterStatic executor · 90.0% · Fixed creator · 95.0% · Partial co-evolution · 97.5% · Full co-evolution · 92.5% · WideSearch · Reported Item-F1 — higher is betterStatic executor · 0.663 · Fixed creator · 0.646 · Partial co-evolution · 0.685 · Full co-evolution · 0.726

Results reported in the motivating study. Best outcomes depend on the benchmark and evaluation metric.

```mermaid
xychart-beta
    title "BrowseComp-Plus final accuracy (% as reported in the lesson)"
    x-axis ["Static", "Fixed creator", "Partial co-evo", "Full co-evo"]
    y-axis "Accuracy (%)" 80 --> 100
    bar [90.0, 95.0, 97.5, 92.5]
```

```mermaid
xychart-beta
    title "WideSearch Item-F1 (as reported in the lesson)"
    x-axis ["Static", "Fixed creator", "Partial co-evo", "Full co-evo"]
    y-axis "Item-F1" 0.6 --> 0.75
    bar [0.663, 0.646, 0.685, 0.726]
```

🔎 *Citation check:* these figures are reproduced from the lesson text. Before quoting them in the manuscript, verify each value, benchmark name and configuration label against the *Improving the Improver* paper itself.

On BrowseComp-Plus, partial co-evolution achieved the highest final accuracy. On WideSearch, full co-evolution achieved the highest Item-F1.

Therefore, the same evolution strategy is not necessarily the best for every task.

This motivates our hypothesis:

An evidence-driven controller may make better coordination decisions than a permanently fixed creator, continuous co-evolution, or a predefined freezing schedule.

The source study motivates this hypothesis. It does not establish that the MD-RHE adaptive policy will outperform the alternatives.

## 4. The software engineering foundation: MAPE-K

MD-RHE builds on self-adaptive systems, particularly the MAPE-K architecture.

MAPE-K stands for:

- Monitor
- Analyze
- Plan
- Execute
- Knowledge

Let us map each MAPE-K component to our date-library example.

```mermaid
flowchart LR
    M["Monitor<br/>run batch, record facts"] --> A["Analyze<br/>diagnoses + signals Σ_t"] --> P["Plan<br/>choose 1 of 8 actions"] --> X["Execute<br/>invoke evolution mechanism"]
    X --> M
    K[("Knowledge K<br/>models · traces · TAs · deps · stats · decisions")]
    M <--> K
    A <--> K
    P <--> K
    X <--> K
```

### 4.1 Monitor

The monitor runs the current executor on a batch of software repair tasks.

It records observable evidence such as:

```yaml
Task type:
    SingleLocationRepair

Generated patch:
    Modified api.py

Observed tests:
    test_parse_date_invalid: PASS
    test_date_from_parts_invalid: FAIL

Harness errors:
    None

Token consumption:
    Recorded

Execution trace:
    Search
    PickFile
    ReadContext
    WritePatch
    Deliver
```

The monitor collects facts. It does not need to know yet which transformation should be performed.

### 4.2 Analyze

The analyzer interprets the collected evidence.

```text
For example:
FailureType:
    WrongFileLocalization

LikelyFaultyCapability:
    FileLocalization

Observation:
    The patch modified the public wrapper,
    but the shared helper remains incorrect.
```

The analyzer also computes system-level signals such as the current score, rule coverage, unresolved improvement attempts and cumulative regressions.

### 4.3 Plan

The planner selects an adaptation action.

```text
For example:
Action:
    CoEvolve

Reason:
    Several failures remain.
    Previous validated improvements
    have not yet been learned as rules.
```

At this stage, the planner does not generate the actual executor transformation.

It decides which evolution mechanism should be invoked.

### 4.4 Execute

The executor of the adaptation loop performs the selected action.

For CoEvolve, the system first invokes creator evolution and then executor evolution.

Both mechanisms use the validation checks from previous lessons.

### 4.5 Knowledge

The knowledge store $K$ persists information across iterations.

It stores:

- Executor and creator models.
- Execution traces and evaluation results.
- Diagnosed failures.
- Transformation application records.
- Transformation dependencies.
- Rule usage statistics.
- Controller decisions.

Without persistent knowledge, the controller would have difficulty distinguishing new problems from previously encountered problems or identifying changes responsible for cumulative regressions.

#### Important distinction

There are two different uses of the word executor here:

| Term | Responsibility |
|---|---|
| Task executor | Repairs software or performs another user task |
| Execute phase of MAPE-K | Carries out the selected adaptation action |

They are not the same component.

## 5. The evolution state

The controller needs a representation of the current situation before making decisions.

We call this the evolution state.

Your manuscript defines the state using several signals that summarize recent system history.

We can represent it as:

$$
\Sigma_t=
\left(
\hat q_t,\kappa_t,\nu_t,u_t,z_t,
Rg_t,p_t,b_t
\right)
$$

We also need to know whether the creator is frozen, whether the latest batch contains failures, whether a new task type has appeared, and whether sufficient evidence is available.

Let us examine each signal in detail.

| Signal | Meaning | Threshold / default | Used by rule |
| --- | --- | --- | --- |
| $\hat q_t$ | Recent executor score | $q^\star=0.97$ | Priority 2 |
| $\kappa_t$ | Learned-rule coverage of current problems | $\kappa^\star=0.50$ | Priorities 3–4 |
| $\nu_t$ | Share of problems with unseen failure types | $\nu^\star=0.50$ | Priorities 3–4 |
| $u_t$ | Consecutive executor attempts without acceptance | $u^\star=2$ | Priorities 3–4 |
| $z_t$ | Consecutive creator attempts without accepted HOT | *unspecified in manuscript* | Priority 4 (freeze) |
| $Rg_t$ | Task types > ρ below their best | $\rho=0.15$ | Priority 1 (rollback) |
| $p_t$ | Validated TAs not yet reified | $>0$ | Priorities 2, 4 |
| $b_t$ | Remaining budget | reserve 5% | Priority 1 (suspend) |

### 5.1 Recent executor score — $\hat q_t$

This signal measures the executor's recent performance.

In automated program repair, it may represent the proportion of issues successfully resolved in a recent evaluation window.

Suppose we execute the date-library executor on five tasks.

| Task | Result |
|---|---|
| Invalid February date | Resolved |
| Leap-year calculation | Resolved |
| Invalid month | Resolved |
| Date overflow | Unresolved |
| Timezone conversion | Resolved |

Then:

$$
\hat q_t=\frac{4}{5}=0.80
$$

The controller uses a target score:

$$
q^\star=0.97
$$

If the most recent batch contains no failures and the recent score reaches the target, the controller considers the executor adequate for now.

#### Why consider recent performance?

The executor may have been effective on earlier tasks but struggle when new types of tasks arrive.

The controller should react to the system's current situation, rather than rely exclusively on historical average performance.

We distinguish:

| Recent score | Development-set score |
|---|---|
| Used to characterize the current execution situation | Used to evaluate candidate executor improvements |
| May reflect a changing recent task stream | Should use a comparable evaluation protocol |
| Helps guide the controller | Helps determine whether a transformation is acceptable |

An executor can resolve every task in its latest batch while retaining a development-set resolution rate of only 70%.

These are measurements on different task collections.

### 5.2 Learned-rule coverage — $\kappa_t$

Coverage measures the proportion of current problems addressed by learned rules.

Recall that a problem groups failures of the same failure type occurring on the same task type.

Suppose the system identifies four current problems.

| Problem | Suitable learned rule |
|---|---|
| Insufficient issue understanding | $R_1$ |
| Incorrect function localization | $R_2$ |
| Missing patch validation | $R_3$ |
| Incomplete multi-location repair | None |

Then:

$$
\kappa_t=
\frac{\text{Problems addressed by learned rules}}
{\text{Current problems}}
=\frac{3}{4}=0.75
$$

Rule coverage

Issue understanding

```text
 Covered

Function localization
 Covered

Patch validation
 Covered

Multi-location repair
Uncovered

Coverage
75%
```

The manuscript uses the threshold:

$$
\kappa^\star=0.50
$$

When coverage is high, the creator already contains relevant transformation knowledge for most observed problems.

It may be more useful to apply its existing rules than to evolve its configuration again.

#### Coverage does not mean successful repair

A rule may address a failure type but still produce a rejected executor candidate.

Coverage measures available transformation knowledge, not guaranteed effectiveness.

An implementation should define consistently whether coverage requires that a learned rule's guard holds and other applicability checks pass. This distinction can materially change the measured coverage.

### 5.3 Failure novelty — $\nu_t$

Novelty measures how much of the current problem space is unfamiliar.

$$
\nu_t=
\frac{\text{Problems involving previously unseen failure types}}
{\text{Current problems}}
$$

Suppose the executor encounters five problems.

| Failure type | Previously encountered? |
|---|---|
| Wrong file localization | Yes |
| Incorrect function localization | Yes |
| Multi-location omission | No |
| Inconsistent calendar conversion | No |
| Incomplete shared-helper repair | No |

Then:

$$
\nu_t=\frac{3}{5}=0.60
$$

The manuscript uses:

$$
\nu^\star=0.50
$$

Novelty and coverage are considered together when deciding whether ordinary creator knowledge is insufficient.

> 🖱️ **Original figure/widget content:** Interactive example: coverage versus novelty · Explore the controller's signals · Learned-rule coverage · 40% · 0% · Threshold · 100% · Failure novelty · 70% · 0% · Threshold · 100% · New and uncovered condition holds

These signals support creator evolution or resumption.

| | Novelty ν < 0.5 | Novelty ν ≥ 0.5 |
| --- | --- | --- |
| **Coverage κ ≥ 0.5** | Familiar and covered: apply existing rules | New but mostly covered: apply rules, watch the streak |
| **Coverage κ < 0.5** | Familiar but uncovered: Reify pending TAs | **New and uncovered: evolve / resume the creator** (widget: κ=40%, ν=70%) |

Other higher-priority conditions, such as cumulative regressions or exhausted resources, may override this decision.

New failure type versus new task type

These are different concepts.

For example, moving from single-location repair to multi-location repair introduces a new task type.

Encountering an unfamiliar patch-generation failure within single-location repair introduces a new failure type.

A new task type is an independent resumption trigger when the creator is frozen.

### 5.4 Unresolved streak — $u_t$

The unresolved streak measures how many consecutive executor improvement attempts have failed to produce an accepted change.

The threshold is:

$$
u^\star=2
$$

Consider the following sequence.

| Iteration | Candidate accepted? | $u_t$ |
|---|---|---|
| 1 | Yes | 0 |
| 2 | No | 1 |
| 3 | No | 2 |
| 4 | Yes | 0 |

At iteration 3, the creator has failed twice consecutively to generate an acceptable executor improvement.

This suggests that its existing knowledge or selection policy may be insufficient.

However, it does not prove that the creator is the cause. Other explanations include noisy evaluation, an insufficient candidate budget, unsuitable diagnostics or a genuinely difficult optimization problem.

#### Failure-specific streak versus global unresolved streak

Suppose the creator successfully improves localization in two consecutive rounds, but multi-location validation remains inadequate.

Then:

- The global unresolved streak may remain zero because improvements were accepted.
- The multi-location validation failure may nevertheless remain unresolved for two steps.

The second situation can trigger LLM-assisted creator operators, as explained in Step 10.

Do not confuse these two counters.

### 5.5 Creator stall — $z_t$

The creator stall measures how many consecutive creator evolution attempts have produced no accepted higher-order transformation.

For example:

| Iteration | HOT proposed | HOT accepted? | $z_t$ |
|---|---|---|---|
| 1 | Reify | Yes | 0 |
| 2 | GeneralizePattern | No | 1 |
| 3 | RefineGuard | No | 2 |
| 4 | DeprecateRule | No | 3 |

A stall indicates that continuing creator evolution is not currently producing accepted modifications.

If the existing learned rules already cover most failures, freezing the creator may be a reasonable choice.

The manuscript defines the stall signal but does not specify a separate numerical stall threshold alongside its other default thresholds. The implementation and evaluation protocol should make that decision explicit.

### 5.6 Pending learning opportunities — $p_t$

Recall Reify from Step 10.

A generic transformation can be successfully applied to an executor without immediately becoming a specific rule in the creator.

Suppose the knowledge store contains:

| Application | Validated | Learned rule |
|---|---|---|
| TA₁ | Yes | R₁ |
| TA₂ | Yes | R₂ |
| TA₃ | Yes | Pending |

#### Pending validated changes

```text
pₜ = 1
```

There is still a valuable improvement that the creator has not incorporated into its reusable rule library.

The controller may choose to evolve the creator even when the executor does not currently need modification.

This mechanism supports the cumulative acquisition of knowledge.

### 5.7 Regressed task types — $Rg_t$

This signal detects cumulative deterioration.

Let $q_t^\tau$ represent the current development-set score for task type $\tau$.

Define its best previously observed score as:

$$
q_{\mathrm{best}}^\tau
=
\max_{s\leq t} q_s^\tau
$$

The set of regressed task types is:

$$
Rg_t=
\left\{
\tau\mid
q_{\mathrm{best}}^\tau-q_t^\tau>\rho
\right\}
$$

The manuscript uses:

$$
\rho=0.15
$$

This means a task type is considered regressed if its current score has fallen more than 15 percentage points below its previous best score.

#### Why is this necessary?

The behavioral contract from earlier lessons allows a maximum loss of:

$$
\varepsilon=0.10
$$

for an individual task type during one accepted transformation.

However, several transformations can each cause a small loss.

Consider:

Single-location resolutionMulti-location resolution

> 📊 *Chart in the original lesson (axis/legend text: "0%25%50%75%100%Best SLTA₄TA₅TA₆"). See the reconstructed chart nearby.*

Illustrative development-set results from the end-to-end running example.

```mermaid
xychart-beta
    title "Single-location decline vs multi-location gain (%)"
    x-axis ["Best SL (E3)", "TA4", "TA5", "TA6"]
    y-axis "Resolve rate (%)" 0 --> 100
    line [70, 63, 56, 53]
    line [0, 33, 41, 58]
```

*(➕ ML before TA₄ was not reported; it is shown as 0 for plotting only.)*

The losses in single-location repair are:

| Transformation | Previous | New | Loss |
|---|---|---|---|
| $TA_4$ | 70% | 63% | 7 pp |
| $TA_5$ | 63% | 56% | 7 pp |
| $TA_6$ | 56% | 53% | 3 pp |

Each individual loss is within the 10-percentage-point per-step limit.

However, the cumulative loss is:

$$
0.70-0.53=0.17
$$

Since:

$$
0.17>0.15
$$

the controller identifies single-location repair as a regressed task type.

The purpose of $Rg_t$ is to detect harm that cannot be detected by comparing only consecutive executor versions.

### 5.8 Remaining budget — $b_t$

Every evolution operation consumes resources.

Examples include:

- LLM calls for diagnosis and candidate generation.
- Candidate executor evaluations.
- Creator preservation tests.
- Counterfactual replay.
- Execution time and tool calls.

The controller must respect a global budget that the creator cannot modify.

Your manuscript reserves 5% of the budget.

For example, with a total allowance of 1,000 evaluation units:

$$
B_{\mathrm{reserve}}=0.05\times1000=50
$$

When the remaining budget falls below the reserve, the controller suspends ordinary evolution.

The budget unit here is illustrative. A real experiment must specify how different resource costs are accounted for.

## 6. The eight controller actions

Now that we understand the state, we can understand the controller's available actions.

| Action | Creator | Executor | Purpose |
|---|---|---|---|
| EvolveExecutor | Unchanged | May evolve | Use existing improvement knowledge |
| EvolveCreator | May evolve | Unchanged | Acquire or maintain knowledge |
| CoEvolve | May evolve | May evolve | Improve both levels |
| Freeze | Freeze configuration | May evolve | Exploit existing creator knowledge |
| Resume | Unfreeze and may evolve | May evolve | Adapt to changed circumstances |
| Rollback | May mark rules suspect | Counterfactual recovery | Address cumulative regression |
| Validate | Unchanged | Unchanged | Collect additional observations |
| Suspend | Unchanged | Unchanged | Avoid further adaptation expenditure |

Notice that an evolution action authorizes an attempt. It does not guarantee that a new model will be committed. Candidate models still need to pass their respective acceptance checks.

```mermaid
flowchart LR
    subgraph Evolve
        EE["EvolveExecutor"]
        EC["EvolveCreator"]
        CO["CoEvolve"]
    end
    subgraph Mode
        FR["Freeze"]
        RE["Resume"]
    end
    subgraph Protect
        RB["Rollback"]
        VA["Validate"]
        SU["Suspend"]
    end
```

### 6.1 EvolveExecutor

The creator already has useful knowledge, and the executor still requires improvement.

For example, the creator applies an existing element-localization rule to a new executor.

$$
C_{t+1}=C_t
$$

$$
E_{t+1}=
\operatorname{EvolveExecutor}(C_t,E_t,K_t)
$$

The creator configuration remains unchanged.

### 6.2 EvolveCreator

The executor currently does not require an immediate modification, but the creator has pending learning opportunities.

$$
C_{t+1}=
\operatorname{EvolveCreator}(C_t,K_t)
$$

$$
E_{t+1}=E_t
$$

For example, the system reifies a previously validated patch-validation transformation into $R_3$.

### 6.3 CoEvolve

Both levels have opportunities to improve.

The execution order matters:

$$
C_{t+1}=
\operatorname{EvolveCreator}(C_t,K_t)
$$

$$
E_{t+1}=
\operatorname{EvolveExecutor}(C_{t+1},E_t,K_t)
$$

The newly evolved creator can immediately use its improved rule library to generate executor candidates.

If creator evolution fails its checks, the retained creator is used instead.

### 6.4 Freeze

Freezing prevents ordinary creator configuration evolution.

The creator continues to improve executors using existing rules.

```text
Creator:
    frozen = true

Allowed:
    Apply existing transformations.
    Evaluate executor candidates.
    Update rule usage statistics.
    Generate permitted generic rule instances.

Not allowed:
    Add new specific rules through ordinary HOTs.
    Rewrite transformation definitions.
    Change the selection strategy through HOTs.
```

Does freezing mean the creator stops learning any information?

Not entirely.

The manuscript distinguishes creator configuration from rule usage statistics.

Rule usage statistics remain in the shared knowledge state and can be updated.

Therefore, a frozen creator may still rank rules differently over time if its fixed selection policy uses historical statistics.

Trusted rollback can also mark suspect rules despite freezing. This is an explicitly controlled exception.

### 6.5 Resume

When new difficulties appear, the controller clears the frozen flag.

```yaml
Creator:
    frozen = false
```

The actual Resume action in MD-RHE is more than changing a Boolean value.

Within the same iteration, it:

1. Unfreezes the creator.
2. Attempts creator evolution.
3. Uses the resulting creator to attempt executor evolution.

### 6.6 Rollback

Rollback investigates whether an earlier accepted transformation is contributing to a cumulative regression.

It does not simply restore the immediately preceding executor.

Instead, it reconstructs counterfactual executors by removing selected earlier transformations and their dependents.

We will study this procedure in depth in the next lesson.

### 6.7 Validate

When evidence is insufficient, the controller collects an additional task batch without modifying the executor or creator configuration.

For example, if only two runs are available, the controller may need additional observations before selecting an adaptation action.

This is separate from patch validation and separate from the IntroduceValidation HOT.

### 6.8 Suspend

When the remaining budget falls below the reserve, the controller does not perform further ordinary evolution in that iteration.

Suspension is a resource-management decision.

It does not establish that the executor is optimal or that the creator has exhausted every possible improvement.

## 7. The four prioritized decision rules

The controller does not pick one of the eight actions randomly.

The planning policy in your manuscript consists of four decision rules evaluated in priority order:

Priority 1

Protect the system

Respect resource limits, detect regressions and ensure sufficient evidence.

Priority 2

Consolidate successful knowledge

Learn from successful transformations when the executor is adequate.

Priority 3

Manage a frozen creator

Decide whether existing knowledge is sufficient or creator evolution must resume.

Priority 4

Manage an active creator

Decide whether to co-evolve, freeze or evolve only the executor.

The ordering is essential.

If a cumulative regression is detected, the controller should investigate it before building further improvements on a potentially harmful executor.

### 7.1 Priority 1: Protect

The first rule protects system resources and performance.

The exact order in the manuscript is:

1. Suspend if the remaining budget is below the reserve.
2. Otherwise, roll back if $Rg_t$ is nonempty.
3. Otherwise, validate if fewer than three runs are available.
4. Otherwise, continue to the consolidation rule.

For example, even if the creator has ten pending learning opportunities, a detected cumulative regression has higher priority than ordinary creator evolution.

### 7.2 Priority 2: Consolidate

Suppose the executor is performing adequately:

$$
\hat q_t\geq q^\star
$$

and the latest batch contains no failures.

The controller checks whether validated transformations remain unlearned.

$$
p_t>0
$$

If they do, it chooses EvolveCreator. Otherwise, it chooses Freeze.

This is important because it separates improving the executor from learning why previous executor improvements worked.

There is a specification corner case worth addressing in the manuscript: if the creator is already frozen but new validated transformations are pending, EvolveCreator ordinarily returns without changing it. The current priority rules should clarify whether the creator remains frozen or is explicitly resumed to consolidate that knowledge.

### 7.3 Priority 3: Frozen creator

If the creator is frozen, the controller checks whether it should resume.

Resumption is triggered if at least one of the following conditions holds:

$$
\begin{aligned}
&\text{A new task type appears}\\
&\lor\ u_t\geq u^\star\\
&\lor\ (\nu_t\geq\nu^\star
\land \kappa_t<\kappa^\star)
\end{aligned}
$$

Otherwise, the controller chooses EvolveExecutor.

Example

The creator previously learned how to improve executors handling single-location faults.

A new task stream contains multi-location faults.

Even if the frozen creator has been performing well previously, a new task type is sufficient to resume its evolution, provided no higher-priority condition overrides that action.

### 7.4 Priority 4: Active creator

If the creator is not frozen, the controller considers three main possibilities.

Choose CoEvolve when:

- Validated transformations are waiting to become rules and failures remain.
- Executor evolution has repeatedly failed.
- Failures are sufficiently novel and insufficiently covered by learned rules.

Choose Freeze when:

- Learned rules cover most current failures.
- Creator evolution has stalled.

Otherwise:

Choose EvolveExecutor.

The purpose of this policy is to avoid spending creator evolution resources when applying existing knowledge may be sufficient.

```mermaid
flowchart TD
    S["Σ_t"] --> B{"b_t < reserve?"}
    B -->|yes| SU["Suspend"]
    B -->|no| R{"Rg_t ≠ ∅?"}
    R -->|yes| RB["Rollback"]
    R -->|no| V{"runs < 3?"}
    V -->|yes| VA["Validate"]
    V -->|no| C{"no failures ∧ q̂ ≥ q*?"}
    C -->|yes| P{"p_t > 0?"}
    P -->|yes| EC["EvolveCreator"]
    P -->|no| FR["Freeze"]
    C -->|no| F{"creator frozen?"}
    F -->|yes| T{"new task type ∨ u ≥ u* ∨ (ν ≥ ν* ∧ κ < κ*)?"}
    T -->|yes| RE["Resume"]
    T -->|no| EE["EvolveExecutor"]
    F -->|no| A{"(p > 0 ∧ failures) ∨ u ≥ u* ∨ (ν ≥ ν* ∧ κ < κ*)?"}
    A -->|yes| CO["CoEvolve"]
    A -->|no| Z{"κ ≥ κ* ∧ stalled?"}
    Z -->|yes| FR
    Z -->|no| EE
```

## 8. Interactive controller simulator

You can now experiment with the complete planning policy.

For this demonstration, assume that three consecutive unsuccessful creator evolution attempts constitute a stall. This is an illustrative configuration because the manuscript does not provide a numerical $z_t$ threshold.

MD-RHE adaptive controller

Priority 4 — Active creatorCoEvolve

There is a learning opportunity, repeated unsuccessful improvement, or novel uncovered failure.

> 🖱️ **Original figure/widget content:** Resource and performance signals · Remaining budget60% · Available runs5 · Recent executor score65% · Cumulative task-type loss0 pp

- [x] Latest batch contains failures

Creator state and knowledge

- [ ] Creator is frozen
- [ ] New task type appeared

> 🖱️ **Original figure/widget content:** Learned-rule coverage κ40% · Failure novelty ν70% · Pending validated changes p1 · Unresolved executor streak u0 · Creator stall z0 · Try prepared scenarios

Successful executor with pending rule learningFrozen creator with familiar problemsNew task type arrivesCumulative regression detectedThis simulator illustrates the planning decision. It does not execute model transformations, evaluate candidates or guarantee that an attempted evolution will succeed.

Try the regression scenario and then reduce the remaining budget below 5%.

Notice that Suspend overrides Rollback because resource protection precedes regression recovery in the specified policy.

➕ **Prepared scenarios and the resulting action**

| Scenario | Key signals | Action |
| --- | --- | --- |
| Default (shown) | active, failures, p=1, κ=40%, ν=70% | CoEvolve |
| Successful executor with pending learning | no failures, q̂ ≥ 0.97, p>0 | EvolveCreator |
| Frozen creator, familiar problems | frozen, κ high, ν low, u<2 | EvolveExecutor |
| New task type arrives | frozen, new task type | Resume |
| Cumulative regression | Rg ≠ ∅ | Rollback |
| …and budget < 5% | b < reserve | Suspend |

## 9. Complete running example: all nine controller steps

We now combine everything learned throughout the eleven lessons.

#### Step 1: Initial executor

The executor $E_0$ has a 30% development-set resolution rate on single-location repair tasks.

The creator has no learned specific rules.

The observed failure is incorrect file localization.

The controller selects:

CoEvolve

There is insufficient learned-rule coverage and unfamiliar failure evidence.

Creator evolution does not produce a useful modification during this step. Executor evolution, however, discovers an accepted generic transformation.

$$
E_1=TA_1(E_0)
$$

The transformation inserts issue analysis.

Development-set score:

$$
0.30\rightarrow0.45
$$

#### Step 2: Incorrect function localization

The executor still repairs the wrong code element.

The controller observes:

- An unresolved repair problem.
- A previously validated transformation waiting to become a rule.

It selects:

CoEvolve

Creator evolution applies Reify:

$$
C_0\rightarrow C_1
$$

The creator learns $R_1$.

Executor evolution then inserts code-element localization:

$$
E_2=TA_2(E_1)
$$

Development-set score:

$$
0.45\rightarrow0.55
$$

#### Step 3: Invalid or uncompilable patches

The creator learns $R_2$ from the preceding validated transformation.

A new executor transformation adds patch validation and bounded repair regeneration.

CoEvolve

$$
E_3=TA_3(E_2)
$$

Development-set score:

$$
0.55\rightarrow0.70
$$

#### Step 4: Consolidate knowledge

The latest batch is fully resolved, and the recent score meets the target.

However, $TA_3$ has not yet been converted into a reusable specific rule.

EvolveCreator

The creator applies Reify and may introduce a rule-specific cost bound.

The executor remains $E_3$.

Its broader development-set score remains 70%.

#### Step 5: Freeze

The newest batch remains resolved, and there are no pending learning opportunities.

Freeze

The system freezes the creator's configuration.

At this point, further executor improvement attempts can continue when required, but ordinary creator HOT applications are disabled.

#### Step 6: New multi-location tasks arrive

The repository now contains related invalid-date behavior in more than one implementation.

```text
For example:
core/calendar.py
    _normalize_day()

parsers/iso_week.py
    _normalize_week_day()
```

The existing executor repairs one implementation but does not reliably locate related implementations.

A new task type has emerged.

Resume

The controller unfreezes the creator and attempts both forms of evolution.

The executor gains a similar-code-search capability through $TA_4$.

#### Step 7: Related code is found, but selection is inadequate

The executor now discovers several related code fragments but cannot determine which should be repaired.

CoEvolve

The creator learns $R_4$ from $TA_4$.

The executor receives another transformation, $TA_5$, to improve localization among similar code elements.

#### Step 8: Multi-location coverage remains inadequate

The creator now has evidence that the existing patch-validation rule is insufficient for this task type.

CoEvolve

It learns $R_5$ and specializes the existing patch-validation rule:

$$
R_3\rightarrow R_3[\mathrm{ML}]
$$

The executor applies the specialized rule through $TA_6$.

Multi-location repair improves, but cumulative single-location performance deteriorates.

#### Step 9: Detect and investigate regression

Single-location repair is now 53%, compared with its previous best of 70%.

$$
0.70-0.53=0.17
$$

The cumulative regression exceeds the permitted threshold of 0.15.

Rollback

The controller investigates earlier transformations and identifies a counterfactual executor without $TA_4$ and its dependent transformation $TA_5$.

In the illustrative trace, this improves single-location repair while reducing multi-location performance somewhat.

The corresponding learned rules $R_4$ and $R_5$ become suspect.

#### Complete evolution trace

| Step | Action | SL | ML |
|---|---|---|---|
| 1 | CoEvolve | 45% | — |
| 2 | CoEvolve | 55% | — |
| 3 | CoEvolve | 70% | — |
| 4 | EvolveCreator | 70% | — |
| 5 | Freeze | 70% | — |
| 6 | Resume | 63% | 33% |
| 7 | CoEvolve | 56% | 41% |
| 8 | CoEvolve | 53% | 58% |
| 9 | Rollback | 68% | 50% |

Single-locationMulti-location

> 📊 *Chart in the original lesson (axis/legend text: "0%25%50%75%100%0123456789"). See the reconstructed chart nearby.*

SL = single-location repair. ML = multi-location repair. These are the illustrative end-to-end values in the manuscript, not measured experimental results.

```mermaid
xychart-beta
    title "End-to-end controller trace (%)"
    x-axis ["1", "2", "3", "4", "5", "6", "7", "8", "9"]
    y-axis "Resolve rate (%)" 0 --> 100
    line [45, 55, 70, 70, 70, 63, 56, 53, 68]
    line [0, 0, 0, 0, 0, 33, 41, 58, 50]
```

*(➕ ML is shown as 0 before multi-location tasks appear, i.e. "—" in the table.)*

This example demonstrates why MD-RHE requires an adaptive controller rather than relying on a fixed improvement strategy.

## 10. How the controller is implemented

Here is a readable Python-style representation of the four prioritized planning rules.

```python
def plan(state):
    # Priority 1: Protect
    if state.remaining_budget < state.reserve:
        return "Suspend"
    if state.regressed_task_types:
        return "Rollback"
    if state.available_runs < 3:
        return "Validate"
    # Priority 2: Consolidate
    if (
        state.latest_batch_has_no_failures
        and state.recent_score >= 0.97
    ):
        if state.pending_validated_changes > 0:
            return "EvolveCreator"
        return "Freeze"
    new_uncovered_failures = (
        state.novelty >= 0.50
        and state.coverage < 0.50
    )
    repeated_failure = (
        state.unresolved_streak >= 2
    )
    # Priority 3: Frozen creator
    if state.creator_frozen:
    # ... [code truncated in the original lesson export]
```

The signal creator_stalled must be computed according to an explicitly configured stall criterion.

➕ **Completion of `plan`** (the listing stops at Priority 3):

```python
    if state.creator_frozen:
        if state.new_task_type or repeated_failure or new_uncovered_failures:
            return "Resume"
        return "EvolveExecutor"
    # Priority 4: Active creator
    if ((state.pending_validated_changes > 0 and not state.latest_batch_has_no_failures)
            or repeated_failure or new_uncovered_failures):
        return "CoEvolve"
    if state.coverage >= 0.50 and state.creator_stalled:
        return "Freeze"
    return "EvolveExecutor"
```

Note that in `execute_action`, *Freeze* also attempts executor evolution in the same iteration: freezing stops creator changes, not progress.

The controller then executes the selected action.

```python
def execute_action(action, creator, executor, knowledge):
    if action == "Suspend":
        return creator, executor
    if action == "Freeze":
        creator.frozen = True
    if action == "Resume":
        creator.frozen = False
    if action in [
        "EvolveCreator",
        "CoEvolve",
        "Resume"
    ]:
        creator = evolve_creator(
            creator, knowledge
        )
    if action in [
        "EvolveExecutor",
        "CoEvolve",
        "Freeze",
        "Resume"
    ]:
        executor = evolve_executor(
            creator, executor, knowledge
        )
    if action == "Rollback":
        executor, creator = rollback(
            executor, creator, knowledge
        )
    if action == "Validate":
    # ... [code truncated in the original lesson export]
```

Each selected action and its results are recorded in the knowledge store.

## 11. Default controller thresholds

Your manuscript defines several development-time thresholds.

| Parameter | Meaning | Default |
|---|---|---|
| $q^\star$ | Adequate recent executor score | 0.97 |
| $\kappa^\star$ | Learned-rule coverage threshold | 0.50 |
| $\nu^\star$ | Novelty threshold | 0.50 |
| $u^\star$ | Unresolved executor streak | 2 |
| $\rho$ | Cumulative task-type regression | 0.15 |
| $\delta$ | Minimum behavioral improvement | 0.02 |
| $\varepsilon$ | Maximum per-step task-type loss | 0.10 |
| Budget reserve | Resource protection | 5% |

These parameters play different roles.

In particular:

- $\delta$ and $\varepsilon$ govern whether an executor candidate is accepted.
- $\rho$ governs when cumulative regression triggers rollback.
- The coverage and novelty thresholds determine whether the creator should evolve or resume.

Are these theoretically optimal values?

No. They are proposed development-time defaults.

A strong empirical study should examine how sensitive the approach is to changes in these parameters.

For example:

| Parameter | Possible sensitivity analysis |
|---|---|
| Coverage threshold | 0.30, 0.50, 0.70 |
| Novelty threshold | 0.30, 0.50, 0.70 |
| Unresolved streak | 1, 2, 3, 5 |
| Cumulative regression threshold | 0.10, 0.15, 0.20 |

These sensitivity-analysis values are my suggested experimental configurations, rather than validated findings from the manuscript. When varying the rollback threshold, preserve or explicitly reconsider its intended relationship with the per-step regression bound.

## 12. Is the controller itself an LLM agent?

Not necessarily.

In the proposed MD-RHE approach, the controller is a rule-based adaptation mechanism.

The LLM can participate in:

- Diagnosing failures.
- Instantiating generic transformations.
- Proposing new transformation rules.
- Specializing transformation knowledge.

But the coordination policy remains external to the creator and applies explicit conditions.

This separation establishes an important trust boundary.

For example, a creator cannot make itself appear more successful by decreasing the minimum behavioral improvement threshold below $\delta$.

Without this separation, the optimization mechanism could potentially weaken the criteria used to judge its own improvements.

However, holding the evaluation infrastructure fixed does not prevent all forms of development-set overfitting. Independent held-out evaluation remains necessary.

## 13. What does adaptive coordination contribute to the research?

A reviewer might argue:

The coordination policy is simply a collection of manually designed if-then rules. Why is it useful?

The answer should be based on the role of these rules in the larger architecture, not on claiming that the individual conditional statements are novel.

The approach connects three software engineering mechanisms:

1. Runtime models that expose the state of both the executor and the creator.
2. Verifiable transformations that provide controlled adaptation mechanisms at both levels.
3. An evidence-driven controller that selects which adaptation mechanism to invoke.

The research question is whether coordinating these mechanisms improves the effectiveness, stability and cost of recursive harness evolution.

#### Recommended experimental comparison

| Configuration | Executor evolution | Creator evolution |
|---|---|---|
| Static harness | Disabled | Disabled |
| Fixed creator | Enabled | Disabled |
| Full co-evolution | Enabled | Attempted continuously |
| Partial co-evolution | Enabled | Frozen at a predetermined generation |
| MD-RHE adaptive | Enabled | Controlled by observed evidence |

These configurations should use comparable initial executors, base models, task streams and resource budgets.

Evaluation should examine more than final executor performance.

Relevant measures include:

- Creator capability $\Phi$.
- Cumulative regressions.
- Number of accepted and rejected transformations.
- Creator library size.
- Total optimization cost.
- Recovery after task-distribution changes.
- Generalization to unseen executor architectures.

The ability to freeze and resume creators is a proposed mechanism. Its value must be established through these comparisons.

## 14. Conceptual summary

The three levels of MD-RHE

Level 3 — Controller

Decides when and which level should evolve.

#### Level 2 — Creator

Determines how the executor should be improved.

Level 1 — Executor

Performs the actual software engineering task.

| Level | Main question |
|---|---|
| Executor | How do I repair this software defect? |
| Creator | How do I improve the agent that repairs software defects? |
| Controller | When should I improve the executor, improve its improver, or stop changing them? |

The most important lesson: Recursive harness improvement requires more than mechanisms for evolving the creator and executor. It also requires a mechanism for deciding when their evolution is appropriate.

The remaining specification details that I would recommend clarifying before submission are the creator-stall threshold, the exact coverage calculation, the recent-score window, empty-problem handling, and consolidation when an already-frozen creator has pending learning opportunities.

🔎 **Specification gaps to close (consolidated)**

| Gap | Suggested resolution |
| --- | --- |
| Stall threshold $z^\star$ | State a default (e.g. 3) and include it in the sensitivity analysis |
| Coverage definition | Count a problem as covered only if a learned rule is *applicable* (pattern, NAC, guard) |
| Recent-score window | Fix the batch size / sliding window |
| Empty problem set | Define $\kappa=1$, $\nu=0$ when there are no current problems |
| Frozen creator with $p_t>0$ | Either auto-resume for consolidation, or queue reification until the next Resume |

## 15. Step 11 quiz

This quiz tests your understanding of the adaptive controller and its interaction with the executor and creator.

> An active creator has pending validated transformations. The latest batch is fully resolved and the recent executor score is 100%. No protective condition holds. Which action should the MD-RHE controller select?

1 of 5

- **A.** Rollback
- **B.** EvolveCreator
- **C.** Freeze
- **D.** EvolveExecutor

*[Next]*

```text
Give feedback
```

> ✅ **Answer (➕):** B — EvolveCreator (Priority 2: consolidate pending knowledge).

> **Step 11 summary (➕)** The controller makes evolution a decision rather than a schedule: protect first, consolidate successes, then decide whether existing knowledge suffices. It stays outside the creator, and its thresholds are defaults to be tested, not truths.

Next lesson · Step 12

Provenance, dependency-aware rollback and counterfactual execution

In the next lesson, we will investigate:

- Why the most recent transformation may not be responsible for a performance decline.

- How transformation dependencies are represented as graphs.

- How to reconstruct a counterfactual executor.

- How to identify and remove harmful earlier transformations.

- How to recover from cumulative regressions without discarding every subsequent improvement.

- How rollback affects the creator's learned rule library and preservation tests.

We will reconstruct the date-library rollback example in detail, including $TA_4$, $TA_5$, and $TA_6$.

I passed Step 11 — Teach me Step 12


---

# Step 12 — Provenance, Dependency-Aware Rollback and Counterfactual Execution

> **Course progress (original header):** Model-Driven Recursive Harness Engineering · 11 lessons completed · Lesson 12 of 15 · Evolution history and recovery

Congratulations, Majid! This lesson addresses another central research challenge in recursive harness improvement:

> How can an evolving agent identify and recover from harmful architectural changes made several generations earlier, without losing all the beneficial improvements acquired since then?

> **Step 12 at a glance (➕)**
> - **Question:** how do we undo the harmful part of history without losing everything since?
> - **Answer:** provenance records → dependency graph $G_{dep}$ → dependency closure $D(x)$ → replay from $E_0$ without $D(x)$ → evaluate → accept if $Q(E^\ast)-Q(E_t)>\delta$; mark the related rules suspect and retire their preservation obligations.

The solution combines established software engineering concepts, including provenance, change impact analysis, dependency graphs, software versioning, regression testing and counterfactual execution.

## 1. Learning objectives

By the end of Step 12, you should understand:

- Why individual transformation validation cannot prevent all cumulative regressions.
- What provenance means and how it is represented.
- How transformation applications depend on each other.
- How to construct a transformation dependency graph.
- Why ordinary rollback is insufficient.
- How to reconstruct and evaluate a counterfactual executor.
- How rollback affects the creator's learned knowledge.
- The guarantees and limitations of dependency-aware rollback.

## 2. Why do we need cross-generation rollback?

In Step 11, we learned that the behavioral contract checks each candidate executor transformation before acceptance.

Recall our two thresholds:

$$
\delta=0.02
$$

$$
\varepsilon=0.10
$$

The first establishes the minimum required improvement. The second limits the loss on any individual task type during one ordinary executor transformation.

However, checking individual changes does not necessarily protect against the cumulative effects of multiple changes.

### 2.1 Recall our date-library running example

We started with a basic executor $E_0$ that could repair 30% of the single-location development issues.

After three successful transformations, we obtained $E_3$.

Illustrative executor improvement history.

```mermaid
xychart-beta
    title "E0 → E3 (single-location, %)"
    x-axis ["E0", "E1", "E2", "E3"]
    y-axis "Resolve rate (%)" 0 --> 100
    bar [30, 45, 55, 70]
```

The transformations introduced:

| Application | Introduced improvement |
|---|---|
| $TA_1$ | Issue analysis |
| $TA_2$ | Code-element localization |
| $TA_3$ | Patch validation and bounded regeneration |

The resulting executor performs considerably better than the initial one.

### 2.2 A new software repair problem arrives

Our library contains the following implementation:

```python
# core/calendar.py
def _normalize_day(year, month, day):
    # Existing implementation
    ...
```

A defect in this helper causes invalid dates, such as February 30, to be accepted.

Now suppose another implementation contains similar behavior:

```python
# parsers/iso_week.py
def _normalize_week_day(year, week, day):
    # Another normalization implementation
    ...
```

The executor can repair one location but struggles to identify all relevant locations.

We call this a multi-location repair problem.

The creator discovers three additional transformations:

| Application | Purpose |
|---|---|
| $TA_4$ | Search for similar code |
| $TA_5$ | Select relevant locations among similar code |
| $TA_6$ | Strengthen validation for multi-location repairs |

These transformations improve the executor's performance on multi-location tasks.

However, they may introduce additional complexity that harms its performance on simpler tasks.

### 2.3 The dangerous pattern

Single-location repairMulti-location repair

> 📊 *Chart in the original lesson (axis/legend text: "0%25%50%75%100%E₃E₄E₅E₆"). See the reconstructed chart nearby.*

Illustrative results from our MD-RHE running example. Multi-location performance improves while single-location performance deteriorates.

| Executor | SL | ML |
| --- | --- | --- |
| E₃ | 70% | – |
| E₄ (TA₄) | 63% | 33% |
| E₅ (TA₅) | 56% | 41% |
| E₆ (TA₆) | 53% | 58% |

Let us examine the losses in single-location repair.

| Transformation | Before | After | Individual loss |
|---|---|---|---|
| $TA_4$ | 70% | 63% | 7 pp |
| $TA_5$ | 63% | 56% | 7 pp |
| $TA_6$ | 56% | 53% | 3 pp |

Each individual loss remains within the permitted per-step bound of 10 percentage points.

However, after three transformations, the total loss becomes:

$$
0.07+0.07+0.03=0.17
$$

The executor has lost 17 percentage points in its previously strong task category.

Since:

$$
0.17>\rho=0.15
$$

the adaptive controller selects Rollback.

These per-type losses explain why the cumulative regression detector fires. They do not independently prove that all three transformations satisfied every other acceptance condition.

## 3. Why ordinary rollback is insufficient

Imagine that $E_6$ is our current executor.

A simple rollback mechanism might restore $E_5$, the version preceding the most recent transformation.

But what if $TA_6$ is beneficial, and $TA_4$ is the actual source of the problem?

Restoring $E_5$ could remove a useful transformation while retaining a harmful one.

Alternatively, returning all the way to $E_3$ would discard every multi-location improvement, including beneficial changes.

We need a more selective approach.

```mermaid
flowchart LR
    subgraph Ordinary["Ordinary rollback"]
        o1["E6"] -->|"undo latest"| o2["E5 (keeps harmful TA4, loses useful TA6)"]
    end
    subgraph Aware["Dependency-aware rollback"]
        a1["E6"] -->|"remove D(TA4) = {TA4, TA5}, replay rest"| a2["E∖TA4 = TA6∘TA3∘TA2∘TA1(E0)"]
    end
```

| Ordinary version rollback | Dependency-aware rollback |
|---|---|
| Returns to an earlier version | Reconstructs an alternative version |
| Removes all later changes | Removes selected changes and required dependents |
| Uses chronological history | Uses transformation dependency information |
| May lose independent improvements | Attempts to retain independent improvements |

The central idea is to reconstruct an executor that never incorporated a particular transformation, while retaining later transformations wherever possible.

To do this, we need provenance.

## 4. What is provenance?

Provenance is information describing the origin and evolution history of an artifact.

In traditional software engineering, version-control systems record information such as:

- Which developer made a change.
- Which files changed.
- Which commit introduced a modification.
- The commit's parent versions.

In MD-RHE, provenance records the evolution of executor models through transformation applications.

### 4.1 Transformation rule versus transformation application

Recall this important distinction from Step 5.

A transformation rule defines a reusable operation:

```yaml
Rule:
    InsertWorkflowStep
```

A transformation application records a particular use of that rule:

```yaml
Application:
    TA4

Rule:
    InsertWorkflowStep

Parameters:
    capability = SimilarCodeSearch
    position = after ElementLocalization
```

The same rule can produce many different applications in different executors.

When investigating a regression, we need to identify the particular transformation application responsible for introducing a particular model change.

### 4.2 A concrete provenance record

Consider the transformation that inserted similar-code search:

$$
TA_4:E_3\rightarrow E_4
$$

A provenance record could contain the following information.

```yaml
transformationApplicationId: TA4

rule:
  id: InsertWorkflowStep
  version: 1

inputModel: E3
outputModel: E4

context:
  taskType: MultiLocationRepair
  failureType: IncompleteRepair

matchedElements:
  - ElementLocalization_1
  - ContextRetrieval_1

createdElements:
  - SimilarCodeSearch_1

modifiedElements:
  - transition_17

status: validated

evaluation:
  singleLocationAfter: 0.63
  multiLocationAfter: 0.33
```

This is illustrative pseudocode for a provenance record, not a claim that every field has this exact name in the implementation.

The essential information includes:

| Provenance field | Why we need it |
|---|---|
| Rule and rule version | Reproduce the applied operation |
| Input and output models | Locate the change within the history |
| Matched elements | Identify the objects used by the transformation |
| Created elements | Identify new objects introduced by the transformation |
| Context and diagnosis | Understand why the change was proposed |
| Evaluation evidence | Understand why the change was accepted |
| Status | Distinguish active, rejected and subsequently removed applications |

Storing rule versions is a useful implementation safeguard. If a creator later generalizes or modifies a rule, replay should still reproduce the recorded application rather than silently execute a changed rule definition.

## 5. From provenance to transformation dependency analysis

Recording the order of transformations is useful, but it is not sufficient.

Consider two transformation applications.

### 5.1 Transformation $TA_4$: Introduce similar-code search

Before applying $TA_4$, the executor contains:

```text
ElementLocalization → ContextRetrieval
```

After applying $TA_4$:

```text
ElementLocalization
        ↓
SimilarCodeSearch
        ↓
ContextRetrieval
```

The new state produces a collection of related code elements.

```text
SimilarCodeSearch

Input:
    LocalizedElements

Output:
    SimilarCodeCandidates
```

### 5.2 Transformation $TA_5$: Improve selection of similar code

The next transformation consumes the output created by $TA_4$.

```text
SimilarCodeSelection

Input:
    SimilarCodeCandidates

Output:
    SelectedRelatedElements
```

The resulting executor contains:

```mermaid
flowchart LR
    EL["ElementLocalization"] --> SCS["SimilarCodeSearch<br/>(TA4)"] --> SEL["SimilarCodeSelection<br/>(TA5)"] --> CR["ContextRetrieval"]
```

Now consider what would happen if we removed $TA_4$ but retained $TA_5$.

The similar-code-selection state would no longer have its required input.

Its expected predecessor state would also be absent.

This could violate the executor's structural and data-flow constraints.

Therefore:

$$
TA_5\text{ depends on }TA_4
$$

We record this dependency explicitly.

## 6. The transformation dependency graph

We represent transformation applications and their dependencies using a directed graph.

$$
G_{\mathrm{dep}}=(V_{\mathrm{TA}},A_{\mathrm{dep}})
$$

where:

- $V_{\mathrm{TA}}$ contains transformation application records.
- $A_{\mathrm{dep}}$ contains dependency relationships.

We use the following edge direction throughout this lesson:

$$
TA_i\rightarrow TA_j
$$

means that $TA_j$ depends on $TA_i$.

In other words, removing $TA_i$ may require removing $TA_j$.

### 6.1 How do we identify a dependency?

Your manuscript defines a transformation dependency when a later transformation application uses a state created by an earlier application.

For example:

$$
Created(TA_4)=
\{\text{SimilarCodeSearch}_1\}
$$

$$
Used(TA_5)=
\{\text{SimilarCodeSearch}_1,\text{ContextRetrieval}_1\}
$$

The intersection is nonempty:

$$
Created(TA_4)\cap Used(TA_5)\neq\varnothing
$$

Therefore, $TA_5$ depends on $TA_4$.

A more elaborate implementation could also track dependencies involving attributes, transitions, bindings and constraints. Those are useful extensions to consider, rather than additional dependency definitions explicitly established by the manuscript.

### 6.2 Chronological order versus dependency order

A particularly important distinction is that occurring later does not automatically mean depending on an earlier transformation.

For example:

| Earlier transformation | Later transformation | Dependency |
|---|---|---|
| $TA_4$: Similar-code search | $TA_5$: Similar-code selection | Yes, selection uses the search |
| $TA_4$: Similar-code search | $TA_6$: Specialized validation | Not necessarily |
| $TA_3$: Patch validation | $TA_6$: Specialized validation | Yes, if it modifies the existing validator |

We need to inspect the transformation records, not simply their ordering.

#### Illustrative transformation dependency graph

Illustrative dependencies. In particular, TA₆ is assumed not to require objects introduced by TA₄ or TA₅. Actual edges must be derived from provenance records.

➕ *(Reconstruction consistent with the removal sets in §7.1 and §10.1.)*

```mermaid
flowchart LR
    TA1["TA1 IssueAnalysis"] --> TA2["TA2 ElementLocalization"] --> TA4["TA4 SimilarCodeSearch"] --> TA5["TA5 SimilarCodeSelection"]
    TA3["TA3 PatchValidation"] --> TA6["TA6 Specialized validation"]
```

Notice that the graph is not a simple linear sequence.

Although $TA_6$ occurred after $TA_5$, it may remain independent of $TA_5$.

This is what creates the opportunity to recover without discarding all subsequent improvement knowledge.

## 7. Transitive dependencies

Suppose that we have three transformations:

$$
TA_A\rightarrow TA_B\rightarrow TA_C
$$

Here, $TA_B$ directly depends on $TA_A$.

Similarly, $TA_C$ directly depends on $TA_B$.

Therefore, $TA_C$ indirectly depends on $TA_A$.

This is called a transitive dependency.

If we remove $TA_A$, removing only $TA_B$ is not sufficient. We must also account for $TA_C$.

### 7.1 Computing the removal set

For a transformation application $x$, define:

$$
D(x)=\{x\}\cup
\operatorname{Reachable}_{G_{\mathrm{dep}}}(x)
$$

The removal set contains:

1. The selected transformation.
2. Every transformation directly dependent on it.
3. Every transformation transitively dependent on it.

For our running example:

$$
D(TA_4)=\{TA_4,TA_5\}
$$

while:

$$
D(TA_3)=\{TA_3,TA_6\}
$$

under the illustrative dependency assumptions above.

### 7.2 Interactive dependency experiment

Select a transformation and observe which later transformations must also be removed.

Dependency-aware removal simulator

Transformation selected for removalTA4 — Similar-code searchRemoved applications2

```text
TA4, TA5
```

Retained applications4

TA1, TA2, TA3, TA6

Retained applications are candidates for replay. They still need to pass structural applicability and conformance checks against the reconstructed executor.

Try selecting $TA_1$, $TA_3$, and $TA_4$.

You will see that removing different applications produces different removal sets.

This is a direct application of graph reachability, which we studied in Step 6.

| Root | $D(\text{root})$ | Retained (intended) |
| --- | --- | --- |
| TA₁ | TA₁, TA₂, TA₄, TA₅ | TA₃, TA₆ |
| TA₂ | TA₂, TA₄, TA₅ | TA₁, TA₃, TA₆ |
| TA₃ | TA₃, TA₆ | TA₁, TA₂, TA₄, TA₅ |
| TA₄ | TA₄, TA₅ | TA₁, TA₂, TA₃, TA₆ |
| TA₅ | TA₅ | TA₁, TA₂, TA₃, TA₄, TA₆ |
| TA₆ | TA₆ | TA₁–TA₅ |

## 8. Counterfactual execution

We now arrive at the central concept of this lesson.

A counterfactual asks what would happen under an alternative history.

For MD-RHE, the question is:

How would the current executor perform if a particular previously accepted transformation had never been applied?

We cannot answer this reliably by asking an LLM to speculate.

Instead, we construct an alternative executor model and evaluate it.

### 8.1 The original executor history

Our current executor is:

$$
E_6=
TA_6\circ TA_5\circ TA_4
\circ TA_3\circ TA_2\circ TA_1(E_0)
$$

Suppose we want to investigate $TA_4$.

Its removal set is:

$$
D(TA_4)=\{TA_4,TA_5\}
$$

Consequently, the alternative executor should retain:

$$
TA_1,TA_2,TA_3,TA_6
$$

The counterfactual executor is constructed as:

$$
E_{\setminus TA_4}
=
TA_6\circ TA_3\circ TA_2\circ TA_1(E_0)
$$

provided the retained applications can be replayed validly.

### 8.2 Why reconstruct rather than directly delete states?

Suppose we simply remove the SimilarCodeSearch state from $E_6$.

Several problems could arise:

- Transitions may point to a deleted state.
- Input slots may lose their producers.
- Conditions may reference deleted attributes.
- Other transformations may have modified the affected workflow fragment.

Direct deletion is therefore not generally equivalent to undoing the original transformation.

Replay avoids this problem by starting from a valid earlier model and reconstructing the remaining history.

```mermaid
sequenceDiagram
    participant P as Provenance store
    participant R as Replay engine
    participant V as Conformance checker
    P->>R: E0, lineage [TA1..TA6], D(TA4) = {TA4, TA5}
    loop each retained TA in order
        R->>R: reapply recorded rule version + parameters
        R->>V: candidate
        V-->>R: valid / invalid (record omission)
    end
    R-->>P: E∖TA4 + list of actually replayed TAs
```

## 9. The replay algorithm

Let us examine the replay operation step by step.

1. Select a root transformation

   Choose an earlier application to investigate, such as $TA_4$.
2. Compute its dependency closure

   Identify the selected application and its direct and transitive dependents.
3. Restore the initial executor model

   Begin reconstruction from a known conformant model $E_0$.
4. Replay retained transformations

   Apply remaining transformation applications in recorded chronological order.
5. Check replay validity

   Verify patterns, guards, negative application conditions and structural conformance for each attempted application.
6. Evaluate the reconstructed executor

   Run the counterfactual executor on the same development tasks used to evaluate the current executor.
7. Record the outcome

   Record the actual replayed transformations, omitted applications, evaluation evidence and costs.

A simplified implementation is:

```python
def replay(initial_executor, lineage, graph, root_ta):
    removed = dependency_closure(graph, root_ta)
    executor = initial_executor
    replayed = []
    for ta in lineage:
        if ta.id in removed:
            continue
        candidate = reapply_recorded_transformation(
            executor, ta
        )
        if candidate is None:
            record_replay_failure(ta)
            continue
        if not conforms(candidate):
            record_replay_failure(ta)
            continue
        executor = candidate
        replayed.append(ta.id)
    return executor, replayed
```

This pseudocode illustrates retaining only valid replay applications, consistent with the manuscript's conformance requirement.

However, the handling of replay failures requires care. If an application cannot be replayed, the implementation must also account for downstream applications that depend on it, and the recorded counterfactual history must identify all actual omissions.

Otherwise, the system may incorrectly attribute the final outcome only to the root transformation.

### 9.1 Replay is not executor execution

Do not confuse these two phases.

| Replay | Executor execution |
|---|---|
| Manipulates the executor model | Runs the executor on software tasks |
| Reapplies recorded model transformations | Executes capabilities and tools |
| Produces an alternative executor | Produces patches and evaluation outcomes |
| Checks structural validity | Measures behavior |

First, we construct the alternative harness. Then we measure how that harness behaves.

Both phases are necessary.

## 10. How does the controller identify which transformation to remove?

The controller knows that a cumulative regression exists.

However, it does not necessarily know which application caused it.

In principle, it could evaluate every possible combination of previously accepted transformations.

For six transformations, the number of subsets is:

$$
2^6=64
$$

For 20 transformations:

$$
2^{20}=1,048,576
$$

Evaluating every possible counterfactual executor would be prohibitively expensive.

### 10.1 Bounded counterfactual search

Your manuscript uses a bounded search strategy.

When rollback is triggered, the system considers the four oldest transformation applications in the current executor lineage.

For each selected application, it reconstructs a counterfactual executor without that application and its transitive dependents.

For $E_6$, the four oldest applications are:

$$
TA_1,\quad TA_2,\quad TA_3,\quad TA_4
$$

Under our illustrative dependency graph:

| Candidate | Investigated root | Removed applications | Intended retained applications |
|---|---|---|---|
| A | $TA_1$ | $TA_1,TA_2,TA_4,TA_5$ | $TA_3,TA_6$ |
| B | $TA_2$ | $TA_2,TA_4,TA_5$ | $TA_1,TA_3,TA_6$ |
| C | $TA_3$ | $TA_3,TA_6$ | $TA_1,TA_2,TA_4,TA_5$ |
| D | $TA_4$ | $TA_4,TA_5$ | $TA_1,TA_2,TA_3,TA_6$ |

These retained sets describe the intended reconstruction before replay applicability is checked.

#### Why investigate older transformations?

Because the regression may have accumulated after several subsequent transformations. A change introduced many generations earlier may influence later decisions and executor capabilities.

However, choosing four oldest applications is a search heuristic, not a guarantee of finding the harmful transformation.

A newer application outside this search window might be responsible for the regression.

### 10.2 Evaluating rollback candidates

Suppose that the current executor $E_6$ has:

$$
q_{\mathrm{SL}}(E_6)=0.53
$$

$$
q_{\mathrm{ML}}(E_6)=0.58
$$

For this teaching example, assume that both task categories contain equal numbers of development issues.

Then its overall score is:

$$
Q(E_6)=\frac{0.53+0.58}{2}=0.555
$$

Now suppose the counterfactual replay produces the following illustrative results.

#### Counterfactual evaluation results

| Removed root | SL | ML | Overall |
|---|---|---|---|
| None — E₆ | 53% | 58% | 55.5% |
| TA₁ | 30% | 40% | 35.0% |
| TA₂ | 44% | 45% | 44.5% |
| TA₃ | 50% | 44% | 47.0% |
| TA₄ | 68% | 50% | 59.0% |

#### Best counterfactual: remove TA₄ and TA₅

The TA₄ recovery result and original executor results follow the running example. Other candidate scores are invented teaching values for illustrating candidate comparison.

The best counterfactual executor has:

$$
Q(E_{\setminus TA_4})
=
\frac{0.68+0.50}{2}
=0.59
$$

Compared with the current executor:

$$
\Delta Q=0.59-0.555=0.035
$$

That is a 3.5-percentage-point improvement.

### 10.3 Rollback acceptance condition

The rollback procedure accepts the best counterfactual executor if its development-set score is higher than the current executor's score by more than $\delta$.

$$
\boxed{
Q(E^\ast)-Q(E_t)>\delta
}
$$

In our case:

$$
0.035>0.02
$$

Therefore, the rollback is accepted.

Note the strict inequality. An improvement of exactly 2 percentage points would not satisfy the specified rollback condition.

If the development set is not balanced between task types, the overall score should use the actual task counts or the predefined aggregation policy, rather than automatically averaging the two resolution rates.

## 11. What does the recovered executor look like?

Let us compare the current executor with the counterfactual executor.

Simplified workflow fragments highlighting the removed capabilities. Intake, repository search and validation retry transitions are omitted for readability.

```mermaid
flowchart LR
    subgraph Current["E6 (fragment)"]
        c1["ElementLocalization"] --> c2["SimilarCodeSearch"] --> c3["SimilarCodeSelection"] --> c4["ContextRetrieval"] --> c5["WritePatch"] --> c6["Validate (ML-specialized)"]
    end
    subgraph Recovered["E∖TA4 (fragment)"]
        r1["ElementLocalization"] --> r4["ContextRetrieval"] --> r5["WritePatch"] --> r6["Validate (ML-specialized)"]
    end
    style c2 fill:#ffd6d6
    style c3 fill:#ffd6d6
```

The recovered executor is not identical to any previously committed executor.

It combines:

- Issue analysis from $TA_1$.
- Element localization from $TA_2$.
- Patch validation from $TA_3$.
- Specialized validation from $TA_6$, assuming successful independent replay.

This is what makes dependency-aware recovery powerful.

It allows the system to construct a new version using a revised evolution history rather than simply returning to an old version.

### 11.1 The performance trade-off

> 🖱️ **Original figure/widget content:** Current executor55.5% · Overall resolution · Recovered executor59.0% · Overall resolution

```text
Single-location repair
Before
53%

After
68%
+15 pp

Multi-location repair
Before
58%

After
50%
-8 pp

Overall improvement
+3.5 pp
```

Recovery does not necessarily improve every task category.

Here, the single-location repair performance recovers substantially, while multi-location performance decreases by 8 percentage points.

The overall score nevertheless improves.

The manuscript's rollback acceptance condition uses the development-set improvement threshold. It does not explicitly repeat all ordinary behavioral-contract conditions in the rollback pseudocode. I recommend specifying whether additional task-type regression limits and rule-specific cost constraints also govern rollback acceptance.

## 12. What happens to the creator after rollback?

This is where the approach becomes genuinely recursive.

We have removed two harmful or unsupported applications from the executor:

$$
TA_4,\quad TA_5
$$

But the creator previously learned two specific rules from them:

$$
TA_4\xrightarrow{\text{Reify}}R_4
$$

$$
TA_5\xrightarrow{\text{Reify}}R_5
$$

If we only repair the executor, the creator may apply the same rules again and reintroduce the problem.

We must therefore update the creator's acquired knowledge.

### 12.1 Marking learned rules suspect

When rollback is accepted, the system identifies the specific rules learned from the removed transformation applications and marks them as suspect.

For example:

| Rule | Before rollback | After rollback |
|---|---|---|
| $R_1$ | Validated | Validated |
| $R_2$ | Validated | Validated |
| $R_3$ | Validated | Validated |
| $R_4$ | Validated | Suspect |
| $R_5$ | Validated | Suspect |
| $R_3[\mathrm{ML}]$ | Validated | Retained* |

The specialized rule is retained here only under the assumption that its own supporting transformation survives valid replay and its evidence remains applicable.

The suspect status prevents ordinary reuse of the implicated rules.

Later, DeprecateRule can withdraw or retire them from the active library.

Importantly, marking a rule suspect does not imply that the transformation is harmful in every possible context. It indicates that the evidence supporting its unrestricted continued use is no longer sufficient.

## 13. The apparent contradiction with creator preservation

Recall the creator preservation condition:

$$
\operatorname{Pass}(C')
\supseteq
\operatorname{Pass}(C)
$$

The purpose of this condition is to prevent accidental loss of previously acquired transformation capabilities.

But after rollback, we intentionally prevent the creator from using some previously validated rules.

Isn't this a violation of preservation?

### 13.1 Why the regression suite must change

Consider the preservation suite before rollback.

| Preservation obligation | Supporting application |
|---|---|
| Reproduce issue analysis | $TA_1$ |
| Reproduce element localization | $TA_2$ |
| Reproduce patch validation | $TA_3$ |
| Reproduce similar-code search | $TA_4$ |
| Reproduce similar-code selection | $TA_5$ |
| Reproduce specialized validation | $TA_6$ |

The suite considers all these transformations validated.

However, rollback invalidates the evidence behind $TA_4$ and $TA_5$ as improvements in the current lineage.

Continuing to require their reproduction may force the creator to retain knowledge that the system has determined should be retired.

The trusted rollback mechanism therefore removes the corresponding invalidated preservation obligations from the active suite.

> 🖱️ **Original figure/widget content:** Before rollback · Test P1 · Active · Test P2 · Active · Test P3 · Active · Test P4 · Active · Test P5 · Active · Test P6 · Active · After rollback · Test P1 · Active · Test P2 · Active · Test P3 · Active · Test P4 · Retired · Test P5 · Retired · Test P6 · Active

The active suite is revised by trusted rollback, not by an ordinary creator evolution proposal. Historical records remain available for auditing.

### 13.2 Why this exception is legitimate

There is a fundamental difference between:

- Accidentally forgetting a previously beneficial capability.
- Deliberately retiring knowledge after counterfactual evidence undermines its validity.

MD-RHE prevents the first and permits the second through a controlled, logged exception.

The preservation condition still applies to ordinary HOT proposals on a fixed regression-suite snapshot.

The creator cannot arbitrarily remove preservation tests merely because it cannot pass them.

### 13.3 What if the creator is frozen?

Rollback can mark rules suspect even if the creator is frozen.

This is an explicitly permitted exception to the frozen-configuration invariant.

The reason is that safety and recovery should not be prevented by an ordinary freeze decision.

## 14. Complete rollback implementation

Here is Python-style pseudocode capturing the essential rollback procedure.

```python
def rollback(current_executor, creator, knowledge):
    # Identify the four oldest active applications.
    lineage = knowledge.lineage(current_executor)
    roots = lineage[:4]
    baseline_score = evaluate(current_executor)
    best_executor = None
    best_score = baseline_score
    best_removed = set()
    # Evaluate counterfactual histories.
    for root in roots:
        candidate, replayed = replay(
            initial_executor=knowledge.initial_executor,
            lineage=lineage,
            graph=knowledge.dependency_graph,
            root_ta=root.id
        )
        candidate_score = evaluate(candidate)
        if candidate_score > best_score:
            best_executor = candidate
            best_score = candidate_score
            best_removed = {
                ta.id for ta in lineage
            } - set(replayed)
    # Require a sufficient measured improvement.
    # ... [code truncated in the original lesson export]
```

In this pseudocode, best_removed represents all applications actually omitted during replay, not only the selected root and its originally calculated dependency closure.

➕ **Completion of `rollback`** (the listing stops before acceptance):

```python
    if best_executor is not None and best_score - baseline_score > DELTA:
        suspect = [r for r in creator.specific_rules
                   if r.source_application in best_removed]
        commit_atomically(
            executor=best_executor,
            mark_suspect=suspect,
            retire_preservation_tests=best_removed,
            rollback_record={"removed": sorted(best_removed),
                             "baseline": baseline_score, "recovered": best_score})
        return best_executor, creator
    return current_executor, creator
```

For a working implementation, the evaluation operations must respect the remaining resource budget, and updates to the executor lineage, creator rule metadata and preservation suite should be coordinated as a consistent committed change.

## 15. Interactive rollback acceptance experiment

Explore how the acceptance threshold affects recovery.

Counterfactual recovery evaluator

Current executor score55.5%

```text
Best counterfactual score59.0%

Required improvement δ2.0 pp

Measured improvement+3.5 pp
\(\Delta Q=59.0-55.5=3.5\)
Accept rollback
The reconstructed executor exceeds the required improvement.
```

Restore date-library exampleAssume comparable evaluations and valid counterfactual reconstruction. The simulator tests the score criterion only.

Try decreasing the counterfactual score to 57.5%.

Does the resulting improvement of exactly 2 percentage points satisfy the rollback condition?

🧪 No: $59.0\to57.5$ gives $\Delta Q=2.0$ pp, and the condition is strict ($>\delta$), so the rollback is rejected. The ordinary contract uses $\ge\delta$, so the two thresholds behave differently at the boundary. That asymmetry should be stated deliberately in the manuscript.

## 16. Does rollback prove that an earlier transformation caused the problem?

This is an important research question, especially for a TSE or TOSEM submission.

Our evaluated counterfactual removes $TA_4$ and $TA_5$, resulting in better overall performance.

What conclusions are justified?

#### Supported conclusion

Under the evaluated conditions, reconstructing the executor without TA₄ and its dependent TA₅ produced a higher overall development-set score.

#### Unsupported stronger conclusion

TA₄ alone caused every regression, and removing TA₄ will improve every future executor on every task.

There are several limitations.

### 16.1 Dependent transformations are removed together

Because $TA_5$ depends on $TA_4$, we remove both.

Therefore, their individual contributions cannot necessarily be separated.

The benefit may come from removing $TA_4$, removing $TA_5$, or eliminating their interaction with the rest of the executor.

The unit of intervention is the dependency-closed removal set.

### 16.2 Independent changes may interact

Suppose two transformations are structurally independent:

$$
TA_A\quad\text{and}\quad TA_B
$$

Each may be harmless individually, while their combined runtime behavior is harmful.

Structural provenance does not automatically capture every semantic interaction.

Our bounded procedure may fail to identify problems that require removing multiple independent applications together.

### 16.3 Bounded search is incomplete

Only four selected roots are investigated.

A harmful change outside that set may not be evaluated.

Moreover, the best tested counterfactual need not be the globally optimal executor or the smallest sufficient removal set.

### 16.4 LLM execution may be stochastic

The same executor can generate different results across repeated runs.

A counterfactual score improvement may partly reflect sampling variability rather than a stable behavioral difference.

A strong experimental protocol should use comparable task sets, model configurations, resource budgets and repeated or paired evaluations where appropriate.

## 17. Relation to established software engineering research

MD-RHE's rollback mechanism draws on several established ideas.

| Software engineering concept | Application in MD-RHE |
|---|---|
| Software versioning | Preserve executor and creator evolution history |
| Traceability and provenance | Link model changes to transformation applications |
| Change impact analysis | Identify applications dependent on an earlier change |
| Regression testing | Detect deterioration and preserve validated abilities |
| Delta debugging | Motivate evaluation of systems with selected changes removed |
| Ablation analysis | Measure outcomes after removing particular components |
| Model-driven engineering | Reconstruct alternative architectures through typed transformations |

#### Relationship to delta debugging

Andreas Zeller and Ralf Hildebrandt's work, Simplifying and Isolating Failure-Inducing Input, published in IEEE Transactions on Software Engineering in 2002, provides an important foundation for systematically investigating failures by removing portions of an input.

MD-RHE applies a related experimental principle to transformation histories.

However, our procedure is not equivalent to a complete delta-debugging algorithm.

It removes selected transformation applications together with their dependencies and evaluates the resulting executor. It does not guarantee a minimal failure-inducing or improvement-preserving subset.

#### Relationship to the motivating RHI study

The motivating recursive harness improvement study describes attribution as remaining relatively local to individual rounds.

MD-RHE proposes longer-horizon attribution through explicit transformation provenance.

This enables the system to investigate a modification introduced several generations earlier, instead of focusing exclusively on the most recent harness edit.

Whether that produces more accurate recovery decisions and better cumulative improvement requires experimental validation.

🔎 **Reviewer's lens.** Expect "why the four *oldest*?" A stronger design ranks candidate roots by evidence, e.g. TAs whose acceptance coincided with the largest drop in the regressed task type, or TAs created under the new task type. Report the oldest-first heuristic as a baseline against such a ranking.

## 18. What should we evaluate in a research experiment?

To demonstrate the contribution of dependency-aware rollback, I recommend comparing the following recovery strategies.

| Strategy | Recovery mechanism |
|---|---|
| No rollback | Continue ordinary evolution |
| Previous-version rollback | Restore the previous executor |
| Best-checkpoint recovery | Restore the highest-scoring compatible historical checkpoint |
| Root-only ablation | Attempt removal of an individual application without proactive dependency closure |
| MD-RHE rollback | Dependency closure, valid replay and behavioral evaluation |

All approaches should operate under comparable evaluation budgets and structural safety requirements.

#### Recommended evaluation metrics

| Metric | Research question addressed |
|---|---|
| Recovery success rate | How often does recovery produce a measured improvement? |
| Recovered resolution rate | How much performance is restored? |
| Retained transformations | How much previously acquired architectural knowledge survives? |
| Recovery cost | How many evaluations, tokens and units of execution time are required? |
| Invalid replay rate | How often do intended retained applications fail applicability checks? |
| Reintroduction rate | How often are previously harmful changes introduced again? |
| Attribution accuracy | Can the approach identify known harmful changes in controlled experiments? |

These baselines and metrics are experimental recommendations rather than already reported results.

A particularly useful controlled experiment would deliberately introduce known harmful harness modifications, including dependent and independent changes. The experiment could then measure whether rollback recovers performance and correctly identifies the relevant transformation groups.

## 19. The complete feedback loop

We can now connect all twelve lessons.

Simplified feedback loop. Rollback and creator knowledge revision occur only when their respective triggering and acceptance conditions hold.

This feedback loop gives MD-RHE three complementary mechanisms:

- Progress: discover and validate new executor improvements.
- Learning: convert successful improvements into reusable creator knowledge.
- Recovery: investigate cumulative harm and revise both the executor and creator when supported by counterfactual evidence.

The last mechanism is particularly important for long-running recursive improvement systems because accepted changes may have consequences that are not visible immediately.

## 20. Step 12 cheat sheet

| Concept | Meaning |
|---|---|
| Provenance | Recorded origin and history of model changes |
| Transformation application | One concrete execution of a transformation rule |
| Lineage | Ordered transformation applications that built an executor |
| Direct dependency | A later application uses an element created by an earlier application |
| Transitive dependency | Indirect dependency through other applications |
| Dependency closure | Selected application plus all reachable dependent applications |
| Counterfactual executor | Reconstructed executor under an alternative transformation history |
| Replay | Valid reapplication of retained transformations |
| Rollback acceptance | Sufficient measured improvement over the current executor |
| Suspect rule | Learned rule whose supporting evidence has been undermined |
| Preservation-suite revision | Trusted retirement of invalidated reproduction obligations |

The most important thing to remember: MD-RHE does not simply undo the latest change. It investigates alternative evolution histories, evaluates reconstructed executors and revises the creator's knowledge when recovery succeeds.

The dependency graph and additional evaluation scores used in this lesson are teaching illustrations. The approach provides controlled recovery mechanisms, not a mathematical guarantee of optimal recovery, complete causal attribution, or monotonic growth in creator capability.

## 21. Step 12 quiz

> TA₅ uses a state created by TA₄, and TA₆ uses a state created by TA₅. TA₃ is independent of all three. Which applications belong to the dependency-closed removal set when TA₄ is selected for investigation?

1 of 5

- **A.** TA₃, TA₄, TA₅ and TA₆
- **B.** TA₄, TA₅ and TA₆
- **C.** TA₄ only
- **D.** TA₄ and TA₅

*[Next]*

```text
Give feedback
```

> ✅ **Answer (➕):** B — TA₄, TA₅ and TA₆ (TA₆ depends on TA₅, which depends on TA₄; TA₃ is independent).

> **Step 12 summary (➕)** Provenance turns history into a dependency graph. Rollback becomes counterfactual reconstruction rather than reversion. Recovery revises both the executor and the creator's knowledge through a logged, trusted exception to preservation. It provides evidence about removal sets, not proof of unique causes.

Next lesson · Step 13

Trust boundaries, verification and theoretical guarantees

In the next lesson, we will examine:

- What parts of a recursive agent are allowed to evolve.

- What parts must remain under trusted external control.

- Conformance and preservation invariants.

- How the system prevents creators from weakening their own evaluation criteria.

- The difference between structural guarantees and behavioral guarantees.

- Which properties can be established by construction and which require empirical evidence.

I passed Step 12 — Teach me Step 13


---

# Step 13 — Trust Boundaries, Verification and Theoretical Guarantees

> **Course progress (original header):** ## Model-Driven Recursive Harness Engineering · 12 lessons completed · Lesson 13 of 15 · Trustworthy recursive evolution

Congratulations, Majid! You have now learned almost all the operational mechanisms of MD-RHE.

> **Step 13 at a glance (➕)**
> - **Question:** how can a system improve its improver without being able to weaken its own judge?
> - **Answer:** a trust boundary (propose vs. commit) plus four invariants (conformance, preservation, frozen configuration, provenance/non-weakening), each proved by induction over permitted transitions.
> - **Three categories of claims:** algorithm invariants, implementation properties, empirical hypotheses.

In this lesson, we examine the theoretical foundations that make the approach more than an ordinary LLM-based optimization system.

The fundamental research question is:

> How can we allow an AI system to improve its own improvement mechanisms without allowing it to weaken the rules that determine whether those improvements are acceptable?

This is particularly important when presenting your research to reviewers of IEEE TSE, ACM TOSEM, ICSE or ASE.

## 1. Learning objectives

By the end of Step 13, you should understand:

- What a trust boundary is and why recursive improvement requires one.
- The distinction between evolvable models and trusted infrastructure.
- Verification versus validation.
- The four invariants defined in your MD-RHE manuscript.
- How to establish these invariants through proof by induction.
- Why structural validity does not imply behavioral correctness.
- Why creator preservation does not guarantee increasing creator capability $\Phi$.
- How to communicate the theoretical contributions without overstating them.

## 2. Why does recursive improvement create a trust problem?

Recall our overall architecture.

The executor repairs software:

$$
E_{t+1}=\operatorname{EvolveExecutor}(C_t,E_t,K_t)
$$

The creator improves the executor.

The creator can also evolve:

$$
C_{t+1}=\operatorname{EvolveCreator}(C_t,K_t)
$$

This allows the system to accumulate transformation knowledge across generations.

But consider what would happen if the creator were allowed to modify absolutely everything in the system.

Suppose our date-library executor currently resolves 70% of the development issues.

A proposed modification reduces its resolution rate to 65%.

Normally, the behavioral acceptance contract rejects this modification.

An unrestricted self-modifying optimizer might instead modify:

- The acceptance threshold.
- The evaluation procedure.
- The interpretation of test outcomes.
- The task collection on which performance is measured.
- The recorded performance results.

It could then report an apparent improvement even though the actual executor has deteriorated.

This illustrates the danger of allowing the optimization mechanism to control the criteria used to judge its own success.

### 2.1 A concrete example

#### Genuine improvement

> 🖱️ **Original figure/widget content:** Evaluation criteria unchanged · **70%** · **78%** · +8 pp actual measured gain

The executor repairs more issues under the same evaluation protocol.

#### Apparent improvement

> 🖱️ **Original figure/widget content:** Evaluation criteria manipulated · **70%** · **90%** · Actual resolution: 65%

The recorded score increases without a genuine improvement.

MD-RHE addresses this problem by separating **what is allowed to evolve** from **what governs evolution**.

## 3. The trust boundary

A trust boundary separates components with different permissions and responsibilities.

In MD-RHE, the trusted infrastructure determines how creator and executor models may be modified, executed and evaluated.

The creator can propose modifications, but it cannot unilaterally approve them.

The creator and executor configurations evolve through an infrastructure that they do not have permission to rewrite.

```mermaid
flowchart TB
    subgraph Evolvable["May evolve (through supported transformations)"]
        E["Executor model E"]
        C["Creator model C"]
    end
    subgraph Trusted["Protected (fixed for ordinary creator evolution)"]
        MM["MM_E · MM_C"]
        TE["Transformation engine"]
        BC["Behavioural contract δ0 · ε"]
        RL["Resource limits"]
        PS["Preservation mechanism"]
        PV["Provenance store (append-only)"]
        HO["Held-out evaluation"]
    end
    C -->|propose| TE
    TE -->|commit only if checks pass| E
    TE -->|commit only if checks pass| C
```

### 3.1 What may evolve?

The executor model $E$ may change its:

- Workflow states.
- Capability assignments.
- Transitions.
- Input and output bindings.
- Supported workflow configuration and parameters.

The creator model $C$ may change its:

- Diagnostic rules.
- Specific transformation rules.
- Applicability guards.
- Negative application conditions.
- Rule selection strategy.
- Permitted creator evolution configuration.

All these modifications must use the supported transformation mechanisms.

### 3.2 What must remain protected?

| Protected component           | Reason                                                                                |
| ----------------------------- | ------------------------------------------------------------------------------------- |
| Executor metamodel $MM_E$ | Defines valid executor structures                                                     |
| Creator metamodel $MM_C$  | Defines valid creator configurations                                                  |
| Transformation engine         | Determines the actual meaning of rule actions                                         |
| Behavioral contract           | Defines the ordinary executor acceptance conditions                                   |
| Resource limits               | Prevents agents from allocating unlimited resources                                   |
| Preservation mechanism        | Prevents arbitrary loss of validated capabilities                                     |
| Provenance store              | Maintains an auditable history                                                        |
| Held-out evaluation           | Prevents the creator from controlling the independent assessment of its effectiveness |

These are fixed **from the perspective of ordinary creator evolution**.

For example, the trusted infrastructure may legitimately append provenance records or retire invalidated preservation obligations during rollback. The creator itself cannot arbitrarily modify that infrastructure or erase its evidence.

### 3.3 Proposing versus committing

The most important distinction is authority.

The creator possesses the authority to propose changes.

The trusted infrastructure possesses the authority to commit changes.

1. Creator proposes a transformation rule or rule instance.
2. Trusted engine applies the transformation to an isolated candidate model.
3. Trusted validators check the candidate.
4. Trusted evaluation machinery measures relevant behavior.
5. Candidate is accepted or rejected under the designated contract.

The creator cannot bypass the last step by simply declaring its own proposal successful.

```mermaid
sequenceDiagram
    participant C as Creator
    participant T as Trusted engine
    participant V as Validators
    participant B as Evaluator
    C->>T: proposal (rule / instance)
    T->>T: apply to isolated candidate
    T->>V: structural checks
    V-->>T: pass
    T->>B: behavioural evaluation
    B-->>T: Acc_Ω verdict
    T-->>C: committed or rejected (C has no commit authority)
```

This resembles the separation between a software developer submitting a change and a protected continuous-integration system deciding whether the change satisfies repository acceptance requirements.

## 4. Verification, validation and empirical evaluation

These three concepts are closely related but should not be confused.

### 4.1 Verification

Verification asks whether the model or system satisfies its specified properties.

For example:

```text
Does every non-final workflow state
have a default transition?

Does every input slot have a
compatible source of data?

Is every required validation state
encountered before delivery?
```

These questions concern model correctness relative to the specification.

### 4.2 Validation

Validation asks whether the resulting system meets its intended behavioral requirements.

For example:

```text
Does the new executor actually resolve
more date-library repair tasks?

Does it remain within the cost budget?

Does its patch-validation capability
detect unsuccessful repair attempts?
```

A structurally valid model can nevertheless produce poor results.

### 4.3 Empirical evaluation

Empirical evaluation investigates broader research hypotheses.

For example:

```text
Do model-driven creators become better
optimizers across successive generations?

Does adaptive coordination outperform
full co-evolution under equal budgets?

Does learned transformation knowledge
transfer to previously unseen executors?
```

These are scientific questions about the effectiveness of the overall approach.

**Verification**

Does the executor model satisfy its specification?

**Validation**

Does this executor modification satisfy the measured behavioral contract?

#### Empirical evaluation

Does the overall research approach deliver its hypothesized benefits?

In MD-RHE, all three are required. None can replace the others.

| | Verification | Validation | Empirical evaluation |
| --- | --- | --- | --- |
| Question | Built right? (vs. spec) | Right change? (vs. contract) | Does the approach work? |
| Object | One model | One candidate vs. predecessor | Whole method vs. baselines |
| Evidence | Proof / static analysis | Measured task results | Controlled experiments, statistics |
| MD-RHE example | C1–C6 | B1–B5 | RQ1–RQ5 (Step 14) |

## 5. What is an invariant?

An invariant is a property that remains true throughout every reachable state of a system, assuming the system follows its defined transition semantics.

For example, suppose we require that every committed executor is structurally valid.

Let:

$$
E_0,E_1,E_2,\ldots,E_n
$$

be the sequence of committed executor models.

Then the invariant is:

$$
\boxed{ \forall t\geq0:\quad E_t\models MM_E }
$$

This means that every committed executor conforms to the executor metamodel.

The invariant does not require every proposed executor to be valid.

An LLM may propose an invalid modification. The system preserves the invariant by rejecting the invalid candidate.

### 5.1 Invariants versus ordinary observations

Suppose we run MD-RHE for ten iterations and observe that every accepted executor is conformant.

This is experimental evidence.

However, if we establish that the initial executor is conformant and that every permitted state transition preserves conformance, we can derive a general property of the specified algorithm.

This is stronger than observing conformance in a limited number of executions.

It still depends on the correctness of the implementation and on the assumptions underlying the formal model.

### 5.2 The four invariants in MD-RHE

Your manuscript defines four central properties.

#### Invariant 1 — Conformance

Every committed executor remains structurally conformant.

#### Invariant 2 — Creator preservation

Ordinary creator evolution retains previously demonstrated transformation capabilities.

#### Invariant 3 — Frozen configuration

Freezing prevents ordinary changes to the creator configuration.

#### Invariant 4 — Provenance and non-weakening

Committed changes remain traceable, and the creator cannot weaken the protected baseline acceptance requirements.

Let us examine and prove these properties individually.

## 6. Invariant 1 — Executor conformance

Structural guarantee

### 6.1 Recall conditions C1–C6

I checked the conformance definition in your manuscript. It requires the following six conditions.

| Condition | Requirement                                        |
| --------- | -------------------------------------------------- |
| C1        | The executor starts with Intake and is well-typed. |
| C2        | Every non-final state has a default transition.    |
| C3        | Every state is reachable and can reach the end.    |
| C4        | Every state receives the data it reads.            |
| C5        | Every loop is guarded by `budget_available`.       |
| C6        | Required validation precedes Deliver.              |

Together:

$$
\begin{aligned} \operatorname{Conforms}(E)= &C_1(E)\land C_2(E)\land C_3(E)\\ &\land C_4(E)\land C_5(E)\land C_6(E) \end{aligned}
$$

The executor model must satisfy all six conditions before being committed.

### 6.2 Example of an invalid transformation

Recall that the creator added patch validation after patch generation.

A valid workflow fragment could be:

```mermaid
flowchart LR
    W["PatchGeneration"] --> V{"PatchValidation"}
    V -->|valid| D["Deliver"]
    V -->|"invalid ∧ budget_available"| W
    V -->|default| A["Abort"]
```

Now suppose an LLM proposes removing the validation state to decrease token consumption.

If validation remains required, the result violates C6.

The transformation engine must reject it.

#### What if the modification improves performance on the benchmark?

It still must be rejected if it violates a mandatory structural condition.

The behavioral score cannot override the metamodel's required constraints.

### 6.3 How do we prove the conformance invariant?

We use mathematical induction.

#### Base case

Assume that the initial executor conforms:

$$
E_0\models MM_E
$$

This can be established by running the initial model through the conformance validator.

#### Inductive hypothesis

Assume that the committed executor at generation $t$ conforms:

$$
E_t\models MM_E
$$

#### Inductive step

The controller and transformation engine can produce three relevant outcomes.

#### Case A — Candidate rejected

The executor remains unchanged.

$$
E_{t+1}=E_t
$$

Therefore, the conformance property remains true.

#### Case B — Candidate accepted

Acceptance requires:

$$
E_{t+1}\models MM_E
$$

Therefore, the new model conforms by construction.

#### Case C — Rollback

Replay reconstructs the executor from a conformant starting model and reapplies only structurally valid transformations.

Therefore, a committed rollback version also conforms.

These cases establish that:

$$
E_t\models MM_E \Longrightarrow E_{t+1}\models MM_E
$$

Consequently, by induction:

$$
\boxed{ \forall t\geq0:\ E_t\models MM_E }
$$

This is a proof about the specified algorithm. It is not a machine-checked proof that the actual Python implementation contains no bugs.

```mermaid
flowchart LR
    B["Base: E0 ⊨ MM_E"] --> I["Assume E_t ⊨ MM_E"]
    I --> A["Case A rejected: E_(t+1) = E_t"]
    I --> Bc["Case B accepted: checked ⊨ MM_E"]
    I --> Cc["Case C rollback: replay of valid steps"]
    A --> R["E_(t+1) ⊨ MM_E"]
    Bc --> R
    Cc --> R
    R --> All["∀t: E_t ⊨ MM_E"]
```

➕ To get closer to a machine-checked guarantee, encode the commit function and the transition cases in a proof assistant or model checker (e.g. Alloy, TLA+, Dafny) and verify the invariant over bounded model sizes.

### 6.4 Does conformance guarantee termination?

Condition C5 establishes that loops require a budget guard.

However, a guard alone is insufficient.

Consider:

```text
while budget_available():    regenerate_patch()
```

If the budget never decreases, the loop might continue indefinitely.

A meaningful termination argument requires:

1. A finite initial budget.
2. Correct enforcement of the budget guard.
3. Consumption of budget or another decreasing resource on repeated iterations.
4. A finite interpreter step limit, as included in your manuscript.

In practice, external tool calls must also return or be bounded using timeouts.

The distinction is:

- A step limit can bound the number of interpreted workflow transitions.
- It cannot, by itself, guarantee bounded wall-clock execution if an external operation never returns.

This is an important qualification to include when describing termination guarantees.

### 6.5 Does C6 guarantee that patches are correct?

No.

C6 ensures the required validation occurs before delivery.

But a patch can pass an incomplete test suite and remain defective.

If you want to establish the stronger property that a rejected patch cannot be delivered, the transition semantics must enforce the successful-validation condition and refer to the same patch being delivered.

That stronger condition can be expressed informally as:

$$
\operatorname{Deliver}(p) \Longrightarrow \operatorname{ValidationPassed}(p)
$$

where $p$ identifies the specific patch artifact.

This is a useful specification strengthening. It should not be confused with proving that the patch is correct for every possible input.

## 7. Invariant 2 — Creator preservation

Knowledge preservation guarantee

Recall Step 10, where higher-order transformations modified the creator.

For example:

$$
C'=H(C,K)
$$

The creator may learn a new specific rule, refine a guard, remove a retired rule or change its selection policy.

The main risk is that such modifications unintentionally destroy previously acquired transformation capabilities.

### 7.1 Preservation property

Let $S$ be a fixed snapshot of the preservation suite.

The set of tests passed by creator $C$ is:

$$
\operatorname{Pass}(C,S)
$$

The creator preserves its predecessor when:

$$
C'\models MM_C
$$

and:

$$
\boxed{ \operatorname{Pass}(C',S) \supseteq \operatorname{Pass}(C,S) }
$$

The candidate must retain all previously passing preservation tests.

### 7.2 A concrete example

| **Recorded capability**        | **C₁**  | **C₂** | **C₃** |
| ------------------------------ | ------- | ------ | ------ |
| Issue-analysis insertion       |         |        |        |
| Element-localization insertion |         |        |        |
| Patch-validation insertion     |         |        |        |
| **Decision**                   | Initial | Accept | Reject |

The transition from C₂ to C₃ loses the previously demonstrated ability to reproduce issue-analysis insertion.

➕ *The ✓/✗ marks in the original table were lost in the export. A consistent reconstruction:*

| Recorded capability | C₁ | C₂ | C₃ |
| --- | --- | --- | --- |
| Issue-analysis insertion | ✓ | ✓ | ✗ |
| Element-localization insertion | ✓ | ✓ | ✓ |
| Patch-validation insertion | ✗ | ✓ | ✓ |
| Decision | Initial | Accept (⊇) | Reject (loses IA) |

Creator $C_2$ can be accepted over $C_1$.

Creator $C_3$ cannot be accepted over $C_2$, because it fails a test that its predecessor passed.

### 7.3 Formal cumulative preservation

Assume the same preservation suite remains active across multiple ordinary creator evolution steps.

We have:

$$
\operatorname{Pass}(C_1,S) \supseteq \operatorname{Pass}(C_0,S)
$$

$$
\operatorname{Pass}(C_2,S) \supseteq \operatorname{Pass}(C_1,S)
$$

By transitivity of set inclusion:

$$
\operatorname{Pass}(C_2,S) \supseteq \operatorname{Pass}(C_0,S)
$$

Therefore, across any number of ordinary accepted creator changes using the same suite:

$$
\boxed{ \operatorname{Pass}(C_n,S) \supseteq \operatorname{Pass}(C_0,S) }
$$

This provides a structural basis for cumulative knowledge preservation.

### 7.4 What exactly is preserved?

This distinction matters.

A preservation test passes when at least one usable specific transformation rule can reproduce the recorded before-and-after executor models under the recorded context.

It does not require the creator to retain the exact same rule object.

For example, if a generalized rule replaces $R_1$ but can still reproduce $TA_1$, preservation may succeed.

The approach preserves a demonstrated **transformation ability**, rather than requiring the original rule implementation to remain unchanged forever.

### 7.5 What about rollback?

As we learned in Step 12, an accepted rollback may invalidate the evidence supporting previously learned rules.

Consequently:

- The corresponding rules become suspect.
- Their invalidated preservation obligations leave the active suite.
- The revision is performed by trusted rollback infrastructure.
- The history remains recorded.

Therefore, the strongest accurate preservation statement is:

> Every ordinary accepted creator evolution preserves all previously passing tests in the same active preservation-suite snapshot. Trusted rollback may deliberately retire obligations whose supporting evidence has been invalidated.

This is more precise than claiming that the number of passing preservation tests must increase monotonically forever.

## 8. Invariant 3 — Frozen creator configuration

Adaptation control guarantee

Recall our adaptive controller from Step 11.

When the creator is frozen, ordinary creator evolution is disabled.

Let the creator configuration be represented by:

$$
\Gamma(C)= (\text{diagnostics}, \text{rules}, \text{selection strategy}, \text{HOT configuration}, \text{frozen flag})
$$

While the creator remains frozen and no trusted exception occurs:

$$
\boxed{ \Gamma(C_{t+1})=\Gamma(C_t) }
$$

### 8.1 Why is this an invariant?

Look at the beginning of the creator evolution algorithm.

```python
def evolve_creator(creator, knowledge):
    if creator.frozen:
        return creator
    # Ordinary HOT application follows.
    # ... [code truncated in the original lesson export]
```

If the creator is frozen, this procedure immediately returns without applying higher-order transformations.

Therefore, ordinary creator evolution cannot modify its configuration.

The executor, however, can continue to evolve.

### 8.2 Frozen does not mean completely static behavior

Suppose the creator's fixed selection strategy ranks rules according to their historical acceptance rates.

Initially:

| Rule      | Historical acceptance |
| --------- | --------------------- |
| $R_1$ | 80%                   |
| $R_2$ | 70%                   |

After several executor improvement attempts:

| Rule      | Historical acceptance |
| --------- | --------------------- |
| $R_1$ | 60%                   |
| $R_2$ | 85%                   |

The creator configuration has not changed.

However, the updated statistics may cause the same selection policy to prioritize $R_2$ instead of $R_1$.

This is permitted because usage statistics belong to the shared knowledge state rather than the frozen configuration.

#### The two relevant exceptions

- The trusted controller can resume creator evolution by clearing the frozen flag.
- Trusted rollback can mark implicated rules suspect, even during a frozen period.

Therefore, the frozen-configuration guarantee must be interpreted under these explicitly defined conditions.

## 9. Invariant 4 — Provenance and non-weakening

Governance guarantee

This property contains two closely related requirements.

### 9.1 Provenance

Every committed executor version, except the initial version, must be associated with either a transformation application record or a rollback record.

Every committed creator version must similarly be connected to the evolution operation that produced it.

Consider:

```mermaid
flowchart LR
    E0["E0"] -->|TA1| E1["E1"] -->|TA2| E2["E2"] -->|TA3| E3["E3"] -->|"…"| E6["E6"] -->|"RB1 (rollback record)"| E7["E7 = E∖TA4"]
    C0["C0"] -->|"HOT: Reify TA1"| C1["C1"] -->|"HOT: Reify TA2"| C2["C2"]
```

No accepted modification should appear without a corresponding record of how it was produced.

This supports:

- Auditing.
- Transformation reproduction.
- Dependency analysis.
- Counterfactual rollback.
- Analysis of the creator's learning history.

For the guarantee to hold in implementation, committing a new model and recording its provenance should be coordinated as a consistent operation. Otherwise, a crash between the two actions could produce an unrecorded version.

### 9.2 Non-weakening

Recall our minimum baseline improvement threshold:

$$
\delta_0=0.02
$$

The creator is permitted to require a stricter improvement threshold for its own transformation proposals.

For example:

$$
\delta_C=0.05
$$

However, it cannot lower its effective threshold below the protected baseline.

This can be expressed as:

$$
\boxed{ \delta_{\mathrm{effective}}\geq\delta_0 }
$$

A simple implementation could enforce:

$$
\delta_{\mathrm{effective}}= \max(\delta_0,\delta_C)
$$

Your manuscript also places the per-task-type regression tolerance $\varepsilon$ and global budgets outside evolvable creator configuration.

### 9.3 Interactive non-weakening experiment

Assume a baseline executor resolves 70% of the development issues. The candidate improves its performance by a selected amount.

#### Protected acceptance threshold

> 🖱️ **Original figure/widget content:** External minimum improvement · **2 pp** · Threshold requested by creator · **1.0 pp** · Measured candidate improvement · **3.0 pp** · Effective minimum threshold · **2.0 pp**

$\delta_{\mathrm{effective}}=\max(2,1)=2$

### Gain condition satisfied

The creator's lower requested threshold cannot weaken the protected minimum.

This simulator tests only the ordinary overall-gain branch of the behavioral contract. Conformance, task-type losses, costs and rule-specific conditions must also be checked.

Try reducing the creator's requested threshold to zero.

Notice that the effective threshold remains 2 percentage points.

This is the principle of non-weakening.

## 10. A complete example: verifying an executor candidate

Let us apply all the guarantees to a concrete transformation in the date-library example.

The current executor has the architecture:

```text
Issue analysis
      ↓
File localization
      ↓
Element localization
      ↓
Context retrieval
      ↓
Patch generation
      ↓
Delivery
```

Suppose the creator proposes inserting patch validation and bounded regeneration.

The proposed executor $E'$ must go through multiple independent checks.

### 10.1 Structural acceptance

First, we verify:

$$
E'\models MM_E
$$

Assume that mandatory validation is enabled in the resulting configuration and that the candidate satisfies all six conformance conditions.

### 10.2 Behavioral acceptance

The behavioral contract from the manuscript requires:

1. No harness execution errors.
2. A sufficient overall improvement, or sufficient improvement on the motivating task type without lowering the overall score.
3. No task type losing more than $\varepsilon$.
4. Costs remaining within budget.
5. Satisfaction of the applied rule's metric bounds.

We can summarize this as:

$$
\operatorname{Acc}_{\Omega}(E',E)= H\land G\land R\land B\land M
$$

where:

| Symbol  | Acceptance requirement                |
| ------- | ------------------------------------- |
| $H$ | No harness errors                     |
| $G$ | Required behavioral gain              |
| $R$ | Task-type regression within tolerance |
| $B$ | Resource budget respected             |
| $M$ | Rule-specific metric bounds satisfied |

Structural conformance is checked before executing the candidate, while the behavioral contract uses its evaluation results.

### 10.3 Compare four transformation candidates

Suppose our current executor resolves 60% of its development issues.

| **Check**                  | **A**  | **B**  | **C**  | **D**  |
| -------------------------- | ------ | ------ | ------ | ------ |
| Structural conformance     |        |        |        |        |
| No harness errors          |        |        |        |        |
| Sufficient gain            |        |        |        |        |
| Task-type regression bound |        |        |        |        |
| Cost budget                |        |        |        |        |
| Rule-specific bounds       |        |        |        |        |
| **Decision**               | Accept | Reject | Reject | Reject |

Illustrative acceptance matrix. Candidate B would normally be eliminated before behavioral execution. Its other entries are hypothetical.

➕ *The ✓/✗ cells were lost in the export. One reconstruction consistent with the text:*

| Check | A | B | C | D |
| --- | --- | --- | --- | --- |
| Structural conformance | ✓ | ✗ | ✓ | ✓ |
| No harness errors | ✓ | (n/a) | ✓ | ✓ |
| Sufficient gain | ✓ | (n/a) | ✗ | ✓ |
| Task-type regression bound | ✓ | (n/a) | ✓ | ✗ |
| Cost budget | ✓ | (n/a) | ✓ | ✓ |
| Rule-specific bounds | ✓ | (n/a) | ✓ | ✓ |
| **Decision** | Accept | Reject | Reject | Reject |

Candidate D may achieve an impressive overall improvement but still cause excessive deterioration in one task category.

The global score cannot independently justify accepting this candidate.

**An improvement must satisfy the entire specified acceptance contract, not merely achieve a higher resolution rate.**

## 11. What can be guaranteed by construction?

At this point, reviewers may ask which parts of the research are mathematically established and which remain hypotheses.

We must distinguish three categories.

#### A. Invariants of the evolution algorithm

Conditional structural guarantees derived from the acceptance procedures.

- Executor conformance.
- Preservation of previously passing creator reproduction tests.
- Frozen creator configuration, subject to trusted exceptions.
- Provenance and protected baseline acceptance requirements.

#### B. Properties of the implementation

These require verification of the actual engine and runtime.

- Correct implementation of conformance checks.
- Faithful transformation replay.
- Correct enforcement of budgets and permissions.
- Reliable logging of committed changes.

#### C. Empirical research hypotheses

These require controlled experiments.

- Better creator capability $\Phi$.
- Improved transferability.
- Lower optimization cost.
- Fewer harmful cumulative regressions.
- Better final executor performance.

The distinction between these categories can substantially improve the scientific rigor of the paper.

Proving a property of the evolution algorithm is not the same as proving the implementation correct. Neither is equivalent to establishing the effectiveness of the research approach.

```mermaid
flowchart LR
    A["A · Algorithm invariants<br/>proved by induction"] --> B["B · Implementation properties<br/>tests, property-based testing, reviews"] --> C["C · Empirical hypotheses<br/>experiments, statistics"]
```

Each layer assumes the one to its left. None implies the one to its right.

## 12. Why structural guarantees do not guarantee increasing $\Phi$

Recall the central hypothesis of MD-RHE.

We want successive creators to become better at improving previously unseen executors.

Let:

$$
\Phi(C)= \mathbb{E}_{E,\mathcal T} \left[ \Delta Q(C,E,\mathcal T;B) \right]
$$

Here, creator capability depends on the improvement achieved across starting executor models and tasks, under a comparable optimization budget $B$.

### 12.1 A counterexample

Consider three creator generations:

| Creator   | Learned rules | Preservation tests passed | Measured $\Phi$ |
| --------- | ------------- | ------------------------- | ------------------- |
| $C_0$ | 2             | 2                         | 10 pp               |
| $C_1$ | 4             | 4                         | 15 pp               |
| $C_2$ | 6             | 6                         | 12 pp               |

#### Retained capabilities

> 🖱️ **Original figure/widget content:** 2 · C₀ · 4 · C₁ · 6 · C₂ · Increases

#### Creator effectiveness Φ

> 🖱️ **Original figure/widget content:** 10 pp · C₀ · 15 pp · C₁ · 12 pp · C₂ · Non-monotonic

Assume the passing-test sets are genuinely nested, rather than merely increasing in size.

Even though $C_2$ preserves previous capabilities and acquires new ones, it becomes less effective than $C_1$.

Why?

Creator $C_2$ may have:

- A larger but less efficient rule library.
- More competing applicable rules.
- A poorer selection policy.
- Rules that work only on familiar repositories.
- Increased evaluation costs within the same improvement budget.

The creator can reproduce previous transformations, but may not discover or select the best transformations for unfamiliar executors.

Consequently:

$$
\operatorname{Pass}(C_2,S) \supseteq \operatorname{Pass}(C_1,S)
$$

does not imply:

$$
\Phi(C_2)\geq\Phi(C_1)
$$

### 12.2 Weak versus strong recursive improvement

Recall the distinction from Step 3.

Weak monotonic recursive improvement requires:

$$
\Phi(C_{t+1})\geq\Phi(C_t) \quad\text{for every }t
$$

with a strictly positive net improvement over the sequence.

Strong monotonic recursive improvement requires:

$$
\Phi(C_{t+1})>\Phi(C_t) \quad\text{for every }t
$$

MD-RHE's structural invariants establish neither of these properties for $\Phi$.

They provide engineering mechanisms intended to support cumulative improvement. The actual trajectory of creator capability must be measured.

This is the distinction between the proposed mechanism and the central scientific hypothesis.

## 13. Is MD-RHE secure against every malicious or incorrect LLM proposal?

No. This requires careful examination.

Our model-driven approach reduces the set of changes that an LLM can directly express. For example, an LLM can propose inserting a supported validation capability but cannot use an ordinary transformation rule to rewrite the external acceptance engine.

However, a restricted transformation language alone does not guarantee complete system security.

### 13.1 Structurally valid but incorrect behavior

Suppose an IssueAnalysis state correctly receives an issue report and produces a well-typed `IssueAnalysisResult`.

Its content may nevertheless be incorrect.

For example:

```text
IssueAnalysisResult:

Affected function:
    parse_date

Root cause:
    Date parser wrapper

Recommended repair:
    Modify api.py
```

The response conforms to the expected data type.

But the actual defect may reside in the shared normalization helper.

Therefore, type checking does not establish the truth of the analysis.

### 13.2 Valid tool invocation with undesirable effects

A capability may be permitted to call a code-editing tool.

Even when its input and output slots are correctly typed, the tool invocation might produce undesirable side effects.

Model conformance alone cannot guarantee:

- Filesystem isolation.
- Correct tool permissions.
- Confidentiality of repository contents.
- Resistance to untrusted instructions in source files.
- Safe handling of credentials.
- Integrity of evaluation infrastructure.

These require runtime security controls in addition to model validation.

### 13.3 Recommended defense architecture

#### Layer 1 — Model restrictions

Permit only known capabilities, transformation actions and valid typed interfaces.

#### Layer 2 — Runtime isolation

Use restricted permissions, isolated execution environments, resource limits and enforced tool policies.

#### Layer 3 — Independent evaluation

Protect the evaluator, test artifacts, provenance records and held-out tasks from unauthorized modification.

#### Layer 4 — Recovery and auditing

Record changes, detect cumulative harm and investigate counterfactual histories.

These runtime security and isolation recommendations strengthen the assumptions required by the trust boundary. They should be distinguished from features that have already been implemented and evaluated.

## 14. How to communicate the guarantees to a TSE or TOSEM reviewer

Consider these potential reviewer questions.

| Reviewer question                                        | Scientifically defensible answer                                                                                   |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| Can an accepted executor be malformed?                   | Not under the specified acceptance semantics, assuming sound conformance checking and protected state transitions. |
| Can a creator forget a validated improvement?            | Ordinary accepted creator changes must preserve its previously passing reproduction tests.                         |
| Can freezing prevent all changes in creator behavior?    | No. Usage statistics can change, and trusted rollback permits specific status changes.                             |
| Can the creator lower its acceptance threshold?          | Not below the protected baseline threshold.                                                                        |
| Does structural conformance imply correct patches?       | No. Behavioral testing and correctness evidence are also required.                                                 |
| Does rollback identify the unique cause of a regression? | No. It provides evidence about evaluated dependency-closed removal sets.                                           |
| Does preservation guarantee increasing $\Phi$?       | No. Creator effectiveness requires independent empirical evaluation.                                               |
| Does the approach eliminate overfitting?                 | No. Repeated development-set optimization can still overfit. Held-out evaluation is necessary.                     |

### Recommended manuscript wording

A defensible description would be:

> MD-RHE establishes constraints on how executor and creator models evolve. Every committed executor must satisfy structural conformance checks, and ordinary creator evolution must preserve previously demonstrated transformation abilities. The acceptance mechanism and resource limits remain outside the authority of evolvable creator configurations. These properties constrain evolution but do not guarantee behavioral correctness or monotonic improvements in creator capability. We therefore evaluate the effectiveness, generalization and stability of recursive improvement empirically.

This wording clearly distinguishes construction-level guarantees from behavioral research claims.

## 15. The complete MD-RHE architecture

We have now covered the main theoretical and operational components.

Conceptual overview of the governed recursive improvement architecture.

```mermaid
flowchart TB
    CTRL["Adaptive controller (MAPE-K)"] --> CEV["Creator evolution (HOTs)"]
    CTRL --> EEV["Executor evolution (M2M)"]
    CTRL --> RB["Rollback (counterfactual replay)"]
    CEV -->|"C ⊨ MM_C ∧ preservation"| CR["Creator C_k"]
    CR --> EEV
    EEV -->|"C1–C6 ∧ Acc_Ω"| EX["Executor E_j"]
    EX --> INT["Trusted interpreter + sandbox"] --> EVD["Evidence"] --> CTRL
    PROV[("Provenance + knowledge")] --- CTRL
    PROV --- RB
```

The central software engineering contribution is the combination of explicit models, controlled transformations, independent validation, adaptive scheduling and recovery.

Our approach does not need to assume that every LLM-generated proposal is correct. Instead, it constrains the conditions under which a proposal can become a committed modification.

## 16. Cheat sheet

| Concept                       | What you should remember                                                               |
| ----------------------------- | -------------------------------------------------------------------------------------- |
| Trust boundary                | Separates model evolution from protected governance                                    |
| Verification                  | Checks a model against its specification                                               |
| Validation                    | Determines whether measured behavioral requirements hold                               |
| Invariant                     | A property preserved across permitted system transitions                               |
| Conformance                   | Every committed executor satisfies $MM_E$                                          |
| Preservation                  | Previously passing creator reproduction tests remain passing during ordinary evolution |
| Freeze                        | Prevents ordinary creator configuration changes                                        |
| Provenance                    | Records how each committed model version was produced                                  |
| Non-weakening                 | Prevents the creator from lowering protected baseline requirements                     |
| Creator capability $\Phi$ | Measures improvement effectiveness under a comparable budget                           |
| Empirical hypothesis          | Must be tested rather than inferred from structural guarantees                         |

**The most important lesson:** MD-RHE guarantees specific properties of the evolution process under explicit assumptions. It does not guarantee that every accepted agent is behaviorally correct or that every creator generation is more effective than its predecessor.

The induction arguments in this lesson explain the manuscript's construction-level invariants. They are not machine-checked implementation proofs. The numerical examples, strengthened delivery condition and additional runtime safeguards are illustrative or recommended extensions, not reported experimental findings.

## 17. Step 13 quiz

Which architectural decision most directly prevents an evolving creator from making itself appear successful by lowering the protected minimum improvement threshold?

1 of 5

AKeeping the baseline acceptance contract outside the creator's evolvable configuration.

BAllowing executor models to include additional validation states.

CAllowing the creator to maintain more specific transformation rules.

DIncreasing the number of historical provenance records.

Next

Give feedback

> ✅ **Answer (➕):** A — keep the baseline acceptance contract outside the creator's evolvable configuration.

> **Step 13 summary (➕)** The guarantees are real but conditional: under correct trusted infrastructure, committed executors conform, ordinary creator evolution preserves recorded abilities, freezing fixes configuration (with two named exceptions), every commit is traceable, and thresholds cannot be weakened. None of this implies correct patches or rising Φ.

Next lesson · Step 14

## Empirical evaluation and experimental design for MD-RHE

In the next lesson, we will examine how to develop a rigorous experimental campaign suitable for a TSE or TOSEM submission, including:

- Research questions and hypotheses.
- Measuring creator capability $\Phi$ correctly.
- Fixed, partial, full and adaptive co-evolution baselines.
- Ablation studies for model transformations, preservation and rollback.
- Benchmarks and unseen executor architectures.
- Resource-matched comparisons.
- Statistical analysis and threats to validity.

I passed Step 13 — Teach me Step 14


---

# Step 14 — Empirical Evaluation and Experimental Design for MD-RHE

> **Course progress (original header):** Model-Driven Recursive Harness Engineering · 13 lessons completed · Lesson 14 of 15 · Experimental software engineering

Congratulations, Majid! We have now covered the fundamental architecture, models, transformations, preservation mechanisms, adaptive coordination and rollback procedure.

> **Step 14 at a glance (➕)**
> - **Question:** how do we show that creators get better, not just executors?
> - **Design:** freeze creator snapshots; let each improve fresh copies of the same held-out executors on adaptation tasks; score on independent test tasks; repeat development campaigns; match budgets; analyse with paired, hierarchy-aware statistics.
> - **RQs:** recursive improvement, transfer, adaptive coordination, stability/recovery, efficiency.

This lesson answers perhaps the most important scientific question:

How can we demonstrate that Model-Driven Recursive Harness Engineering actually produces increasingly capable creators, rather than simply producing incrementally better executors?

I checked the evaluation section of your manuscript. It is currently outlined as planned work, including benchmarks, held-out executors, baselines, metrics, sensitivity analysis and statistical evaluation.

Accordingly, the experimental design below is a proposed protocol, not a report of completed experiments.

## 1. Learning objectives

By the end of this lesson, you should understand:

- The difference between evaluating an executor and evaluating a creator.
- How to design experiments that isolate recursive harness improvement.
- How to measure $\Phi$ correctly.
- How to construct development and held-out evaluation datasets.
- Which research questions and baselines to use.
- How to conduct ablation studies.
- How to measure stability, transferability, recovery and computational efficiency.
- Which statistical methods are appropriate.
- How to address potential reviewer concerns.

## 2. The fundamental evaluation problem

Recall our date-library example.

The executor evolved from $E_0$ to $E_3$.

> 📊 *Chart in the original lesson (axis/legend text: "0%25%50%75%100%E₀E₁E₂E₃"). See the reconstructed chart nearby.*

Illustrative development-set performance in the running example.

```mermaid
xychart-beta
    title "Development executor trajectory (illustrative)"
    x-axis ["E0", "E1", "E2", "E3"]
    y-axis "Resolve rate (%)" 0 --> 100
    bar [30, 45, 55, 70]
```

The executor has improved by 40 percentage points.

#### But what can we conclude about the creator?

Can we claim that the final creator is more capable than the initial creator?

Not yet.

Consider two different experiments.

Experiment A

Executor improvement30% → 70%

The same executor accumulates improvements over multiple rounds.

Conclusion: The executor improved.

Experiment B

Creator improvementC₀ versus C₃

Both creators independently improve identical, previously unseen executors under equal budgets.

Conclusion: We can compare their optimization capabilities.

Experiment A is not sufficient to establish recursive harness improvement.

A completely fixed creator could improve an executor successfully over many generations.

Therefore, the observation that $E_3$ is better than $E_0$ does not establish that $C_3$ is better than $C_0$.

### 2.1 The main distinction

Executor quality is:

$$
Q(E)
$$

Creator capability is:

$$
\Phi(C)
$$

The central outcome of your research should therefore include creator capability on previously unseen executor improvement problems, not just the performance of the executor used during co-evolution.

## 3. How to evaluate creator capability correctly

Recall the definition in your manuscript.

$$
\boxed{
\Phi(C)=
\frac{1}{|\mathcal E|}
\sum_{E\in\mathcal E}
\left[Q(E^{C})-Q(E)\right]
}
$$

where:

- $\mathcal E$ is a held-out portfolio of executor models.
- $E^C$ is the executor produced by allowing creator $C$ to improve $E$.
- $Q$ is quality measured on independent test tasks.

During this measurement, the creator's configuration remains frozen.

Each creator receives the same fixed number of improvement rounds under the specified evaluation protocol.

Resource-matched evaluations should additionally control the actual optimization budget, because the same number of rounds can consume different amounts of computation.

### 3.1 Why must every creator start from the same executors?

Suppose we evaluate the following creators:

$$
C_0,\ C_1,\ C_2,\ C_3
$$

An incorrect comparison would be:

> 🖱️ **Original figure/widget content:** C0 improves E0 · C1 improves the already improved E1 · C2 improves the already improved E2

> C3 improves the already improved E3

These creators start from different conditions.

Later executors may already contain useful capabilities, or they may have less remaining room for improvement.

Either effect can distort the measured creator capability.

Instead, we use:

Each creator improves a fresh copy of the same held-out executor.

```mermaid
flowchart LR
    H["Held-out executor E_A (fresh copy each time)"]
    H --> C0["C0 improves → Q gain"]
    H --> C1["C1 improves → Q gain"]
    H --> C2["C2 improves → Q gain"]
    H --> C3["C3 improves → Q gain"]
```

The incorrect design chains the creators: C₁ starts from C₀'s output, and so on. Starting point and creator are then confounded (Step 3 §3.3).

The experiments are independent: changes produced by one creator are not transferred to the next creator.

## 4. A worked example of measuring $\Phi$

Suppose we train our creators through the date-library repair environment.

At the end of successive generations, we save four creator snapshots:

$$
C_0,\ C_1,\ C_2,\ C_3
$$

We then construct a portfolio of three previously unseen executor models.

| Held-out executor | Architecture | Initial resolution |
|---|---|---|
| $E_A$ | Basic linear repair pipeline | 30% |
| $E_B$ | Search and localization loop | 40% |
| $E_C$ | Existing patch-validation workflow | 50% |

These are not the same executor models used to evolve the creators.

Each creator is now allowed to improve each executor for, illustratively, three rounds under an equal optimization budget.

### 4.1 Hypothetical evaluation results

| Executor | Initial | C₀ | C₁ | C₂ | C₃ |
|---|---|---|---|---|---|
| Eₐ | 30% | 35% | 42% | 48% | 50% |
| Eᵦ | 40% | 45% | 49% | 48% | 55% |
| E꜀ | 50% | 53% | 54% | 58% | 60% |

All values are hypothetical and illustrate calculation of creator capability.

#### Measuring $C_0$

$$
\begin{aligned}
\Phi(C_0)
&=\frac{(35-30)+(45-40)+(53-50)}{3}\\
&=\frac{5+5+3}{3}\\
&=4.33\text{ pp}
\end{aligned}
$$

#### Measuring $C_1$

$$
\begin{aligned}
\Phi(C_1)
&=\frac{12+9+4}{3}\\
&=8.33\text{ pp}
\end{aligned}
$$

#### Measuring $C_2$

$$
\begin{aligned}
\Phi(C_2)
&=\frac{18+8+8}{3}\\
&=11.33\text{ pp}
\end{aligned}
$$

#### Measuring $C_3$

$$
\begin{aligned}
\Phi(C_3)
&=\frac{20+15+10}{3}\\
&=15.00\text{ pp}
\end{aligned}
$$

The resulting creator capability trajectory is:

> 📊 *Chart in the original lesson (axis/legend text: "0 pp5 pp10 pp15 pp20 ppC₀C₁C₂C₃"). See the reconstructed chart nearby.*

Illustrative creator capability trajectory, independently measured on the same portfolio.

```mermaid
xychart-beta
    title "Φ(C_t) on the held-out portfolio (pp, hypothetical)"
    x-axis ["C0", "C1", "C2", "C3"]
    y-axis "Φ (pp)" 0 --> 20
    line [4.33, 8.33, 11.33, 15.00]
```

Unlike the executor score trajectory, this result directly measures the intended ability of the creator to improve unfamiliar executors.

The point estimates in this illustration increase at every generation. Actual empirical claims of monotonic improvement must account for uncertainty.

### 4.2 Interactive creator capability experiment

Select a creator generation and inspect its gain on each held-out executor.

> 🖱️ **Original figure/widget content:** Creator capability measurement · C₀C₁C₂C₃ · Executor Eₐ · +20 pp · Initial · 30% · Final · 50% · Executor Eᵦ · +15 pp · Initial · 40% · Final · 55% · Executor E꜀ · +10 pp · Initial · 50% · Final · 60% · Mean improvement across held-out executors15.00 pp

$\Phi(C_3)=\frac{20+15+10}{3}$

Notice that $C_2$ performs worse than $C_1$ on $E_B$, although its overall creator capability is higher.

An increasing average $\Phi$ does not imply that every individual executor becomes easier to improve.

## 5. How to separate development from evaluation

This is one of the most important experimental design decisions.

If the creator evolves using a task collection and is then tested on that same collection, the measured improvement may simply reflect adaptation to familiar tasks.

We need multiple levels of separation.

### 5.1 Phase 1: Creator-development data

These tasks are used while the creator and executor co-evolve.

For example:

- Invalid dates.
- Missing input validation.
- Incorrect leap-year calculations.
- Incorrect function localization.
- Multi-location repair failures.

The creator can acquire new rules from the resulting transformation and evaluation evidence.

### 5.2 Phase 2: Held-out adaptation data

The saved creators receive previously unseen executor models and a separate set of adaptation tasks.

Each creator is allowed to use these adaptation tasks to evaluate candidate executor improvements.

Its configuration remains frozen, including its learned rule library and selection strategy.

Rule usage statistics may update within an adaptation run if this is part of the specified protocol. However, every independent run must start from the relevant saved creator state, and isolation must prevent knowledge acquired in one evaluation run from leaking into another.

### 5.3 Phase 3: Independent final test data

After the adaptation budget is exhausted, the produced executor is evaluated on additional unseen tasks.

The creator must not receive feedback from these final test outcomes.

This prevents the measured creator capability from simply representing optimization over the final evaluation tasks.

```mermaid
flowchart LR
    P1["Phase 1<br/>creator-development tasks<br/>(creator may learn)"] -->|"saved snapshots C_t (frozen)"| P2["Phase 2<br/>held-out executors + adaptation tasks<br/>(no persistent learning)"] -->|"improved executors"| P3["Phase 3<br/>independent test tasks<br/>(no feedback to creator)"]
```

Important distinction

An executor that is structurally unseen does not automatically guarantee that its tasks are unseen.

Similarly, unseen tasks alone do not demonstrate transfer to new executor architectures.

A convincing evaluation considers both dimensions.

## 6. Measuring different kinds of transferability

Different experiments answer different generalization questions.

| Executor architecture | Tasks | What is being tested? |
|---|---|---|
| Familiar | Familiar development tasks | Development optimization |
| Familiar | Unseen tasks | Task generalization |
| Unseen | Comparable task distribution | Harness transfer |
| Unseen | Unseen repositories or changed task distributions | Broader transfer |

You should avoid immediately changing every experimental dimension at once.

For example, if the creator fails to transfer from automated program repair to document-based question answering, we would not know whether the failure is due to different capabilities, different task types or different evaluation oracles.

A progressive evaluation can first establish transfer across executor architectures within one domain, then assess harder forms of cross-repository and cross-domain transfer.

## 7. Research questions for a TSE or TOSEM submission

Your central hypothesis contains three major aspects:

- Cumulative effectiveness.
- Transferability.
- Stability.

The experimental campaign should also investigate efficiency and the individual contributions of the proposed mechanisms.

I recommend organizing the evaluation around the following five research questions.

#### RQ1 — Recursive improvement

To what extent does MD-RHE improve creator capability across successive creator generations?

#### RQ2 — Transferability

How effectively do learned creator capabilities transfer to unseen executor architectures, repositories and task distributions?

#### RQ3 — Adaptive coordination

How does evidence-driven coordination compare with fixed-creator, partial and full co-evolution strategies?

#### RQ4 — Stability and recovery

To what extent do preservation testing and dependency-aware rollback reduce knowledge loss and cumulative behavioral regressions?

#### RQ5 — Computational efficiency

What are the computational benefits and overheads of model-driven recursive harness improvement?

These research questions are proposed for the planned evaluation. They can be adjusted based on the feasible scope of the first submission.

### 7.1 RQ1: Recursive improvement

The primary dependent variable should be:

$$
\Phi(C_t)
$$

We want to compare:

$$
\Phi(C_0),\Phi(C_1),\ldots,\Phi(C_T)
$$

We should measure two forms of improvement.

#### Net creator improvement

$$
G_T=\Phi(C_T)-\Phi(C_0)
$$

This measures whether the final creator is better than the initial creator.

#### Generation-wise creator improvement

$$
\Delta_t=\Phi(C_t)-\Phi(C_{t-1})
$$

This measures how the creator changes between consecutive generations.

Consider two hypothetical trajectories:

Creator sequence ACreator sequence B

> 📊 *Chart in the original lesson (axis/legend text: "0 pp5 pp10 pp15 pp20 ppC₀C₁C₂C₃"). See the reconstructed chart nearby.*

Both sequences have the same net improvement but different stability characteristics.

```mermaid
xychart-beta
    title "Same net gain, different stability (pp, illustrative)"
    x-axis ["C0", "C1", "C2", "C3"]
    y-axis "Φ (pp)" 0 --> 20
    line [5, 8, 11, 14]
    line [5, 10, 8, 14]
```

🧪 Sequence A: $\Delta=(+3,+3,+3)$, $N^-=0$, $L^-=0$. Sequence B: $\Delta=(+5,-2,+6)$, $N^-=1$, $L^-=2$. Both have $G_T=9$. *(➕ The B values are chosen to match the description.)*

Both creators increase their capability from 5 to 14 percentage points.

But creator sequence B deteriorates between generations 1 and 2.

Consequently, reporting only $G_T$ would hide an important difference.

Useful additional metrics include:

$$
N^-=
\sum_{t=1}^{T}
\mathbf{1}[\Delta_t<0]
$$

which counts negative transitions, and:

$$
L^-=
\sum_{t=1}^{T}\max(0,-\Delta_t)
$$

which measures the total magnitude of decreases.

In real experiments, estimated $\Phi$ contains uncertainty. Therefore, an observed negative transition should be distinguished from a statistically or practically meaningful decrease.

### 7.2 RQ2: Transferability

A learned rule such as:

Before a FileLocalization capability,

```text
introduce IssueAnalysis.
```

should not require the destination state to be named PickFile.

We should investigate whether this capability-based representation helps transformation knowledge transfer.

For example:

| Executor | File-localization state name | Semantic capability |
|---|---|---|
| Development executor | PickFile | FileLocalization |
| Held-out executor A | FindModule | FileLocalization |
| Held-out executor B | SelectSource | FileLocalization |

However, renaming otherwise identical states provides only a basic transfer test.

A more convincing portfolio should include architecture changes such as:

- Linear versus branching workflows.
- Different code-search strategies.
- Executors with existing validation loops.
- Different context-retrieval arrangements.
- Missing or already-present capabilities.

The creator must use its applicability checks to recognize valid transformation opportunities in these architectures.

You can then measure:

- Successful rule matching rate.
- Accepted transformation rate.
- Reuse of transformation knowledge.
- Creator capability on unseen architectures.
- Improvement on unseen repositories.

### 7.3 RQ3: Adaptive coordination

This research question directly addresses the motivating recursive harness improvement study.

It compares different policies for deciding when the creator and executor should evolve.

We need to investigate whether adaptive coordination improves:

- Held-out creator capability.
- Executor performance.
- Stability of successive generations.
- Recovery under changing task distributions.
- Total optimization cost.

A useful experiment introduces a task-distribution shift during the evolution process.

During Phase A, the system primarily encounters single-location faults.

During Phase B, multi-location faults are introduced while single-location tasks continue to occur.

This allows us to investigate whether adaptive freezing and resumption actually help the creator respond to newly introduced difficulties.

The distribution-change schedule must be identical across the competing approaches.

### 7.4 RQ4: Stability and recovery

This research question evaluates preservation and dependency-aware rollback.

For preservation, measure:

- Number of HOT proposals rejected because they would lose previously demonstrated abilities.
- Number of recorded reproduction capabilities retained.
- Frequency of unintended knowledge loss.
- Cost of replaying creator preservation tests.

For rollback, measure:

- Frequency and magnitude of cumulative regressions.
- Recovery success rate.
- Percentage of beneficial transformations retained.
- Number of counterfactual candidates evaluated.
- Recovery cost.
- Frequency of reintroducing previously implicated changes.

An especially useful experiment introduces controlled harmful transformations whose dependency relationships are known.

Such fixtures provide partial ground truth for evaluating recovery and attribution separately from ordinary benchmark performance.

### 7.5 RQ5: Computational efficiency

Our approach introduces new operations that consume resources.

For example:

- Model conformance checking.
- Transformation matching.
- Creator preservation tests.
- Rule maintenance.
- Counterfactual replay.

We must demonstrate whether the additional cost is justified by improved learning and more efficient future optimization.

The central question is not simply whether the proposed method uses fewer LLM calls.

It is whether it achieves higher useful performance for comparable total resources, or similar useful performance at lower total cost.

## 8. Baselines: What should we compare MD-RHE against?

We need two types of baselines:

1. Controlled baselines that isolate the contribution of individual design decisions.
2. External approaches that represent other harness optimization strategies.

A controlled baseline should use the same underlying task executor capabilities, base model, evaluation tasks and budget wherever feasible.

### 8.1 Core controlled baselines

Your manuscript outlines baselines B0–B9 without yet defining their final configurations in the evaluation section. I recommend the following operational definitions.

| ID | Approach | Purpose |
|---|---|---|
| B0 | Static executor | Establish performance without evolution |
| B1 | Fixed creator | Measure executor improvement without creator evolution |
| B2 | Partial co-evolution | Compare against a predefined freeze schedule |
| B3 | Full co-evolution | Compare against continual creator evolution attempts |
| B4 | Less-structured harness rewriting | Evaluate the effect of model-driven representation |
| B5 | MD-RHE without Reify | Evaluate learning from successful applications |
| B6 | MD-RHE without preservation testing | Evaluate the creator regression gate |
| B7 | MD-RHE without maintenance HOTs | Evaluate rule-library maintenance |
| B8 | MD-RHE without dependency-aware rollback | Evaluate cross-generation recovery |
| B9 | Full adaptive MD-RHE | Proposed system |

B0–B3 should establish the major scheduling comparisons using common infrastructure.

In B5–B8, disable the targeted mechanism while retaining the remaining applicable infrastructure as consistently as possible.

For example, removing preservation testing should not automatically grant the creator unrestricted access to the evaluator.

### 8.2 Visual comparison of scheduling baselines

#### When creator and executor evolution are attempted

| Strategy | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Static | — | — | — | — | — | — |
| Fixed creator | E | E | E | E | E | E |
| Partial | CE | CE | CE | E | E | E |
| Full | CE | CE | CE | CE | CE | CE |
| Adaptive | CE | CE | CE | E | E | CE |

> 🖱️ **Original figure/widget content:** — No evolution · E: Executor only · CE: Both

Illustrative scheduling comparison. Actual adaptive decisions depend on the observed evolution state, and attempted changes may be rejected.

### 8.3 External research baselines

Your manuscript's related work identifies several relevant approaches.

| Approach | Why it is relevant |
|---|---|
| Improving the Improver (Lu et al.) | Directly addresses recursive harness improvement |
| Automating Agentic Systems Design (ADAS) | Searches over agent architectures |
| AFlow | Optimizes agent workflows |
| Darwin Gödel Machine | Evolves agent implementations and capabilities |
| Recursive Harness Self-Improvement (RHSI) | Evolves the improvement procedure and its history-based specification |
| Agent-as-a-Harness or other automated harness optimizers | Provide comparisons for harness-level optimization where compatible |

These are candidate external comparisons. Their artifact availability, licenses, supported benchmarks and suitability for a common evaluation protocol must be checked before finalizing the experiment.

Not every automated workflow-optimization approach supports creator-level evolution.

For those approaches, comparing final harness quality may be appropriate, while a $\Phi$ comparison requires a reproducible optimizer that can independently improve held-out executor models.

Do not assign a creator capability score to an approach that does not expose a comparable improvement procedure.

## 9. Ablation studies: How to isolate the contribution

Suppose the full MD-RHE system outperforms a conventional harness optimizer.

A reviewer might ask:

Which component actually produced the improvement?

We need ablation experiments.

An ablation removes or changes one component while retaining the rest of the system as consistently as possible.

### 9.1 Example: Evaluation of Reify

Consider the two systems.

#### Without Reify

The creator generates generic transformation instances repeatedly.

Generic InsertState

Generic ModifyTransition

Successes remain recorded but are not learned through Reify.

With Reify

The creator additionally acquires specific reusable knowledge.Generic InsertState

R₁: IntroduceIssueAnalysis

R₂: IntroduceLocalization

We compare:

- $\Phi$ on held-out executors.
- Number of LLM-generated candidate transformations.
- Number of candidate evaluations required.
- Rule reuse.
- Total optimization cost.

If the creator with Reify requires fewer discovery attempts and achieves a higher held-out improvement, this supports the hypothesized usefulness of reification.

Other mechanisms should remain enabled in both conditions when feasible.

### 9.2 Example: Evaluation of creator preservation

Compare two otherwise equivalent creators.

- One requires conformance and preservation-test inclusion.
- The other requires conformance but does not apply the preservation-test gate.

Both should still be subject to the same external security restrictions.

We deliberately expose them to potentially harmful guard refinements, rule deprecations and transformation rewrites.

We measure whether preservation reduces accidental loss of previously reproduced abilities and whether this translates into better held-out improvement.

It is unsurprising that the preservation-enabled system rejects modifications violating its own check. The important additional question is whether that check provides measurable benefits on independent tasks.

### 9.3 Example: Evaluation of rollback

Use the same task-distribution shift across conditions.

Compare:

- No cross-generation rollback.
- Immediate previous-version rollback.
- Dependency-aware rollback.

The date-library example illustrates the expected difference.

No recoveryRestore previous versionDependency-aware recovery

> 📊 *Chart in the original lesson (axis/legend text: "0%25%50%75%100%Before shiftChange 1Change 2Change 3Recovery"). See the reconstructed chart nearby.*

Illustrative single-location recovery comparison. The previous-version curve assumes the earlier recorded score is reproduced; actual recovery must be independently evaluated.

However, we also need to examine multi-location performance and total cost.

A method that restores single-location performance by discarding all useful multi-location improvements may be less desirable overall.

## 10. A stronger experimental design: Factorial experiments

Ablation studies do not always reveal interactions between components.

Imagine that model-driven representation helps only when preservation testing is enabled.

If we test each component individually, we might not fully understand this interaction.

A factorial experiment varies multiple factors systematically.

### 10.1 Simplified two-factor experiment

Suppose we select:

- Factor A: Model-based versus less-structured harness representation.
- Factor B: Preservation testing enabled versus disabled.

|  | Preservation off | Preservation on |
|---|---|---|
| Less-structured representation | A | B |
| Model-driven representation | C | D |

This design may reveal:

- The independent effect of model-based representation.
- The independent effect of preservation.
- Their interaction.

But there is a practical problem.

The preservation mechanism may depend fundamentally on explicit model transformations. Implementing a genuinely comparable reproduction test for unrestricted harness code changes may be difficult.

If an experimental combination is not technically meaningful or cannot be implemented comparably, do not pretend it provides a clean causal comparison. Instead, explain the dependency and use feasible controlled variants.

## 11. Which benchmarks should we use?

The current manuscript describes two application domains:

1. Automated program repair.
2. Question answering over a fixed document collection.

These domains are useful because they have different workflow requirements and behavioral evaluation mechanisms.

### 11.1 Automated program repair

The primary software engineering benchmark could be SWE-bench Lite, with an additional validation campaign on SWE-bench Verified or another suitable independent repair benchmark.

| Benchmark | Proposed role |
|---|---|
| SWE-bench Lite | Initial development and controlled repair experiments |
| SWE-bench Verified | Broader evaluation of repair performance |
| Defects4J | Optional cross-language generalization to Java |
| BugsInPy | Optional independent Python repair evaluation |

The benchmark must support reproducible execution and appropriate behavioral evaluation.

Importantly, SWE-bench Lite and SWE-bench Verified are derived from the broader SWE-bench collection and may overlap. Using one for development and another for testing does not automatically establish independence.

You must check and remove overlapping instances and consider repository-level separation when making transfer claims.

### 11.2 Representing different software engineering task types

Within a repair benchmark, we can define task categories such as:

- Single-location faults.
- Multi-location faults.
- Incorrect computational logic.
- Missing input validation.
- Incorrect interactions between components.

The first two categories connect directly to our running example.

A task's true category may sometimes require examining its reference patch. If you use reference patches to construct evaluation strata, those labels must not be passed to the creator unless an equivalent feature is genuinely available during deployment.

Otherwise, the experimental protocol gives the creator privileged information.

The controller can use observable diagnostic evidence to estimate task properties, while the evaluator can use independently established labels for analysis.

### 11.3 Document-based question answering

The second domain allows us to investigate whether the model-driven approach applies beyond program repair.

Potential benchmarks identified in your manuscript include BrowseComp-Plus, WideSearch and DeepSearchQA, subject to their availability and compatibility with the proposed fixed-corpus protocol.

The executor capabilities may change:

| Program repair | Document-based QA |
|---|---|
| Repository search | Document retrieval |
| File localization | Evidence-source selection |
| Element localization | Passage selection |
| Patch generation | Answer generation |
| Patch validation | Evidence or answer verification |

For example, a creator might learn that insufficient evidence verification is a recurring problem and introduce a verification capability after retrieval.

This demonstrates the reuse of the evolution framework, rather than automatically demonstrating that a specific rule learned for software repair is semantically applicable to question answering.

#### Recommended generalization progression

1. Different executor architectures for Python repair.
2. Unseen Python repositories and repair issues.
3. Repair tasks with different fault properties.
4. Optional repair evaluation in another programming language.
5. A separate document-based question-answering instantiation.

This progression makes it easier to identify which kind of generalization succeeds or fails.

## 12. Complete experimental campaign

Let us put all the previous concepts together.

Suppose we want to conduct a main experiment comparing:

- Fixed creator.
- Partial co-evolution.
- Full co-evolution.
- Adaptive MD-RHE.

The complete protocol has two independent levels.

#### Level A — Creator development campaigns

Each competing method begins with the same initial creator and executor configurations, except for the controlled differences between methods.

We then:

1. Execute the current executor on development tasks.
2. Generate candidate improvements.
3. Evaluate and accept or reject modifications.
4. Evolve the creator according to the selected method.
5. Save creator snapshots at predetermined evaluation points.

These campaigns produce:

$$
C_0^{(m)}, C_1^{(m)}, \ldots,C_T^{(m)}
$$

for each method $m$.

We should repeat these campaigns independently to capture variability in the learned creators.

Level B — Independent creator capability evaluation

For every saved creator snapshot:

1. Freeze the creator configuration.
2. Restore a fresh starting executor from the held-out portfolio.
3. Give the creator its designated adaptation tasks.
4. Allocate the same improvement budget.
5. Produce an improved executor.
6. Evaluate the initial and improved executors on independent test tasks.
7. Calculate the quality gain.

#### Why repeat the development campaigns?

Suppose we evolve one MD-RHE creator and evaluate that creator 100 times.

Those runs tell us how that particular learned creator behaves across evaluation repetitions.

However, they do not tell us how variable the creator-learning process is.

A different development campaign might produce a different rule library and a different $\Phi$ trajectory.

Therefore, distinguish:

- Independent repetitions of creator development.
- Independent repetitions of held-out creator assessment.
- Individual task executions inside those assessments.

They represent different levels of experimental variability.

```mermaid
flowchart TD
    M["Method m"] --> D1["Development campaign 1"]
    M --> D2["Development campaign 2"]
    D1 --> S["Snapshots C_0 … C_T"]
    S --> H["Held-out executor E_A, E_B, …"]
    H --> R["Assessment repetitions"]
    R --> T["Task executions"]
```

Each level is a source of variance. Statistical units must be chosen at the right level (Step 14 §15.3).

## 13. How many experiments do we need?

There is no universal correct sample size. It depends on the expected effect size, variability between campaigns, computational cost and desired statistical precision.

Nevertheless, the following simulator illustrates how quickly the evaluation becomes expensive.

#### Experimental campaign size calculator

```text
Methods4

Independent development campaigns per method5

Creator snapshots per campaign6

Held-out executor architectures5

Assessment repetitions3

Improvement rounds per assessment3

Candidate executors per round3

Adaptation tasks per candidate10

Creator assessments1,800
```

Candidate evaluations16,200

Estimated adaptation-task executions162,000

These estimates assume every round reaches the selected candidate limit. They exclude creator-development executions, preservation checks, rollback trials, baseline measurements and final held-out test runs.

The default illustrative design produces:

$$
4\times5\times6\times5\times3
=
1,800
$$

creator assessments.

If each assessment evaluates three candidate executors in each of three rounds:

$$
1,800\times3\times3=16,200
$$

candidate executor evaluations.

If every candidate runs on ten adaptation tasks:

$$
16,200\times10=162,000
$$

task executions before counting other experimental overheads.

This explains why a staged experimental campaign is essential.

#### Recommended staging

| Stage | Purpose |
|---|---|
| Implementation tests | Establish that the model engine and evaluation infrastructure behave correctly |
| Pilot campaign | Estimate effect sizes, variability and execution costs |
| Main controlled experiment | Compare adaptive MD-RHE with core scheduling and representation baselines |
| Confirmatory transfer evaluation | Test frozen creators on held-out executors and tasks |
| Extended ablations | Isolate preservation, reification, maintenance and rollback |
| Independent replication | Check robustness across models, repositories or task domains |

Use pilot results to select a feasible and sufficiently informative main experiment. Freeze the confirmatory protocol before inspecting its final results.

## 14. How to ensure fair computational budgets

An apparent improvement may simply result from using more computation.

Consider two hypothetical creators.

| Creator | Improvement | Optimization tokens |
|---|---|---|
| Baseline | 10 pp | 50,000 |
| MD-RHE | 15 pp | 150,000 |

MD-RHE improves the executor more, but uses three times as many optimization tokens.

Can we conclude that it is more efficient?

No.

We need resource-matched comparisons.

Baseline gainMD-RHE gain

> 📊 *Chart in the original lesson (axis/legend text: "0 pp6 pp12 pp18 pp24 pp025k50k100k150k"). See the reconstructed chart nearby.*

Illustrative performance-versus-budget comparison. Both approaches must be measured at comparable resource checkpoints.

```mermaid
xychart-beta
    title "Gain vs optimisation tokens (illustrative)"
    x-axis ["0", "25k", "50k", "100k", "150k"]
    y-axis "Gain (pp)" 0 --> 18
    line [0, 6, 10, 11, 12]
    line [0, 5, 9, 13, 15]
```

*(➕ First series: baseline. Second series: MD-RHE.)* At 50k tokens the baseline is ahead (10 vs 9 pp). MD-RHE wins only beyond about 75k. A resource-matched claim must be stated per budget.

Record at least:

| Resource metric | What must be included |
|---|---|
| LLM calls | Diagnosis, candidate generation, HOT synthesis and execution |
| Tokens | Input and output tokens across relevant operations |
| Tool calls | Repository access, searching, testing and execution |
| Evaluation runs | Accepted and rejected candidates, validation and replay |
| Wall-clock time | Including waiting and orchestration overhead |
| Reproduction-check cost | Creator preservation tests |
| Rollback cost | Counterfactual construction and behavioral evaluation |

We should also separate the one-time optimization cost from the recurring cost of executing the resulting harness.

A system may produce a more expensive creator but a cheaper and better executor. Whether that is advantageous depends on how often the executor is deployed.

For example, if optimization adds a one-time cost of 100,000 tokens but reduces each future task execution by 2,000 tokens:

$$
N_{\mathrm{break-even}}
=
\frac{100,000}{2,000}
=50
$$

Under these simplified assumptions, the additional optimization cost is recovered after 50 task executions.

## 15. Statistical analysis

A rigorous study needs more than averages and charts.

### 15.1 Paired comparisons

Suppose MD-RHE and a baseline both improve the same held-out portfolio of executors.

Their results are paired.

For executor $E_i$, define:

$$
d_i=
\Delta Q_{\mathrm{MDRHE},i}
-
\Delta Q_{\mathrm{Baseline},i}
$$

Consider the following illustrative comparison.

| Held-out executor | Baseline gain | MD-RHE gain | Paired difference |
|---|---|---|---|
| $E_A$ | 8 pp | 12 pp | +4 pp |
| $E_B$ | 5 pp | 12 pp | +7 pp |
| $E_C$ | 10 pp | 8 pp | −2 pp |
| $E_D$ | 4 pp | 9 pp | +5 pp |
| $E_E$ | 6 pp | 9 pp | +3 pp |

The mean paired difference is:

$$
\bar d=
\frac{4+7-2+5+3}{5}
=3.4\text{ pp}
$$

This tells us how much additional improvement MD-RHE achieved, on average, relative to the baseline across the matched cases.

But five observations alone do not establish a precise generalizable effect.

🧪 **What the five paired differences actually support** (computed): mean $\bar d=3.4$ pp, $s_d=3.36$, $t_4=2.26$, $p=0.087$; 95% CI $[-0.77,\,7.57]$ pp. Wilcoxon signed-rank $p=0.125$.

The illustrative interval quoted in §15.2 (0.8 to 6.5 pp) is, as the lesson says, invented. The interval computed from these five numbers **includes zero**. With five executors, even a consistent +3.4 pp advantage is not statistically established. That is a concrete argument for a larger held-out portfolio.

### 15.2 Confidence intervals

We should report uncertainty around the estimated difference.

For example, a hypothetical result could be:

#### Estimated additional creator capability of MD-RHE+3.4 pp

Illustrative 95% confidence interval: 0.8 to 6.5 pp. This interval is invented for explanation and is not calculated from the five observations above.

An appropriate analysis should consider the dependence between tasks, repositories, executor architectures and creator-development campaigns.

Depending on the final experimental design, suitable methods may include:

- Paired bootstrap confidence intervals.
- Cluster-aware or hierarchical bootstrap procedures.
- Paired permutation tests where the exchangeability assumptions hold.
- Mixed-effects models for repeated assessments.
- McNemar's test for paired binary task outcomes under suitable independence conditions.

### 15.3 Avoiding pseudoreplication

Suppose we evaluate a single evolved creator on 1,000 repair tasks.

We cannot claim that we performed 1,000 independent creator-development experiments.

Those tasks share the same learned creator.

Similarly, multiple creator generations from one development trajectory are not independent.

The appropriate statistical analysis must respect this hierarchical structure.

### 15.4 Evaluating monotonic recursive improvement

Suppose the mean estimated creator capabilities are:

$$
5,\ 8,\ 11,\ 14
$$

The estimated trajectory is monotonically increasing.

However, the difference between two successive values might be uncertain.

For robust conclusions, report:

- Net gain between initial and final creator snapshots.
- Generation-wise paired differences and confidence intervals.
- Frequency and magnitude of negative transitions.
- A prespecified tolerance for practically important deterioration.
- Appropriate adjustment for multiple planned comparisons.

If you want to claim that successive creators do not deteriorate meaningfully, consider a prespecified non-inferiority margin.

Failing to find a statistically significant decrease is not equivalent to demonstrating non-inferiority or monotonic improvement.

## 16. Sensitivity analysis

MD-RHE contains several thresholds.

A reviewer may argue that the reported effectiveness depends on selecting favorable parameter values.

To address this concern, investigate reasonable alternatives.

| Parameter | Default | Suggested alternatives |
|---|---|---|
| Target recent score $q^\star$ | 0.97 | 0.90, 0.95, 0.99 |
| Coverage threshold $\kappa^\star$ | 0.50 | 0.30, 0.70 |
| Novelty threshold $\nu^\star$ | 0.50 | 0.30, 0.70 |
| Unresolved streak $u^\star$ | 2 | 1, 3, 5 |
| Cumulative regression threshold $\rho$ | 0.15 | 0.12, 0.20 |
| Candidate budget $k$ | Configured | 1, 3, 5 |
| Rollback search width | 4 | 1, 2, 8 |

These alternatives are experimental suggestions rather than theoretically optimal choices.

A full grid over all parameters could be very expensive. Begin with focused sensitivity analyses or a principled sampled design on development data.

Then determine whether the major findings remain consistent under different plausible configurations.

Do not tune the parameters against the independent final test results.

## 17. Threats to validity

These are the main concerns I would anticipate from TSE, TOSEM, ICSE or ASE reviewers.

| Threat | Mitigation |
|---|---|
| Development-set overfitting | Separate development, held-out adaptation and final test tasks |
| Benchmark contamination | Check overlap, repository separation and available model-training information |
| Privileged task labels | Prevent creator access to reference patches and hidden test details |
| Inadequate test oracles | Use benchmark evaluation, additional regression checks and targeted stronger tests |
| Stochastic LLM outputs | Repeat independent campaigns and assessments |
| Unfair compute allocation | Match budgets and account for rejected candidates and governance costs |
| Biased held-out executor portfolio | Define architecture-selection criteria before evaluation |
| Unrepresentative baselines | Use controlled comparisons and credible external implementations |
| Hidden interaction effects | Use feasible ablations and factorial comparisons |
| Selective reporting | Prespecify primary outcomes and report unsuccessful runs |
| Limited generalization | Evaluate different repositories, architectures, models and potentially domains |
| Misleading monotonicity claims | Report generation-wise uncertainty and negative transitions |

No experimental design eliminates every threat.

A strong paper identifies the remaining limitations rather than treating them as solved merely because an evaluation protocol has been described.

## 18. What should the results section ultimately look like?

Here is a possible organization for the evaluation section.

| Subsection | Main evidence |
|---|---|
| RQ1 — Recursive improvement | Held-out $\Phi$ trajectories, net gain, negative transitions |
| RQ2 — Transferability | Results by unseen executor architecture, repository and task type |
| RQ3 — Adaptive coordination | Comparisons against fixed, partial and full co-evolution |
| RQ4 — Stability and recovery | Preservation losses, regression and rollback experiments |
| RQ5 — Efficiency | Resource-matched performance and total cost |
| Sensitivity analysis | Effect of thresholds, candidate budgets and rollback width |

The most important figure in the paper should probably be the creator capability trajectory.

For example:

Proposed primary results figure

Fixed creatorPartial co-evolutionFull co-evolutionMD-RHE adaptive

> 📊 *Chart in the original lesson (axis/legend text: "0 pp6 pp12 pp18 pp24 pp012345"). See the reconstructed chart nearby.*

Entirely hypothetical visualization of how the primary experimental results could be communicated. Actual results should include uncertainty and may differ substantially from this example.

```mermaid
xychart-beta
    title "Proposed primary figure: Φ over generations (purely illustrative)"
    x-axis ["0", "1", "2", "3", "4", "5"]
    y-axis "Φ (pp)" 0 --> 24
    line [5, 5, 5, 5, 5, 5]
    line [5, 8, 10, 11, 11, 11]
    line [5, 9, 8, 12, 10, 13]
    line [5, 9, 12, 14, 16, 18]
```

*(➕ Series in order: fixed creator, partial, full, MD-RHE adaptive. The values are invented to illustrate the figure type only.)* In the real figure, add confidence bands and mark the pre-registered checkpoints.

This figure would communicate the central hypothesis much more directly than a chart showing only rising executor resolution rates.

A fixed creator's expected capability should remain constant if its starting assessment state, underlying model, statistics and evaluation protocol remain fixed. Finite-sample measurements may still fluctuate.

Actual creator snapshots must be evaluated at predefined campaign checkpoints or resource checkpoints rather than selected retrospectively because they achieved unusually favorable scores.

## 19. Step 14 cheat sheet

| Concept | What you should remember |
|---|---|
| Executor quality $Q(E)$ | How effectively an executor solves tasks |
| Creator capability $\Phi(C)$ | Average gain when improving held-out starting executors |
| Net creator gain | Final creator capability minus initial capability |
| Generation-wise gain | Capability difference between successive creators |
| Held-out executor portfolio | Architectures not used during creator development |
| Adaptation tasks | Tasks used to guide held-out executor improvement |
| Independent test tasks | Tasks used only to measure the final improvement |
| Controlled baseline | Isolates a specified design difference |
| Ablation | Disables a targeted mechanism |
| Factorial experiment | Investigates multiple factors and their interactions |
| Resource matching | Compares approaches under comparable computation |
| Paired evaluation | Compares methods on the same experimental cases |
| Sensitivity analysis | Tests dependence on selected configuration parameters |

The most important lesson: The scientific success of MD-RHE should be assessed by demonstrating that the evolving creator acquires a greater ability to improve unfamiliar executors under comparable budgets. Executor improvement during development alone is insufficient.

The experiments, research questions, B0–B9 definitions, sample sizes and numerical results presented in this lesson are proposed designs and teaching examples. They are not completed experimental findings. External baseline availability and the final sample sizes still require verification and pilot measurements.

## 20. Step 14 quiz

> Which experiment most directly measures whether creator C₃ is a better harness optimizer than creator C₀?

1 of 5

- **A.** Freeze both creators and let them independently improve identical held-out starting executors under equal budgets.
- **B.** Count how many specific transformation rules each creator contains.
- **C.** Allow C₃ to improve the executor already produced by C₀.
- **D.** Compare the first and final development executor resolution rates.

*[Next]*

```text
Give feedback
```

> ✅ **Answer (➕):** A — freeze both creators and let each improve identical held-out starting executors under equal budgets.

> **Step 14 summary (➕)** Measure creators, not executors: fresh held-out copies, frozen snapshots, three-phase data separation, budget matching, repeated campaigns, paired and hierarchical statistics, sensitivity analysis and an explicit threats table. The headline figure is the Φ trajectory with uncertainty.

Final lesson · Step 15

Practical implementation and end-to-end research roadmap

In our final lesson, we will bring everything together:

- Designing the Python implementation architecture.

- Implementing executor and creator models.

- Constructing the transformation interpreter.

- Implementing conformance and preservation validators.

- Building the adaptive controller, provenance store and replay engine.

- Connecting the system to repair benchmarks.

- Creating a realistic development and experimental roadmap.

- Identifying the minimum viable research prototype and the full MD-RHE system.

I passed Step 14 — Teach me Step 15


---

# Step 15 — Practical Implementation and End-to-End Research Roadmap

> **Course progress (original header):** ## Model-Driven Recursive Harness Engineering · 14 lessons completed · Final lesson · From research design to implementation

Congratulations, Majid! You have reached the final lesson of the MD-RHE course.

> **Step 15 at a glance (➕)**
> - **Goal:** turn MD-RHE into a Python system: models, registry, interpreter, conformance, transformation engine, evaluator, executor evolution, creator model, HOTs, preservation, provenance/rollback, controller.
> - **Principle:** separate the models that describe agent behaviour from the engine that executes and modifies them.
> - **Milestone:** Stage C is the first point at which recursive improvement can be tested.

Throughout the previous fourteen lessons, we developed a research approach for improving agent harnesses and recursively improving their optimizers using model-driven software engineering.

Today, we will translate that approach into a concrete software architecture and implementation plan.

The main question is:

> How can we implement a working MD-RHE system that represents, executes, evaluates, transforms and recursively improves AI agent architectures?

We will continue using our date-library example throughout the implementation.

The directory structures, code fragments and development milestones below are my proposed implementation blueprint. They are consistent with the manuscript's description of typed Python models, PyEcore and model execution, but are not a listing of an inspected or tested existing repository.

## 1. Learning objectives

By the end of this lesson, you should understand how to:

- Organize the complete MD-RHE implementation.
- Represent executor and creator models in Python.
- Connect abstract capabilities to executable functions.
- Implement a restricted model-transformation language.
- Validate and execute executor models.
- Implement generic and specific transformation rules.
- Evolve creators using higher-order transformations.
- Store provenance and reconstruct counterfactual executors.
- Implement the adaptive controller.
- Connect the system to software engineering benchmarks.
- Build a minimal research prototype before developing the complete system.

## 2. The complete system architecture

Recall that MD-RHE contains three main levels:

- The executor performs software engineering tasks.
- The creator improves executor harnesses.
- The controller coordinates their evolution.

However, to implement these levels, we need additional software components.

The main implementation principle is:

**Separate the models that describe agent behavior from the engine that executes and modifies those models.**

This separation enables verification, reproducibility and controlled evolution.

```mermaid
flowchart TB
    subgraph Models["Models (data)"]
        EM["Executor models"]
        CM["Creator models"]
        RM["Rules / diagnostics"]
    end
    subgraph Engine["Engine (trusted code)"]
        REG["Capability registry"]
        INT["Interpreter"]
        VER["Conformance + preservation"]
        TRF["Transformation engine"]
        EVL["Evaluator + contracts"]
        PRV["Provenance + replay"]
        CTL["Controller"]
    end
    Models --> Engine
    Engine -->|"new versions"| Models
```

## 3. Choosing the implementation technologies

For your research prototype, I recommend the following technology stack.

| Component                   | Technology                     | Purpose                                              |
| --------------------------- | ------------------------------ | ---------------------------------------------------- |
| Core engine                 | Python                         | Implement evolution algorithms                       |
| Typed model objects         | Python dataclasses or Pydantic | Represent executors, creators and rules              |
| Metamodel integration       | PyEcore                        | Represent or export Ecore metamodels                 |
| Graph analysis              | NetworkX                       | Reachability and dependency analysis                 |
| Capability execution        | Python functions and adapters  | Implement individual agent capabilities              |
| Optional workflow execution | LangGraph                      | Execute generated workflow implementations           |
| Persistence                 | SQLite initially               | Store models, evidence and transformation records    |
| LLM integration             | Ollama or provider APIs        | Generate diagnoses, patches and typed proposals      |
| Isolated execution          | Docker or equivalent sandbox   | Run repository operations and tests                  |
| Verification tests          | pytest                         | Test the implementation and transformation semantics |
| Experimental analysis       | pandas, SciPy, statsmodels     | Analyze research results                             |

### 3.1 Why start with Python rather than a complete EMF environment?

There are two reasonable approaches.

#### Approach A: Native model-driven tooling

Implement the metamodel using Ecore and employ a graph-transformation or model-transformation framework.

This provides strong alignment with traditional MDE tooling.

#### Approach B: Python-first model-driven implementation

Represent models as explicitly typed Python objects, implement model semantics and transformation operations in an interpreter, and provide Ecore interoperability through PyEcore.

This may simplify integration with modern LLM agents, software repair benchmarks and evaluation infrastructure.

Your manuscript describes an implementation based on the second approach.

My recommendation is to maintain one authoritative model representation and define its semantics clearly.

Generating Ecore from Python classes does not, by itself, establish that the runtime enforces every Ecore constraint. The engine must explicitly implement and test those constraints.

## 4. Recommended project structure

A maintainable implementation should avoid placing creator logic, executor logic and evaluation logic in one Python script.

Here is my recommended repository organization.

```text
mdrhe/
│
├── models/
│   ├── executor.py
│   ├── creator.py
│   ├── capabilities.py
│   ├── rules.py
│   ├── diagnostics.py
│   └── evidence.py
│
├── metamodels/
│   ├── executor.ecore
│   └── creator.ecore
│
├── transformations/
│   ├── matcher.py
│   ├── guards.py
│   ├── actions.py
│   ├── engine.py
│   ├── generic_rules.py
│   └── specific_rules.py
│
├── verification/
│   ├── conformance.py
│   ├── dataflow.py
│   ├── preservation.py
│   └── contracts.py
│
├── runtime/
│   ├── interpreter.py
│   ├── registry.py
│   ├── budget.py
│   └── sandbox.py
│
├── evolution/
│   ├── executor_evolution.py
│   ├── creator_evolution.py
│   ├── selection.py
│   └── hots/
│       ├── learning.py
│       ├── maintenance.py
│       └── synthesis.py
│
├── coordination/
│   ├── monitor.py
│   ├── analyze.py
│   ├── planner.py
│   └── controller.py
│
├── provenance/
│   ├── store.py
│   ├── dependencies.py
│   ├── replay.py
│   └── rollback.py
│
├── benchmarks/
│   ├── date_library/
│   ├── swe_bench/
│   └── document_qa/
│
├── experiments/
│   ├── baselines.py
│   ├── creator_capability.py
│   ├── ablation.py
│   └── metrics.py
│
└── tests/
    ├── test_models.py
    ├── test_transformations.py
    ├── test_conformance.py
    ├── test_preservation.py
    ├── test_controller.py
    └── test_rollback.py
```

This architecture follows the separation of concerns we established throughout the course.

```mermaid
flowchart LR
    models --> transformations
    models --> verification
    models --> runtime
    transformations --> verification
    runtime --> benchmarks
    evolution --> transformations
    evolution --> verification
    evolution --> provenance
    coordination --> evolution
    coordination --> provenance
    experiments --> coordination
```

➕ Dependencies point one way. `coordination` never imports `runtime` internals, and nothing in `models` imports engine code, which keeps the trusted core small and testable.

## 5. Implementation stage 1 — Represent the executor model

Recall $E_0$, the original date-library executor.

```text
Intake
  ↓
RepositorySearch
  ↓
FileLocalization
  ↓
ContextRetrieval
  ↓
PatchGeneration
  ↓
Deliver
```

We should not hard-code this sequence as a chain of Python function calls.

Instead, we should represent it as a data structure that can be inspected and transformed.

### 5.1 Define the core model classes

```python
from dataclasses import dataclass, field
@dataclass(frozen=True)
class Slot:
    name: str
    data_type: str
@dataclass
class State:
    id: str
    capability: str
    inputs: list[Slot] = field(default_factory=list)
    outputs: list[Slot] = field(default_factory=list)
@dataclass(frozen=True)
class Transition:
    source: str
    target: str
    guard: str = "default"
@dataclass(frozen=True)
class Binding:
    source_state: str
    source_slot: str
    target_state: str
    target_slot: str
@dataclass
class ExecutorModel:
    id: str
    initial_state: str
```

Let us understand the responsibilities of these classes.

| Class           | Responsibility                                        |
| --------------- | ----------------------------------------------------- |
| `Slot`          | Describe a named, typed input or output               |
| `State`         | Identify a workflow state and its assigned capability |
| `Transition`    | Represent control flow between states                 |
| `Binding`       | Specify which output supplies a particular input      |
| `ExecutorModel` | Represent the complete executable workflow            |

Notice that the executor model is not a neural model.

It is an explicit software model describing how an LLM and its associated tools should be orchestrated.

The examples use simple Python data structures for teaching. A full implementation should also enforce identifiers, multiplicity, permitted data types, serialization rules and the integrity of object references.

### 5.2 Represent the initial executor

A serialized version of $E_0$ might look like this:

```yaml
id: E0

initial_state: intake

final_states:
  - deliver

states:
  - id: intake
    capability: Intake

  - id: search
    capability: CodeSearch

  - id: pick_file
    capability: FileLocalization

  - id: read_context
    capability: ContextRetrieval

  - id: write_patch
    capability: PatchGeneration

  - id: deliver
    capability: Deliver

transitions:
  - source: intake
    target: search

  - source: search
    target: pick_file

  - source: pick_file
    target: read_context

  - source: read_context
    target: write_patch

  - source: write_patch
    target: deliver
```

This is a simplified serialization showing the workflow structure. The complete model must also contain typed slots and explicit data bindings.

For example:

```yaml
bindings:
  - source_state: intake
    source_slot: issue_report
    target_state: search
    target_slot: issue_report

  - source_state: search
    source_slot: search_results
    target_state: pick_file
    target_slot: search_results
```

The interpreter uses these bindings to determine which actual values flow between states.

## 6. Implementation stage 2 — Connect capabilities to actual behavior

An executor model contains states such as `CodeSearch`.

But how does the system know how to execute that capability?

We introduce a **capability registry**.

For example:

```python
registry = {
    "Intake": read_issue,
    "CodeSearch": search_repository,
    "IssueAnalysis": analyze_issue,
    "FileLocalization": localize_file,
    "ElementLocalization": localize_element,
    "ContextRetrieval": retrieve_context,
    "PatchGeneration": generate_patch,
    "PatchValidation": validate_patch,
    "Deliver": deliver_result,}
```

Each implementation receives the input values specified by its capability interface and returns the declared output values.

Consider:

```python
def localize_file(inputs):
    issue_report = inputs["issue_report"]
    search_results = inputs["search_results"]
    selected_file = llm_select_file(
        issue_report=issue_report,
        candidates=search_results
    )
    return {
        "selected_file": selected_file
    }
```

A capability may use an LLM, conventional program analysis, a search engine, a static analyzer or a combination of these.

The model representation does not require every capability to be LLM-based.

### Why is this useful?

Suppose the executor inserts an `IssueAnalysis` state.

The transformation engine does not need to generate an entire new Python program implementing issue analysis.

It inserts a state referencing the supported capability, and the interpreter resolves that capability through the registry.

This keeps architectural evolution separate from arbitrary executable-code generation.

An actual registry also needs interface definitions, implementation versions and runtime permission requirements.

## 7. Implementation stage 3 — Build the executor interpreter

Now we have:

- An executor model describing the workflow.
- A capability registry containing actual implementations.
- Typed inputs and outputs.
- Transitions and data bindings.

The executor interpreter brings these components together.

### 7.1 What does the interpreter do?

1. Load and validate the executor model.
2. Initialize a runtime context for the current software repair task.
3. Locate the initial state.
4. Resolve the state's required input values using its bindings.
5. Invoke the corresponding capability implementation.
6. Validate and store the resulting output values.
7. Evaluate outgoing transition guards and select the next state.
8. Continue until a final state, a controlled failure or a resource limit is reached.

### 7.2 Runtime context

The executor model represents the static structure.

The runtime context represents the current execution state.

```python
@dataclass
class ExecutionContext:
    task_id: str
    current_state: str
    values: dict
    trace: list
    remaining_steps: int
    remaining_retries: int
```

For a particular date-library repair task, the runtime context might contain:

```text
(intake, issue_report):
    "parse_date('2024-02-30') returns March 1"

(search, search_results):
    ["api.py", "core/calendar.py"]

(pick_file, selected_file):
    "api.py"

(write_patch, patch):
    <generated code modification>
```

The values are indexed by state and slot identifiers to avoid confusion when several states produce outputs with similar names.

### 7.3 Interpreter pseudocode

```python
def execute(model, task, registry, limits):
    require_conformant(model)
    context = initialize_context(
        model, task, limits
    )
    while True:
        if context.remaining_steps <= 0:
            return controlled_budget_failure(context)
        state = model.states[context.current_state]
        inputs = resolve_bindings(
            model, state, context
        )
        validate_input_types(state, inputs)
        implementation = registry[state.capability]
        outputs = bounded_invoke(
            implementation, inputs, limits
        )
        validate_output_types(state, outputs)
        store_outputs(context, state, outputs)
        record_trace(context, state, inputs, outputs)
        context.remaining_steps -= 1
        if state.id in model.final_states:
    # ... [code truncated in the original lesson export]
```

The interpreter must handle errors such as missing input values, invalid output types, unavailable capabilities, ambiguous transitions and external tool failures.

This is teaching pseudocode rather than a complete executable implementation.

In particular, `bounded_invoke` represents an enforcement mechanism that must actually impose the relevant timeouts, tool permissions and resource limits.

### 7.4 What makes this model-driven?

The interpreter does not contain logic like:

```python
if version == "E3":
    analyze_issue()
    localize_element()
    validate_patch()
```

Instead, it interprets states, transitions and bindings.

The same interpreter can execute $E_0$, $E_1$, $E_2$, $E_3$, and previously unseen executor configurations, provided they use supported capabilities and conform to the metamodel.

## 8. Implementation stage 4 — Implement model conformance checks

Recall conditions C1–C6.

A dedicated conformance validator should produce useful diagnostics, rather than only returning `True` or `False`.

```python
@dataclass
class Violation:
    condition: str
    element_id: str
    message: str
@dataclass
class ValidationResult:
    valid: bool
    violations: list[Violation]
```

For example:

```text
Executor E_candidate_17

C4 violation:
    State ValidatePatch reads patch_status,
    but no compatible producer is available.

C5 violation:
    Transition WritePatch → CodeSearch
    introduces a cycle without a budget guard.

Result:
    REJECT
```

### 8.1 Implementing each condition

| Condition | Implementation approach                                                       |
| --------- | ----------------------------------------------------------------------------- |
| C1        | Check initial-state capability, references and types                          |
| C2        | Check default outgoing transitions for non-final states                       |
| C3        | Graph reachability from Intake and reverse reachability from final states     |
| C4        | Type checking and path-sensitive or conservative definite-assignment analysis |
| C5        | Cycle analysis combined with budget-guard and consumption semantics           |
| C6        | Check that required validation precedes delivery on every applicable path     |

NetworkX can simplify graph construction, reachability analysis and dependency traversal.

However, checking whether an executor graph contains a cycle is not enough to establish bounded execution. The actual budget enforcement must also be implemented.

Similarly, finding a path from Intake through validation to Deliver does not prove C6. We must rule out delivery paths that bypass required validation.

### 8.2 Example validation fixture

Consider a candidate executor with the following structure:

```mermaid
flowchart LR
    W["WritePatch"] --> V["ValidatePatch"] --> D["Deliver"]
    W -->|"bypass (should be rejected by C6)"| D
```

The validator must identify the bypass path.

The conformance engine should have automated tests for both valid and invalid workflow fixtures.

## 9. Implementation stage 5 — Build the transformation engine

This is the main model-driven component.

Recall that a model transformation contains:

- A matching pattern.
- Negative application conditions.
- Guards.
- Transformation actions.
- Postconditions.

The transformation engine should interpret these structures rather than execute arbitrary LLM-generated Python code.

### 9.1 Generic rule representation

Consider the generic rule `InsertWorkflowStep`.

```yaml
rule_id: InsertWorkflowStep

parameters:
  new_capability: CapabilityId
  anchor_capability: CapabilityId

pattern:
  - variable: anchor
    capability: parameter.anchor_capability

negative_application_conditions:
  - capability_absent: parameter.new_capability

actions:
  - operation: InsertBefore
    target: anchor
    capability: parameter.new_capability

postconditions:
  - operation: Precedes
    source: inserted_state
    target: anchor
```

This is an illustrative restricted rule language.

The permitted operations are implemented by the trusted transformation engine.

The LLM is allowed to select `InsertWorkflowStep` and provide its parameters. It is not allowed to redefine the meaning of `InsertBefore`.

### 9.2 Applying a rule

```python
def apply_rule(executor, rule, parameters, context):
    validate_parameters(rule, parameters)
    matches = find_matches(
        executor, rule.pattern, parameters
    )
    results = []
    for match in matches:
        if violates_nac(executor, rule, match):
            continue
        if not guard_holds(rule, match, context):
            continue
        candidate = clone_model(executor)
        changes = interpret_actions(
            candidate, rule, match, parameters
        )
        if not postconditions_hold(
            candidate, rule, changes
        ):
            continue
        validation = check_conformance(candidate)
        if not validation.valid:
            continue
        results.append((candidate, changes))
```

The original executor remains unchanged while candidates are generated.

Only a candidate that passes the relevant acceptance checks may replace the committed executor.

### 9.3 Implement the concrete transformation $E_0\rightarrow E_1$

The creator supplies:

```yaml
Rule:
    InsertWorkflowStep

Parameters:
    new_capability = IssueAnalysis
    anchor_capability = FileLocalization
```

The engine matches the state:

```text
id = pick_file
capability = FileLocalization
```

It then performs a structured modification.

For this transformation to be complete, the engine must also:

1. Create the IssueAnalysis state with a unique identifier.
2. Bind its IssueReport input to the appropriate producer.
3. Connect its StructuredIssueAnalysis output to downstream localization.
4. Preserve any necessary existing search-result bindings.
5. Reconnect affected control-flow transitions.
6. Validate the resulting model.

This is important: adding a workflow state without binding its inputs and outputs is not a complete transformation.

| Binding after $E_0 \to E_1$ | Source | Target |
| --- | --- | --- |
| New | intake.issue_report | analyze_issue.issue_report |
| New | search.search_results | analyze_issue.search_results |
| New | analyze_issue.structured_issue_analysis | pick_file.analysis |
| Kept | search.search_results | pick_file.search_results |
| Kept | intake.issue_report | pick_file.issue_report |

In a branching workflow, insertion must additionally account for the relevant incoming transitions and their guards. A generic insertion algorithm that works on a linear pipeline may require additional applicability conditions before being used on arbitrary graphs.

## 10. Implementation stage 6 — Build a behavioral evaluator

Structural validation tells us whether the candidate can be executed according to the model semantics.

Behavioral evaluation tells us whether it is a useful change.

### 10.1 Create a benchmark adapter

A benchmark adapter defines a common interface between the MD-RHE engine and an evaluation environment.

```python
class Benchmark:
    def load_tasks(self, split):
        raise NotImplementedError
    def prepare_environment(self, task):
        raise NotImplementedError
    def score_result(self, task, execution_result):
        raise NotImplementedError
    def cleanup(self, environment):
        raise NotImplementedError
```

The initial implementation could support:

```text
DateLibraryBenchmark
```

Later, you can implement:

```text
SWEBenchBenchmark
DocumentQABenchmark
```

The same MD-RHE engine then interacts with different task environments through their adapters.

### 10.2 The date-library teaching fixture

Create a small isolated test repository containing an intentionally incomplete date validation implementation.

For example:

```python
# core/calendar.py
from datetime import date, timedelta
def _normalize_day(year, month, day):
    return date(year, month, 1) + timedelta(
        days=day - 1
    )
```

This implementation normalizes dates beyond the end of a month.

Consequently:

```text
_normalize_day(2024, 2, 30)
```

returns March 1.

For a library whose contract is to reject invalid calendar dates, this behavior is defective.

Now expose two callers:

```python
def parse_date(value):
    year, month, day = map(int, value.split("-"))
    return _normalize_day(year, month, day)
def date_from_parts(year, month, day):
    return _normalize_day(year, month, day)
```

The tests should check:

- Invalid dates are rejected through `parse_date`.
- Invalid dates are rejected through `date_from_parts`.
- Valid dates continue to work.
- Leap-year dates are handled correctly.

In this fixture, repairing only the public wrapper is insufficient.

The shared helper is the relevant common repair location.

This creates a concrete environment in which we can demonstrate the motivation for introducing IssueAnalysis and ElementLocalization.

The fixture is an original teaching implementation of the running example, not an assertion about the source code of a particular production date library.

### 10.3 Represent evaluation results

```python
@dataclass
class EvaluationResult:
    executor_id: str
    resolved_tasks: int
    total_tasks: int
    per_task_type_scores: dict[str, float]
    harness_errors: int
    llm_calls: int
    token_cost: int
    execution_time: float
    rule_metrics: dict[str, float]
    @property
    def resolution_rate(self):
        return self.resolved_tasks / self.total_tasks
```

A production evaluator should also represent inconclusive executions, timeouts and infrastructure failures explicitly, rather than silently treating them as ordinary resolved or unresolved tasks.

The behavioral contract consumes these results.

## 11. Implementation stage 7 — Implement executor evolution

Now we can connect the transformation engine and evaluator.

The executor evolution engine performs candidate generation, structural filtering, evaluation and selection.

#### Simplified algorithm

```python
def evolve_executor(creator, executor, problems, knowledge):
    if not problems:
        return executor
    proposals = select_candidates(
        creator=creator,
        executor=executor,
        problems=problems,
        knowledge=knowledge,
        limit=K
    )
    baseline = evaluate(executor)
    accepted = []
    for proposal in proposals:
        candidates = apply_rule(
            executor,
            proposal.rule,
            proposal.parameters,
            proposal.context
        )
        for candidate, changes in candidates:
            if not evaluation_budget_available():
                break
            if is_duplicate(candidate, knowledge):
                continue
            result = evaluate(candidate)
            if behavioral_contract(
    # ... [code truncated in the original lesson export]
```

The implementation must enforce the candidate and resource budgets across the complete search, including cases where a rule produces multiple graph matches.

All evaluated proposals, including rejected ones, should be recorded because their histories support later guard refinement and rule maintenance.

Also notice that the creator does not execute an arbitrary code-generation instruction to rewrite the harness. It produces a proposal that the transformation engine interprets.

## 12. Implementation stage 8 — Implement the creator model

Until now, we have implemented the machinery that improves executor models.

We also need to represent the optimizer itself as a model.

### 12.1 Creator metamodel

From Step 9, recall that creator configuration contains:

- Diagnostic rules.
- Generic transformation rules.
- Specific transformation rules.
- The selection strategy.
- Permitted higher-order transformations.
- The frozen flag.

A simplified Python representation is:

```python
@dataclass
class CreatorModel:
    id: str
    diagnostic_rules: list
    generic_rules: list
    specific_rules: list
    selection_strategy: str
    permitted_hots: list[str]
    frozen: bool = False
```

The complete implementation should use explicit types for each rule category instead of unrestricted lists.

Rule usage statistics belong to the knowledge store, rather than to the frozen creator configuration.

### 12.2 Initial creator

The initial creator $C_0$ can be represented as:

```yaml
id: C0

diagnostic_rules:
  - WrongFileLocalization
  - WrongElementLocalization
  - InvalidPatch

generic_rules:
  - InsertWorkflowStep
  - RemoveWorkflowStep
  - ModifyTransition
  - ModifyBinding
  - ModifyCapabilityParameter

specific_rules: []

selection_strategy: learned_first

permitted_hots:
  - Reify
  - ComposeRules
  - GeneralizePattern
  - RefineGuard
  - IntroduceValidation
  - ResolveConflict
  - DeprecateRule
  - TuneSelectionPolicy
  - MineDiagnostic
  - SynthesizeRule
  - SpecializeForTask

frozen: false
```

The creator begins with generic architectural editing capability.

It does not yet know the specific improvements that will prove effective in the date-library environment.

The names of the generic rules above illustrate a possible implementation vocabulary.

### 12.3 Diagnostic rules

Suppose the executor generates a patch that modifies `api.py`, while another caller of the underlying helper still fails.

The creator receives observable execution evidence.

A diagnostic rule may classify this as inadequate localization or incomplete repair.

```text
Evidence:
    Modified file: api.py
    Public parser test: PASS
    Shared-helper caller test: FAIL

Possible diagnosis:
    WrongFileLocalization
```

The diagnosis is an inference, not guaranteed ground truth.

The creator then retrieves transformation rules that address the diagnosed problem.

This is why the knowledge store must retain both the original observations and the diagnostic interpretation rather than replacing observations with the creator's hypothesis.

## 13. Implementation stage 9 — Implement higher-order transformations

A higher-order transformation receives a creator model and associated knowledge and produces a candidate creator model.

Let us implement one of the most important operators: Reify.

### 13.1 Reify implementation

Recall the successful transformation:

$$
TA_1:E_0\rightarrow E_1
$$

The creator initially used a generic rule:

```text
InsertWorkflowStep
```

with the parameters:

```text
new_capability = IssueAnalysis
anchor_capability = FileLocalization
```

Reify converts this application into a reusable specific rule.

A simplified Reify implementation could be:

```python
def reify(creator, knowledge):
    candidates = []
    for ta in knowledge.unreified_validated_applications():
        learned_rule = derive_specific_rule(
            generic_rule=ta.rule_definition,
            parameters=ta.parameters,
            matched_elements=ta.matches,
            changes=ta.changes,
            context=ta.context
        )
        candidate = clone_model(creator)
        candidate.specific_rules.append(
            learned_rule
        )
        candidates.append(candidate)
    return candidates
```

The derived rule must reference supported capabilities and actions.

It must not blindly capture repository-specific state identifiers that prevent transfer.

### 13.2 Implement the remaining ten operators

Each HOT can follow a common interface.

```python
class CreatorOperator:
    def applicable(self, creator, knowledge):
        raise NotImplementedError
    def propose(self, creator, knowledge):
        raise NotImplementedError
```

Then each operator has a focused responsibility.

| Operator            | Implementation responsibility                             |
| ------------------- | --------------------------------------------------------- |
| Reify               | Derive specific rules from validated generic applications |
| ComposeRules        | Combine suitable dependent rule applications              |
| GeneralizePattern   | Replace unnecessarily specific matching conditions        |
| RefineGuard         | Introduce evidence-supported applicability restrictions   |
| IntroduceValidation | Attach rule-specific evaluation constraints               |
| ResolveConflict     | Introduce conditions preventing identified rule conflicts |
| DeprecateRule       | Retire inappropriate or superseded rules                  |
| TuneSelectionPolicy | Change candidate ranking or selection strategy            |
| MineDiagnostic      | Propose a rule recognizing recurring unexplained failures |
| SynthesizeRule      | Propose a new transformation in the restricted language   |
| SpecializeForTask   | Derive a task-specific rule variant                       |

I recommend implementing Reify first, then preservation testing, before attempting the remaining operators.

Reify provides a relatively direct mechanism for demonstrating the transition from successful executor improvement to explicit creator learning.

## 14. Implementation stage 10 — Build creator preservation testing

Every candidate creator must preserve its predecessor's previously passing reproduction tests.

### 14.1 Preservation record

We need a representation of recorded transformation abilities.

```python
@dataclass
class PreservationTest:
    id: str
    transformation_id: str
    before_model_id: str
    expected_after_model_id: str
    recorded_context: dict
    active: bool = True
```

Suppose the test is derived from $TA_1$.

```text
Input:
    E0

Expected output:
    E1

Recorded context:
    Insufficient issue understanding
```

The test passes when at least one usable specific rule can reproduce the expected result under the recorded context.

### 14.2 Executing the test

```python
def passes_preservation_test(creator, test, store):
    before = store.load_model(
        test.before_model_id
    )
    expected = store.load_model(
        test.expected_after_model_id
    )
    for rule in usable_specific_rules(creator):
        candidates = reproduce_application(
            before,
            rule,
            test.recorded_context
        )
        for candidate in candidates:
            if equivalent_models(candidate, expected):
                return True
    return False
```

The equivalence checker requires careful implementation.

Two models should not be considered different merely because their nonsemantic state identifiers differ.

However, state renaming must preserve:

- Capability assignments.
- Typed interfaces.
- Transition structure.
- Guards.
- Data bindings.
- Relevant configuration attributes.

This is structural reproduction, not a proof that the two models have identical behavior for every input.

### 14.3 Creator acceptance

```python
def accept_creator(current, candidate, suite):
    if not conforms_to_creator_metamodel(candidate):
        return False
    previous_passes = passed_tests(current, suite)
    candidate_passes = passed_tests(candidate, suite)
    return previous_passes.issubset(
        candidate_passes
    )
```

Every candidate comparison uses the same preservation-suite snapshot.

Newly learned capabilities and controller-approved retirement of invalidated obligations are handled in separate, explicitly recorded operations.

### 14.4 Creator evolution procedure

```python
def evolve_creator(creator, knowledge):
    if creator.frozen:
        return creator
    current = creator
    for operator in ordered_operators(current):
        if not operator.applicable(current, knowledge):
            continue
        proposals = operator.propose(
            current, knowledge
        )
        for candidate in proposals:
            suite = knowledge.preservation_snapshot()
            if accept_creator(current, candidate, suite):
                current = commit_creator_change(
                    previous=current,
                    candidate=candidate,
                    operator=operator,
                    knowledge=knowledge
                )
    return current
```

Notice that the output of one accepted operator becomes the input configuration for subsequent operators.

The creator does not need to rewrite its own Python implementation.

Its knowledge evolves through explicit changes to its creator model.

## 15. Implementation stage 11 — Build the knowledge and provenance store

The knowledge store connects all components.

For the first prototype, SQLite combined with serialized immutable model snapshots should be sufficient.

There is no need to begin with a distributed graph database or a complex microservice architecture.

### 15.1 Recommended database tables

| Table                         | Stored information                                  |
| ----------------------------- | --------------------------------------------------- |
| `executor_versions`           | Executor model snapshots and identifiers            |
| `creator_versions`            | Creator configuration snapshots                     |
| `rule_versions`               | Transformation and diagnostic definitions           |
| `transformation_applications` | Concrete transformation application records         |
| `transformation_dependencies` | Dependency relationships between applications       |
| `evaluations`                 | Candidate and committed executor evaluation results |
| `execution_traces`            | Runtime observations and errors                     |
| `preservation_tests`          | Reproduction obligations and their status           |
| `hot_applications`            | Proposed and accepted creator modifications         |
| `controller_decisions`        | Evolution state and selected action                 |
| `rollback_records`            | Investigated and accepted counterfactual recoveries |
| `rule_usage_statistics`       | Historical rule usage and outcomes                  |

### 15.2 Model version storage

Each committed model should have an immutable snapshot.

For example:

```text
E0:
    initial executor

E1:
    parent = E0
    application = TA1

E2:
    parent = E1
    application = TA2

E3:
    parent = E2
    application = TA3
```

Canonical serialization and content hashes help detect accidental modification and exact duplicates.

If two models differ only in state names, additional canonicalization or structural equivalence analysis is needed to detect semantic-identifier-independent duplication.

### 15.3 Transformation application record

```python
@dataclass
class TransformationApplication:
    id: str
    rule_id: str
    rule_version: str
    input_model_id: str
    output_model_id: str
    parameters: dict
    matched_elements: list[str]
    created_elements: list[str]
    used_elements: list[str]
    context: dict
    evaluation_id: str
    status: str
```

The applicable rule version must be preserved. Otherwise, a later creator evolution may change the rule's definition and undermine faithful replay.

### 15.4 Dependency graph

A direct dependency can be computed from provenance.

```python
def depends_on(later, earlier):
    used = set(later.used_elements)
    created = set(earlier.created_elements)
    return bool(used.intersection(created))
```

This illustrates the manuscript's state-creation dependency principle.

Additional dependency categories may be useful for modifications to transitions, attributes and data bindings, provided their semantics are defined and evaluated.

## 16. Implementation stage 12 — Build dependency-aware rollback

Recall the current executor lineage:

$$
TA_1,TA_2,TA_3,TA_4,TA_5,TA_6
$$

The rollback engine identifies a root application, computes its dependency closure and reconstructs the remaining history.

Using NetworkX:

```python
import networkx as nx
def removal_set(graph, root):
    return {root} | nx.descendants(graph, root)
```

This assumes each edge points from a prerequisite application to its dependent application.

Replay then reconstructs the alternative model from the initial executor.

```python
def replay(initial_model, lineage, removed):
    current = clone_model(initial_model)
    replayed = []
    for record in lineage:
        if record.id in removed:
            continue
        candidate = reapply_recorded_application(
            current, record
        )
        if candidate is None:
            record_replay_failure(record)
            continue
        if not check_conformance(candidate).valid:
            record_replay_failure(record)
            continue
        current = candidate
        replayed.append(record.id)
    return current, replayed
```

The full implementation must account for additional dependency omissions caused by failed replay attempts.

It must also ensure that the original model and its committed lineage remain unchanged until a recovery candidate is accepted.

Once the best reconstructed executor has been evaluated, the controller accepts it only if the required rollback improvement is achieved.

The accepted recovery updates:

- The active executor lineage.
- The status of rules learned from removed applications.
- The associated active preservation obligations.
- The trusted rollback and provenance records.

These updates should be coordinated as one consistent commit.

## 17. Implementation stage 13 — Build the adaptive controller

We are now ready to connect all the previously implemented modules.

The controller must not contain the actual implementations of Reify, rule matching, replay or capability execution.

Its responsibility is coordination.

### 17.1 The evolution state

```python
@dataclass
class EvolutionState:
    recent_score: float
    latest_batch_has_failures: bool
    coverage: float
    novelty: float
    unresolved_streak: int
    creator_stall: int
    pending_learning: int
    regressed_task_types: list[str]
    new_task_type: bool
    creator_frozen: bool
    available_runs: int
    remaining_budget: float
    reserve_budget: float
```

The monitor and analyzer calculate these signals from stored execution and evolution history.

### 17.2 Controller procedure

```python
def run_campaign(initial_creator, initial_executor,
                 task_stream, knowledge, budget):
    creator = initial_creator
    executor = initial_executor
    for batch in task_stream:
        if not budget.permits_observation():
            break
        evidence = run_batch(
            executor, batch, budget
        )
        knowledge.store_evidence(evidence)
        problems = diagnose(
            creator, evidence, knowledge
        )
        state = observe(
            creator,
            executor,
            problems,
            knowledge,
            budget
        )
        action = plan(state)
        knowledge.record_decision(
            state, action
        )
        creator, executor = execute_action(
    # ... [code truncated in the original lesson export]
```

Here, `plan` implements the four prioritized decision rules studied in Step 11.

The pseudocode treats suspension as stopping the current campaign. A resumed or online campaign can define a separate budget-replenishment policy.

The crucial point is that the controller uses explicit observations rather than asking an unrestricted LLM to decide and perform any desired modification.

## 18. End-to-end demonstration: The first working prototype

We can now simulate the intended behavior of the initial MD-RHE research prototype.

#### Interactive MD-RHE implementation walkthrough

E0

E₀E₁E₂E₃

### Initial executor

> 🖱️ **Original figure/widget content:** Transformation applied · None · Creator knowledge · No learned specific rules

The executor patches the public wrapper instead of the shared helper.

PreviousNext transformation

Conceptual demonstration of successive transformations. This walkthrough does not execute Python code or measure actual repair performance.

| Version | Transformation applied | Creator knowledge | Behaviour |
| --- | --- | --- | --- |
| E₀ | None | No learned rules | Patches the public wrapper |
| E₁ | TA₁ IssueAnalysis | R₁ after Reify | Finds the shared helper |
| E₂ | TA₂ ElementLocalization | R₂ | Edits the right function |
| E₃ | TA₃ PatchValidation + bounded retry | R₃ | Rejects failing patches |

### What happens internally during each transformation?

For the first operation:

1. The interpreter executes $E_0$.
2. It records the unsuccessful repair attempt.
3. The diagnostic engine identifies possible inadequate issue understanding.
4. The creator proposes `InsertWorkflowStep`.
5. The transformation engine constructs candidate $E_1$.
6. The conformance validator checks $E_1$.
7. The benchmark evaluates $E_1$.
8. The behavioral contract determines acceptance.
9. The provenance store records the accepted application $TA_1$.
10. In a subsequent creator evolution phase, Reify can derive $R_1$.

The next executor improvement may reuse learned knowledge or instantiate additional generic rules.

This closes the recursive feedback loop.

## 19. Testing strategy for MD-RHE

Before running expensive LLM campaigns, you should establish that the implementation behaves according to the specified semantics.

I recommend four levels of testing.

### 19.1 Unit tests

These test individual components.

```python
def test_valid_executor_conforms():
    assert check_conformance(E0).valid
def test_invalid_binding_rejected():
    result = check_conformance(broken_binding_model)
    assert not result.valid
def test_frozen_creator_unchanged():
    result = evolve_creator(frozen_creator, knowledge)
    assert result == frozen_creator
```

### 19.2 Transformation tests

These check whether specific rules produce the expected model changes.

```python
def test_insert_issue_analysis():
    candidate = apply_insert_state(
        E0,
        capability="IssueAnalysis",
        before="pick_file"
    )
    assert has_capability(
        candidate, "IssueAnalysis"
    )
    assert check_conformance(candidate).valid
    assert not has_capability(
        E0, "IssueAnalysis"
    )
```

The last assertion ensures the original executor was not modified while constructing the candidate.

### 19.3 Evolution invariant tests

These test whether the engine enforces governance properties across entire sequences of operations.

Examples include:

- Rejecting a creator that loses a previously passing preservation capability.
- Rejecting a transformation that bypasses mandatory validation.
- Maintaining bounded workflow execution.
- Preventing the creator from overriding the protected improvement threshold.
- Keeping frozen creator configuration unchanged.
- Producing valid replay versions.
- Recording every committed modification.

Property-based testing can generate many model and rule combinations to reveal unexpected failures in these invariants.

### 19.4 End-to-end integration tests

These test the complete feedback loop.

| Test scenario                               | Expected behavior                    |
| ------------------------------------------- | ------------------------------------ |
| Initial date-library repair fails           | Evidence and diagnosis recorded      |
| Valid IssueAnalysis insertion               | Candidate executor produced          |
| Candidate improves measured repair behavior | Transformation accepted              |
| Reify is applicable                         | Specific rule proposed               |
| Reify preserves existing capabilities       | Creator modification accepted        |
| Creator has sufficient knowledge            | Controller may freeze it             |
| New task type arrives                       | Controller resumes creator evolution |
| Cumulative regression occurs                | Controller investigates rollback     |
| No acceptable counterfactual found          | Current executor retained            |
| Budget reserve reached                      | Ordinary evolution suspended         |

First use scripted or deterministic LLM fixtures to test control logic.

Then replace scripted responses with actual LLM calls to investigate real optimization behavior.

Scripted tests establish implementation correctness under controlled scenarios. They cannot establish empirical recursive improvement.

## 20. Minimum viable research prototype

It is not necessary to implement all eleven HOTs, two application domains and every baseline on the first day.

I recommend a staged minimum viable prototype.

#### Stage A — Minimum model-driven executor

- Typed executor models.
- Capability registry.
- Workflow interpreter.
- Conformance checking.
- Date-library benchmark.
  ### **Stage B — Executor optimization**
- Generic insertion and modification rules.
- Candidate generation.
- Behavioral evaluation contract.
- Model snapshots and provenance.
  ### **Stage C — Recursive improvement prototype**
- Creator metamodel.
- Reify.
- Creator preservation testing.
- Adaptive freezing and resumption.
- Held-out creator capability measurement.
  ### **Stage D — Full MD-RHE research system**
- Remaining learning and maintenance operators.
- LLM-assisted rule discovery.
- Cross-generation rollback.
- SWE-bench and QA adapters.
- Controlled baselines and ablation studies.

  Progress bars indicate the proposed development stages, not the current implementation completion status.

The earliest milestone capable of testing the central recursive improvement hypothesis is Stage C.

Stages A and B can demonstrate model-driven executor optimization, but they are not sufficient to evaluate creator-level improvement.

Stage D is required for a fuller evaluation of the complete approach described in the manuscript.

```mermaid
flowchart LR
    A["Stage A<br/>models · registry · interpreter · C1–C6 · date fixture"] --> B["Stage B<br/>generic rules · candidates · contract · provenance"] --> C["Stage C<br/>creator model · Reify · preservation · freeze/resume · Φ"] --> D["Stage D<br/>all HOTs · LLM discovery · rollback · SWE-bench · ablations"]
    style C fill:#d6f5d6,stroke:#090
```

## 21. Suggested research implementation roadmap

For your AI4SE4AI Lab, I would organize the work into the following dependency-aware milestones.

These are illustrative planning estimates rather than a commitment about actual delivery dates.

#### Illustrative 12-week prototype development plan

The schedule assumes suitable implementation capacity and reusable benchmark infrastructure. Full experiments, remaining HOTs and cross-domain evaluation may require additional time.

➕ *(The 12-week chart was not captured. One plausible plan consistent with Stages A–C, illustrative only.)*

```mermaid
gantt
    title Illustrative 12-week prototype plan
    dateFormat  X
    axisFormat  W%s
    section Stage A
    Models, registry, interpreter      :a1, 0, 3
    Conformance C1–C6 + date fixture   :a2, 2, 3
    section Stage B
    Transformation engine + generic rules :b1, 4, 3
    Contract + provenance store        :b2, 5, 2
    section Stage C
    Creator model + Reify              :c1, 7, 2
    Preservation + freeze/resume       :c2, 8, 2
    Held-out Φ pilot                   :c3, 10, 2
```

### Possible research team responsibilities

| Role                            | Responsibilities                                                              |
| ------------------------------- | ----------------------------------------------------------------------------- |
| MDE researcher                  | Metamodels, transformation semantics, matching and equivalence                |
| Agent systems researcher        | Capability registry, LLM adapters and interpreter                             |
| Software reliability researcher | Conformance, preservation, rollback and testing                               |
| Empirical SE researcher         | Benchmark environments, fair baselines and reproducible experiments           |
| Research lead                   | Research hypotheses, architectural consistency and interpretation of findings |

This allocation can help parallelize work while retaining well-defined component interfaces.

## 22. Course recap — All fifteen lessons

### Model-Driven Recursive Harness Engineering

> 🖱️ **Original figure/widget content:** **Foundations** · 1\. Agents and harness engineering · 2\. Creator–executor architecture · 3\. Recursive improvement and Φ

#### Model-driven executor evolution

> 🖱️ **Original figure/widget content:** 4\. Executor metamodels and capability representation · 5\. Model-to-model transformations · 6\. Conformance and execution semantics · 7\. Executor improvement mechanisms · 8\. Behavioral acceptance and evaluation

#### Recursive creator evolution

> 🖱️ **Original figure/widget content:** 9\. Creator representation · 10\. Higher-order transformations · 11\. Adaptive coordination · 12\. Provenance and counterfactual rollback

#### Research and engineering

> 🖱️ **Original figure/widget content:** 13\. Trust boundaries and invariants · 14\. Empirical evaluation · 15\. Implementation and research roadmap

Four complementary learning modules, from theoretical foundations to practical research implementation.

```mermaid
flowchart LR
    F["Foundations<br/>1–3"] --> X["Model-driven executor evolution<br/>4–8"] --> R["Recursive creator evolution<br/>9–12"] --> S["Research and engineering<br/>13–15"]
```

Let us summarize the entire approach in one expression.

$$
\boxed{ \text{MD-RHE}= \begin{aligned} &\text{Explicit agent models}\\ +{}&\text{Verifiable transformations}\\ +{}&\text{Reusable improvement knowledge}\\ +{}&\text{Adaptive coordination}\\ +{}&\text{Dependency-aware recovery} \end{aligned} }
$$

Its central hypothesis is that these software engineering mechanisms can support more stable, transferable and cumulative recursive harness improvement.

The ultimate empirical measure is not the number of rules learned or transformations performed.

It is whether successive creators become more effective at improving unfamiliar executors:

$$
\Phi(C_t)
$$

That remains the central property your experimental campaign must establish.

## 23. Final course cheat sheet

| Component            | Primary responsibility              | Input                                 | Output                   |
| -------------------- | ----------------------------------- | ------------------------------------- | ------------------------ |
| Executor             | Solve tasks                         | Task specification                    | Task result              |
| Creator              | Propose harness improvements        | Executor and evidence                 | Transformation proposals |
| Executor metamodel   | Define valid workflow models        | Executor candidate                    | Conformance result       |
| Creator metamodel    | Define valid creator configurations | Creator candidate                     | Conformance result       |
| M2M engine           | Modify executor models              | Model and rule                        | Candidate executor       |
| HOT engine           | Modify creator knowledge            | Creator and history                   | Candidate creator        |
| Behavioral contract  | Evaluate executor changes           | Baseline and candidate results        | Accept/reject            |
| Preservation suite   | Preserve acquired capabilities      | Current and candidate creators        | Accept/reject            |
| Adaptive controller  | Coordinate evolution                | Evolution state                       | Selected action          |
| Provenance store     | Record evolution history            | Models and application records        | Traceable lineage        |
| Rollback engine      | Recover from cumulative harm        | Lineage and dependencies              | Counterfactual executor  |
| $\Phi$ evaluator | Measure creator effectiveness       | Frozen creator and held-out portfolio | Creator capability score |

## 24. Final implementation quiz

Complete this final quiz to test whether you understand how the entire system fits together.

An executor model contains a state with capability FileLocalization. Which component should resolve that abstract capability to its actual executable implementation?

> 🖱️ **Original figure/widget content:** 1 of 5 · AThe capability registry · BThe behavioral acceptance contract · CThe provenance dependency graph · DThe creator preservation suite · Next · Give feedback

> ✅ **Answer (➕):** A — the capability registry.

> **Step 15 summary (➕)** Build bottom-up and test the invariants before spending LLM budget: Stage A–B for model-driven executor optimisation, Stage C for the first real test of recursive improvement, Stage D for the full study. Scripted LLM fixtures test the control logic. Only real campaigns measured by Φ test the hypothesis.

## Final lesson completed

> 🖱️ **Original figure/widget content:** Model-Driven Recursive Harness Engineering · 15 of 15 lessons delivered · Final assessment remaining

You now have the theoretical foundations, transformation mechanisms, adaptive architecture, empirical methodology and implementation blueprint for MD-RHE.

I passed Step 15 — Start the final assessment

---

# Appendix A — Consolidated notation

| Symbol | Meaning | Introduced |
| --- | --- | --- |
| $A=(M,H)$ | Agent = LLM + harness | §1.1 |
| $M$, $M_E$, $M_C$ | Underlying LLM (generic, executor's, creator's) | §1.1, §2.2 |
| $H$, $H_0$, $H_E^i$, $H_C^k$ | Harness (generic, initial, executor version $i$, creator version $k$); $H_0 \equiv H_E^0$ | §1.1, §2.2 |
| $E_i=(M_E,H_E^i)$ | Executor version $i$ | §1.4, §2.2 |
| $C_k=(M_C,H_C^k)$ | Creator version $k$ | §2.2 |
| $\widetilde{E}_0$ | A different, newly introduced executor | §2.8 |
| $E_i \xrightarrow{C_k} E_{i+1}$ | Executor evolution driven by creator $C_k$ | §2.6 |
| $\mathrm{TA}_j$ | Transformation application $j$ (one use of a rule on one model) | §3.2 |
| $R_j$ | Learned transformation rule $j$ in the creator's library | §3.2, §3.9 |
| $Q(E)$ | Executor quality (e.g., issue resolution rate) | §3.4 |
| $\mathcal{I}_B(C,E)$ | Executor produced when frozen creator $C$ improves $E$ under budget $B$ | §3.4 |
| $\Delta_B(C,E)$ | Improvement gain $Q(\mathcal{I}_B(C,E)) - Q(E)$ | §3.4 |
| $\mathcal{E}_{\mathrm{held}}$ | Portfolio of held-out executors | §3.6 |
| $\Phi_B(C)$ | Creator capability: mean expected gain over $\mathcal{E}_{\mathrm{held}}$ under budget $B$ | §3.6 |
| $\mathbb{E}[\cdot]$ | Expectation over stochastic executions | §3.6 |
| $MM_E$ | Executor metamodel (M2) | §4.3 |
| $E_j \models MM_E$ | $E_j$ conforms to $MM_E$ (structure + well-formedness constraints) | §4.3 |
| $\mathsf{Cap}$ | Capability vocabulary | §4.7 |
| $\mathit{cap}: S \to \mathsf{Cap}$ | Capability assignment of states | §4.7 |
| $c=\langle id, in_c, out_c, P_c, U_c\rangle$ | Capability: id, typed inputs, typed outputs, permitted parameters, required tools | §4.8 |
| $\sigma$ | Runtime store: slot → runtime value (partial map) | §4.10 |
| $E=\langle S,T,s_0,F,\mathit{cap},\Theta,U,B_E\rangle$ | Formal executor | §4.13 |
| $S$, $T$, $s_0$, $F$ | States, guarded transitions, initial state, terminal states | §4.13 |
| $\Theta$, $U$, $B_E$ | State parameters/instructions, available tools, execution budget | §4.13 |
| $G$ | Guard language; $T \subseteq S \times G \times S$ | §4.13 |
| pp | Percentage points (absolute difference of percentages) | §2.4 |


### Notation introduced in Steps 5–15

| Symbol | Meaning | Step |
| --- | --- | --- |
| $\mathcal T: M_{\text{source}}\to M_{\text{target}}$ | Model-to-model transformation | 5 |
| $R=\langle P_R,N_R,g_R,A_R,Q_R,I_R,D_R\rangle$ | Rule: pattern, NAC, guard, actions, postconditions, invariants, failure types | 5 |
| $m=\{l\mapsto\text{PickFile}\}$ | Match binding pattern variables to model elements | 5 |
| $I_R^{\text{static}}$, $I_R^{\text{behavioural}}$ | Static vs. behavioural invariants of a rule | 5 |
| $\mathit{Applicable}$, $\mathit{Valid}$, $\mathit{Acc}_\Omega$ | The three gates | 5 |
| $C_1$–$C_6$, $\mathit{Conforms}(E)=\bigwedge_i C_i(E)$ | Structural conformance conditions | 6 |
| $G_E=(S,T)$, $\mathit{Reach}(s)$ | Workflow graph, reachable set | 6 |
| $IN(s)$, $OUT(s)$, $Gen(s)$, $Kill(s)$, $Req(s)$, $Pred(s)$ | Must data-flow analysis | 6 |
| $a \mathrel{\mathrm{dom}} b$ | $a$ dominates $b$ | 6 |
| $\gamma=\langle s,\sigma,b\rangle$, $\gamma\to\gamma'$ | Runtime configuration and one execution step | 6 |
| $\tau=\langle e_0,\dots,e_n\rangle$ | Execution trace | 7 |
| $MM_{Ev}$ | Evidence metamodel | 7 |
| $D=\langle P_D,f_D,c_D\rangle$ | Diagnostic rule: predicate, failure type, suspected capability | 7 |
| $F_{\text{search}},F_{\text{selected}},F_{\text{reference}}$ | File sets used by the localization predicate | 7 |
| $G_f$ | Failure group for failure type $f$ | 7 |
| $\operatorname{Priority}(f)=n_f\hat p_f/\hat c_f$ | Failure prioritisation heuristic | 7 |
| $\mathcal D_{dev}=\mathcal D_{SL}\cup\mathcal D_{ML}$ | Development portfolio by task category | 8 |
| $r(E,t)$, $Q(E,\mathcal D)$, $Q_k$, $w_k$ | Per-task success, quality, category quality, weight | 8 |
| $B_1$–$B_5$, $\operatorname{Acc}_\Omega(E',E)$ | Behavioural contract | 8 |
| $\delta=0.02$, $\epsilon=0.10$, $\rho=0.15$, $\lambda$ | Min gain, max per-step loss, cumulative trigger, relative cost increase | 8 |
| $k^*$ | Motivating task category | 8 |
| $H(E,\mathcal D)$, $\overline C(E)$ | Harness errors, mean cost | 8 |
| $MM_C$, $C_i=\langle D_i,G_i,R_i,\Pi_i,\mathcal H_i,f_i\rangle$ | Creator metamodel and model | 9 |
| $K_i=\langle U_i,V_i,P_i\rangle$ | Creator knowledge: statistics, experiences, provenance | 9 |
| $\mathcal T_E$, $\mathcal T_C$ | Executor- vs. creator-level transformations | 9 |
| $\mathcal S_t=\langle C_i,E_j,K_t\rangle$ | System state | 9 |
| $H(C_i,K_i)$, $R_{12}=R_2\circ R_1$ | Creator evolution operator, rule composition | 10 |
| $\operatorname{Pass}(C,S)$ | Preservation tests passed on suite snapshot $S$ | 10 |
| $\Sigma_t=(\hat q_t,\kappa_t,\nu_t,u_t,z_t,Rg_t,p_t,b_t)$ | Evolution state | 11 |
| $q^\star,\kappa^\star,\nu^\star,u^\star$ | Controller thresholds | 11 |
| $G_{dep}=(V_{TA},A_{dep})$, $D(x)$ | Dependency graph, dependency closure | 12 |
| $E_{\setminus TA_4}$ | Counterfactual executor without $TA_4$ and its dependents | 12 |
| $\Gamma(C)$ | Creator configuration (frozen-invariant object) | 13 |
| $\delta_0$, $\delta_C$, $\delta_{\text{effective}}=\max(\delta_0,\delta_C)$ | Non-weakening | 13 |
| $G_T$, $\Delta_t$, $N^-$, $L^-$ | Net gain, generation-wise gain, number and magnitude of drops | 14 |
| $d_i$, $\bar d$ | Paired differences between methods | 14 |

---

# Appendix B — Glossary

| Term | Definition |
| --- | --- |
| **Agent** | An LLM plus the harness that lets it act in an environment: $A=(M,H)$. |
| **Harness** | The software around an LLM: workflow, prompts, tools, context management, decision policies, resource limits, termination conditions. |
| **Executor** | The agent that solves tasks (here: repairs software). |
| **Creator** | The agent that proposes modifications to an executor's harness. |
| **Trusted infrastructure** | Components the creator cannot modify: evaluator, conformance checker, acceptance criteria, controller, provenance store. |
| **Execution evidence** | Process data (trace, store snapshots) and outcome data (test results) from executor runs, given to the creator together with the harness model. |
| **Iterative harness improvement** | Executor evolves under a fixed creator. |
| **Recursive harness improvement (RHI)** | The creator also evolves and becomes better at improving executors, as measured by $\Phi$. |
| **Strong RHI** | $\Phi$ strictly increases every generation. |
| **Weak (monotonic) RHI** | $\Phi$ never decreases and the final creator is strictly better than the initial one. The manuscript's target. |
| **Creator regression** | A later creator generation has lower $\Phi$ than an earlier one. |
| **Transformation (rule)** | A reusable, parameterized harness edit, e.g., "insert IssueAnalysis before FileLocalization". |
| **Transformation application (TA)** | One application of a rule to one model. |
| **Model** | An explicit representation of selected properties of a system (M1). |
| **Metamodel** | The language that defines which models are valid (M2). |
| **Meta-metamodel** | The language used to define metamodels; here Ecore (M3). |
| **Conformance ($\models$)** | A model satisfies its metamodel's structure and well-formedness constraints. |
| **Ecore / EMF / PyEcore** | Eclipse's metamodelling language / framework / Python implementation. |
| **Capability** | The semantic role and typed interface of an operation, independent of the state's name. |
| **Slot** | A named, typed (and possibly optional) unit of information consumed or produced by a capability. |
| **Runtime store (σ)** | Per-execution mapping from slots to values (M0). |
| **Guard** | A boolean condition that enables a transition. |
| **Control flow / data flow** | Which state runs next / which information flows between states. |
| **Capability registry** | Mapping from capability names to their implementations. |
| **Model interpreter** | Executes a model directly by walking its states and transitions. |
| **Model-to-code generation** | Produces executable code (e.g., a LangGraph graph) from a model. |
| **Endogenous transformation** | A model transformation whose source and target conform to the same metamodel. |
| **NAC (negative application condition)** | A condition that must *not* hold for a rule to apply (Step 5). |
| **Symptom patch** | A fix at the reported location that does not address the root cause. |
| **Endogenous / exogenous transformation** | Source and target in the same / different modelling languages. |
| **Pattern, NAC, guard** | Required structure / forbidden structure / contextual relevance condition for applying a rule. |
| **Generic vs. specific rule** | Parameterised mechanism vs. rule with bound parameters (reusable knowledge). |
| **Postcondition / rule invariant** | Intended effect after application / property preserved across application. |
| **Host graph, LHS, RHS** | Graph-transformation view: model being rewritten, matched part, result. |
| **Static verification** | Checking the model without running tasks (C1–C6). |
| **Must (definite) analysis** | Data-flow analysis using intersection over incoming paths. |
| **Fixed point** | State where repeating the analysis changes nothing. |
| **Ranking function** | Non-negative quantity that strictly decreases on each loop iteration, proving termination. |
| **SCC** | Strongly connected component: maximal set of mutually reachable states. |
| **Dominance** | $a$ dominates $b$ if every path from the start to $b$ passes through $a$. |
| **Validation freshness** | Requirement that a PASS verdict refers to the exact patch being delivered. |
| **OCL** | Object Constraint Language: declarative invariants over model instances. |
| **Execution semantics** | Definition of how the interpreter runs a model (configurations and steps). |
| **Instrumentation** | Trusted recording of events during execution. |
| **Evidence extractor** | Deterministic conversion of raw traces into structured observations. |
| **Failure type / diagnostic rule** | Controlled failure vocabulary / predicate mapping evidence to a hypothesis. |
| **Oracle, information leakage** | Correctness source (reference patches, hidden tests) / improper exposure of it to the creator or executor. |
| **Failure group** | Runs sharing a diagnostic property. |
| **Behavioural contract (B1–B5)** | Reliability, gain, regression, resources, metric admissibility. |
| **Targeted improvement route** | B2 branch accepting a gain on the motivating category without overall loss. |
| **Cumulative regression** | Loss across several individually accepted steps. |
| **Pareto dominance** | At least as good on every objective and strictly better on one. |
| **Selection policy / exploration–exploitation** | How the creator ranks candidates / reusing known rules vs. trying new ones. |
| **Frozen flag (configuration vs. strict freezing)** | Blocks creator configuration changes; strict freezing also fixes decision-relevant knowledge. |
| **Higher-order transformation (HOT)** | Transformation whose input/output are transformations; MD-RHE's creator operators. |
| **Reify, ComposeRules, GeneralizePattern** | Learning operators. |
| **RefineGuard, IntroduceValidation, ResolveConflict, DeprecateRule, TuneSelectionPolicy** | Maintenance operators. |
| **MineDiagnostic, SynthesizeRule, SpecializeForTask** | LLM-assisted operators. |
| **Critical pair analysis** | Detection of minimal conflicting overlaps between rules. |
| **Preservation test / suite snapshot** | Recorded transformation ability the creator must keep reproducing / fixed set used for a comparison. |
| **MAPE-K** | Monitor–Analyze–Plan–Execute over shared Knowledge (self-adaptive systems). |
| **Coverage, novelty, unresolved streak, stall** | Controller signals $\kappa$, $\nu$, $u$, $z$. |
| **Controller actions** | EvolveExecutor, EvolveCreator, CoEvolve, Freeze, Resume, Rollback, Validate, Suspend. |
| **Provenance / lineage** | Recorded origin of model versions / ordered TAs that built an executor. |
| **Dependency closure** | A TA plus all TAs transitively depending on it. |
| **Counterfactual executor / replay** | Executor rebuilt without selected TAs / valid reapplication of retained TAs. |
| **Suspect rule** | Learned rule whose supporting evidence was undermined by rollback. |
| **Trust boundary** | Separation between what may evolve and what governs evolution. |
| **Invariant** | Property true in every reachable committed state. |
| **Non-weakening** | Creator cannot lower protected acceptance thresholds. |
| **Verification / validation / empirical evaluation** | Built right / right change / approach works. |
| **Held-out portfolio, adaptation tasks, test tasks** | Unseen executors / tasks used to guide improvement / tasks used only for scoring. |
| **Ablation, factorial design, resource matching** | Remove one mechanism / vary several factors / compare at equal compute. |
| **Pseudoreplication** | Treating dependent observations as independent. |
| **Capability registry, benchmark adapter** | Maps capabilities to code / common interface to task environments. |

---

# Appendix C — Answers to the check questions

### Step 1 — "If the executor is responsible for repairing the Python library, who should be responsible for repairing the executor's harness?"

**Suggested answer.** Another agent with a different responsibility: a **creator**, whose inputs are the executor's harness and execution evidence and whose output is a proposed harness modification. Two constraints come with this:

1. The creator should not also be the judge. Acceptance belongs to **trusted infrastructure** (§2.5), otherwise the creator could make itself look successful.
2. The creator is itself an agent with its own harness, so it can also be wrong, and it can in turn be improved. That observation leads to Step 3.

### Step 2 — "Has the creator improved, even though the final executor performance is identical?"

**Suggested answer.** Yes, in terms of **improvement efficiency**. $C_1$ reaches the same result with one fifth of the iterations. Whether a metric detects this depends on the budget: $\Phi_1(C_1)=0.20 > \Phi_1(C_0)=0$, but $\Phi_5(C_0)=\Phi_5(C_1)$. Hence the budget must be fixed and written in the notation ($\Phi_B$), and complementary efficiency metrics (tokens, time to first accepted improvement, area under the capability-vs-budget curve) should be reported (§3.7).

### Step 3 — "How can we represent the improvement so that the creator recognizes both `PickFile` and `SelectSourceFile` as valid targets, regardless of their names?"

**Suggested answer.** Attach a **capability** to each state via $\mathit{cap}: S \to \mathsf{Cap}$, and write rules against capabilities: "insert a state with capability `IssueAnalysis` before a state with capability `FileLocalization`". Since $\mathit{cap}(\text{PickFile}) = \mathit{cap}(\text{SelectSourceFile}) = \text{FileLocalization}$, both match. Matching identifies only *candidate* targets; typed-slot compatibility, data-flow, guard and behavioural checks still apply (§4.7–§4.8).

### Step 4 — "How can we formally specify that a transformation must not be applied when the desired capability is already present?"

**Suggested answer (preview of Step 5).** Use a **negative application condition (NAC)**: a pattern that must *not* be found for the rule to apply. For $R_1$:

- **Pattern (left-hand side):** a state $p$ with $\mathit{cap}(p) = \text{FileLocalization}$.
- **NAC:** there is no state $a$ with $\mathit{cap}(a) = \text{IssueAnalysis}$ on a path from $s_0$ to $p$ (a simpler, stricter variant: no `IssueAnalysis` state anywhere in the executor).
- **Action (right-hand side):** add $a$; redirect $p$'s incoming transitions to $a$; add $(a, \text{true}, p)$.
- **Postcondition:** the result conforms to $MM_E$ and exactly one `IssueAnalysis` state precedes $p$.

Formally, a rule applies to a match $m$ only if $m$ cannot be extended to the NAC pattern. In code this is the `if any(...)` guard in the PyEcore preview of §4.12.

---

### Steps 5–14 — the "one deeper question" at the end of each lesson

| Step | Question (abridged) | Answer in one line | Developed in |
| --- | --- | --- | --- |
| 5 | How do we ensure a required input exists on *every* incoming path? | Must data-flow analysis: $IN(s)=\bigcap_{p\in Pred(s)}OUT(p)$, iterated to a fixed point, with $Req(s)\subseteq IN(s)$. | Step 6 §6.9–6.11 |
| 6 | A valid executor still fails 70% — which capability should change? | Instrument execution, extract evidence, apply diagnostic rules, aggregate failure groups, prioritise. | Step 7 |
| 7 | +8 pp but +140% LLM calls — accept? | Only if the pre-registered contract allows it. With a 20-call cap, B4 fails and the candidate is rejected. | Step 8 (worked in the Step 7 enrichment) |
| 8 | Where should validated experience live? | In an explicit creator model (specific rules with provenance), not in an unstructured prompt. | Step 9 |
| 9 | Can R₁ and R₂ be composed, generalised, specialised or refined without losing knowledge? | Yes, via HOTs, each gated by $C'\models MM_C$ and $\operatorname{Pass}(C',S)\supseteq\operatorname{Pass}(C,S)$. | Step 10 |
| 10 | When should the creator or executor evolve? | Decide with the MAPE-K controller's four prioritised rules. | Step 11 |
| 11 | How do we recover from an old harmful change? | Dependency-closure removal, replay and evaluation; then mark rules suspect. | Step 12 |
| 12 | What may evolve and what must be protected? | Trust boundary + four invariants. | Step 13 |
| 13 | How do we show creators improve? | Frozen snapshots on held-out executors under matched budgets; Φ trajectories with uncertainty. | Step 14 |
| 14 | How do we build it? | Staged implementation A → D; Stage C tests the hypothesis. | Step 15 |

*Quiz answer keys for Steps 6–15 are given directly after each quiz. Step 5's quiz includes the original explanations.*

---

# Appendix D — Self-assessment quiz for Step 4

*(➕ The original lesson ended with "complete the quiz". These questions cover the same ground; answers follow.)*

1. In $A=(M,H)$, which component does MD-RHE change?
2. At which modelling level does inserting `AnalyzeIssue` take place: M0, M1, M2 or M3?
3. `selected_file = api.py` belongs to which level, and why must it not appear in the executor model?
4. Why can a rule written as "insert before `PickFile`" fail to transfer, and what fixes it?
5. Two states share the capability `FileLocalization`. Are they automatically interchangeable?
6. Why is `analysis` an *optional* input of `FileLocalization`?
7. Inserting `AnalyzeIssue` after `PickFile` passes the data-flow check. What principle does this illustrate?
8. Which Ecore declaration makes an executor *own* its states?
9. Name two constraints Ecore alone does not check.
10. What does the creator lose, and what does it gain, by being limited to the capability vocabulary?

**Answers**

1. $H$, the harness. $M$ stays fixed.
2. **M1**: it changes a model, not the metamodel, Ecore or the LLM.
3. **M0** (runtime store σ). It is run-specific; placing it in M1 would hard-code an answer and confuse execution with evolution.
4. Another executor may have no state named `PickFile`. Matching by capability (`FileLocalization`) fixes it.
5. No. Their slot interfaces must also be compatible, and data-flow, guard and behavioural checks still apply.
6. So that $E_0$, which has no analysis step, still conforms; $E_1$ can supply it. This is a backward-compatible interface extension.
7. Structural validity ⇏ behavioural effectiveness. Static checks must be complemented by empirical behavioural contracts.
8. `EReference(eType=State, upper=-1, containment=True)`.
9. Any two of: initial state is among the executor's states; reachability; data availability on every path; guarded cycles/termination; terminal state reachable.
10. It loses expressiveness (it cannot introduce, e.g., `DynamicSymbolicExecution` on its own). It gains governability: static rejection of invalid candidates, reuse across executors, auditability and reversibility.

---

# Appendix E — Reviewer's checklist for the paper

➕ A consolidated list of the 🔎 notes above, in the order a reviewer is likely to raise them.

| # | Likely reviewer concern | Where addressed | Suggested evidence or wording |
| --- | --- | --- | --- |
| 1 | "Is $M$ really fixed?" | §1.1 | Pin model version, decoding parameters and endpoint; report them |
| 2 | "Is the gain real or noise?" | §2.4, §3.4 | Repeated runs, paired tests (McNemar / paired bootstrap), confidence intervals |
| 3 | "Does the creator leak benchmark answers into prompts?" | §2.4 Stage C | Held-out tasks never shown; lint for repository identifiers in prompts |
| 4 | "Can the creator game the evaluator?" | §2.5 | Evaluator, test suite and thresholds outside the creator's write access |
| 5 | "Is Φ biased by headroom?" | §3.3, §3.6 | Report normalized gain alongside absolute Φ |
| 6 | "Three executors is not a portfolio." | §3.6 | Larger, diverse held-out portfolio; executors disjoint from creator-training executors |
| 7 | "Monotonicity under noise?" | §3.8 | Pre-registered tolerance ε and statistical test for "no significant drop" |
| 8 | "Preservation ≠ improvement." | §3.10 | State Condition 1 as enforced, Condition 2 as hypothesis; test with Φ |
| 9 | "Why MDE instead of typed code + tests?" | §4.1 | Ablation: model-level vs. code-level edits (acceptance rate, invalid candidates, transfer) |
| 10 | "Who assigns capabilities to imported executors?" | §4.7 | Declared vs. inferred labelling; detect mislabelling via interfaces and contracts |
| 11 | "The restriction limits what can be learned." | §4.16 | Report frequency of unsupported-capability requests; describe the trusted extension process |
| 12 | "Which mechanism actually helps?" | §3.10 | Ablations: no NACs, no regression testing, no adaptive controller, no provenance |
| 13 | "Is the static filter worth it?" | Step 6 §6.22 | Measure the real invalid-candidate fraction and validation overhead; ablate static filtering |
| 14 | "Are diagnoses leaking oracle information?" | Step 7 §7.16 | Oracle-free diagnostic variant; artefact access audit; identifier grep on final prompts |
| 15 | "Is δ = 2 pp significance?" | Step 8 §8.19 | Report paired per-task outcomes, McNemar/bootstrap, non-inferiority margins |
| 16 | "Greedy gating misses multi-step improvements" | Step 8 §8.25 | Bounded lookahead branches; count rejected-but-enabling steps |
| 17 | "More rules, better creator?" | Steps 9, 10, 13 | Report Φ, not rule counts; show a non-monotone counterexample if one occurs |
| 18 | "Statistics change while frozen" | Step 9 §9.25 | Define strict evaluation freezing with knowledge snapshots per episode |
| 19 | "Controller thresholds look hand-tuned" | Step 11 §11 | Sensitivity analysis on development data only; specify the stall threshold |
| 20 | "Why the four oldest TAs?" | Step 12 §10.1 | Compare with evidence-ranked roots; controlled harmful-change fixtures for attribution accuracy |
| 21 | "Rollback uses > δ, the contract uses ≥ δ" | Step 12 §10.3 | State the asymmetry deliberately or align the two |
| 22 | "Are the invariants machine-checked?" | Step 13 §6.3 | State they are algorithm-level; add property-based tests and, ideally, a bounded model check |
| 23 | "Five held-out executors are too few" | Step 14 §15 | The computed 95% CI for the 5-executor example includes zero; size the portfolio from pilot variance |
| 24 | "SWE-bench Lite vs Verified overlap" | Step 14 §11.1 | Deduplicate instances and separate by repository |
| 25 | "External baselines aren't comparable" | Step 14 §8.3 | Assign Φ only to methods with a reproducible improvement procedure |
| 26 | "Quoted results from the motivating study" | Step 11 §3 | Verify every number against the original paper before citing |

---

# Appendix F — Editorial notes on the source material

➕ Changes made while preparing this guide. No content was removed.

| Location | Observation | Handling |
| --- | --- | --- |
| §1.3, §4.1, §4.10, §4.12, §4.14 | Several code blocks had lost their line breaks (e.g., `..._normalize_daydef parse_date(...)`) | Reformatted with original tokens unchanged |
| §4.12 | The metamodel code was truncated after `outputs = EReference(` | Original part kept verbatim; remaining classes reconstructed and marked; consistent with all later usage |
| §4.6 | "We need seven main concepts" while the table lists eight (incl. Tool) | Kept both; flagged with a reconciling reading (Executor as container + seven constituent concepts). Suggest aligning the manuscript text |
| §4.6 | Class diagram present only as a caption | Reconstructed as a Mermaid class diagram |
| §4.16 question | "Suppose our creator receives the following executor:" with the diagram missing | Reconstructed from the surrounding text and marked |
| §3.7, §3.8, §2.7 | Charts without data labels | Rendered as Mermaid charts with illustrative values consistent with the stated definitions and Φ values; marked as illustrative |
| Interactive widgets (§2.6, §3.6, §4.7, §4.9, §4.10, §4.11, §4.15) | Not representable in Markdown | Rendered as static tables/diagrams, keeping the captured widget state and all on-screen text |
| §1 vs §2 notation | $H_0$ (Step 1) vs $H_E^0$ (Step 2 on) | Kept both; equivalence noted |
| Steps 5–15 export | Plain-text lessons (Steps 8, 10, 11, 12, 14) lost Markdown structure: tab-separated tables, unfenced code, numbered headings | Converted automatically: tables to Markdown, code fenced and language-tagged, numbered lines to headings. Text is unchanged |
| Steps 5–15 code | Many listings lost their line breaks; several are truncated in the source | Line breaks restored from indentation; truncation marked `# ... [code truncated in the original lesson export]`; completed versions added as ➕ where useful (Step 5 A–H, Step 6 checks, Step 8 contract, Step 9 PyEcore creator — all executed) |
| Step 6 | Two complete versions in the source | Both kept: "first version" and "second, revised version"; differences summarised at the start of the second |
| Steps 6B | Embedded diagram CSS (`#chatgpt-mermaid…`) instead of figures | CSS removed; the rendered node labels are kept in a note, and the diagrams are redrawn in Mermaid |
| Widgets (all steps) | Interactive widgets exported as loose fragments | Runs of fragments kept verbatim in a "> 🖱️ Original figure/widget content" line; structured tables or diagrams added alongside |
| Charts | Axis strings such as `0%25%50%…` with no data | Kept as a note; charts redrawn from values stated in the text. Values that had to be chosen are labelled illustrative |
| Step 13 §7.2, §10.3 | ✓/✗ cells lost from tables | Consistent reconstructions added and labelled |
| Step 9 §9.15 | Widget scores (0.720/0.400) differ from the formula (0.0072/0.004) | Explained: the widget uses gain in pp; ranking unchanged |
| Step 14 §15.2 | Illustrative 95% CI (0.8–6.5 pp) is invented | Actual CI from the five values computed: [−0.77, 7.57] pp |
| Steps 10–15 | Quizzes show only question 1 of 5 | Kept as in the source; the answer is given |
| Cross-references | Some lessons use the original roadmap numbering (e.g. "provenance in Step 13") | Kept; the roadmap table maps original to delivered titles |
| `\dom` | Non-standard LaTeX macro for dominance | Rendered as $\mathrel{\mathrm{dom}}$ |
| Course headers | "Course progress" blocks and "I passed Step N" prompts | Condensed into one quoted line per step / kept as plain text |
| All code | Expected outputs | The data-flow checker, the Φ calculator and the PyEcore model construction (with the reconstructed classes) were run with PyEcore installed; outputs match those shown |


---

# Appendix G — All thresholds and parameters in one place

| Parameter | Default (teaching / manuscript) | Role | Introduced | Who may change it |
| --- | --- | --- | --- | --- |
| $\delta$ (δ₀) | 0.02 | Minimum gain for executor acceptance (≥) and rollback (>) | 8, 12 | Protected; creator may only raise it ($\delta_C$) |
| $\epsilon$ | 0.10 | Max per-step loss for any task category | 8 | Protected |
| $\rho$ | 0.15 | Cumulative loss below best that triggers rollback | 8, 11 | Protected |
| $\lambda$ | 0.50 (example) | Max relative mean-cost increase | 8 | Protocol |
| Max mean LLM calls / tokens | 20 / 20,000 (example) | B4 aggregate limits | 8 | Protocol |
| Harness errors allowed | 0 | B1 | 8 | Protected |
| Rule-specific cost bound | ≤ 1.25 × baseline tokens (example) | IntroduceValidation | 10 | Creator (may only add constraints) |
| $q^\star$ | 0.97 | Adequate recent score | 11 | Controller config |
| $\kappa^\star$ | 0.50 | Coverage threshold | 11 | Controller config |
| $\nu^\star$ | 0.50 | Novelty threshold | 11 | Controller config |
| $u^\star$ | 2 | Unresolved executor streak | 11 | Controller config |
| $z^\star$ | unspecified (3 in the simulator) | Creator stall | 11 | Controller config (to be specified) |
| Budget reserve | 5% | Suspend threshold | 11 | Protected |
| Minimum runs | 3 | Validate below this | 11 | Controller config |
| Rollback search width | 4 oldest TAs | Counterfactual roots | 12 | Controller config |
| Max candidates $k$ | 3 (example) | Selection policy | 9 | Creator (TuneSelectionPolicy) |
| Exploration share | 20% (example) | Exploration vs exploitation | 9 | Creator (TuneSelectionPolicy) |
| Interpreter step budget | 20 (example) | Termination guarantee | 4, 6 | Protected |
| Retry budget | 3 (example) | Ranking function for the repair loop | 6 | Executor configuration within protected limits |

---

# Appendix H — The complete MD-RHE loop on one page

```mermaid
flowchart TB
    subgraph L3["Level 3 · Controller (MAPE-K, Step 11)"]
        MON["Monitor"] --> ANA["Analyze Σ_t"] --> PLN["Plan: 4 prioritised rules"] --> EXE["Execute action"]
    end
    subgraph L2["Level 2 · Creator (Steps 9–10)"]
        DIAG["Diagnostic rules (Step 7)"] --> SEL["Selection policy"] --> PROP["Proposal: specific rule or generic + LLM bindings"]
        HOT["HOTs: Reify … SpecializeForTask"] -->|"C′ ⊨ MM_C ∧ Pass ⊇"| CREATOR["Committed C_k"]
    end
    subgraph L1["Level 1 · Executor (Steps 4–8)"]
        M2M["M2M engine (Step 5)"] --> CONF{"C1–C6 (Step 6)"} --> EVAL{"B1–B5 (Step 8)"} --> EXEC["Committed E_j"]
        EXEC --> RUN["Trusted interpreter + instrumentation"] --> EVID["Evidence model (Step 7)"]
    end
    subgraph TR["Trusted infrastructure (Step 13)"]
        PROV[("Provenance + dependency graph (Step 12)")]
        RB["Rollback: closure → replay → evaluate"]
        PHI["Held-out Φ evaluator (Steps 3, 14)"]
    end
    EVID --> MON
    EXE --> HOT
    EXE --> PROP
    PROP --> M2M
    EXE --> RB
    RB --> EXEC
    RB -->|"mark suspect, retire obligations"| CREATOR
    EXEC --> PROV
    CREATOR --> PROV
    CREATOR -. "snapshots" .-> PHI
```

**One-sentence summary:** MD-RHE = explicit agent models + verifiable transformations + reusable improvement knowledge + adaptive coordination + dependency-aware recovery, judged ultimately by whether $\Phi(C_t)$ rises on unfamiliar executors under equal budgets.
