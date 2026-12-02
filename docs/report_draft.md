# Graduation Project Report

**Project:** Replenishment Decision Quality: A Simulation-Based Evaluation and
Monitoring Framework for ML-Driven Retail Stock Distribution
**Author:** Kagan Sahin
**Date:** Final version, 2 December 2026 (Week 9)

> Status: final. The system is implemented, tested (37 passing tests) and
> verified in two independent clean environments with identical output
> checksums. Sections 1-12 record the Week 1-2 definition, Sections 13-17 the
> design (Section 15 presents the final implemented architecture), Sections
> 18-37 the Week 4-7 implementation and validation history, Sections 38-42 the
> Week 8 traceability, visual evidence, limitations, conclusion and references,
> and Section 43 the Week 9 final technical audit and demonstration materials.

## 1. Introduction

Machine learning is now used routinely in retail operations, and one of its
most common applications is replenishment: deciding which products, and in
what quantities, should be distributed from central warehouses to individual
stores. A typical replenishment platform combines a sales forecasting model
with business rules such as minimum stock levels, pack sizes, and store
priorities, and produces distribution decisions every day.

Software engineering for such systems does not end at deployment. Like any
other production system, they require continuous evaluation and monitoring.
This project focuses on that often-neglected layer: measuring how good the
forecasts and the resulting replenishment decisions actually are. Because
evaluating a real system on confidential production data is rarely possible
- and even aggregate statistics derived from it can be sensitive - the
project uses a fully self-contained simulation: a synthetic retail world,
built from general retail domain knowledge only, in which every decision can
be measured against a known ground truth, and in which the evaluation
framework itself can be validated by injecting errors with known causes
before it is ever applied to a real forecaster.

## 2. Problem Statement

A production replenishment system produces daily decisions, but the quality of
those decisions is not measured in a structured way. Concretely:

1. **Forecast accuracy is not tracked systematically.** Predictions are
   compared with actual sales only occasionally and informally, so systematic
   error patterns (by store, category, or season) remain invisible.
2. **Decision deviations are unexplained.** When the quantity actually shipped
   differs from the quantity the model asked for, the difference may be
   caused by warehouse stock limits, business-rule constraints, or other
   factors. There is no automatic classification of these deviation causes.
3. **Evaluation is blocked by data confidentiality.** Real replenishment data
   is commercially sensitive, so systematic quality measurements are difficult
   to perform, share, or reproduce outside the company that owns the system.
4. **Improvement is therefore not targeted.** Without measurement, it is
   impossible to know whether effort should be spent on better models, changed
   business rules, or warehouse operations.

## 3. Motivation

The financial impact of replenishment errors is direct: stock-outs cause lost
sales and dissatisfied customers, while overstock ties up working capital and
shelf space. In seasonal retail, an over-distributed product often cannot be
sold at full price later in the season, so mistakes are expensive and largely
irreversible.

There is also a software engineering motivation. Published industry case
studies report that monitoring and evaluation are among the most commonly
neglected aspects of deployed machine learning systems, and that model
performance can degrade silently without them. A monitoring framework turns
the replenishment system from a black box into a measurable, auditable
component.

Finally, the data confidentiality problem itself motivates the design. Instead
of depending on confidential production data - or even on statistics derived
from it - the project builds a fully self-contained synthetic retail world: a
fictional multi-category retail chain whose behaviour (seasonality, store and
product heterogeneity) is based only on general, publicly known retail domain
knowledge. This makes the entire evaluation pipeline reproducible by anyone
with no external dependency, while the known ground truth of the simulation
enables measurements that are impossible on real data - such as comparing
forecasts to true demand rather than to censored sales - and allows the
evaluation framework itself to be validated by injecting forecast errors with
precisely known causes before it is ever applied to a real forecaster.

## 4. Project Objective

The objective is to develop a simulation-based evaluation and monitoring
framework for ML-driven replenishment decisions that:

1. generates a realistic synthetic retail world (stores, products, warehouse
   stock, daily sales history, and a hidden future period with known true
   demand) using only general retail domain knowledge, with no real or
   confidential data of any kind;
2. provides forecasts through a pluggable interface: a built-in
   error-injection emulator (for self-validating the evaluation framework)
   and, optionally, a real statistical/ML model trained on the synthetic
   history;
3. simulates rule-based replenishment decisions (minimum stock levels, pack
   sizes, warehouse availability) and the resulting store inventory and
   sales;
4. computes forecast-accuracy metrics (WAPE, MAPE, bias) at store-product
   level and aggregates them by store, product category, and season;
5. classifies the causes of forecast-vs-shipped deviations (model error,
   stock constraint, rule constraint, other), validated with known-answer
   tests before being applied to any forecaster;
6. presents results in an interactive dashboard.

## 5. Preliminary Scope

### 5.1 In scope (first version)

- Synthetic retail world generator with known ground truth (no real data).
- Pluggable forecaster interface with a built-in error-injection emulator.
- Optional real forecasting model using the same interface.
- Rule-based replenishment simulator.
- Forecast-accuracy metrics and multi-level aggregation (store, category,
  season).
- Deviation-cause classification, validated with known-answer tests.
- Interactive dashboard for exploring the results.
- Unit and integration tests for the generator, emulator, metrics, and
  classification logic.

### 5.2 Out of scope (first version)

- Any use of real or confidential data, or any parameter calibrated from such
  data (the project runs fully on synthetic data based on general domain
  knowledge).
- Modifying a production replenishment engine (the project evaluates
  decisions; it does not optimize them).
- Automatic retraining or tuning of forecasting models.
- Real-time or streaming analysis.
- Customer-level analysis and price optimization.
- A database connector (an optional one may be added later as an extension
  outside this graduation project).

## 6. Project Scope (Week 2 Update)

The confirmed scope of the first version covers the five pipeline
components: synthetic retail world generation, the pluggable forecaster
(built-in error-injection emulator plus an optional real model), the
rule-based replenishment simulator, the evaluation framework (metrics and
deviation-cause classification, validated with known-answer tests), and the
interactive dashboard, supported by automated tests. Explicitly excluded:
any use of real or confidential data (or parameters derived from it),
modifying a production replenishment engine, automatic model retraining,
real-time streaming analysis, customer-level analysis, and price
optimization. The full specification, including priorities and acceptance
criteria, is maintained in `docs/requirements.md`.

## 7. Requirements Analysis

The system serves three stakeholder groups with distinct needs. Retail
analytics and planning teams need aggregated, segment-level views of system
performance to steer improvement efforts. Category managers and demand
planners need stock-health indicators (stock-outs, overstock) for their
product ranges. ML engineers need model-level feedback (forecast accuracy,
systematic bias) separated from operational effects (warehouse shortages,
rule constraints), because each of these problems has a different owner.
The unifying need is traceability: every observed error should be
attributable to a cause, so that responsibility for improvement is
actionable. A second, equally important need is trust in the measurement
tool itself: before the evaluation framework is applied to any forecaster,
it must be shown to recover known deviation causes correctly, which is why
the forecaster interface includes a controllable error-injection emulator.
This analysis directly motivates FR-02 (emulator), FR-05, and FR-06 as the
core of the system.

