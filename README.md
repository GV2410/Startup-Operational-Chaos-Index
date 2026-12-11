# Operational Chaos Index (OCI)

A practical analytics project exploring whether everyday task data can reveal when a small team is becoming operationally overloaded.

**The question behind the project:** a startup can look busy and still be losing control of its work. Deadlines slip, tasks sit without updates, and a few people quietly become bottlenecks. I wanted to explore whether these signals could be brought together into one measure that is easier for a founder or operations lead to monitor.

> **Data note:** The included task records are synthetic and were generated for demonstration and testing. They are not company records and should not be presented as real operational findings.

## What this project does

OCI combines five workflow signals into a score from 0 to 100. A higher score indicates more operational friction in the observed task data.

| Signal | Weight | What it captures |
|---|---:|---|
| Delay incidence | 30% | Share of due-or-completed tasks that are late or currently overdue |
| Average delay severity | 20% | Typical lateness, scaled to a 10-day reference |
| Workload concentration | 20% | Share of open work assigned to people carrying unusually high active loads |
| Deadline miss rate | 20% | Share of completed tasks that finished after their due date |
| Communication gap | 10% | Share of open tasks with no update in more than 5 days |

Weights are initial design choices, not statistically estimated coefficients. Thresholds are provisional and require validation on real operating data.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python src/oci_analysis.py --input data/raw/sample_tasks_synthetic.csv --output data/processed --as-of 2026-06-30
streamlit run dashboard/app.py
```

## Score calculation

`OCI = 100 × (0.30D + 0.20A + 0.20W + 0.20M + 0.10C)`

Each component is normalised to 0–1. The working bands are 0–30 (lower observed friction), 31–60 (watch list), and 61–100 (elevated friction). These are exploratory prompts, not industry benchmarks or employee ratings.

## Repository map

- `data/raw/` — synthetic demonstration task data
- `src/` — data cleaning, metric calculation and OCI score
- `dashboard/` — Streamlit dashboard
- `docs/` — methodology, case study, dictionary and Power BI handoff
- `reports/` — interpretation and prototype run notes
- `tests/` — basic calculation tests

## Limitations

Task records do not explain why a delay happened. Open-task counts do not measure effort or task complexity. Stale updates can reflect tool habits rather than communication failures. The model needs validation against independent delivery outcomes and feedback from operational users before it is used for decisions.

## Author's note

This project explores how a messy operational question can be translated into a measurable analytical framework. The useful part is not the composite score by itself; it is whether the component signals help someone ask a better question and take a practical action.
