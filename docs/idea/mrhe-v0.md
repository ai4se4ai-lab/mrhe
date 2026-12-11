# **Model-Driven Recursive Harness Engineering (MD-RHE)**

## **1. Research vision**

### **Central hypothesis**

> Representing creator and executor harnesses as explicit models, evolving them through verifiable model transformations, and adaptively coordinating their evolution can improve the stability, transferability, and cumulative effectiveness of recursive harness improvement.

### **Research idea**

Recent advances in agentic AI demonstrate that the effectiveness of an LLM-based agent depends not only on its underlying language model but also on the software infrastructure that governs its behavior. This infrastructure, commonly referred to as a *harness*, determines how an agent reasons, accesses tools, manages memory, executes workflows, and verifies its results.

Existing approaches increasingly allow agents to modify their own harnesses and even the mechanisms responsible for generating those modifications. However, as demonstrated in *Improving the Improver: Does Recursive Harness Improvement Emerge in Web Search Agents?*, autonomous creator–executor co-evolution does not necessarily result in cumulative improvement. Successive generations of creators may lose previously acquired capabilities, introduce harmful modifications, or fail to generalize their improvement strategies to previously unseen tasks. Furthermore, continuously evolving the creator is not always beneficial. 

improving-the-improver.pdf

We propose treating recursive harness improvement as a **model-driven software evolution problem**, rather than relying exclusively on autonomous LLM-driven modifications.

The proposed approach introduces explicit metamodels for creator and executor harnesses, model-to-model transformations for their evolution, higher-order transformations for improving the transformation mechanisms themselves, and a runtime adaptation controller that determines when each component should evolve.

The ultimate objective is to develop an agentic system that can:

- Represent its own architecture and improvement mechanisms explicitly.
- Learn reusable transformation rules from execution experience.
- Improve those transformation rules across generations.
- Preserve previously validated improvement capabilities.
- Determine when further creator evolution is beneficial.
- Suspend and resume evolution as task characteristics change.
- Detect and recover from harmful modifications and their cumulative consequences.
- Transfer improvement knowledge to previously unseen agent architectures.

The fundamental research question is therefore:

**Can recursive harness improvement be systematically engineered through model-driven software engineering rather than relying on its spontaneous emergence from autonomous agent evolution?**

# **2. Problem statement and research motivation**

The attached study investigates a system consisting of two agents.

- A **Creator** is responsible for improving agent harnesses.
- An **Executor** is responsible for performing actual tasks, such as web search.

At each generation, the creator improves the executor and subsequently modifies its own harness.

### **Existing autonomous creator–executor co-evolution**

The authors investigate whether this repeated co-evolution results in increasingly capable creators.

Their results reveal several important limitations.

## **2.1 Loss of previously acquired improvement capabilities**

The paper shows that a creator may become more effective in one generation but subsequently lose that capability.

For example, on BrowseComp-Plus using DeepSeek Flash V4.1, the creator's improvement capability, measured through accuracy gains on held-out tasks, follows this trajectory:

### **Creator capability across generations**

Actual results from Table 1 of the attached study

-10 pp-5 pp0 pp5 pp10 ppC0C1C2C3C4C5C6C7C8

Each creator improves the same reference executor under identical evaluation conditions.

Although (C_8) is more capable than (C_0), it is not more capable than (C_1) according to this accuracy metric. The intermediate improvements repeatedly disappear. 

improving-the-improver.pdf

From a software engineering perspective, this resembles a **software regression problem**. New versions introduce modifications without systematically preserving the useful behavior of previous versions.

## **2.2 Lack of generalization**

The study also finds that creators frequently learn benchmark-specific strategies rather than general improvement capabilities.

For example, strategies learned through BrowseComp-Plus do not consistently transfer to DeepSearchQA, even when the creator has undergone additional generations of evolution. 

improving-the-improver.pdf

From a software engineering perspective, this resembles a problem of **insufficient abstraction, modularity, and software reuse**.

An improvement is learned as a concrete modification to one harness rather than as a reusable transformation pattern that can be applied to other compatible harnesses.

## **2.3 Unnecessary creator evolution**

Another particularly important finding concerns the appropriate time to stop creator evolution.

BrowseComp-Plus

# **97.5%**

Accuracy when creator evolution stops midway

# **92.5%**

Accuracy with full co-evolution

WideSearch

# **0.726**

Item-F1 with full co-evolution

# **0.685**

Item-F1 when creator evolution stops midway

Source: Table 3, page 11. WideSearch's exact success rate does not follow the same ranking as Item-F1.

Stopping creator evolution is beneficial for one benchmark, whereas continuing it is beneficial for another according to the reported metrics. 

improving-the-improver.pdf

This suggests that the decision to continue creator evolution should depend on the current task, available improvement mechanisms, observed failures, and remaining computational resources.

From a software engineering perspective, this is a **self-adaptive system and runtime decision-making problem**.

## **2.4 Cumulative harmful modifications**

The authors observe that effective creators can identify harmful modifications by examining execution traces. However, their analysis primarily focuses on individual evolution rounds, making it difficult to identify harmful effects that accumulate across several generations.

The authors explicitly identify longer-horizon evaluation of past modifications as a direction for future research. 

improving-the-improver.pdf

This resembles a **software evolution, change-impact analysis, and traceability problem**.

## **2.5 Increasing architectural complexity**

The paper observes that stronger creators maintain compact, measurement-centred harnesses, whereas weaker creators tend to accumulate additional rules and middleware. 

improving-the-improver.pdf

This resembles the accumulation of architectural technical debt.

Our proposed approach would therefore treat harness complexity as an explicit property that can be measured, constrained, and reduced through transformations.

### **Summary of the research gap**

| Identified problem                                           | Foundational SE challenge              | Proposed MDRHE mechanism       |
| ------------------------------------------------------------ | -------------------------------------- | ------------------------------ |
| Creator capability fluctuates                                | Software regression                    | Contract-based evolution       |
| Improvement strategies do not generalize                     | Abstraction and reuse                  | Reusable M2M transformations   |
| Creators evolve unnecessarily                                | Runtime adaptation                     | MAPE-K controller              |
| Harmful changes accumulate                                   | Change-impact analysis                 | Transformation provenance      |
| Harnesses become unnecessarily complex                       | Architectural technical debt           | Model analysis and refactoring |
| Improvement mechanisms do not become systematically stronger | Evolution of transformation mechanisms | Higher-order transformations   |

# **3. Proposed approach: Model-Driven Recursive Harness Engineering**

The proposed approach is based on a fundamental separation between four concepts:

1. The model describing how an executor performs tasks.
2. The model describing how a creator improves executors.
3. The transformation mechanisms responsible for evolving both models.
4. The runtime adaptation mechanism responsible for coordinating their evolution.

Rather than directly modifying agent source code, prompts, tools, and execution workflows, creators propose structured transformations over explicit models.

These transformations become first-class software artifacts that can be analyzed, tested, composed, versioned, and evolved.

## **3.1 Overall architecture**

Proposed MDRHE architecture. Creator and executor models evolve independently under a shared adaptive controller.

The architecture contains a small, stable infrastructure responsible for enforcing model conformance, executing transformations, protecting evaluation criteria, and managing versions.

This infrastructure remains outside the creator's unrestricted modification scope. Otherwise, a creator could appear to improve by weakening its own validation criteria rather than becoming a more effective optimizer.

The creator may propose new transformation rules and evaluation strategies, but it cannot silently modify the independent benchmark evaluator or bypass the system's mandatory constraints.

# **4. Running example: An evolving research assistant**

To demonstrate the entire approach, consider an AI research assistant responsible for answering questions by searching a collection of documents.

I use a web search example because it directly corresponds to the application domain of the attached study. The documents, execution traces, and numerical results in this example are hypothetical and are intended to explain the proposed method.

## **4.1 Initial task**

The executor receives the following question:

> Which research institute launched Project Orion in 2022 and appointed Dr. Mira Chen as its director in 2024?

Suppose the document collection contains the following records:

| Document | Content                                                         |
| -------- | --------------------------------------------------------------- |
| D1       | Northbridge Institute launched Project Orion in 2022.           |
| D2       | Dr. Mira Chen became director of Northbridge Institute in 2024. |
| D3       | Westlake Institute launched Project Orion in 2020.              |
| D4       | Dr. Mira Chen previously worked at Westlake Institute.          |
| D5       | A news article summarizes several unrelated Orion projects.     |

The expected answer is **Northbridge Institute**, supported by D1 and D2.

However, the initial executor has a very simple workflow.

### **Initial executor harness — E₀**

Receive question

Generate search query

Search documents

Generate answer

**Incorrect answer: Westlake Institute**

The executor retrieves D3 and D4 but fails to verify the required dates or combine evidence across documents.

The failure is not necessarily caused by insufficient LLM reasoning capabilities. It may result from limitations in the harness:

- The question is not decomposed into individual constraints.
- The retrieval strategy does not account for multiple pieces of evidence.
- The workflow contains no explicit verification step.
- The executor can terminate without satisfying all question requirements.

Our objective is to improve the harness without changing the underlying LLM.

# **5. Step 1 — Define the executor metamodel**

The first step is to define a domain-specific modeling language for executor harnesses.

The executor metamodel, (MM_E), describes the structural and behavioral components of an executor.

## **5.1 Executor metamodel**

Unlike an informal collection of Python files and natural-language instructions, this metamodel explicitly defines the types of components that an executor can contain and the relationships between them.

## **5.2 Instantiate the initial executor**

The initial executor (E_0) is a model conforming to this metamodel.