## 8. Functional Requirements

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-01 | The system shall generate a synthetic retail world - stores, products, a central warehouse, daily sales history, and a hidden future period with known true demand - from user-specified parameters and a random seed, using only general retail domain knowledge (never real or confidential data, nor statistics derived from it). | Must |
| FR-02 | The system shall provide a pluggable forecaster interface and a built-in parametric error-injection emulator capable of producing forecasts with controllable, precisely known error characteristics (bias, variance, seasonal drift). | Must |
| FR-03 | The system shall optionally support a real forecasting model (statistical or ML-based) trained purely on the synthetic history, implementing the same forecaster interface as the emulator. | Should |
| FR-04 | The system shall simulate rule-based replenishment decisions (minimum stock level, pack size, warehouse availability) and the resulting store inventory, sales, and stock-out days. | Must |
| FR-05 | The system shall compute forecast-accuracy metrics (WAPE, MAPE, bias) at store-product level and aggregate them by store, product category, and season. | Must |
| FR-06 | The system shall classify each forecast-vs-shipped deviation by cause: model error, stock constraint, rule constraint, or other. | Must |
| FR-07 | The system shall display metrics, deviation-cause distributions, and outcome indicators (stock-outs, overstock, lost sales) in an interactive dashboard with store, category, and date filters. | Should |

## 9. Non-Functional Requirements

| ID | Quality | Requirement | How to Verify |
|----|---------|-------------|---------------|
| NFR-01 | Performance | With the benchmark scenario configuration (30 stores, 300 products, 730 days of daily history — a designated performance scenario that is larger than the interactive CLI/dashboard demo defaults of 10 stores, 200 products and 365 days), the synthetic world generator shall complete within 60 seconds on the development laptop. | Timed test run of the generator, recorded as testing evidence in Week 6. |
| NFR-02 | Reproducibility | With identical parameters and random seed, the system shall produce identical datasets and identical evaluation results across repeated runs. | Automated test: run the pipeline twice with the same seed and compare output checksums / DataFrame equality. |
| NFR-03 | Correctness | (a) Metric implementations (WAPE, MAPE, bias) shall return values that match hand-calculated results on a small fixed test dataset. (b) When the error-injection emulator (FR-02) produces a deviation with a single known cause, the deviation classifier (FR-06) shall recover that exact cause. | Unit tests with hand-computed expected metric values, and known-answer classification tests driven by the emulator (standard-library `unittest`, Week 6). |
| NFR-04 | Data Independence | The full pipeline (generate -> forecast -> simulate -> evaluate -> dashboard) shall run end to end without any database connection, external API call, or real data file; only generated data and a small committed synthetic test fixture are used. | Run the default pipeline on a machine with no network access and no database configured; it must complete successfully. |

## 10. Constraints and Assumptions

**Constraints:**

1. No real or confidential data - and no parameter derived from such data -
   may be used anywhere in the project; the generator's behaviour is informed
   only by general, non-proprietary retail domain knowledge.
2. Single developer with a fixed 9-week timeline alongside a part-time
   internship; compute resources limited to a consumer laptop.

**Assumptions:**

1. A parametric error-injection emulator with controllable bias, variance,
   and seasonal drift is a sufficient proxy for the range of forecast-error
   patterns a real ML-driven replenishment system can exhibit - sufficient
   both to validate the evaluation framework under known conditions and to
   demonstrate its use.

Because calibration is based on general retail domain knowledge rather than
any specific dataset, the project validates the *evaluation methodology*
under controlled, known conditions; it does not measure the real accuracy of
any specific company's system. The component design (a standard forecaster
interface and standard input tables) keeps a future connection to a real data
source possible outside the scope of this graduation project.

## 11. Use Cases / User Stories

### US-01: Forecast accuracy by segment (FR-05, FR-07)

> As a retail analytics team member, I want to see forecast accuracy (WAPE,
> MAPE, bias) broken down by store, product category, and season, so that I
> can identify where the replenishment system performs poorly.

Acceptance criteria: (1) given a completed evaluation run, when the user
selects a store and category filter, the displayed metrics equal the values
recomputed from the raw records for that segment; (2) when no filter is
selected, overall metrics for the entire dataset are displayed.

### US-02: Deviation cause analysis (FR-04, FR-06)

> As an ML engineer, I want forecast-vs-shipped deviations classified by
> cause (model error, stock constraint, rule constraint), so that I know
> whether to improve the forecaster, the rules, or warehouse operations.

Acceptance criteria: (1) given a day on which the warehouse held less stock
than requested, the deviation for that store-product pair is labeled "stock
constraint"; (2) given a day on which the shipped quantity was rounded down
to a multiple of the pack size, the deviation is labeled "rule constraint".

### US-03: Reproducible experiments with no external dependencies (FR-01, NFR-02, NFR-04)

> As a demand planner, I want to regenerate the synthetic retail world with
> a specific seed and custom parameters, with no database or external file
> required, so that I can reproduce experiments and share exact
> configurations with anyone.

Acceptance criteria: (1) running the generation twice with the same seed and
parameters produces identical output (checksum equality); (2) the full
pipeline runs successfully on a machine with no database configured and no
network access.

### US-04: Framework self-validation through controlled error injection (FR-02, FR-06, NFR-03)

> As the developer, I want to inject forecast errors with precisely known
> causes using the emulator, so that I can verify the evaluation framework
> attributes each deviation to the correct cause before trusting it on any
> real forecaster.

Acceptance criteria: (1) given a store-product-day where only a stock
constraint was injected, the classifier labels the deviation "stock
constraint" and not any other cause; (2) given a store-product-day where
only a rule constraint was injected, the classifier labels the deviation
"rule constraint" and not any other cause.

## 12. Development Plan

| Week | Project-Specific Deliverable |
|------|------------------------------|
| 3 | Component and data-flow design: module layout, synthetic world table schema (stores, products, sales, warehouse, decisions), forecaster interface definition, technology decisions with justification. |
| 4 | Working prototype: the synthetic world generator produces 1 year of daily sales for a small world (e.g., 10 stores, 200 products) with category seasonality, deterministically from a fixed seed; no real data or external file is read. |
| 5 | Core functionality: error-injection emulator, optional real forecaster, replenishment simulator, WAPE/MAPE/bias computation, deviation classification, first dashboard page. |
| 6 | Testing and validation evidence: known-answer tests proving the deviation classifier recovers emulator-injected causes correctly, metric correctness tests (hand-computed examples), generator determinism test, timed performance run. |
| 7 | Reproducibility: single-command pipeline (install + run) with no database or external file dependency, requirements.txt, setup guide in README, peer clone-and-run test. |
| 8 | Completed report, professional README, masked/sample screenshots of the dashboard and pipeline outputs. |
| 9 | Final demonstration: live end-to-end run (generate -> forecast -> simulate -> evaluate -> dashboard), including the self-validation (known-answer) results, and presentation. |

## 13. Methodology (Week 3)

Sections 13-17 record the original Week 3 design. The architecture diagrams in
Section 15 were redrawn in Week 8 to match the implemented, integrated system;
the differences between the proposal and the implementation are explained there
and in Section 38.

The engineering approach follows a simulation-based evaluation methodology.
Rather than evaluating a deployed system on confidential production data, the
project reproduces the essential decision chain of a replenishment system
inside a controlled simulation, and builds the evaluation layer on top of it.
This fits the problem for three reasons:

1. **Ground truth is available.** Because the simulation generates the future,
   true demand is known, so forecast accuracy can be measured against demand
   rather than against stock-out-censored sales - something impossible with
   real retail data.
2. **The evaluation tool can be tested under controlled conditions.** A
   controllable emulator can create specified forecast-error patterns; separate
   simulator scenarios can impose stock or rule limits. Known-answer tests can
   check the evaluator on those scenarios, but do not establish universal
   correctness (Section 15, Figure 3.2).
