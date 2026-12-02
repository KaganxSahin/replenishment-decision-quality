# Replenishment Decision Quality

A simulation-based evaluation and monitoring framework for ML-driven retail
stock distribution. Fully synthetic, reproducible, and runnable from this
repository alone.

## Project Overview

This project implements an evaluation layer for the complete replenishment
decision chain: a seeded synthetic retail world, a pluggable forecaster with a
controlled error-injection emulator, a replenishment simulator, and an
evaluation framework with CLI and Streamlit dashboard outputs.

- **Course:** SWE497 Software Engineering Graduation Project I, Fall 2026-2027
- **Author:** Kagan Sahin (220513375)
- **Instructor:** Dr. Fatma Kuzey Edes Huyal
- **Status:** Final (Week 9) - implemented, tested (37 passing tests) and
  verified in two independent clean environments with identical output
  checksums; final report and demonstration materials included.
- **Language:** English
- **Confidentiality:** all data and results are fictional synthetic output. No
  real company data, schema, derived parameters or performance claims.

## Problem

A replenishment outcome depends on demand forecasts, business rules and
warehouse stock. A forecast-accuracy number alone cannot explain whether a lost
sale or overstock came from the forecast, a rule such as pack size or minimum
stock, or a stock limitation. Teams need that distinction to direct improvement
work to the right place.

## Objectives

1. Generate a deterministic synthetic world with history and hidden future
   demand (FR-01).
2. Produce forecasts through a pluggable interface, with a controlled
   error-injection emulator for known-answer testing (FR-02).
3. Simulate replenishment decisions under minimum-stock, pack-size and finite
   warehouse-stock constraints (FR-04).
4. Measure WAPE, MAPE and bias with store/category/season/store-product
   breakdowns and outcome indicators (FR-05).
5. Assign and summarize heuristic deviation causes: stock constraint, rule
   constraint, model error or other (FR-06).
6. Provide an interactive dashboard with store/category/date filters (FR-07).

The optional real statistical/ML forecaster (FR-03) is **not implemented**;
the emulator is the built-in, deliberately controllable forecaster.

## Main Features

- Seeded, parameterized world generation (stores, products, history, horizon).
- History-only forecasting: future true demand never reaches the forecaster.
- Known forecast-error injection (bias, noise variance, seasonal drift).
- Replenishment simulation with shipments, sales, lost sales, stock-outs and
  overstock, plus documented heuristic cause labels.
- Metrics with segment drill-downs and cause summaries.
- One shared pipeline (`run_pipeline`) behind both the CLI and the dashboard.
- 37 automated tests, including hand-calculated metrics and controlled
  known-answer scenarios.

## Architecture

![Final integrated system architecture](docs/design/architecture.png)

`run_pipeline(PipelineConfig)` passes in-memory pandas DataFrames through five
components: Synthetic World Generator -> Forecaster -> Replenishment Simulator
-> Evaluation Framework -> CLI/Dashboard. The simulator receives forecasts,
true demand, catalog and warehouse stock; the evaluator consumes its outcome
table. There is no database, external API or data file.

The known-answer self-validation loop is documented in
[Figure 3.2](docs/design/emulator-selfvalidation.png); editable diagram source
is in `docs/design/`. Requirement-to-component-to-test mapping is in the
[project report, Section 38](docs/report_draft.md).

## Technology Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12.10 |
| Data | NumPy 2.5.3, pandas 3.0.6 |
| UI | Streamlit 1.67.0 |
| Tests | Standard-library `unittest`, Streamlit `AppTest` |
| Environment | venv, pip, Git; verified on Windows 11 |

## Installation

Tested on Windows 11 with Python 3.12.10 and Git for Windows. A normal consumer
laptop is sufficient; no GPU, database, external data file, API key or `.env`
file is used. `.env.example` contains only placeholders for a possible,
out-of-scope future data-source connection; do not copy or configure it for
this application.

From a terminal, clone the repository and enter the **repository root**:

```cmd
git clone https://github.com/KaganxSahin/replenishment-decision-quality.git
cd replenishment-decision-quality
python -m venv .venv
```

Activate the new environment. Windows Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Then install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Configuration

Runtime parameters are CLI flags or dashboard sidebar controls; there is no
configuration file to edit.

| Parameter | Demo default | Notes |
|---|---|---|
| `--seed` | 42 | Same seed and parameters reproduce identical results |
| `--stores` / `--products` | 10 / 200 | Fast demo defaults |
| `--history-days` | 365 | Historical sales window |
| `--future-days` | 28 | Evaluation horizon |
| `--start-date` | 2024-01-01 | World start date |
| `--forecast-bias`, `--forecast-variance`, `--seasonal-drift` | 0.0, 0.01, 0.1 | Emulator error injection |
| `--minimum-stock` | 1 | Replenishment rule |

The separate NFR-01 performance benchmark scenario uses 30 stores, 300 products
and 730 days; it is not the interactive default.

## Running

Integrated pipeline (all stages, in memory):

```bash
python -m src.rdq --seed 42
```

Smaller demonstration for a quick installation check:

```bash
python -m src.rdq --seed 42 --stores 2 --products 3 --history-days 28 --future-days 2
```

Expected output includes table names and row counts, SHA-256 hashes, sample
forecasts, simulation outcomes, segment metrics and a cause summary. For the
small run: 168 historical and 12 future rows, with 12 forecasts and 12
simulation outcomes. All values are synthetic; future true-demand samples are
withheld from CLI output. Use `--help` for all options.

Launch the interactive dashboard:

```bash
python -m streamlit run src\rdq\dashboard.py --server.address 127.0.0.1 --server.port 8501 --server.headless true
```

On Linux/macOS, use forward slashes: `src/rdq/dashboard.py`. Open the local
address printed by Streamlit (normally `http://127.0.0.1:8501`). The dashboard
exposes run settings, store/category/date filters, metrics, cause summaries
and simulation records.

## Tests

Run all tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

Current result: **37 tests passed**. Coverage includes synthetic-world
invariants, forecaster behavior, simulator conservation and cause scenarios,
hand-calculated metrics, dashboard filters, CLI/integration, same-seed
reproducibility and a generator performance check. Detailed case tables:
[testing-week-06.md](docs/testing-week-06.md).

## Usage Examples

```bash
# Reproduce the documented demo run
python -m src.rdq --seed 42

# Inject 20% systematic overforecasting
python -m src.rdq --seed 42 --forecast-bias 0.2

# Tighten the minimum-stock rule
python -m src.rdq --seed 42 --minimum-stock 5
```

In the dashboard, change the seed or injection sliders to regenerate the run,
then use store/category/date filters to inspect a segment. Cause labels follow
documented simulator precedence (stock -> rule -> model -> other); they are
heuristic, not independent causal inference.

## Screenshots and Demo Evidence

Captured 1 December 2026 from the real running system (seed 42, demo defaults).
Raw terminal text is preserved under `evidence/week-08/`.

![Dashboard overview: filters, metrics, cause chart and forecast comparison](assets/screenshots/dashboard-overview.png)

*Dashboard overview (seed 42): WAPE 59.7%, MAPE 51.4%, bias +7.1%, lost sales
65,200 for this synthetic run.*

![Dashboard filtered to one store](assets/screenshots/dashboard-filtered.png)

*Store-1 filter applied; headline metrics and charts recompute from the
filtered records.*

![Cause summary, outcome indicators and segment metrics](assets/screenshots/dashboard-details.png)

*Cause summary with lost-sales shares, stock-out/overstock indicators and
segment metric table.*

![Pipeline terminal output](assets/screenshots/cli-output.png)

*CLI stage output with row counts and checksums (captured terminal text
rendered as an image; original in `evidence/week-08/cli-run.txt`).*