```
ExecutorHarness:
  id: ResearchAssistant
  version: 0

  workflow:
    initialState: ReceiveQuestion

    states:
      - ReceiveQuestion
      - GenerateQuery
      - RetrieveDocuments
      - GenerateAnswer

    transitions:
      - from: ReceiveQuestion
        to: GenerateQuery

      - from: GenerateQuery
        to: RetrieveDocuments

      - from: RetrieveDocuments
        to: GenerateAnswer

  tools:
    - DocumentSearch
    - FullDocumentRetrieval

  memory:
    type: ConversationMemory

  executionPolicy:
    maxSearchCalls: 20
    maxExecutionSteps: 30
```

This is a simplified illustrative model serialization. The actual implementation could use Ecore, a typed graph representation, or another executable modeling language.

## **5.3 Model-level constraints**

The metamodel allows us to introduce constraints such as:

- Every workflow must have a valid initial state.
- Every tool invocation must have compatible input and output types.
- Workflow transitions must reference existing states.
- Every execution path must respect the execution budget.
- A workflow containing a mandatory verification obligation cannot deliver an unverified answer.

For example, an OCL constraint could check that workflow transitions reference valid states:

```
context Workflow

inv ValidTransitions:
    self.transitions->forAll(t |
        self.states->includes(t.source) and
        self.states->includes(t.target)
    )
```

More complex behavioral properties, such as whether every path to answer delivery passes through a verification state, could be checked using graph analysis or temporal logic.

### **How this addresses the original study**

The original paper defines a harness as a configuration over context, interfaces, orchestration, and state management. Our approach extends this representation with typed model elements, relationships, and explicit constraints.

Consequently, harness modifications are no longer unrestricted changes to software artifacts. They become structured and inspectable changes to a model.

This does not guarantee better task performance, but it provides a foundation for systematic analysis and controlled evolution.

# **6. Step 2 — Define the creator metamodel**

The creator is responsible for diagnosing executor failures, selecting appropriate improvement strategies, and proposing transformations.

The creator is also represented as an explicit model.

This is essential because recursive harness improvement requires not only that executor models evolve, but also that the creator's mechanisms for producing improvements evolve.

## **6.1 Creator metamodel**

The creator metamodel explicitly represents:

| Component            | Responsibility                                                        |
| -------------------- | --------------------------------------------------------------------- |
| DiagnosticStrategy   | Identifies and classifies failures from runtime evidence.             |
| TransformationRule   | Defines how an executor model can be modified.                        |
| RuleSelectionPolicy  | Determines which transformation is suitable for a particular problem. |
| EvaluationStrategy   | Determines how candidate improvements should be investigated.         |
| MetaTransformation   | Modifies existing transformation rules or produces new rules.         |
| ImprovementKnowledge | Stores accumulated knowledge about successful and harmful changes.    |
| CreatorWorkflow      | Coordinates diagnosis, transformation, and evaluation.                |
| EvolutionPolicy      | Manages candidate exploration and improvement resources.              |

## **6.2 Initial creator model**

Initially, the creator possesses only a small number of generic transformation mechanisms.

```
CreatorHarness:
  id: ResearchHarnessCreator
  version: 0

  diagnosticStrategies:
    - AnalyzeIncorrectAnswer
    - AnalyzeMissingEvidence
    - AnalyzeExcessiveToolCalls

  transformationRules:
    - RefinePrompt
    - ReplaceTool
    - InsertWorkflowStep
    - RemoveWorkflowStep

  ruleSelectionPolicy:
    strategy: EvidenceBasedSelection

  evaluationStrategy:
    metrics:
      - AnswerAccuracy
      - EvidenceRecall
      - SearchCost

  evolutionPolicy:
    maxCandidates: 5
```

This creator can propose relatively simple changes. For example, it can add a workflow step or modify a prompt.

However, it does not yet possess a specialized rule for decomposing a multi-constraint question, validating evidence, or diagnosing contradictory information.

These capabilities will be acquired through evolution.

## **6.3 Why represent creators and executors separately?**

Although both agents may use the same underlying LLM, their responsibilities are fundamentally different.

The executor searches for solutions to a task.

The creator searches for improvements to the system responsible for solving the task.

Their models therefore have different semantics.

[ C_i=(M,H_i^C) ]

[ E_j=(M,H_j^E) ]

Where (M) is the fixed base language model, (H_i^C) is the creator's harness model, and (H_j^E) is the executor's harness model.

The indices (i) and (j) are deliberately independent. The executor may undergo ten transformations while the creator remains unchanged, or the creator may undergo several improvements before a new executor is generated.

This independence is central to our adaptive evolution strategy.

# **7. Step 3 — Represent task execution and failure evidence as runtime models**

The next step is to capture the executor's actual behavior.

Rather than giving the creator a large collection of raw logs and asking it to discover problems directly, we introduce a runtime model that explicitly represents execution evidence.

This follows the principles of **modelsrun.time**.

## **7.1 Initial execution trace**

When (E_0) attempts the Project Orion question, the monitoring infrastructure records the following events.

1. **Question received**

   Four relevant constraints: project name, launch year, director identity, and appointment year.
2. **Search query generated**

   Project Orion Mira Chen institute
3. **Documents retrieved**

   D3, D4 and D5
4. **Candidate selected**

   Westlake Institute
5. **Answer returned**

   Incorrect: launch year and appointment evidence are not satisfied.

## **7.2 Generate a runtime evidence model**

An extraction transformation converts this execution trace into a structured runtime model.

```
ExecutionEvidence:
  executorVersion: 0
  taskType: MultiConstraintFactFinding

  taskConstraints:
    - ProjectName: Orion
    - LaunchYear: 2022
    - Director: Mira Chen
    - AppointmentYear: 2024

  retrievedDocuments:
    - D3
    - D4
    - D5

  supportedConstraints:
    - ProjectName

  missingConstraints:
    - Director
    - AppointmentYear

  conflictingConstraints:
    - LaunchYear

  observations:
    queryCount: 1
    verificationPerformed: false
    answerCorrect: false
```

In a practical deployment, the system may not always know whether the answer is correct. It must distinguish externally observed ground truth from inferred or uncertain failures.

For example, missing supporting evidence can be detected without knowing the correct answer, whereas answer accuracy requires a trusted oracle or evaluation mechanism.

## **7.3 Generate a failure model**

A diagnosis transformation converts runtime observations into explicit failure hypotheses.

[ T_D: RuntimeEvidence\rightarrow FailureModel ]

The creator can now reason over explicit relationships between the task, executor architecture, runtime observations, and potential failure causes.

This does not automatically establish causality. The failure model contains hypotheses that must be investigated through controlled transformations and subsequent evaluation.

### **How this addresses the original study**

The paper observes that effective creators construct diagnostic tools that distinguish failure categories, such as retrieval failures and answer-synthesis failures, rather than relying on raw traces alone. Our approach makes this diagnostic structure an explicit part of the model-driven architecture. 

improving-the-improver.pdf

# **8. Step 4 — Evolve the executor using model-to-model transformations**

Once the creator identifies a potential failure cause, it must determine how to modify the executor.

Instead of asking the LLM to freely rewrite the executor's implementation, we introduce explicit model-to-model transformation rules.

A transformation rule contains a source pattern, applicability conditions, a model rewrite operation, and conditions that the resulting model must satisfy.

## **8.1 Transformation rule structure**

We define a transformation rule as:

[ R=\langle P,G,A,Q,I,V\rangle ]

| Element | Meaning                                       |
| ------- | --------------------------------------------- |
| (P)     | Source model pattern that the rule matches    |
| (G)     | Guard determining when the rule is applicable |
| (A)     | Model modification actions                    |
| (Q)     | Required postconditions                       |
| (I)     | Properties that must remain invariant         |
| (V)     | Empirical validation requirements             |

The rule separates the structural modification from the circumstances under which it is expected to be useful.

## **8.2 Running example: Introduce question decomposition**

The creator observes that the executor attempts to satisfy four constraints with a single query.

It proposes a transformation called `IntroduceTaskDecomposition`.

```
TransformationRule:
  id: R1
  name: IntroduceTaskDecomposition
  version: 1

  sourcePattern:
    - ReceiveQuestion
    - GenerateQuery

  guards:
    - task.hasMultipleConstraints
    - workflow.hasNoDecompositionStep

  actions:
    - createState: DecomposeQuestion
    - insertBefore:
        state: DecomposeQuestion
        target: GenerateQuery

    - modifyQueryGeneration:
        input: DecomposedConstraints

  postconditions:
    - DecompositionPrecedesQueryGeneration

  invariants:
    - ExistingToolsRemainAvailable
    - ExecutionBudgetIsPreserved

  validation:
    - MeasureConstraintCoverage
    - MeasureAnswerAccuracy
    - MeasureSearchCost
```

The LLM can participate in synthesizing the candidate rule. However, an independent transformation engine checks whether the rule is well-formed and applies it to the executor model.

### **M2M transformation R1**

The new executor decomposes the original question into two subquestions:

1. Which institute launched Project Orion in 2022?
2. Which institute appointed Dr. Mira Chen as its director in 2024?

This enables the executor to generate more targeted search queries and retrieve D1 and D2.

## **8.3 Introduce evidence verification**

The creator also identifies the absence of a verification step.

It proposes a second transformation rule, `InsertEvidenceVerification`.

```
TransformationRule:
  id: R2
  name: InsertEvidenceVerification
  version: 1

  sourcePattern:
    - RetrieveDocuments
    - GenerateAnswer

  guards:
    - workflow.hasNoEvidenceVerification
    - task.requiresEvidence

  actions:
    - insertState: VerifyEvidence

    - addTransition:
        from: VerifyEvidence
        to: GenerateAnswer
        guard: AllRequiredConstraintsSupported

    - addTransition:
        from: VerifyEvidence
        to: GenerateQuery
        guard: EvidenceIncompleteAndBudgetAvailable

    - addTransition:
        from: VerifyEvidence
        to: ReportInsufficientEvidence
        guard: EvidenceIncompleteAndBudgetExhausted

  postconditions:
    - AnswersRequireSupportingEvidence

  validation:
    - MeasureUnsupportedAnswerRate
    - MeasureEvidenceRecall
    - MeasureExecutionCost
```