3. **It is reproducible and data-independent.** A single seed regenerates the
   whole world and the whole pipeline, with no database, external API, or real
   data file (NFR-02, NFR-04), so anyone can reproduce every result.

Development proceeds iteratively along the pipeline: generator (Week 4), then
forecaster + simulator + evaluator (Week 5), then testing and validation
(Week 6), matching the milestone plan in Section 12.

## 14. Proposed System (Week 3)

**Goal.** Measure the decision quality of an ML-driven replenishment system:
track forecast accuracy by segment, and attribute every forecast-vs-shipped
deviation to a cause (model error, stock constraint, rule constraint, other).

**Users.** Retail analytics and planning teams, category managers / demand
planners, and ML engineers (Section 7). Within the graduation project the
direct user is the developer/analyst running the pipeline and the dashboard.

**Main functions.** The five pipeline functions FR-01..FR-07: generate the
world, produce forecasts (emulator + optional real model), simulate
replenishment, evaluate (metrics + deviation-cause classification), and
visualise, with automated tests.

**Boundaries.** All components run locally; there is no server, database,
cloud, or external API. The system reads no real data. It evaluates decisions
produced inside the simulation; it does not modify any production engine
(Section 5.2). The only user-facing component is the dashboard; everything
else is library/CLI code.

## 15. System Architecture (Week 3)

**Figure 3.1 - Final Integrated System Architecture** (docs/design/architecture.png;
editable source: docs/design/architecture.mmd and docs/design/generate_diagrams.py,
redrawn in Week 8 to match the implemented code).

Figure 3.1 presents the architecture as implemented and verified in Week 7.
The Synthetic World Generator sends `sales_history` to the Forecaster, and the
product catalog and warehouse snapshot to the Replenishment Simulator. The
Forecaster produces forecasts that the Simulator turns into daily ship
decisions by applying the business rules. The hidden future true demand goes
to the Simulator (dashed arrow) so that sales, lost sales and stock-outs can be
realized against ground truth; it is never passed to the Forecaster. The
Simulator emits the combined decisions/outcomes table - including forecast,
true demand, shipped quantity and its heuristic cause label - to the Evaluation
Framework, which computes metrics and summarizes causes for the CLI and
Dashboard. `run_pipeline(PipelineConfig)` orchestrates all components with
in-memory pandas DataFrames; there is no database, external API or data file.

Significant corrections relative to the Week 3 proposal: (1) the missing
Forecaster-to-Simulator arrow was added; (2) ground truth is routed to the
Simulator, not directly to the Evaluator, because the Simulator realizes sales
against true demand and the Evaluator reads the resulting outcome table;
(3) the optional real forecasting model is explicitly marked "not implemented";
(4) cause labels are documented as simulator-assigned heuristics that the
Evaluator only summarizes, not independent causal inference.

*Reading Figure 3.1:* the run starts in the Generator (1); the Forecaster (2)
receives history and produces forecasts; the Simulator (3) applies rules and
stock limits and realizes outcomes; the Evaluation Framework (4) measures
accuracy and summarizes causes; output is produced by the CLI and Dashboard (5).

**Figure 3.2 - Known-Answer Self-Validation** (docs/design/emulator-selfvalidation.png,
redrawn in Week 8).

Figure 3.2 illustrates the implemented known-answer loop
(tests/test_week6_validation.py). The emulator is fitted on constant synthetic
history and injects only forecast error (known bias, variance or drift);
warehouse stock, pack size, minimum stock and actual demand are independently
specified scenario inputs to the Simulator - the emulator does not inject
stock or rule constraints. For each scenario the expected shipment, lost sales
and cause label are hand-computed from the scenario conditions and compared
with the actual simulation output. Tests T05-T08 cover isolated and
overlapping causes; T14 (added 25 November) covers the corrected minimum-stock
attribution case. These tests validate the documented heuristic behavior in
controlled scenarios; they cannot prove correctness in all cases or resolve
overlapping real-world causes.

**Component responsibilities and one complete data flow** are given in Tables
B and C of docs/design/design-decisions.md (single store-product-day followed
through all five components), and the interface/data dictionary in
docs/design/component-interfaces.md.

## 16. Technology Selection (Week 3)

Two consequential decisions are recorded as ADRs (docs/design/design-decisions.md):

- **ADR-01 - emulator vs real model first.** Selected: a parametric
  error-injection emulator as the core forecaster behind a pluggable
  interface; alternative: a real ML model as the core forecaster. Rationale:
  the emulator is the only way to verify the evaluation framework with
  known-answer tests, and it fits the single-developer, 9-week constraint;
  the pluggable interface keeps a real model attachable.
- **ADR-02 - seed-generated vs committed data.** Selected: generate all data
  on demand from a fixed seed via one CLI entry point; alternative: commit
  generated data files. Rationale: a fixed seed already guarantees bit-for-bit
  reproducibility without storing data, keeping the repo small and guaranteeing
  data independence by construction.

The Week 3 proposal selected Python 3.12 with NumPy/pandas, LightGBM or
statsmodels for a possible optional model, Streamlit for the dashboard, and
pytest for tests. The Week 5 implementation uses the standard-library
`unittest` runner and does not include LightGBM, statsmodels, or pytest. The
installed Week 5 stack and actual versions are recorded in Section 26.

## 17. Design Decisions, Risks and Limitations (Week 3)

**Trade-offs.** The emulator-based core (ADR-01) trades realism of the error
source for verifiability of the evaluator; the seed-generated-data choice
(ADR-02) trades a pre-built dataset for guaranteed reproducibility and data
independence. Both are deliberate and documented.

**Risks** (full table in docs/design/design-decisions.md, Table E):

- **R1:** the parametric demand model may not reproduce realistic error
  patterns - mitigated by configurable emulator error profiles and the
  optional real forecaster as a stress case.
- **R2 (highest):** deviation-cause classification may be ambiguous when
  several causes coincide on one day - mitigated by an explicit priority rule
  (stock -> rule -> model -> other) and by single-cause known-answer tests.

**Known limitations.** The synthetic world is a simplification (no promotions,
price elasticity, or supply delays in the first version); the framework
validates the evaluation methodology under controlled conditions and does not
measure any real retailer's accuracy; connecting to a real data source is a
future, out-of-scope extension (Section 10).

**Week 4 prototype goal (verifiable).** In Week 4, I will demonstrate the
synthetic world generator, where a generation config (10 stores, 200 products,
1 year) passes through the Synthetic World Generator to produce `sales_history`
and a hidden `true_demand`, printed as row counts and a sample to the
terminal, with two identical-seed checksums as proof of determinism.

## 18. Implementation Overview (Week 4 - Delivered)

The first prototype implements a synthetic world generator addressing FR-01.
A seed and command-line parameters determine the store and product counts,
historical duration, future horizon, and start date. The generator creates
fictional store and product catalogs, a warehouse stock snapshot, daily
historical sales, and a separate future true-demand period. Illustrative
category seasonality and store/product characteristics are generated without
using confidential records or real-data-derived parameters.

The historical sales series is a simplified demand-based series: it does not
simulate historical inventory, stock-outs or replenishment. Future demand is
provided separately for later evaluation, and no forecaster is implemented.
The default run (10 stores, 200 products, 365 historical days and 28 future
days) produced 730,000 historical sales rows and 56,000 future-demand rows.
Two runs with seed 42 produced matching checksums for all five tables in the
current environment. Initial automated generator checks are recorded in
Section 20; full system validation remains future work.
Forecasting, replenishment decisions, metrics, attribution, and the dashboard
remain unimplemented. The prototype does not use a database or save datasets.