![All 37 tests pass](assets/screenshots/test-results.png)

*Full automated test output (`evidence/week-08/tests.txt`).*

## Repository Structure

```text
replenishment-decision-quality/
+- src/rdq/                 # Application code
|  +- generator.py          # FR-01 synthetic world generator
|  +- forecaster.py         # Forecaster protocol + error-injection emulator
|  +- simulator.py          # FR-04/FR-06 replenishment and cause labels
|  +- evaluation.py         # FR-05 metrics and cause summaries
|  +- pipeline.py           # Shared integrated pipeline
|  +- dashboard.py          # FR-07 Streamlit dashboard
|  +- __main__.py           # CLI entry point
+- tests/                   # unittest suite (37 tests)
+- docs/
|  +- report_draft.md       # Final graduation project report (Sections 1-43)
|  +- requirements.md       # Numbered FR/NFR, use cases, constraints, milestones
|  +- project_scope.md      # Scope and exclusions
|  +- design/               # Final architecture diagrams and design decisions
|  +- testing-week-06.md    # Detailed test cases and results
|  +- reproducibility-week-07.md  # Clean-environment R01-R06 results
|  +- development-stage-*.md# Weekly development process records
|  +- weekly-progress/      # Weekly progress records
|  +- weekly_log.md         # Consolidated weekly log
+- evidence/                # Real terminal outputs and check scripts
+- assets/screenshots/      # Captured dashboard/pipeline/test images
+- requirements.txt         # Pinned direct dependencies
+- .env.example             # Inactive placeholders for future integration only
+- README.md
```

## Known Limitations

- Synthetic evidence only; no real retailer performance is claimed or implied.
- Cause attribution is a documented priority heuristic, not independent causal
  inference; overlapping real-world causes may not be separated correctly.
- Simplified world: no historical stock-outs in history, no warehouse inflows,
  lead times or store priorities.
- No trained forecasting model (optional FR-03 not implemented).
- Verified on one Windows 11 / Python 3.12.10 machine; no independent peer
  test; OS-isolated offline dashboard operation not established; performance
  figure is a single generator-only measurement.

## Future Improvements

1. Add a real statistical/ML forecaster behind the `Forecaster` protocol.
2. Model historical stock-outs, warehouse inflows, lead times and priorities.
3. Strengthen cause attribution with independently validated methods.
4. Independent peer and OS-isolated offline verification; broader performance
   measurements across machines and the full pipeline.
5. Optional company-controlled local integration, without exporting data.

## Documentation and Development Records

- [Graduation project report](docs/report_draft.md) - Sections 1-43, including
  requirements traceability (38), final visual evidence (39), consolidated
  limitations (40), conclusion/future work (41), references (42) and the final
  technical audit (43).
- [Demonstration materials](docs/demonstration-week-09.md) - demo plan,
  60-120 second technical pitch, CV entry and LinkedIn draft (not published).
- [Final technical audit](evidence/week-09/final-audit.md) - second
  clean-environment verification of the demonstration commit.
- [Requirements and milestones](docs/requirements.md) |
  [Project scope](docs/project_scope.md)
- [Testing report](docs/testing-week-06.md) |
  [Reproducibility results](docs/reproducibility-week-07.md)
- Development stages: [1](docs/development-stage-1.md) -
  [5](docs/development-stage-5.md)
- Weekly records: [weekly log](docs/weekly_log.md) and `docs/weekly-progress/`
- Terminal evidence: `evidence/week-04/` through `evidence/week-08/`
- Annotated references: [references.md](docs/references.md)

## Author and References

**Kagan Sahin** - SWE497 Software Engineering Graduation Project I,
Altinbas University, 2026-2027.

Academic basis: Makridakis et al. (2020), *The M4 Competition*; Hyndman &
Koehler (2006), *Another look at measures of forecast accuracy*. Technical
references (Python, NumPy, unittest, Streamlit, Git) are listed with links in
[docs/references.md](docs/references.md).