After applying both transformations, the executor becomes (E_2).

Executor E₂ after introducing decomposition and evidence verification.

The executor can now combine evidence from D1 and D2 and correctly identify Northbridge Institute.

Notice that both transformations modify the explicit workflow model. They do not require changes to the LLM's parameters.

## **8.4 Generate and execute the new harness**

After applying the transformations, the system generates an executable representation of the resulting model.

[ T_G: ExecutorModel\rightarrow ExecutableHarness ]

For example, a model-to-text transformation could generate a LangGraph workflow:

```
workflow.add_node("decompose", decompose_question)workflow.add_node("query", generate_queries)workflow.add_node("retrieve", retrieve_evidence)workflow.add_node("verify", verify_evidence)workflow.add_node("answer", generate_answer)workflow.add_node("insufficient", report_insufficient)workflow.add_edge(START, "decompose")workflow.add_edge("decompose", "query")workflow.add_edge("query", "retrieve")workflow.add_edge("retrieve", "verify")workflow.add_conditional_edges(    "verify",    assess_evidence,    {        "complete": "answer",        "incomplete": "query",        "budget_exhausted": "insufficient"    })workflow.add_edge("answer", END)workflow.add_edge("insufficient", END)
```

The runtime implementation must enforce the corresponding execution budget and transition conditions.

The transformation engine checks structural correctness before generation, and the execution environment measures actual behavior after generation.

# **9. Step 5 — Validate executor improvements through behavioral contracts**

A syntactically valid transformation is not necessarily a beneficial transformation.

For example, introducing a verification step may improve accuracy while significantly increasing execution cost. Introducing additional searches may improve evidence coverage but also overwhelm the LLM with irrelevant documents.

We therefore distinguish between two types of validation.

**Structural validation**

Determines whether the transformed model is well-formed and respects architectural constraints.

Metamodel conformance, type compatibility, valid transitions, bounded execution, and required workflow properties.

**Behavioral validation**

Determines whether the transformed agent actually performs better.

Task accuracy, evidence recall, regression testing, resource consumption, and robustness.

## **9.1 Define behavioral contracts**

Each executor has a behavioral contract:

[ K_E=\langle O,P,B,\epsilon\rangle ]

Where:

- (O) defines desired improvement objectives.
- (P) defines previously established behaviors that should be preserved.
- (B) defines resource budgets.
- (\epsilon) defines acceptable performance tolerances.

For the research assistant:

```
BehavioralContract:
  improvementObjectives:
    - IncreaseAnswerAccuracy
    - IncreaseEvidenceRecall

  preservationObligations:
    - PreserveSingleAnswerCapability
    - PreserveSupportedAnswers
    - PreserveValidToolUsage

  resourceConstraints:
    maxSearchCalls: 20
    maxExecutionSteps: 30

  tolerances:
    maximumAccuracyRegression: 0.02
```

## **9.2 Evaluate the transformed executors**

Consider the following hypothetical results over a development validation suite.

| Metric                      | E₀  | E₁  | E₂  |
| --------------------------- | --- | --- | --- |
| Answer accuracy             | 60% | 72% | 82% |
| Evidence recall             | 55% | 78% | 90% |
| Unsupported answer rate     | 30% | 20% | 8%  |
| Average search calls        | 8   | 11  | 12  |
| Single-answer task accuracy | 85% | 85% | 85% |

Both transformations improve the target behavior while preserving the previously established single-answer capability.

The system therefore records evidence supporting the transformations.

However, this does not yet constitute recursive harness improvement. At this stage, we have only improved the executor.

The next step is to improve the creator's ability to produce such improvements.

# **10. Step 6 — Evolve the creator using higher-order transformations**

This is the central innovation of the proposed research.

Traditional model-to-model transformations modify models.

**Higher-order transformations modify the transformations themselves.**

Because the creator contains an explicit model of its transformation rules, it can propose modifications to these rules based on accumulated execution evidence.

## **10.1 From concrete modifications to reusable improvement knowledge**

The initial creator (C_0) used generic workflow operations to produce two successful transformations:

- R1: IntroduceTaskDecomposition.
- R2: InsertEvidenceVerification.

Instead of remembering these modifications merely as textual lessons, it proposes storing them as reusable, typed transformation rules.

The creator then evaluates whether these rules can be applied to other executor architectures and task configurations.

This produces the first evolved creator:

[ C_1=T_C(C_0,K_0) ]

Where (K_0) represents the evidence collected during previous improvement attempts.

The distinction is that (C_1) does not merely know the answer to the Project Orion question. It possesses reusable mechanisms for addressing a class of failures involving missing decomposition and missing verification.

## **10.2 Apply the evolved creator to another executor**

Suppose we introduce an executor that has a completely different workflow:

```
Plan → Parallel retrieval → Aggregate → Respond
```

This executor has never participated in the previous evolution process.

It receives the following question:

> Which organization developed System Atlas in 2021 and received Certification B in 2023?

Although the concrete entities and executor architecture are different, the failure pattern may be similar.

The evolved creator attempts to match its reusable transformation rules against the new executor model.

For this to work, the transformation rules must refer to **semantic capabilities**, rather than specific workflow state names.

For example:

```
sourcePattern:
  - Component:
      capability: EvidenceRetrieval

  - Component:
      capability: AnswerDelivery
```

Instead of requiring states literally named `RetrieveDocuments` and `GenerateAnswer`, the rule matches model elements that perform equivalent functions.

This is a crucial mechanism for achieving transferability.

## **10.3 Generalize the transformation rules themselves**

The system may subsequently discover that R1 is unnecessarily expensive for simple questions.

For example:

> In which year was Project Orion launched?

This question contains only one information requirement. Decomposing it into multiple searches adds unnecessary overhead.

Although R1 already requires multiple constraints, the creator may discover that the original task classification is too coarse. Some questions contain multiple constraints but can still be answered from a single authoritative document.

The creator therefore proposes a higher-order transformation that refines R1's applicability conditions.

### **Higher-order transformation: Refine rule applicability**

**R1 version 1**

Decompose when:

Multiple constraints exist and no decomposition step is present.

**R1 version 2**

Decompose when:

Constraints require separate evidence, existing retrieval is insufficient, and expected benefit justifies the cost.

The higher-order transformation modifies an improvement rule, rather than an individual executor workflow.

The corresponding meta-transformation could be represented as:

```
HigherOrderTransformation:
  id: HOT1
  name: RefineApplicabilityGuard

  input:
    type: TransformationRule

  conditions:
    - RuleUsefulInSomeContexts
    - RuleUnnecessarilyExpensiveInOtherContexts
    - DistinguishingTaskFeaturesIdentified

  actions:
    - PreserveExistingRewrite
    - RefineApplicabilityGuard
    - AddCostBenefitCondition
    - ExtendValidationSuite

  validation:
    - PreservePreviouslyValidatedUseCases
    - ReduceUnnecessaryApplications
    - TestOnUnseenDevelopmentHarnesses
```

The transformation produces a new rule version:

[ HOT_1(R_1^{(1)})=R_1^{(2)} ]

The creator now becomes (C_2).

The important point is that the creator's improvement capability has potentially increased. It can make a more informed decision about when an executor should be modified.

## **10.4 Types of higher-order transformations**

The approach could support several generic operations over transformation definitions.

| Higher-order transformation | Purpose                                                            |
| --------------------------- | ------------------------------------------------------------------ |
| GeneralizePattern           | Replace architecture-specific elements with semantic abstractions. |
| RefineGuard                 | Improve the circumstances under which a rule is applicable.        |
| ComposeRules                | Combine complementary rules into a coordinated improvement.        |
| SplitRule                   | Separate a rule that addresses multiple unrelated problems.        |
| IntroduceValidation         | Add checks needed to verify a rule's expected effects.             |
| ResolveConflict             | Modify rules that interfere with each other.                       |
| OptimizeTransformation      | Reduce unnecessary modifications or execution overhead.            |
| DeprecateRule               | Withdraw rules whose supporting evidence no longer holds.          |

These are foundational software engineering mechanisms applied to the evolution of improvement knowledge.

## **10.5 Formalizing recursive transformation**

Let (\mathcal R_i) denote the transformation rule library available to creator (C_i).

The creator improves executors through first-order transformations:

[ E{j+1}=Apply(R,E_j) ]

Where:

[ R\in\mathcal R_i ]

Creator evolution occurs through higher-order transformations:

[ \mathcal R{i+1} =HOT(\mathcal R_i,K_t) ]

Where (K_t) contains execution evidence and transformation history.

The new creator is:

[ C{i+1}=(D{i+1},\mathcal R{i+1},S{i+1}) ]

Here, (D) represents diagnostic capabilities, (\mathcal R) the transformation library, and (S) the rule selection and improvement strategies.

The creator may therefore become better at diagnosing problems, discovering transformations, selecting transformations, and evaluating their effects.

These changes must be evaluated collectively against unseen harnesses before we can conclude that the new creator is genuinely more capable.

# **11. Step 7 — Determine when to stop evolving the creator**

The previous stages explain how both executors and creators can evolve.

However, we should not assume that creator evolution is always necessary.

Suppose the creator (C_2) now possesses several reliable transformation rules:

| Rule | Purpose                              |
| ---- | ------------------------------------ |
| R1   | Context-sensitive task decomposition |
| R2   | Evidence verification                |
| R3   | Eliminate duplicate queries          |
| R4   | Select an appropriate retrieval tool |

The executor is subsequently evaluated on additional tasks involving research questions with multiple constraints.

The system observes that most failures can be addressed using the existing transformation library.

At this point, continuing to modify the creator may introduce unnecessary risks and costs.

The system should instead freeze the creator and allow it to continue improving executors.

## **11.1 Independent creator and executor evolution**

### **Decoupled evolution**