**Figure 4.1 - Synthetic world generator demonstration (terminal output).**
The [first run](../evidence/week-04/run-1.txt) shows the five table row counts,
three fictional sample rows per table, and table checksums. The [second
run](../evidence/week-04/run-2.txt) used the same command and seed; the
[byte comparison](../evidence/week-04/comparison.txt) reports no differences
between the two captured outputs. Both runs were performed on 4 November 2026
with Python 3.12.10 and the dependency versions described in Section 19.
This demonstrates repeatability for this configuration and environment, not
statistical realism or validation of the unimplemented components. The
samples contain only generated fictional data; no confidential records or
real-data-derived parameters were used. The README explains how to reproduce
the comparison.

## 19. Development Environment and Technologies (Week 4)

The development environment uses Python 3.12.10 and Git 2.55.0 on Windows.
An isolated `.venv` was created using Python's `venv` module. NumPy 2.5.3 and
pandas 3.0.6 are specified in `requirements.txt` and were installed in this
virtual environment. The initial environment-check entry point was later
replaced by `python -m src.rdq`, which runs the generator. Installation and
execution commands are documented in the README. The entry point and
`python -m pip check` both completed successfully in `.venv`. A separate clean
virtual environment was also created on 4 November 2026; installation from
`requirements.txt`, `pip check`, the
default run and all eight tests succeeded. Its default output matched the
recorded first run byte for byte in the same Python environment.

| Component | Actual technology | Role and reason |
|---|---|---|
| Language and environment | Python 3.12.10, `venv`, Windows | Python provides a locally runnable CLI; `venv` isolates dependencies. |
| Libraries | NumPy 2.5.3, pandas 3.0.6 | NumPy generates seeded random quantities and pandas holds the tabular outputs. |
| Testing | Python standard-library `unittest` | Runs preliminary checks without an additional test dependency. |
| Data and database | Generated in memory; no database | Keeps the prototype self-contained and independent of confidential data. |
| Version control | Git 2.55.0; GitHub repository | Git records development history; GitHub hosts the project and issues. |

## 20. Preliminary Generator Validation (Week 4)

The following checks were run on 4 November 2026 using Python 3.12.10 and the
standard-library `unittest` runner. The small test world has 3 stores, 5
products, 4 historical days and 2 future days. The command
`.venv\Scripts\python -m unittest discover -s tests -v` ran 8 tests; all 8
passed. These results apply to the generator prototype only, not to the
unimplemented forecasting and evaluation components.

| ID | Input / check | Expected result | Observed result | Status |
|---|---|---|---|---|
| P01 | Small world (3 stores, 5 products, 4 history days, 2 future days) | Five tables with 3, 5, 5, 60 and 30 rows respectively | Expected tables and counts returned | Pass |
| P02 | Same settings and seed 42, generated twice | Each corresponding table is identical | All five DataFrames matched | Pass |
| P03 | Same small-world settings, seed 42 versus 43 | Historical sales output changes | Sales tables differed | Pass |
| P04 | Small-world references and quantities | Valid store/product references, unique date-store-product rows and nonnegative quantities | Checks passed for historical sales, future demand and warehouse stock | Pass |
| P05 | Start date 2024-02-27, including leap day | Contiguous history and future dates, with future strictly after history | Expected dates and warehouse snapshot date matched | Pass |
| P06 | Minimum dimensions of 1 and seed 0 | One row per table and a separate future date | Expected rows and dates returned | Pass |
| P07 | Zero or negative sizes/durations, or negative seed | Invalid configuration rejected | ValueError raised for each case | Pass |
| P08 | CLI with zero stores, negative seed or invalid date | Nonzero exit and informative error, without a traceback | All three were rejected as expected | Pass |

No generator defect was observed in these preliminary checks. They do not
establish statistical realism, performance at larger scales, or the accuracy
of the future forecasting, replenishment or attribution logic.

## 21. Prototype Implementation (Week 4)

**Feature:** Seeded synthetic retail world generation. **Requirement:** FR-01,
implemented for the limited generator scope described in Section 18.

**Input:** The CLI accepts a non-negative seed, positive store and product
counts, positive history and future durations, and an ISO start date. The
reproducible demonstration uses seed 42 and the defaults described in
Section 18. Invalid values are rejected rather than generating a world.

**Processing:** `src/rdq/__main__.py` parses arguments and constructs the
validated `WorldConfig`. In `src/rdq/generator.py`, `generate_world` uses a
seeded NumPy generator to create fictional store and product characteristics
and warehouse quantities. It combines illustrative category seasonality with
store and product factors and draws daily quantities from a Poisson
distribution. It builds separate history and future DataFrames over consecutive,
non-overlapping dates. These values are simulated assumptions, not estimates
from real data.

**Output and architecture:** The generator returns five pandas tables:
`stores`, `products`, `warehouse`, `sales_history`, and `true_demand`. The CLI
prints row counts, three examples and a checksum for each table. This implements
the Synthetic World Generator component of the Week 3 design; the planned
forecaster, replenishment simulator, evaluation framework and dashboard are not
connected or implemented yet. Figure 4.1 in Section 18 shows the actual output.
The preliminary checks in Section 20 test selected generator behavior only.

## 22. Technical Challenges and Solutions (Week 4)

During environment setup, a combined Git commit command failed because of
Windows `cmd.exe` quoting. The command was retried using PowerShell, after
which the local environment setup commit `3fd8bdb` was created. The commit is
verifiable in the local Git history; no separate failure transcript was saved.

The generator's normal, boundary and invalid-input checks found no defect, so
no generator bug fix is claimed. Separating future demand from historical sales
and using a fixed seed were design decisions for the prototype, not fixes for
observed failures. The comparison in Figure 4.1 and the tests in Section 20
record the resulting behavior.

## 23. Development Process - Stage 1 (Week 4)

