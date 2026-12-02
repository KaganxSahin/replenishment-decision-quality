# Week 9 Demonstration Materials

All demonstrations use fictional synthetic data only. Tested final commit:
`9df226cdafe0f3420d9690f8f9517d48d53d48d5`.

## 1. Demonstration plan (8-minute rehearsal)

| Time | What to show | Talking points |
|---|---|---|
| 0:00–1:00 | Title + problem | Replenishment outcomes depend on forecast, business rules and warehouse stock. A forecast-accuracy number alone cannot say who is responsible for a lost sale. Target users: retail planning/ML/operations teams. Objective: an evaluation layer that measures accuracy and separates deviation causes. |
| 1:00–2:00 | Architecture diagram (`docs/design/architecture.png`) | Five components; one shared `run_pipeline`; in-memory DataFrames; hidden future demand goes to the simulator, never the forecaster; pluggable forecaster protocol. |
| 2:00–3:30 | Live CLI: `python -m src.rdq --seed 42` | Input parameters → generated world → emulator forecast → simulation → evaluation. Point at row counts and SHA-256 checksums: same seed reproduces identical tables. |
| 3:30–5:00 | Live dashboard (`python -m streamlit run src\rdq\dashboard.py ...`) | Show filters, WAPE/MAPE/bias, lost sales, cause chart, forecast-vs-actual chart. Apply the store-1 filter: metrics recompute (59.7% → 71.7% WAPE) and match the segment table. Personal contribution: entire pipeline, heuristic attribution, evaluation and UI. |
| 5:00–6:30 | Testing + one real challenge | 37 tests; hand-calculated metrics (T09); known-answer cause scenarios (T05–T08, Figure 3.2). Challenge: minimum-stock rule wrongly absorbed lost sales caused by an underforecast (T14). Explain root cause (condition treated `minimum_stock > forecast` as a limitation even when it raised shipments), the fix (attribute lost sales to the layer that actually limited fulfillment) and the regression test. |
| 6:30–8:00 | Results, limitations, GitHub, next steps | Clean-clone verification and identical checksums across two environments; 37/37 tests. Limitations: heuristic labels, no trained model (FR-03 optional), synthetic-only evidence, no OS-offline/peer verification. Next improvement: a real statistical/ML forecaster behind the existing protocol. |

**Backup if the live environment fails:** use `assets/screenshots/`
(dashboard overview, filtered view, details, CLI output, test results) and the
captured terminal texts in `evidence/week-08/` and `evidence/week-09/`; explain
any failure honestly rather than claiming a pass.

## 2. Technical pitch (60–120 seconds)

> A replenishment system can lose a sale for three different reasons: a wrong
> forecast, a business rule like pack size, or an empty warehouse. Accuracy
> metrics alone cannot tell them apart, so improvement work can easily target
> the wrong team. I built an evaluation layer that separates these causes for
> retail planning and ML teams.
>
> I personally engineered the whole pipeline in Python: a seeded synthetic
> retail world, a pluggable forecaster with a controlled error-injection
> emulator, a replenishment simulator that applies stock and pack-size rules,
> and an evaluation framework with WAPE, MAPE and bias metrics plus cause
> summaries, exposed through a CLI and a Streamlit dashboard. I chose NumPy and
> pandas for vectorized, reproducible generation, and Streamlit for fast,
> testable UI development.
>
> My hardest challenge was cause attribution: a minimum-stock rule was
> absorbing lost sales actually caused by an underforecast. I fixed the
> attribution to follow the layer that truly limited fulfillment and added
> regression tests. The system is verified by 37 automated tests, including
> hand-calculated metrics and known-answer scenarios, and a fresh-clone
> installation produced identical checksums in two environments.
>
> Next, I would plug a real statistical or LightGBM forecaster into the
> existing protocol and strengthen attribution beyond the current heuristic.

(approximately 230 words; rehearse without reading word for word)

## 3. CV-ready project entry

**Replenishment Decision Quality — Graduation Project (SWE497), 2026**
Designed and implemented a simulation-based evaluation framework for ML-driven
retail replenishment in Python: built a seeded synthetic retail world, a
pluggable forecaster with controlled error injection, a replenishment simulator
(minimum-stock, pack-size and finite warehouse-stock constraints) and an
evaluation layer with WAPE/MAPE/bias metrics, segment drill-downs and heuristic
deviation-cause summaries, delivered through a CLI and a Streamlit dashboard.
Verified correctness with 37 automated tests, including hand-calculated metrics
and known-answer cause scenarios; fixed three defects found in reviews and
added regression tests; validated reproducibility by installing from a fresh
GitHub clone and obtaining identical SHA-256 checksums across two environments.
Technologies: Python, NumPy, pandas, Streamlit, unittest.
GitHub: https://github.com/KaganxSahin/replenishment-decision-quality

## 4. LinkedIn-ready project post (DRAFT — not published)

> **How do you know whether a lost sale is the model's fault?**
>
> That question motivated my graduation project. In retail replenishment, an
> outcome can be shaped by the demand forecast, by business rules such as pack
> size or minimum stock, or by warehouse availability. A single accuracy metric
> cannot separate them — and that can send improvement work to the wrong team.
>
> So I built **Replenishment Decision Quality**: a simulation-based evaluation
> and monitoring framework for ML-driven retail stock distribution.
>
> What I engineered personally:
> - A seeded, fully synthetic retail world (no real company data anywhere)
> - A pluggable forecaster with a controlled error-injection emulator
> - A replenishment simulator applying stock and pack-size constraints
> - An evaluation framework with WAPE/MAPE/bias, segment drill-downs and
>   heuristic deviation-cause summaries
> - A CLI and an interactive Streamlit dashboard
>
> Tech: Python, NumPy, pandas, Streamlit, unittest.
>
> The hardest engineering challenge was cause attribution: my minimum-stock
> rule was absorbing lost sales actually caused by an underforecast. I traced
> the root cause, corrected the attribution logic to follow the layer that
> truly limited fulfillment, and added regression tests to prove it.
>
> Verification: 37 automated tests, hand-calculated metric checks, known-answer
> cause scenarios, and a fresh-clone installation that reproduced identical
> SHA-256 checksums in two separate environments.
>
> What I learned: evaluation engineering is as much about honest limitations as
> about metrics. My cause labels are a documented heuristic, not causal proof —
> and my next step is to plug a real statistical/ML forecaster into the
> existing protocol.
>
> Repository: https://github.com/KaganxSahin/replenishment-decision-quality
>
> #SoftwareEngineering #GraduationProject #Python #DataEngineering #MachineLearning #Streamlit

**Suggested visuals for the post (student-created, synthetic data only):**
`docs/design/architecture.png` and `assets/screenshots/dashboard-overview.png`.
**Before publishing:** the draft contains no private data or credentials; the
repository is public and contains only synthetic data. Publishing is the
student's decision; this draft has not been posted.