Freezing the creator means preserving its current diagnostic mechanisms, transformation library, selection policy, and other behavior-defining components.

Runtime observations can continue to be recorded in an external knowledge repository, but they cannot silently change the frozen creator's persistent improvement policy.

This makes freezing a well-defined software configuration operation, rather than simply instructing the LLM not to modify itself.

## **11.2 Introduce a runtime adaptation controller**

We use the MAPE-K architecture from self-adaptive software engineering.

### **Monitor**

Collect runtime evidence about:

- Executor success and failure rates.
- Creator improvement effectiveness.
- Recent transformation outcomes.
- Unresolved failure categories.
- Transformation-rule coverage.
- Resource consumption.
- Changes in task characteristics.

### **Analyze**

Determine whether the remaining problem originates from the executor or the creator.

For example, if a reliable transformation is already available but has not been applied, the limitation is likely at the executor level.

If the creator repeatedly fails to identify or generate an effective transformation, the limitation may reside in the creator's diagnostic or improvement mechanism.

### **Plan**

Select the most appropriate adaptation action.

| Action           | Meaning                                                       |
| ---------------- | ------------------------------------------------------------- |
| EvolveExecutor   | Apply existing creator knowledge to the executor.             |
| EvolveCreator    | Improve the creator's rules or diagnostic strategies.         |
| CoEvolve         | Coordinate changes to both models.                            |
| FreezeCreator    | Preserve the current creator version.                         |
| ResumeCreator    | Reactivate creator evolution following new evidence.          |
| Validate         | Investigate an uncertain modification or failure hypothesis.  |
| Rollback         | Restore a validated model version or withdraw a harmful rule. |
| SuspendEvolution | Stop active evolution while continuing monitoring.            |

### **Execute**

Perform the selected model transformation, validate the resulting model, generate its executable harness, and collect new evidence.

# **12. Step 8 — Resume creator evolution when the task changes**

Let us extend our running example.

After successfully addressing the original fact-finding questions, the system receives a new type of task:

> Identify all research institutes that launched an Orion-related project between 2020 and 2024, and report each institute's project name, launch year, and director.

Unlike the original question, this task requires a complete collection of records rather than a single correct answer.

Suppose the corpus includes several fictional institutes satisfying these criteria.

The existing executor:

1. Decomposes the question.
2. Retrieves relevant evidence.
3. Verifies the first discovered institute.
4. Returns a correct but incomplete answer.

The executor satisfies its local evidence verification obligation, but it fails the global completeness requirement.

### **New task reveals a limitation in the improvement mechanism**

**Required answer**

Northbridge Institute

Westlake Institute

Eastfield Institute

Southport Institute

4 valid records

**Executor output**

Northbridge Institute

Westlake missing

Eastfield missing

Southport missing

1 verified record

Existing verification checks the correctness of discovered records, but not the completeness of the returned collection.

The creator (C_2) attempts to use existing transformation rules.

However, task decomposition and evidence verification do not resolve the missing coverage problem.

This is an important signal: the limitation may now be in the creator's available improvement mechanisms.

## **12.1 Detect the need for creator evolution**

The runtime model could contain the following state:

```
EvolutionState:
  creatorVersion: 2
  executorVersion: 6

  taskType: MultiRecordEnumeration

  observations:
    recordPrecision: 1.0
    recordRecall: 0.25
    recentExecutorImprovements: 0
    unresolvedFailure: IncompleteCoverage

  transformationKnowledge:
    applicableRuleCandidates: 2
    successfulCandidates: 0
    missingCapability: CoverageAwareTermination

  remainingBudget: 120
```

The recall value in this illustrative example assumes a benchmark with known ground truth. In a live open-world task, the system would instead use available coverage indicators and uncertainty estimates.

The adaptive controller determines that further application of existing rules is unlikely to produce the desired improvement.

It therefore reactivates creator evolution.

## **12.2 Evolve the verification transformation**

The existing transformation R2 has an important limitation: it treats verification as a condition that determines whether the executor has found a supported answer.

The creator proposes a higher-order transformation that distinguishes between verification semantics for different task types.

The evolved creator (C_3) can now generate executor workflows tailored to different task semantics.

It introduces:

- Per-record evidence verification.
- Duplicate detection.
- Coverage estimation.
- A search frontier containing unexplored sources.
- Budget-aware termination conditions.
- An explicit incomplete-result status when completeness cannot be established.

## **12.3 Generate the new executor E₇**

Now the executor can distinguish between finding a correct individual record and obtaining sufficient coverage of the requested collection.

Importantly, the creator has acquired a potentially reusable improvement capability: it can adapt verification and termination strategies according to the semantics of an executor's task.

This is more general than a lesson saying, "Search for more research institutes."

### **How this addresses the original study**

The attached paper finds that different tasks require different search strategies. Fixed-corpus fact-finding emphasizes query formulation, while table-completion tasks emphasize coverage and collecting records across pages. 

improving-the-improver.pdf

MDRHE explicitly represents these task characteristics and associates them with transformation applicability conditions.

Instead of applying a fixed evolution schedule, it resumes creator evolution when previously learned improvement knowledge proves inadequate.

# **13. Step 9 — Preserve improvement knowledge across generations**

So far, we have demonstrated how the system can evolve the executor, improve the creator, freeze creator evolution, and resume it when new task requirements emerge.

However, we have not yet fully addressed the problem of cumulative improvement.

The creator may acquire many transformation rules over time. Some rules may become obsolete, conflict with other rules, or introduce harmful behavior that only becomes observable several generations later.

To address this, we introduce a **Transformation Provenance and Dependency Model**.

## **13.1 Transformation provenance**

Every transformation application produces a provenance record.

```
TransformationApplication:
  id: TA-017

  creatorVersion: C2

  transformation:
    id: R1
    version: 2

  sourceModel: E4
  targetModel: E5

  motivation:
    failureType: IncompleteConstraintCoverage

  evidence:
    - ExecutionTrace-231
    - FailureModel-072

  validation:
    accuracyImprovement: 0.08
    additionalSearchCalls: 2
    regressionDetected: false

  dependencies:
    - TransformationApplication-012

  status: Validated
```

This record allows the system to answer several questions:

- Why was a transformation introduced?
- Which failure was it intended to address?
- Which executor versions contain the transformation?
- Which subsequent transformations depend on it?
- What evidence supports its continued use?
- Under which task conditions was it validated?

This makes evolution knowledge inspectable rather than leaving it embedded in unstructured prompts or execution histories.

## **13.2 Running example: A harmful improvement discovered later**

Suppose the creator introduces an aggressive query expansion rule:

> For every decomposed constraint, generate five alternative search queries.

Initially, this rule improves evidence recall.

The system subsequently introduces parallel search to execute those queries efficiently and an evidence-ranking mechanism to prioritize their results.

However, after several generations, the system encounters tasks involving ambiguous project names. Aggressive query expansion retrieves large quantities of unrelated information and causes incorrect entity associations.

The original query expansion rule is now suspected of contributing to degraded performance.

Suspect rule

Potentially affected

Not directly affected

The problem cannot necessarily be resolved by removing the latest transformation.

The latest change may merely expose a problem introduced several generations earlier.

The provenance graph allows the creator to trace the failure back to earlier transformations and identify their dependent changes.

## **13.3 Counterfactual transformation analysis**

To determine whether the query expansion rule is actually responsible for the regression, we execute alternative configurations.

Let the current executor be:

[ E=T{R_9}\circ T{R_8}\circ\cdots\circ T{R_5}(E{base}) ]

The system constructs alternative executor models by selectively disabling or replaying transformations.

| Configuration                               | Accuracy | Evidence recall | Search calls |
| ------------------------------------------- | -------- | --------------- | ------------ |
| Current executor                            | 72%      | 88%             | 19           |
| Without R8                                  | 73%      | 88%             | 18           |
| Without R6 and dependent R8                 | 76%      | 87%             | 16           |
| Without R5 and its dependent changes        | 85%      | 86%             | 10           |
| With a context-sensitive replacement for R5 | 87%      | 92%             | 13           |

*Hypothetical experimental results used to demonstrate the approach.*

Removing R5 requires reassessing or replaying its dependent transformations to maintain model consistency.

These experiments suggest that the regression may originate from the aggressive query expansion strategy rather than the latest modification.

The creator can subsequently replace R5 with a context-sensitive transformation:

> Expand a search query only when available evidence indicates insufficient retrieval coverage and when additional queries are unlikely to introduce substantial ambiguity.

This produces a revised rule and potentially a better creator.

However, conclusions about causality require controlled experiments, repeated executions, and consideration of interactions between rules. A performance difference from removing multiple dependent transformations cannot always be attributed exclusively to one rule.

## **13.4 Transformation conflict detection**

Because transformation rules have explicit source patterns, guards, and rewrite operations, we can also analyze potential conflicts before execution.

For example:

| Rule A                  | Rule B                        | Potential conflict                             |
| ----------------------- | ----------------------------- | ---------------------------------------------- |
| ExpandSearchQueries     | LimitSearchCost               | Query expansion may exhaust the search budget. |
| StopAfterVerifiedAnswer | EnsureCollectionCoverage      | Premature termination in enumeration tasks.    |
| RemoveUnusedTool        | IntroduceEvidenceVerification | Removes a tool required by verification.       |
| IncreaseContextWindow   | LimitTokenConsumption         | Conflicting resource objectives.               |

Graph transformation techniques, such as critical-pair analysis, could identify certain structural conflicts.

Behavioral conflicts involving LLM reasoning would still require empirical validation.

## **13.5 Preserve, revise, and withdraw knowledge**

A learned rule should not automatically remain valid forever.

Each rule can have an explicit lifecycle.

When a rule becomes suspect, it should not be applied automatically until its validity has been reassessed.

This prevents the system from repeatedly building new improvements on top of unsupported assumptions.

### **How this addresses the original study**

