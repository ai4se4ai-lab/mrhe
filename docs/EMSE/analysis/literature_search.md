# Literature search log (EMSE manuscript)

Date: 2026-12-18. Databases: Scopus Search API (title/abstract/keywords) and IEEE Xplore API. Author lists and
venues of new entries were confirmed through Crossref by DOI. Scopus abstracts were not available with the API key
used, so IEEE Xplore abstracts were used where available. arXiv-only records (Improving the Improver, Recursive
Harness Self-Improvement, Hyperagents, Meta-Harness, Hierarchical Self-Improvement, Agentic Harness Engineering)
come from the earlier inventory in references.bib and still need a check for published versions before submission.

| # | Database | Query | Hits | Included |
|---|---|---|---|---|
| q1 | Scopus | TITLE-ABS-KEY(("harness optimization" OR "agent workflow" OR "harness engineering") AND ("self-improvement" OR "recursive" OR "meta-optimization")) | 5 | GENE (zhou2026gene) |
| q2 | Scopus | TITLE-ABS-KEY(("higher-order transformation" OR "model transformation by example") AND ("learning" OR "adaptation" OR "preservation")) | 36 | Baki 2016 (existing), Lano 2022, Dao 2025 |
| q3 | Scopus | TITLE-ABS-KEY(("automated program repair" OR "software engineering agent") AND ("workflow optimization" OR "automated agent design")) | 0 | - |
| q4 | Scopus | self-improving / self-evolving AND coding / LLM agent, PUBYEAR > 2022 | 68 | Zhao 2026 (safety of self-evolving agents) |
| q5 | Scopus | "large language model" AND (program repair OR issue resolution) AND agent, PUBYEAR > 2022 | 102 | existing repair-agent entries confirmed |
| q6 | Scopus | agentic workflow / agent design AND automated AND optimisation, PUBYEAR > 2023 | 306 | AFlow (existing) |
| q7 | Scopus | LLM agent AND (runtime enforcement OR guardrail OR runtime verification) | 127 | AgentSpec (existing), AgentGuard, TraceCaps |
| q8 | Scopus | fault/bug localization AND LLM AND issue/repository | 53 | BugCerberus (Chang 2026) |
| q9 | Scopus | agent workflow memory / procedural memory / skill library | 61 | Agent Workflow Memory, Voyager, MetaFlows |
| q11 | Scopus | search-based / evolutionary AND model transformation / model-driven | 177 | Hegedüs 2015, Fleck 2017, MOMoT, MDEOptimiser (existing) |
| i1 | IEEE | (harness engineering OR agent harness OR agent workflow) AND (self-improvement OR recursive OR self-evolving), from 2023 | 3 | GENE, Qiu 2026 |
| i2 | IEEE | (program repair OR issue resolution) AND (LLM agent OR software engineering agent), from 2024 | 7 | Wang 2026 trajectory survey |
| i3 | IEEE | (model-driven engineering OR model transformation OR metamodel) AND (large language model OR LLM), from 2023 | 70 | SHERPA, Chen 2023 (existing) |
| i4 | IEEE | (self-adaptive OR MAPE-K OR models at runtime) AND (large language model OR LLM), from 2023 | 51 | Li 2024 (SEAMS), Nascimento 2023 (existing) |

Inclusion rule: the paper changes or governs an LLM agent's workflow, learns reusable rules or workflows from
experience, governs changes to models with checks, or is a repair agent or fault localisation approach that the
manuscript uses to motivate a design choice. Forward and backward citation chasing remains open.