| Field | Actual record |
|---|---|
| Date | 4 November 2026 |
| Objective | Demonstrate an input-to-output prototype for FR-01. |
| Implemented functionality | Seeded generation of fictional stores, products, warehouse stock, sales history and separate future demand, with CLI summaries. |
| Technical decision | Generate values in memory from illustrative parameters and a seed, keeping the history and future periods separate. |
| Problem and solution | A Windows command-quoting issue interrupted the setup commit; retrying with PowerShell succeeded. No generator defect was observed in preliminary checks. |
| Related issue | [Issue #3](https://github.com/KaganxSahin/replenishment-decision-quality/issues/3) tracks the Week 4 generator prototype. |
| Commit | [3fd8bdb](https://github.com/KaganxSahin/replenishment-decision-quality/commit/3fd8bdb) initializes the environment; [63f6f72](https://github.com/KaganxSahin/replenishment-decision-quality/commit/63f6f72) implements the generator and preliminary tests. |
| Evidence | Figure 4.1: [first run](../evidence/week-04/run-1.txt), [second run](../evidence/week-04/run-2.txt), and [comparison](../evidence/week-04/comparison.txt). |
| Next step | Week 5: develop the forecaster interface and error-injection emulator, followed by the replenishment simulator. |

The separate [Stage 1 record](development-stage-1.md) and
[Week 4 progress record](weekly-progress/week04.md) provide further details.

## 24. Week 4 Limitations and Handoff

At the end of Week 4, the prototype contained only the seeded synthetic-world
generator. The history was a demand-based approximation, not simulated sales
subject to inventory constraints. Warehouse inventory was a single snapshot,
and forecasting, replenishment, evaluation, and dashboard functionality had not
yet been implemented. The Week 4 evidence and preliminary generator checks in
Sections 18-23 remain historical records of that milestone.

## 25. Implementation Overview (Week 5)

The Week 5 implementation extends the Week 4 generator into a runnable local
pipeline. `src/rdq/forecaster.py` defines a `Forecaster` protocol and the
`ErrorInjectionEmulator`. Its `fit` method accepts historical sales only; its
`predict` method produces non-negative forecast quantities for a requested
future horizon, using a trailing baseline and configurable bias, seasonal
drift, variance, and seed. The future true-demand table is not passed to the
forecaster.

`src/rdq/simulator.py` applies minimum-stock and pack-size rules, allocates
finite warehouse stock, carries store inventory across simulated days, and
records shipped quantities, sales, lost sales, overstock, and stock-out flags.
`src/rdq/evaluation.py` calculates WAPE, MAPE, and bias overall and by store,
product category, season, and store-product pair. It also summarizes the
simulator's assigned cause labels. The cause labels are a deterministic
heuristic with the priority stock constraint, rule constraint, model error,
then other: rows with lost sales are attributed to the layer that limited
fulfillment (warehouse stock, pack-size rounding, otherwise the forecast
error), while the minimum-stock rule is labeled `rule constraint` only when
it raised the shipped quantity on a row without lost sales. The labels are
not independently inferred by the evaluator and do not establish exclusive
real-world causality.

`src/rdq/pipeline.py` provides the shared `run_pipeline` orchestration used by
the CLI and dashboard. `src/rdq/dashboard.py` provides Streamlit controls for
synthetic run settings and store/category/date filters, and displays metrics,
cause summaries, forecast-versus-demand charts, stock indicators, and records.
The optional statistical/ML forecaster is not implemented.

**Figure 5.1 - Week 5 end-to-end CLI output.** The actual default run is
recorded in [pipeline-run.txt](../evidence/week-05/pipeline-run.txt). With seed
42, the world contained 10 stores, 200 products, 200 warehouse rows, 730,000
historical rows, and 56,000 future-demand rows; the pipeline produced 56,000
forecasts and simulation records. The CLI withheld future-demand samples. The
run's overall synthetic metrics were WAPE 0.5973, MAPE 0.5137, and bias 0.0711.
These values apply only to this synthetic configuration and are not estimates
of any real retailer's system performance.

## 26. Development Environment and Technologies (Week 5)

The project was run on Windows with Python 3.12.10 in the repository's
`.venv`. The installed and pinned core versions are NumPy 2.5.3, pandas 3.0.6,
and Streamlit 1.67.0. Tests use Python's standard-library `unittest`; the
project does not use pytest, LightGBM, or statsmodels in this implementation.
`python -m pip check` reported no broken requirements.

| Component | Technology | Current use |
|---|---|---|
| Synthetic generation and numerical processing | NumPy 2.5.3, pandas 3.0.6 | Seeded world generation and in-memory DataFrames. |
| Forecast emulator and simulation | Python 3.12.10, NumPy, pandas | Forecast generation, replenishment rules, inventory and outcomes. |
| Evaluation and dashboard | pandas, Streamlit 1.67.0 | Metrics, cause summaries, interactive filtering and charts. |
| Verification | `unittest` | 27 tests across generator, emulator, simulation, evaluation, pipeline, and dashboard. |
| Data and external services | In-memory synthetic data; no database or API | No real data files, external service calls, or database connections are required for the run. |

Install and run instructions are in the updated README. The CLI command is
`.venv\Scripts\python -m src.rdq --seed 42`; launch the dashboard separately
with `.venv\Scripts\python -m streamlit run src\rdq\dashboard.py`.

## 27. Prototype Implementation (Week 5)

**Implemented pipeline:** `generate_world` creates the synthetic world;
`ErrorInjectionEmulator.fit` and `predict` use historical sales to generate
forecasts; `simulate_replenishment` combines forecasts with generated future
demand and inventory constraints; `evaluate_results` calculates segment metrics
and summarizes simulator cause labels. `run_pipeline` returns the world,
forecasts, combined simulation outcomes, and evaluation results. The CLI prints
row counts, selected samples, metrics, and cause summaries. It does not persist
any generated data.

**Demonstration and repeatability:** [The first run](../evidence/week-05/pipeline-run.txt)
and [the repeated run](../evidence/week-05/pipeline-run-repeat.txt) were
executed with the same command and seed. The recorded
[byte comparison](../evidence/week-05/repeatability-check.txt) reports no
differences in the complete CLI outputs. The full test output is in
[tests.txt](../evidence/week-05/tests.txt): 27 tests ran and passed. This
verifies the tested implementation behavior in the recorded environment; it is
not the comprehensive Week 6 validation and does not establish statistical
realism or general causal-classification correctness.

## 28. Technical Challenges and Solutions (Week 5)

The first dashboard smoke-test run exposed import failures when Streamlit's
`AppTest` loaded modules using package-relative imports. The dashboard imports
were changed to the project's absolute `src.rdq` package paths. Streamlit 1.67
also required the supported dataframe width argument; the calls were updated
and the dashboard smoke/filter test passed in the final 27-test run.

A simulator rule check initially treated a pack-size rounding case incorrectly
when determining whether the business rule constrained the requested quantity.
The condition was narrowed to the minimum-stock rule or an actual pack-size
reduction, and the targeted simulator scenario and complete test suite passed.

The architecture comparison also identified an intentional simplification that
must not be overstated: the simulator returns a combined decisions/outcomes
table, and the simulator—not the evaluator—assigns heuristic cause labels.
The Week 5 report and README now state these boundaries. Dedicated known-answer
cause-classification tests remain outstanding; no claim of completing them is
made.

## 29. Development Process - Stages 2 and 3 (Week 5)

Stage 2 records the forecaster protocol, error emulator, inputs and outputs,
repeatability behavior, and its remaining optional-model limitation in
[development-stage-2.md](development-stage-2.md). Stage 3 records the
replenishment simulation, evaluation metrics, dashboard handoff, and cause
classification limitation in [development-stage-3.md](development-stage-3.md).
The detailed weekly record is in [week05.md](weekly-progress/week05.md) and the
[weekly log](weekly_log.md). The implementation commit is
[9fa5d47](https://github.com/KaganxSahin/replenishment-decision-quality/commit/9fa5d47dbfcbba332bd31494a32af780450ea6a2); the documentation and evidence
commit is [d000103](https://github.com/KaganxSahin/replenishment-decision-quality/commit/d00010385d81f161504c5ce5ca41c08e814d60f7). Both were pushed to `origin/main`.
GitHub issue statuses were not changed during this step.

## 30. Current Limitations and Next Steps (as recorded at the end of Week 5)

The current prototype is a controlled synthetic demonstration, not a production
monitoring tool. Historical sales are generated from demand without historical
stock-outs. Warehouse stock is an opening snapshot that depletes during the
horizon; no warehouse replenishment inflows, lead times, or store priorities are
modeled. The emulator uses a trailing average and injected noise rather than a
trained forecasting model. The simulator's precedence-based cause labels are
heuristic, and overlapping constraints can obscure attribution. As of this
Week 5 record, known-answer classification tests had not yet been implemented
(they were completed in Week 6, Sections 31-33). The evaluation reports
synthetic-run metrics only and cannot substantiate any real retailer's
performance.

Next, Week 6 work should add focused known-answer tests for isolated and
combined stock/rule/model-error scenarios, strengthen metric and boundary
validation, and perform the planned performance run. The Week 5 implementation
and documentation were subsequently committed and pushed; issue statuses were
not changed at that time.

## 31. Testing Methodology (Week 6)

On 23 November 2026 the project was tested on Windows 11 build 26200 with
Python 3.12.10, NumPy 2.5.3, pandas 3.0.6 and Streamlit 1.67.0. Python
`unittest` was selected for unit, boundary, CLI and integration tests; Streamlit
`AppTest` was used to check the actual dashboard filters. The generator was
measured using `time.perf_counter`. The complete suite contained 33 tests and
passed in 12.601 seconds. All inputs were fictional synthetic data.

Test cases were selected from the numbered functional/non-functional
requirements. They include positive, invalid and boundary inputs, same-seed
reproducibility, hand-calculated metrics, simulator conservation, controlled
cause scenarios, UI filter agreement and a generator performance run. The
[detailed testing report](testing-week-06.md) supplies each important case ID,
component/goal, input, expected and actual result, status, and evidence.

## 32. Validation Against Requirements (Week 6)

FR-01 generation tests validate table sizes, unique references, date separation,
minimum dimensions and repeatability. FR-02 tests validate baseline/bias,
seed-controlled noise, and invalid inputs. FR-04 and FR-06 are checked using
an emulator fitted to constant four-unit history plus independently specified
demand, warehouse and pack constraints. Seven controlled cases cover isolated
stock and rule restrictions, under/overforecast, no error, and overlapping
constraints under documented priority. The emulator injects forecast bias;
warehouse and rule constraints are separate scenario inputs. FR-05 is checked
against manually calculated WAPE, MAPE and bias, zero actuals, and segment
values. FR-07 is checked through store, category and date filters with displayed
metrics recomputed independently from filtered raw rows.

These checks provide evidence for selected configurations rather than proof of
universal correctness. FR-03 remains unimplemented. The simulator—not an
independent causal classifier—assigns priority-based labels to all rows; this
does not demonstrate exclusive real-world cause attribution or fully establish
FR-06's forecast-versus-shipped wording. NFR-02 was tested in one environment.
NFR-04 is partially tested: a small pipeline succeeded with Python socket
connection hooks blocked, but an OS-isolated offline dashboard run was not
performed. These boundaries and the historical baseline assumptions remain
explicitly documented.

## 33. Testing Results and Experimental Results (Week 6)

| Test / requirement | Input and expected result | Observed result | Status |
|---|---|---|---|
| T05: stock, FR-06/NFR-03 | Forecast 4, demand 4, pack 1, stock 2: ship 2 and label stock | Ship 2, lost sales 2, stock constraint | PASS |
| T06: rule, FR-06/NFR-03 | Forecast 4, demand 4, pack 3, stock 20: ship 3 and label rule | Ship 3, lost sales 1, rule constraint | PASS |
| T07: model/no error | Forecast 2, 6, 4 against demand 4: model, model, other | Expected shipments, losses and labels matched | PASS |
| T08: overlapping constraints | Stock+rule+model, then rule+model: stock priority, then rule | Both priority labels and expected shipments matched | PASS |
| T09: FR-05/NFR-03 | Forecast [3,1,4], demand [2,0,5]: WAPE 3/7, MAPE 0.35, bias 1/7 | 0.4285714286, 0.35, 0.1428571429 | PASS |
| T11: FR-07 | Store/category/date filter: metrics match independent calculation from raw rows | Filter and WAPE/MAPE/bias/lost-sales assertions matched | PASS |
| T12: NFR-01 | 30 stores, 300 products, 730 history days; generator <60 seconds | 6,570,000 history rows, 9,000 future rows, 0.607 seconds | PASS |
| T13: NFR-04 partial | Small pipeline with Python socket connects blocked; 12 outcomes | 12 outcomes; no OS-level isolation or dashboard included | PARTIAL |

Full inputs and results are recorded in [testing-week-06.md](testing-week-06.md),
[checks.txt](../evidence/week-06/checks.txt), and the
[33-test log](../evidence/week-06/tests.txt). The performance figure refers to
one generator-only run on the recorded machine; it is not a measurement of
the entire pipeline. No application defect was observed in these Week 6 runs,
so there is no invented failure/fix/retest sequence or product bug-fix commit.
The Windows Git commit command initially failed because of quoting; retrying
with an unspaced message successfully recorded the test/evidence commit
[5749236](https://github.com/KaganxSahin/replenishment-decision-quality/commit/5749236).

**Post-submission correction (25 November 2026).** A pre-Week-7 review
reproduced two defects outside the 23 November test coverage: lost sales from
an underforecast were labeled `rule constraint` when the minimum-stock rule had
actually raised shipments (the `minimum_stock > forecast` condition was treated
as a limitation), and selecting only the start of the dashboard evaluation-date
range raised a `TypeError` in the date filter. Both were corrected, three
regression tests were added, and the full 36-test suite was rerun
successfully. Details are in the
[post-submission correction record](testing-week-06.md) and the
[retest log](../evidence/week-06/post-submission-fix-retest.txt).

## 34. Development Process - Stage 4 and Next Steps

The [Stage 4 record](development-stage-4.md) documents date, objective,
methods, actual problems, evidence, commit and next steps. The
[Week 6 progress record](weekly-progress/week06.md) and
[weekly log](weekly_log.md) summarize the same actual results.

Week 7 should independently install and run the project and test the complete
pipeline and dashboard in a genuinely offline, no-database environment.
Further work must distinguish heuristic labels from independent causal
attribution and keep real retailer performance claims outside the project.

## 35. System Integration and Installation (Week 7)

On 25 November 2026 the complete application was verified from a fresh GitHub
clone, not only from the original development directory. The existing five
components communicate through `run_pipeline(PipelineConfig)` and in-memory
pandas DataFrames: the generator supplies history and future demand; the
emulator receives only history and produces forecasts; the simulator combines
forecasts, future demand, products and warehouse stock; the evaluator consumes
outcome records; CLI and dashboard consume the same result. Future true demand
is not supplied to the forecaster. The architecture did not change.

The clean installation used Windows 11 build 26300, Python 3.12.10 and Git for
Windows. Pinned direct dependencies are NumPy 2.5.3, pandas 3.0.6 and Streamlit
1.67.0; pip resolves their transitive dependencies. No GPU, database, external
data file, credentials or `.env` is required. The committed `.env.example`
contains only placeholders for a future, out-of-scope data-source integration.

The verified installation procedure is: clone the public repository; enter its
root; create `.venv`; activate it; run `python -m pip install -r
requirements.txt`; run `python -m src.rdq --seed 42`; run the unit tests with
`python -m unittest discover -s tests -v`; and optionally start Streamlit using
`python -m streamlit run src\rdq\dashboard.py --server.address 127.0.0.1
--server.port 8501 --server.headless true`. Linux/macOS activation uses
`source .venv/bin/activate` and the dashboard path uses forward slashes.
README provides a quick two-store example, expected output, and troubleshooting
for pip, import path, Python version and occupied dashboard port. Package-index
or local package-cache access is needed to install dependencies.

## 36. Reproducibility Validation and Results (Week 7)

Tester: Kağan Şahin, the project developer. No peer was available, so the guide's
developer-led clean-environment alternative was used; no independent peer test
is claimed. Baseline commit: `8740ff5`.

| ID | Operation | Expected | Actual | Status |
|---|---|---|---|---|
| R01 | Clone | Repository downloads | Baseline cloned into a separate folder | PASS |
| R02 | Install | Dependencies install in fresh venv | Requirements installed; pip check clean | PASS |
| R03 | Configure | All required settings available | No `.env`, database or external dataset needed | PASS |
| R04 | Start | Pipeline and dashboard start | Dashboard import fixed; CLI/AppTest passed on retest | PASS after fix |
| R05 | Main use case | Integrated pipeline produces output | 168 history, 12 future, 12 forecasts/outcomes and evaluation tables | PASS |
| R06 | Tests | Automated suite succeeds | 37 tests passed | PASS |

A real integration defect appeared when `AppTest` loaded the dashboard from
outside the repository root: `from src.rdq...` raised `ModuleNotFoundError`.
The dashboard now derives the repository root from its file location and adds
it to `sys.path` if needed. A regression test covers this working-directory
condition; clean-environment CLI, dashboard and the complete test suite passed
after correction. Failure and retest evidence is stored under
`evidence/week-07/` and explained in
[reproducibility-week-07.md](reproducibility-week-07.md).

Two further observations were not application defects: an interrupted venv
creation lacked pip and was repaired with `python -m ensurepip --upgrade`, and
an execution-environment working-directory issue required explicit `cd`. A
blanket socket guard was also attempted for the dashboard, but it blocked
AppTest's own Windows asyncio loopback socketpair. This experiment therefore
does not prove OS-level offline dashboard operation. The unguarded dashboard
AppTest passed. No browser, independent peer, other operating system, or
OS-isolated network result is claimed.

## 37. Development Process - Stage 5 and Answers (Week 7)

The [Stage 5 record](development-stage-5.md) and
[Week 7 progress](weekly-progress/week07.md) document integration, the actual
problem/correction, evidence, commit and next steps.

1. **What does reproducibility mean and why is it important?** It means another
   developer can use the repository and stated environment to install and run
   the same system and obtain the same seeded results. It reveals hidden
   machine-specific assumptions and makes testing and review trustworthy.
2. **What dependencies are necessary?** Python 3.12, Git, NumPy 2.5.3, pandas
   3.0.6 and Streamlit 1.67.0 with pip-resolved dependencies. No database,
   credentials, GPU or external dataset is necessary.
3. **How do the components communicate?** `run_pipeline` passes in-memory
   DataFrames from generation through forecasting, simulation and evaluation;
   the CLI and dashboard consume that common result.
4. **What must another developer do?** Clone, enter the repository root, create
   and activate a venv, install `requirements.txt`, run the CLI and tests, and
   optionally launch Streamlit with the README commands.
5. **What integration/installation problems occurred?** Dashboard import failed
   outside the repository root; path resolution and a regression test fixed it.
   A venv lacked pip after interrupted setup; `ensurepip` restored it. The
   blanket socket-guard attempt was inconclusive for the dashboard, not a
   successful offline test.
6. **How was correctness verified?** Fresh-clone installation, CLI output,
   dashboard/AppTest, a new import regression test, and all 37 tests passed.
   Existing known-answer and hand-calculated checks remain included.
7. **What happens if someone downloads the repository today?** On the tested
   Windows/Python configuration they can install the listed packages and run
   the complete synthetic CLI, tests and dashboard using the guide, without
   real data or configured services. Installation still needs package access.
8. **What remains before final demonstration?** Complete final report and
   screenshots, test a live browser dashboard, optionally obtain peer and
   OS-offline verification, and demonstrate end-to-end/self-validation behavior.
   The optional real forecasting model and broader causal attribution remain
   outside current implementation.

Week 8 will finalize the report/README and add masked synthetic-output
screenshots. Week 9 will demonstrate the integrated pipeline and known-answer
self-validation live.

## 38. Technical Consistency and Requirements Traceability (Week 8)

The report was checked against the implemented code, the diagrams, README and
the test evidence on 1 December 2026. The architecture diagrams (Section 15)
now match the integrated code; NFR-01 distinguishes the benchmark scenario
from the demo defaults; NFR-03 names the actual `unittest` framework; and
Week 5-era "not yet implemented" statements are marked as historical records.

| Requirement | Implementation | Main verification | Status |
|---|---|---|---|
| FR-01 Synthetic world | `src/rdq/generator.py` (`generate_world`, `WorldConfig`) | T01 dimensions/separation, T04 boundaries, CLI run (Figure 8.4) | Implemented, tested |
| FR-02 Forecast emulator | `src/rdq/forecaster.py` (`Forecaster` protocol, `ErrorInjectionEmulator`) | Baseline/bias, seeded noise, invalid input tests | Implemented, tested |
| FR-03 Real forecasting model | — | — | Not implemented (optional, "Should") |
| FR-04 Replenishment simulation | `src/rdq/simulator.py` (`simulate_replenishment`) | T05-T08, conservation, allocation tests | Implemented, tested |
| FR-05 Metrics | `src/rdq/evaluation.py` (WAPE, MAPE, bias, segments) | T09 hand-calculated, T10 edge cases | Implemented, tested |
| FR-06 Deviation cause | `src/rdq/simulator.py` (priority heuristic) + summary in `evaluation.py` | T05-T08, T14 corrected attribution; heuristic scope documented | Implemented with limitations |
| FR-07 Dashboard | `src/rdq/dashboard.py` (Streamlit) | T11 filter agreement, T15 partial-date fix, Week 7 import fix, live screenshots (Figures 8.1-8.3) | Implemented, tested |
| NFR-01 Performance | Vectorized generator | T12: 6,570,000 history rows in 0.607 s (<60 s), one run on the recorded machine | Verified for that scenario |
| NFR-02 Reproducibility | Seeded generation, one shared pipeline | T02 same-seed table equality; same-seed checksums in CLI output | Verified in tested environment |
| NFR-03 Correctness | Known-answer tests | 37 tests, including hand-calculated metrics and controlled cause scenarios (Figure 8.5) | Verified for covered cases |
| NFR-04 Data independence | No database/API/external files | T13 socket-guarded pipeline; clean-clone run without `.env` (R03) | Verified except OS-isolated offline dashboard |

Full requirement text is in [requirements.md](requirements.md); detailed case
inputs/outputs are in [testing-week-06.md](testing-week-06.md) and the
reproducibility table in [reproducibility-week-07.md](reproducibility-week-07.md).

## 39. Final Visual Evidence (Week 8)

All screenshots were captured on 1 December 2026 from the real running system
(seed 42, default demo configuration: 10 stores, 200 products, 365 historical
days, 28-day horizon). Every value is fictional synthetic output. The capture
script is `evidence/week-08/capture_final_evidence.py`; raw terminal texts are
in `evidence/week-08/`.

**Figure 8.1 - Dashboard overview** (assets/screenshots/dashboard-overview.png).
The live dashboard shows the run-configuration sidebar (seed, store/product
counts, history, horizon, emulator injection settings), store/category/date
filters, headline metrics (WAPE 59.7%, MAPE 51.4%, bias +7.1%, lost sales
65,200), the deviation-cause bar chart and the forecast-versus-actual demand
line chart.

**Figure 8.2 - Dashboard with a store filter applied**
(assets/screenshots/dashboard-filtered.png). Filtering to store 1 changes the
headline metrics (WAPE 71.7%, MAPE 46.5%, bias +7.0%, lost sales 4,997) and
both charts, demonstrating that filters recompute results from the underlying
records. The store-1 WAPE matches the independent segment table (Figure 8.3,
store 1: 0.7166).

**Figure 8.3 - Cause summary and segment metrics**
(assets/screenshots/dashboard-details.png). The cause table reports
observations, lost sales and lost-sales share per heuristic cause (rule
constraint: 37,638 observations and 76.44% of lost sales in this run); the
outcome panel shows 30,386 stock-out rows and 70 overstock units; the segment
table breaks metrics down by store, category, season and store-product pair.
These figures describe this seeded synthetic run only - they are not evidence
about any real retailer, and cause shares reflect the simulator's heuristic
labels, not independent causal measurement.

**Figure 8.4 - Pipeline terminal output** (assets/screenshots/cli-output.png,
rendered from the captured real terminal text `cli-run.txt`). The CLI prints
each stage with row counts and SHA-256 checksums (730,000 history rows, 56,000
future/forecast/outcome rows), sample forecasts, and the simulation summary,
including 30,386 stock-out rows and 65,200 lost sales - matching the dashboard.

**Figure 8.5 - Automated test results** (assets/screenshots/test-results.png,
rendered from the captured real terminal text `tests.txt`). All 37 tests pass,
covering generation, forecasting, simulation, metrics, dashboard behavior,
integration and reproducibility.

## 40. Consolidated Limitations (Week 8)

1. **Synthetic evidence only.** All data and results are generated by generic
   retail assumptions. Nothing here measures or implies any real retailer's
   performance, and no company data, schema or derived parameter is included.
2. **Heuristic cause attribution.** `deviation_cause` is a priority-based label
   assigned by the simulator and merely summarized by the evaluator. Overlapping
   constraints are resolved by documented precedence, not by causal inference;
   the forecast-versus-shipped comparison in the original FR-06 wording is not
   fully realized. Controlled tests verify the heuristic, not real-world causes.
3. **Simplified world.** Historical sales are generated from demand without
   historical stock-outs; warehouse stock is a single opening snapshot that
   depletes without replenishment inflows; lead times and store priorities are
   not modeled.
4. **No trained forecasting model.** FR-03 (optional "Should") is not
   implemented; the built-in forecaster is a trailing-average emulator with
   controlled error injection, deliberately chosen for known-answer testing.
5. **Verification boundaries.** Tests and the clean-clone check were performed
   on one Windows 11 / Python 3.12.10 machine. No independent peer test was
   available. OS-isolated offline dashboard operation was not established: the
   blanket socket guard blocked AppTest's own Windows loopback. The performance
   figure is a single generator-only measurement, not full-pipeline performance
   and not a guarantee for other machines.
6. **Demonstration pending.** Live dashboard screenshots and CLI/test evidence
   are complete, but the guided end-to-end and self-validation demonstration is
   scheduled for Week 9.

## 41. Conclusion and Future Work

The project set out to answer a question that accuracy metrics alone cannot:
when a replenishment outcome deviates, is the forecast, a business rule or the
warehouse responsible? The delivered system demonstrates this evaluation idea
end to end in a fully reproducible, data-independent form. A seeded synthetic
world supplies history and hidden future demand; a pluggable forecaster with a
controlled error-injection emulator produces forecasts; the replenishment
simulator applies minimum-stock and pack-size rules under finite warehouse
stock and realizes sales, lost sales and stock-outs; the evaluation framework
computes WAPE, MAPE and bias with segment breakdowns and summarizes heuristic
cause labels; and both a CLI and an interactive dashboard present the results.
Correctness was checked with 37 automated tests, including hand-calculated
metrics and controlled known-answer scenarios; three post-release defects were
found, fixed and regression-tested; installation was verified from fresh
GitHub clones in two separate environments, and the final audit (Section 43)
confirmed that both environments produce identical SHA-256 checksums for every
pipeline table. The strongest verified result is therefore not a single
accuracy number but reproducible correctness: 37/37 passing tests and identical
outputs across independent installations. The system's value is a working,
inspectable evaluation methodology and reference implementation rather than a
production monitoring tool; its most important limitation is that cause
attribution remains a documented heuristic rather than independently validated
causal inference.

Future work: (1) implement the optional real forecaster (statistical or
LightGBM) behind the existing `Forecaster` protocol and compare it with the
emulator; (2) extend the world with historical stock-outs, warehouse inflows,
lead times and store priorities; (3) strengthen attribution from heuristic
labels toward scenario-decomposition or causal methods with independently
validated ground truth; (4) run independent peer and OS-isolated offline
verification; (5) under the data owner's control, evaluate a real company
integration locally without exporting data or schema; and (6) repeat
performance measurements across machines and the full pipeline.

## 42. References

Full annotations are in [references.md](references.md).

- [A1] Makridakis, Spiliotis, Assimakopoulos (2020). "The M4 Competition:
  100,000 time series and 61 forecasting methods." *International Journal of
  Forecasting*, 36(1), 54-74. Motivates forecasting as a repeatable experiment
  rather than a model-only exercise.
- [A2] Hyndman & Koehler (2006). "Another look at measures of forecast
  accuracy." *International Journal of Forecasting*, 22(4), 679-688.
  Justifies WAPE/MAPE/bias choice and the treatment of zero-actual cases.
- [T1] Python Software Foundation, *Python Language Reference* and
  *venv/pip documentation*. Language and reproducible-environment basis.
- [T2] NumPy Developers, *NumPy Reference*. Vectorized seeded generation.
- [T3] Python Software Foundation, *unittest documentation*. Standard-library
  test discovery and controlled fixtures.
- [T4] Git project, *git-clone documentation*. Clean-environment baseline.
- [T5] Streamlit, *Streamlit documentation*. Dashboard and `AppTest` testing.

## 43. Final Technical Audit and Demonstration (Week 9)

On 2 December 2026 the exact demonstration version (commit `9df226c`) was
audited in a second clean environment: fresh GitHub clone, new virtual
environment, `pip install -r requirements.txt`, `pip check` clean. The main use
case ran end to end (730,000 history rows; 56,000 future/forecast/outcome
rows), all 37 tests passed (15.203 s), and the live dashboard rendered in
Chrome with the expected metrics. All seven SHA-256 table checksums are
identical to the 1 December run on the original machine, demonstrating
cross-environment reproducibility. A security scan of source, configuration and
commit history found no real passwords, API keys, tokens or private keys; the
only match is the empty `DB_PASSWORD=` placeholder in `.env.example` for a
future, out-of-scope integration. Full record:
[final-audit.md](../evidence/week-09/final-audit.md), with `final-cli.txt`,
`final-tests.txt` and `final-dashboard-live.png` in the same directory.

Demonstration materials are in [demonstration-week-09.md](demonstration-week-09.md):
an 8-minute live demonstration plan (problem, architecture, live CLI and
dashboard, testing with the real attribution challenge, results and
limitations), a 60-120 second technical pitch, a CV-ready project entry and a
LinkedIn-ready draft post (not published). Local screenshots and captured
terminal outputs serve as backup if the live environment fails.

The final submission package consists of this report (PDF), the public GitHub
repository with complete source code and professional README, the final
architecture diagrams, five development-stage records, testing and
reproducibility evidence, final screenshots, demonstration materials, the CV
entry, the LinkedIn draft and the technical pitch. Known limitations carried
into submission are unchanged (Section 40): developer-led verification on one
OS/Python configuration, no OS-isolated offline dashboard proof, optional
FR-03 not implemented, and heuristic rather than causal attribution. No
unresolved failures remain and no false passes are claimed.