This directly addresses the authors' observation that creator attribution primarily occurs within individual evolution rounds.

Instead of examining only the difference between (E_t) and (E{t+1}), our approach maintains a longitudinal representation of transformations, their dependencies, and their supporting evidence.

The creator can therefore reason about improvements introduced several generations earlier.

# **14. Formalizing adaptive creator–executor co-evolution**

We can now formalize the overall evolution mechanism.

## **14.1 System state**

At time (t), the MDRHE system is represented by:

[ \Sigma_t=\langle C_i,E_j,K_t,S_t,B_t\rangle ]

Where:

| Symbol | Meaning                                           |
| ------ | ------------------------------------------------- |
| (C_i)  | Current creator model                             |
| (E_j)  | Current executor model                            |
| (K_t)  | Evolution knowledge and transformation provenance |
| (S_t)  | Runtime task and system state                     |
| (B_t)  | Remaining computational budget                    |

The creator and executor evolve using independent version counters.

## **14.2 Executor transformation**

An executor transformation is defined as:

[ T_E(C_i,E_j,K_t,S_t)\rightarrow E' ]

The creator identifies an appropriate transformation using its diagnostic and selection mechanisms.

The candidate executor (E') is then validated.

If accepted:

[ E{j+1}=E' ]

Otherwise, the existing executor remains active while the candidate is rejected, revised, or retained for further investigation.

## **14.3 Creator transformation**

Creator evolution is defined as:

[ T_C(C_i,K_t,S_t)\rightarrow C' ]

The candidate creator (C') may contain:

- New diagnostic strategies.
- New transformation rules.
- Revised applicability conditions.
- Improved transformation selection strategies.
- More effective validation mechanisms.

The candidate creator is evaluated on a development portfolio of executor-improvement problems before deployment.

If it is accepted:

[ C{i+1}=C' ]

Crucially, the final research evaluation set remains inaccessible throughout this process.

## **14.4 Adaptive action selection**

The system selects an action from:

[ \mathcal A= { a_E,a_C,a{CE},a_V,a_R,a_S } ]

Where the actions correspond to executor evolution, creator evolution, joint evolution, validation, rollback, and suspension.

An adaptive decision can be formulated as:

[ a_t^=\arg\max{a\in\mathcal A{\mathrm{feasible}}} U(a\mid\Sigma_t) ]

The utility function balances immediate performance, future improvement capability, cost, and risk.

[ \begin{aligned} U(a\mid\Sigma_t)={}& w_E,\mathbb E[\Delta Q_E(a)]\ &+w_C,\mathbb E[\Delta Q_C^{(h)}(a)]\ &-\lambda,Cost(a)\ &-\mu,Risk(a)\ &-\gamma,Complexity(a) \end{aligned} ]

Here:

- (Q_E) represents executor task performance.
- (Q_C^{(h)}) represents the expected value of creator improvements over a future horizon (h).
- (Cost) represents tokens, tool calls, time, and computational resources.
- (Risk) represents potential regressions and uncertainty.
- (Complexity) represents unnecessary growth in the harness.

The distinction between immediate and future benefit is important.

Evolving the creator may provide little benefit for the current task but substantial benefit across a future stream of unfamiliar executors.

Conversely, when a current task can be solved using an existing transformation, evolving the creator may waste resources.

## **14.5 Practical adaptation policy**

For an initial prototype, rather than introducing reinforcement learning immediately, I would implement a deterministic adaptation policy using guarded transitions.

The policy could subsequently be replaced by a learned controller once sufficient evolution data becomes available.

### **Interactive adaptive evolution controller**

Change the current runtime state to see how the controller selects an adaptation action.

Current executor performance

78%

Existing transformation-rule coverage

85%

Recent executor improvement

6 pp

Novelty of observed failures

15%

Remaining computation budget

60%

Confidence in runtime evidence

80%

Selected adaptation action

# **Freeze creator and evolve executor**

Reset exampleIllustrative controller with hypothetical thresholds. Actual thresholds and decision policies must be calibrated experimentally.

A production controller should not make decisions based on one noisy observation. It should consider multiple recent executions, uncertainty estimates, and potentially introduce hysteresis to prevent repeatedly switching between creator and executor evolution.

# **15. Complete MDRHE algorithm**

The following algorithm integrates all the mechanisms introduced so far.

## **Algorithm 1: Model-Driven Recursive Harness Engineering**

**Inputs:**

- Creator metamodel (MM_C).
- Executor metamodel (MM_E).
- Initial creator (C_0).
- Initial executor (E_0).
- Evolution task stream (D{evo}).
- Behavioral contracts.
- Computational budget (B).

**Outputs:**

- Evolved creator (C_i).
- Evolved executor (E_j).
- Validated transformation library.
- Evolution provenance graph.

```
C = initial_creatorE = initial_executorK = initialize_evolution_knowledge()B = initial_budgetwhile B > 0:    # 1. Execute the current executor    task = select_evolution_task()    result, traces, cost = execute(E, task)    B -= cost    # 2. Construct runtime models    runtime_model = extract_runtime_model(        task, result, traces    )    failure_model = diagnose(        C, E, runtime_model    )    # 3. Update longitudinal knowledge    K.record_execution(        C, E, runtime_model, failure_model    )    # 4. Choose an adaptation action    action = controller.select_action(        creator=C,        executor=E,        knowledge=K,        runtime_state=runtime_model,        remaining_budget=B
```

This is conceptual pseudocode. A complete implementation must enforce budget limits before each operation, handle uncertain validation outcomes, support transactional model updates, and manage concurrent or ongoing executor tasks.

## **Overall workflow**

chatgpt-mermaid-r_s3{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-r_s3 .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-r_s3 .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-r_s3 .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-r_s3 .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-r_s3 .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-r_s3 .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-r_s3 .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-r_s3 .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-r_s3 .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-r_s3 .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-r_s3 .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-r_s3 .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-r_s3 svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-r_s3 p{margin:0;}#chatgpt-mermaid-r_s3 .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(237, 237, 237);}#chatgpt-mermaid-r_s3 .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-r_s3 .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-r_s3 .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-r_s3 .label text,#chatgpt-mermaid-r_s3 span{fill:rgb(237, 237, 237);color:rgb(237, 237, 237);}#chatgpt-mermaid-r_s3 .node rect,#chatgpt-mermaid-r_s3 .node circle,#chatgpt-mermaid-r_s3 .node ellipse,#chatgpt-mermaid-r_s3 .node polygon,#chatgpt-mermaid-r_s3 .node path{fill:rgb(17, 40, 19);stroke:rgb(58, 132, 63);stroke-width:1px;}#chatgpt-mermaid-r_s3 .rough-node .label text,#chatgpt-mermaid-r_s3 .node .label text,#chatgpt-mermaid-r_s3 .image-shape .label,#chatgpt-mermaid-r_s3 .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-r_s3 .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-r_s3 .rough-node .label,#chatgpt-mermaid-r_s3 .node .label,#chatgpt-mermaid-r_s3 .image-shape .label,#chatgpt-mermaid-r_s3 .icon-shape .label{text-align:center;}#chatgpt-mermaid-r_s3 .node.clickable{cursor:pointer;}#chatgpt-mermaid-r_s3 .root .anchor path{fill:rgb(175, 175, 175)!important;stroke-width:0;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-r_s3 .arrowheadPath{fill:rgb(175, 175, 175);}#chatgpt-mermaid-r_s3 .edgePath .path{stroke:rgb(175, 175, 175);stroke-width:1px;}#chatgpt-mermaid-r_s3 .flowchart-link{stroke:rgb(175, 175, 175);fill:none;}#chatgpt-mermaid-r_s3 .edgeLabel{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-r_s3 .edgeLabel p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-r_s3 .edgeLabel rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-r_s3 .labelBkg{background-color:rgba(0, 0, 0, 0.5);}#chatgpt-mermaid-r_s3 .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-r_s3 .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-r_s3 .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-r_s3 div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgb(48, 48, 48);border:1px solid rgba(255, 255, 255, 0.15);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-r_s3 .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-r_s3 rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-r_s3 .icon-shape,#chatgpt-mermaid-r_s3 .image-shape{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-r_s3 .icon-shape p,#chatgpt-mermaid-r_s3 .image-shape p{background-color:rgb(0, 0, 0);padding:2px;}#chatgpt-mermaid-r_s3 .icon-shape .label rect,#chatgpt-mermaid-r_s3 .image-shape .label rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-r_s3 .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-r_s3 .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-r_s3 .node .neo-node{stroke:rgb(58, 132, 63);}#chatgpt-mermaid-r_s3 [data-look="neo"].node rect,#chatgpt-mermaid-r_s3 [data-look="neo"].cluster rect,#chatgpt-mermaid-r_s3 [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-r_s3-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-r_s3 [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-r_s3 [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-r_s3-gradient);stroke-width:1px;}#chatgpt-mermaid-r_s3 [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-r_s3 [data-look="neo"].node .neo-line path{stroke:rgb(58, 132, 63);filter:none;}#chatgpt-mermaid-r_s3 [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-r_s3-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-r_s3 [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-r_s3 [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-r_s3-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-r_s3 [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-r_s3-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-r_s3 .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(140, 223, 173);}#chatgpt-mermaid-r_s3 .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(140, 223, 173);}#chatgpt-mermaid-r_s3 .node tspan[font-weight="normal"],#chatgpt-mermaid-r_s3 .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-r_s3 .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(2, 28, 12);stroke:rgb(26, 75, 45);stroke-width:1px;}#chatgpt-mermaid-r_s3 .node rect,#chatgpt-mermaid-r_s3 .node circle,#chatgpt-mermaid-r_s3 .node ellipse,#chatgpt-mermaid-r_s3 .node polygon,#chatgpt-mermaid-r_s3 .node path{fill:rgb(0, 55, 22);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-r_s3 .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-r_s3 .mermaid-decision .label-container{fill:rgb(2, 28, 12);stroke:rgb(26, 75, 45);stroke-dasharray:2,2;}#chatgpt-mermaid-r_s3 .edgePaths .flowchart-link{stroke:rgb(175, 175, 175);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-r_s3 .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-r_s3 :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}Initialize creator and executormodelsExecute current taskCollect execution evidenceConstruct runtime and failuremodelsAnalyze evolution knowledgeSelect adaptation actionFreeze creator and evolveexecutorEvolve creatorCo-evolve bothCollect additional evidenceAnalyze provenance andrecoverSuspend evolutionModel transformationsStructural and behavioralvalidationAccept candidate?Commit new model versionPreserve current validatedversionUpdate transformationknowledgeMonitor for conditionsrequiring resumptionExisting rules sufficientImprovement mechanisminadequateCoupled limitationsUncertain evidenceDetected regressionObjectives met or budgetexhaustedYesNo

The central distinction from existing approaches is that the adaptation decision is not tied to a predetermined generation number.

Instead, it is based on the current capabilities of the creator, the executor, and the task.

# **16. Complete running example across multiple generations**

The following example summarizes how the proposed approach evolves over time.

### **Evolution timeline**

Illustrative evolution trajectory. Creator and executor versions advance at different rates.

| Stage | Current observation                                        | Selected action                                       | Result |
| ----- | ---------------------------------------------------------- | ----------------------------------------------------- | ------ |
| t₀    | Executor lacks decomposition and verification.             | Establish baseline.                                   | C₀, E₀ |
| t₁    | Creator identifies missing workflow mechanisms.            | Evolve executor and learn reusable rules.             | C₁, E₂ |
| t₂    | Duplicate searches remain problematic.                     | Evolve executor using existing operations.            | C₁, E₃ |
| t₃    | Decomposition is unnecessarily expensive on simple tasks.  | Refine transformation applicability using HOT.        | C₂, E₃ |
| t₄    | Existing rules address most observed failures.             | Freeze creator; improve executor.                     | C₂, E₄ |
| t₅    | Additional executor improvements remain available.         | Continue executor evolution.                          | C₂, E₅ |
| t₆    | New enumeration tasks expose incomplete coverage.          | Diagnose inadequacy of existing rules.                | C₂, E₆ |
| t₇    | Creator cannot address coverage using existing mechanisms. | Resume creator evolution and specialize verification. | C₃, E₇ |
| t₈    | Revised transformation supports both task types.           | Validate and reuse improvements.                      | C₃, E₈ |

The example illustrates three distinct forms of improvement.

**Executor-level improvement:** The agent becomes better at answering research questions.

**Creator-level improvement:** The agent becomes better at identifying and generating appropriate harness transformations.

**Recursive improvement:** Successive creators potentially accumulate generalized improvement mechanisms that help them improve previously unseen executors.

Only the third property establishes the stronger form of improvement investigated in the attached study.

# **17. How to demonstrate cumulative recursive improvement**

This is arguably the most important part of the research.

We must avoid claiming that a system demonstrates recursive improvement simply because the final executor performs better than the initial executor.

We must also avoid claiming recursive improvement merely because a controller rejects weaker creators.

The research needs to demonstrate that successor creators possess increasingly effective improvement mechanisms.

## **17.1 Creator capability evaluation**

Following the evaluation protocol of the attached paper, every creator generation should be evaluated under equivalent conditions.

The original study evaluates creators by allowing each generation to improve the same reference executor using identical feedback and improvement budgets, before measuring the resulting harness on unseen tasks. 

improving-the-improver.pdf

We extend this evaluation to multiple executor architectures.

Suppose we have a portfolio of previously unseen executor harnesses:

**Executor A**

Single-answer retrieval agent

**Executor B**

Multi-record collection agent

**Executor C**

Parallel multi-agent search system

**Executor D**

Software repair agent for cross-domain evaluation

Every creator is independently given the same starting models and corresponding adaptation evidence.

The resulting executor improvements are evaluated on held-out tasks.

## **17.2 Define creator improvement capability**

Let (\mathcal E{test}) be the unseen executor portfolio.

Define the creator's capability as:

[ \begin{aligned} \Phi(C_i)=\frac{1}{|\mathcal E{test}|} \sum{E\in\mathcal E{test}} \big[ &Q(Improve(C_i,E),D_E^{test})\ -&Q(E,D_E^{test}) \big] \end{aligned} ]

Where:

- (Improve(C_i,E)) is the executor produced by creator (C_i).
- (Q) is a predefined quality metric or normalized utility.
- (D_E^{test}) contains tasks unavailable during creator adaptation.

All creators receive equivalent inference budgets and evaluation opportunities.

For heterogeneous domains, we must define a consistent normalization before aggregating performance metrics.

## **17.3 Measure inter-generation improvement**

We calculate:

[ \Delta_i=\Phi(C{i+1})-\Phi(C_i) ]

Under the strong definition of recursive harness improvement, successor creators should consistently outperform their predecessors.

The desired property is:

[ \Phi(C{i+1})>\Phi(C_i) ]

We also examine cumulative improvement:

[ G_i=\Phi(C_i)-\Phi(C_0) ]

A robust evaluation should report individual generation differences, cumulative gains, regression frequency, and statistical uncertainty.

### **Illustrative experimental hypothesis**

### **Creator improvement capability on unseen executors**

Autonomous co-evolutionMDE without adaptive controlProposed MDRHE

0 pp9 pp18 pp27 pp36 ppC0C1C2C3C4C5C6

Hypothetical trajectories illustrating the research hypothesis. These are not measured results.

The objective is not necessarily to obtain perfectly monotonic empirical measurements, which can be unrealistic given stochastic LLM behavior.

Rather, we investigate whether the expected improvement capability exhibits persistent growth and whether negative inter-generation changes become less frequent or less severe.

If improvements are only positive on average but not across successive generations, the study should report that distinction instead of claiming the original paper's strict definition of RHI has been satisfied.

## **17.4 Separate preservation, discovery, and generalization**

To strengthen the research, I would evaluate three separate capabilities.

| Capability     | Research question                                                                  |
| -------------- | ---------------------------------------------------------------------------------- |
| Preservation   | Does the creator retain previously demonstrated improvement capabilities?          |
| Discovery      | Does the creator become better at discovering new useful transformations?          |
| Generalization | Can the creator apply its knowledge to previously unseen executors and task types? |

This distinction is essential.

For example, a transformation library might grow larger across generations and preserve every previously learned rule. Nevertheless, the creator may not become better at discovering genuinely new improvements.

We therefore need experiments in which previously learned transformations are insufficient, forcing the creator to synthesize new rules or revise existing ones.

One possible evaluation is to give successive creators improvement problems involving failure categories that never appeared during their evolution.

We can measure how many candidate transformations, tool calls, or tokens each creator requires to discover a validated improvement.

A creator that achieves the same improvement with fewer attempts may also demonstrate improved optimization efficiency.

## **17.5 Distinguish engineered improvement from performance-gated selection**

Consider a system that generates ten candidate creators but accepts only the highest-performing candidate.

Its deployed creator sequence may appear monotonically improving.

However, this does not establish that the underlying mechanism generating creator improvements has become more effective.

To address this, we should separately evaluate:

- All candidate creators, including rejected ones.
- Accepted creator generations.
- The success rate of proposed transformations.
- Improvement magnitude under a fixed budget.
- The number of candidates needed to discover a beneficial transformation.
- Generalization of the selected creator on an independent evaluation portfolio.

We must also compare MDRHE against an equally budgeted performance-gated approach without model-driven transformations.

This addresses a potential reviewer objection that the observed improvements result only from external selection rather than the proposed recursive transformation mechanisms.

# **18. Experimental research design**

## **18.1 Research questions**

| RQ                              | Research question                                                                                                                 |
| ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| **RQ1 — Effectiveness**         | To what extent does model-driven harness evolution improve executor performance compared with unconstrained harness optimization? |
| **RQ2 — Recursive improvement** | Do higher-order transformations enable creator improvement capability to accumulate across successive generations?                |
| **RQ3 — Adaptive evolution**    | Can runtime models effectively determine when creator evolution should be suspended, continued, or resumed?                       |
| **RQ4 — Transferability**       | To what extent can learned transformation rules generalize to previously unseen executor architectures and task domains?          |
| **RQ5 — Dependability**         | Can transformation provenance and behavioral contracts reduce regressions and identify harmful cross-generation interactions?     |
| **RQ6 — Efficiency**            | Can adaptive model-driven evolution achieve greater improvement per unit of computational cost than fixed or full co-evolution?   |

## **18.2 Experimental baselines**

The evaluation should retain the original study's baselines and introduce additional baselines that isolate our contributions.

| Approach                       | Explicit models | Creator evolution | Adaptive scheduling |
| ------------------------------ | --------------- | ----------------- | ------------------- |
| Static Executor                | No              | No                | No                  |
| Fixed Creator                  | No              | No                | No                  |
| Full Autonomous Co-Evolution   | No              | Yes               | No                  |
| Partial Co-Evolution           | No              | Partial           | No                  |
| Performance-Gated Co-Evolution | No              | Yes               | No                  |
| Adaptive Non-MDE Co-Evolution  | No              | Yes               | Yes                 |
| Model-Driven Co-Evolution      | Yes             | Yes               | No                  |
| **MDRHE**                      | **Yes**         | **Yes**           | **Yes**             |

Two comparisons are particularly important.

First, comparing MDRHE with adaptive non-MDE co-evolution reveals whether the explicit models and transformations provide value beyond adaptive scheduling.

Second, comparing MDRHE with performance-gated co-evolution reveals whether the observed gains result from structured improvement knowledge rather than simply rejecting poor modifications.

All experiments should use comparable base models, seed harness capabilities, development data, and total computational budgets.

## **18.3 Benchmarks**

I would organize the evaluation into three levels.

**Level 1 — Reproduce the original study**

BrowseComp-Plus, DeepSearchQA, and WideSearch.

Establish whether MDRHE improves the same types of executor and creator capabilities investigated in the attached study.

**Level 2 — Unseen executor architectures**

Sequential, parallel, planning-based, retrieval-augmented, and multi-agent harnesses.

Evaluate architectural generalization independently of task generalization.

**Level 3 — Cross-domain transfer**

Software engineering agents for bug fixing, fault localization, test generation, or repository analysis.

Investigate whether generic transformation knowledge learned in one domain can improve agents in another.

For software repair, SWE-bench Verified would be a natural candidate.

However, I would initially focus on one domain and a small portfolio of heterogeneous executor architectures. Cross-domain transfer can become a subsequent experiment once the model-driven infrastructure is mature.

## **18.4 Data partitioning**

To avoid evaluation contamination, we need more than a simple training/test split.

The final test set should not be used to decide when to freeze or resume the creator.

We should also hold out some executor architectures entirely from evolution.

Otherwise, a creator may simply learn how to improve familiar harness structures.

## **18.5 Evaluation metrics**

| Dimension              | Metrics                                                                     |
| ---------------------- | --------------------------------------------------------------------------- |
| Executor effectiveness | Accuracy, F1, evidence recall, task completion rate                         |
| Creator effectiveness  | Improvement magnitude achieved on reference executors                       |
| Recursive capability   | Inter-generation capability changes, cumulative gains, negative transitions |
| Stability              | Regression frequency, regression severity, preservation rate                |
| Transferability        | Improvement on unseen tasks, harness architectures, and domains             |
| Adaptation quality     | Benefit of freeze/resume decisions, opportunity cost, switching frequency   |
| Transformation quality | Applicability, conflict frequency, successful application rate              |
| Complexity             | Workflow states, transitions, rule count, rule dependencies                 |
| Efficiency             | LLM tokens, tool calls, runtime, improvement per unit of cost               |
| Traceability           | Ability to identify transformation-induced regressions across generations   |

## **18.6 Ablation studies**

The proposed framework contains several interconnected mechanisms. We need to investigate their individual contributions.

| Removed mechanism            | What the ablation investigates                                             |
| ---------------------------- | -------------------------------------------------------------------------- |
| Explicit metamodels          | Whether structured representations improve evolution outcomes.             |
| Higher-order transformations | Whether evolution of the rules themselves enables cumulative improvement.  |
| Adaptive controller          | Whether dynamic freezing and resumption improve performance or efficiency. |
| Behavioral contracts         | Whether contract-based validation preserves existing capabilities.         |
| Transformation provenance    | Whether longitudinal knowledge improves regression diagnosis.              |
| Semantic rule patterns       | Whether abstraction enables architectural and domain transfer.             |
| Complexity analysis          | Whether controlled refactoring prevents unnecessary harness growth.        |

Each ablation should use equivalent evaluation criteria and account for additional resources consumed by the removed or substituted mechanism.

## **18.7 Statistical analysis**

Because the underlying agents are stochastic, a single evolution trajectory is insufficient.

The experiments should include repeated independent evolution runs across different random seeds, base models, and executor portfolios.

I would report paired performance differences, bootstrap confidence intervals, effect sizes, inter-generation trends, and the distribution of regression events.

For adaptive stopping, I would also compare the controller against an oracle stopping schedule selected retrospectively. The oracle is not a deployable baseline, but it provides an estimate of how much improvement opportunity the adaptive controller leaves unused.

# **19. Potential formal properties of the approach**

A significant advantage of treating recursive harness improvement as a software engineering challenge is that certain properties can be formalized independently of LLM task performance.

## **19.1 Model conformance preservation**

For any accepted executor transformation:

[ E_j\models MM_E ]

And:

[ E{j+1}=T_E(E_j) ]

We require:

[ E{j+1}\models MM_E ]

An analogous property applies to creator transformations.

This can be guaranteed through appropriate transformation semantics and mandatory conformance checking.

## **19.2 Structural behavioral preservation**

Suppose (\mathcal I_E) contains mandatory workflow invariants.

For every accepted transformation:

[ E{j+1}\models\mathcal I_E ]

For example, every execution path that returns a verified answer must pass through an appropriate verification state.

Model checking or graph-based analysis can establish this property relative to the modeled workflow semantics.

## **19.3 Frozen creator consistency**

If the controller freezes the creator at time (t), the behavior-defining creator configuration remains unchanged until an explicit resumption event.

[ Frozen(C_i)\Rightarrow C{t+k}=C_i ]

This applies while the freeze remains active and excludes external runtime observations that do not modify its persistent improvement mechanisms.

## **19.4 Provenance completeness**

Every committed transformation must have an associated provenance record.

[ Committed(T)\Rightarrow \exists p\in K:Records(p,T) ]

This ensures that the origin and supporting evidence of every accepted modification can be investigated.

## **19.5 Bounded evolution**

Every evolution operation must respect the available computational budget.

[ \sum{a\in A{\mathrm{executed}}}Cost(a)\leq B_0 ]

This requires enforceable operation budgets rather than retrospective cost reporting alone.

## **19.6 Limits of formal guarantees**

The framework can potentially guarantee model conformance, certain workflow properties, provenance completeness, and bounded resource consumption.

It cannot generally guarantee that:

- An LLM generates a correct diagnosis.
- A structurally correct transformation improves task accuracy.
- An evidence verification step establishes factual truth.
- Every successor creator generalizes better.
- Recursive improvement continues indefinitely.

These remain empirical research questions.

This distinction between formally verifiable software properties and empirically evaluated AI capabilities is important to the scientific credibility of the proposed approach.

# **20. How MDRHE addresses each limitation of the original study**

The proposed approach is designed to respond directly to the empirical findings of *Improving the Improver*.

Problem 1 — Unstable creator improvement

**Previously acquired improvements disappear across generations.**

MDRHE represents improvements as versioned transformation artifacts with explicit contracts and validation evidence.

**Expected effect:** Reduce avoidable regressions and preserve previously validated improvement mechanisms.

Problem 2 — Poor generalization

**Creators learn benchmark-specific strategies.**

MDRHE abstracts concrete modifications into semantic, guarded transformation patterns that can match different executor architectures.

**Expected effect:** Improve reuse and transfer to previously unseen harnesses.

Problem 3 — Inappropriate evolution stopping points

**Continued creator evolution helps some tasks but harms others.**

MDRHE uses runtime models and MAPE-K to select between creator evolution, executor evolution, suspension, and resumption.

**Expected effect:** Allocate improvement resources to the component that most needs evolution.

Problem 4 — Local attribution

**Creators examine individual modifications but miss cumulative side effects.**

MDRHE maintains transformation provenance, dependency graphs, and counterfactual execution mechanisms across generations.

**Expected effect:** Detect harmful interactions and identify earlier changes contributing to current regressions.

Problem 5 — Growing harness complexity

**Weak creators continually add rules and middleware.**

MDRHE supports explicit complexity metrics, rule composition, redundant-component detection, and model refactoring.

**Expected effect:** Maintain compact harnesses without discarding useful behavior.

Problem 6 — Lack of cumulative recursive improvement

**Modifying the creator does not necessarily make it a better improver.**

MDRHE introduces higher-order transformations that evolve reusable transformation rules, diagnostic mechanisms, and selection strategies.

**Expected effect:** Enable the accumulation of general improvement capabilities rather than isolated executor modifications.

These expected effects are hypotheses to investigate experimentally, not established results.

# **21. Implementation architecture**

For an initial implementation, I would recommend a Python-based infrastructure supported by established MDE technologies.

## **21.1 Technologies**

| Component                      | Suggested technology                                                     |
| ------------------------------ | ------------------------------------------------------------------------ |
| Metamodeling                   | Eclipse Modeling Framework and Ecore                                     |
| Python modeling infrastructure | PyEcore                                                                  |
| Model-to-model transformation  | Henshin, ATL, ETL, or a typed Python graph-rewriting engine              |
| Higher-order transformation    | Reified transformation models and executable meta-transformation rules   |
| Behavioral modeling            | Guarded finite-state machines                                            |
| Structural constraints         | OCL or Python-based invariant checking                                   |
| Model checking                 | nuXmv or SPIN                                                            |
| Executable harness generation  | Jinja2 and Python                                                        |
| Agent orchestration            | LangGraph                                                                |
| Runtime instrumentation        | OpenTelemetry and structured event traces                                |
| Model versioning               | Git and content-addressed model snapshots                                |
| Provenance storage             | Neo4j or a typed property graph                                          |
| Evaluation infrastructure      | Pytest and benchmark-specific evaluation frameworks                      |
| Adaptive controller            | Deterministic MAPE-K policy, extended later with learned decision-making |

The initial prototype does not need to integrate all these technologies.

A practical first version could use PyEcore, a restricted declarative transformation language, LangGraph, Python-based model validation, and Git-based version management.

## **21.2 Suggested repository organization**

```
mdrhe/
│
├── metamodels/
│   ├── creator.ecore
│   ├── executor.ecore
│   ├── transformation.ecore
│   ├── runtime.ecore
│   └── provenance.ecore
│
├── models/
│   ├── creators/
│   ├── executors/
│   └── runtime/
│
├── transformations/
│   ├── executor/
│   ├── creator/
│   └── higher_order/
│
├── controller/
│   ├── monitor.py
│   ├── analyzer.py
│   ├── planner.py
│   └── executor.py
│
├── validation/
│   ├── structural.py
│   ├── behavioral.py
│   ├── regression.py
│   └── model_checker.py
│
├── generation/
│   ├── langgraph_generator.py
│   └── templates/
│
├── provenance/
│   ├── dependency_graph.py
│   ├── version_manager.py
│   └── impact_analysis.py
│
├── evaluation/
│   ├── creator_evaluation.py
│   ├── executor_evaluation.py
│   ├── generalization.py
│   └── cost_analysis.py
│
├── baselines/
├── experiments/
└── tests/
```

The transformation engine and the mandatory validation infrastructure should remain independent of the LLM-generated creator configurations.

This ensures that changes to the creator cannot bypass structural constraints or compromise the validity of the evaluation.

# **22. Potential research contributions**

I would organize the paper around five contributions.

### **Contribution 1 — Model-driven formalization of recursive harness evolution**

A modeling framework that represents creator harnesses, executor harnesses, improvement rules, runtime evidence, and transformation provenance as explicit models.

This formalization establishes a foundation for systematic analysis and controlled evolution of agentic systems.

### **Contribution 2 — Higher-order transformations for evolving improvement mechanisms**

A mechanism that allows creators to evolve their own transformation rules and improvement strategies.

The approach moves beyond modifying individual agents by making the knowledge responsible for generating improvements explicit, reusable, and evolvable.

### **Contribution 3 — Adaptive coordination of creator and executor evolution**

A runtime adaptation framework that dynamically determines whether to evolve the executor, evolve the creator, suspend creator evolution, resume it, or investigate potential regressions.

Unlike fixed-generation co-evolution, the framework uses current task requirements, failure patterns, available transformation knowledge, and resource budgets.

### **Contribution 4 — Longitudinal transformation assurance**

An evidence-based mechanism for tracking transformations and their dependencies across generations, evaluating cumulative effects, preserving previously established capabilities, and withdrawing unsupported improvement rules.

### **Contribution 5 — Empirical evaluation of engineered recursive improvement**

A generation-wise evaluation investigating whether model-driven mechanisms can produce increasingly capable creators under equivalent computational budgets and independent evaluation conditions.

The evaluation distinguishes executor performance, creator improvement capability, generalization, stability, and adaptation efficiency.

# **23. Research hypotheses**

In addition to the central hypothesis, we could formulate five operational hypotheses.

| Hypothesis                  | Expected result                                                                                                                                    |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| H1 — Structured evolution   | Explicit harness models and M2M transformations reduce invalid and unnecessarily complex modifications compared with unrestricted harness editing. |
| H2 — Cumulative capability  | Higher-order transformations enable greater cumulative creator capability on unseen executors than ordinary iterative harness modification.        |
| H3 — Adaptive allocation    | Adaptive creator–executor scheduling achieves greater improvement per unit of computational cost than fixed co-evolution schedules.                |
| H4 — Knowledge transfer     | Semantic transformation patterns generalize better across unseen executor architectures than architecture-specific modifications.                  |
| H5 — Longitudinal assurance | Provenance-guided change-impact analysis reduces the persistence and cumulative severity of harmful modifications.                                 |

These hypotheses should be tested independently. It is possible, for example, that model-driven evolution improves stability and efficiency without achieving the strong definition of recursive improvement.

Such a result would still provide meaningful scientific insight.

# **24. Expected novelty and positioning**

The novelty should not be described as simply introducing metamodels to LLM agents.

Metamodeling, model-to-model transformation, higher-order transformation, runtime models, and self-adaptation are all established software engineering concepts.

The novel research opportunity is their integration to address the specific problem of **recursive harness improvement**.

| Existing research area         | MDRHE's proposed extension                                                                                          |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------- |
| Model-driven engineering       | The improvement mechanism is itself an evolving model.                                                              |
| Higher-order transformations   | Transformation evolution is guided by empirical agent execution evidence.                                           |
| Self-adaptive software systems | The controller adapts not only task execution but also when the mechanism responsible for adaptation should evolve. |
| Software evolution             | Changes are evaluated according to their effects on future improvement capabilities.                                |
| Agent harness optimization     | Improvements become reusable and verifiable model transformations.                                                  |
| Recursive self-improvement     | Cumulative improvement is pursued through explicit software engineering mechanisms.                                 |

The strongest conceptual contribution is the introduction of **two distinct adaptation levels**, where adaptation at the second level improves the mechanisms operating at the first level.

This creates a hierarchical self-adaptive system in which the objects being adapted are themselves adaptation mechanisms.

The question of when to activate each level becomes a first-class software engineering concern.

# **25. Proposed abstract**

# Model-Driven Recursive Harness Engineering

Recent advances in agentic AI have enabled large language model (LLM) agents to improve their task-solving harnesses and, increasingly, the mechanisms responsible for generating those improvements. However, existing autonomous creator–executor co-evolution approaches do not reliably achieve recursive harness improvement, where successive creator generations become increasingly capable of improving previously unseen harnesses. Acquired improvement capabilities may disappear across generations, learned strategies may fail to generalize, and continued creator evolution may introduce unnecessary complexity and computational costs. We argue that these limitations should be investigated as software engineering challenges involving controlled evolution, abstraction, reuse, traceability, and runtime adaptation.

We propose Model-Driven Recursive Harness Engineering (MDRHE), a framework that represents creator and executor harnesses as explicit models conforming to separate metamodels. Executor evolution is performed through contract-governed model-to-model transformations, while higher-order transformations enable creators to evolve their own diagnostic mechanisms, transformation rules, and improvement strategies. A runtime adaptation controller coordinates these evolution processes by determining when to evolve, freeze, or resume creator and executor evolution based on execution evidence, task characteristics, transformation applicability, and computational budgets. Furthermore, a longitudinal transformation provenance model supports change-impact analysis, regression detection, and the reassessment of previously acquired improvement knowledge.

Through generation-wise evaluation across heterogeneous executor architectures and previously unseen tasks, we investigate whether explicit modeling, higher-order transformations, and adaptive evolution control can improve the stability, transferability, and cumulative effectiveness of recursive harness improvement. Our central hypothesis is that recursive improvement can be systematically engineered through foundational software engineering mechanisms rather than relying solely on its autonomous emergence.

# **26. Recommended research development plan**

Given the scope of this idea, I would not try to implement every mechanism simultaneously.

I would develop it through four progressive stages.

1

Phase 1

**Model-driven harness evolution**

Develop the creator and executor metamodels, executable model generation, and a basic M2M transformation engine.

Expected outcome: Demonstrate that structured transformations can improve several executor architectures.

2

Phase 2

**Recursive transformation engineering**

Represent transformation definitions as models and introduce higher-order transformations that generalize and refine improvement rules.

Expected outcome: Measure creator capability across successive generations.

3

Phase 3

**Adaptive co-evolution**

Introduce runtime models and the MAPE-K controller to coordinate independent creator and executor evolution.

Expected outcome: Evaluate when freezing, resuming, or co-evolving is most beneficial.

4

Phase 4

**Longitudinal assurance and transfer**

Introduce provenance graphs, counterfactual transformation analysis, regression preservation, and cross-domain evaluation.

Expected outcome: Investigate cumulative improvement, stability, and generalization.

A minimum viable research prototype would require:

- Two explicit harness metamodels.
- A small transformation language with approximately five to ten generic transformations.
- A mechanism for generating higher-order transformations.
- A runtime controller supporting creator evolution, executor evolution, freezing, and resumption.
- A portfolio of heterogeneous web-search executor harnesses.
- Generation-wise creator evaluation under fixed computational budgets.

This would already be sufficient to investigate the central hypothesis without building an excessively complicated system.

# **27. Research risks and limitations**

There are several important challenges that should be acknowledged from the beginning.

| Risk                                                                | Mitigation                                                                                    |
| ------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| Metamodels restrict the possible improvement space.                 | Allow controlled extensibility and compare with unrestricted harness editing.                 |
| Higher-order transformations generate invalid or ineffective rules. | Use typed transformation semantics and independent validation.                                |
| Rule libraries become increasingly complex.                         | Introduce rule refactoring, subsumption analysis, and complexity objectives.                  |
| Performance fluctuations arise from stochastic LLM behavior.        | Use repeated paired evaluations and uncertainty-aware decisions.                              |
| Creators overfit development validation suites.                     | Maintain separate meta-adaptation and final test portfolios.                                  |
| Adaptive control consumes more resources than it saves.             | Include controller, monitoring, and validation costs in all comparisons.                      |
| Performance-gated selection is mistaken for recursive improvement.  | Evaluate candidate discovery, acceptance rates, and unseen-harness generalization separately. |
| Provenance records correlations rather than causal dependencies.    | Use controlled replay, counterfactual execution, and explicit uncertainty.                    |
| Creators eventually reach a capability ceiling.                     | Measure saturation explicitly and avoid assuming indefinite improvement.                      |

The proposal is grounded in the findings of the attached paper and established software engineering concepts. However, its novelty relative to recent publications on recursive harness improvement, adaptive harness optimization, and higher-order agent evolution still requires an independent literature review, which I could not conduct because live web search is unavailable.

# **28. Central research message**

The original study asks:

> Does recursive harness improvement emerge through autonomous creator–executor co-evolution?

Our proposed research asks:

> Can we engineer recursive harness improvement by explicitly modeling the mechanisms responsible for agent evolution and systematically improving those mechanisms through evidence-driven, verifiable, and adaptive transformations?

The conceptual difference can be summarized as follows.

### **From autonomous evolution to engineered evolution**

Conceptual research objective, not a guaranteed improvement trajectory.

The most important idea is that **we are not simply engineering better AI agents. We are engineering the software mechanisms through which AI agents become better at improving other agents.**

This shifts the focus from the autonomous modification of agent harnesses to the systematic evolution of improvement knowledge itself.

Model-to-model transformations provide the foundation for structured executor evolution. Higher-order transformations provide the mechanism for improving the improver. Runtime models and adaptive control determine when each level should evolve. Behavioral contracts and longitudinal provenance provide the mechanisms for preserving, reassessing, and withdrawing acquired knowledge.

Together, these mechanisms establish a coherent research direction at the intersection of foundational software engineering, model-driven engineering, self-adaptive systems, and recursive agentic AI.
