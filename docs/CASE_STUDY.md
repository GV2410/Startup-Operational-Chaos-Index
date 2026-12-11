# Case study: making operational friction visible

## The problem

In a small company, the operational warning signs are often scattered across a task board. One project is late, a few tasks have not moved, and the same people keep receiving new work. Looking at each issue separately makes it difficult to see whether the team has a broader workflow problem.

## The idea

OCI is an attempt to turn those signals into a compact diagnostic view. It is not intended to label a team as good or bad. Its purpose is to help a founder or operations lead decide where to investigate.

## What the prototype demonstrates

The repository includes a generated task dataset, a repeatable Python calculation, a component scorecard and a Streamlit interface. The data is synthetic, so any displayed score is a software demonstration—not evidence about an actual startup.

## How a manager might use it

- A high delay-incidence component could prompt a review of planning assumptions and dependency management.
- A high workload-concentration component could prompt a capacity and handoff review.
- A high communication-gap component could prompt clearer update expectations or better workflow tooling.
- A rising score over time could trigger a structured review, but the score should always be read alongside the underlying task records.

## What I would validate next

1. Test definitions with founders and operations managers.
2. Compare the index with real delivery outcomes over several months.
3. Check whether team size or task complexity biases the workload component.
4. Run sensitivity analysis on weights and thresholds.
5. Add qualitative context so the dashboard explains possible causes rather than only showing symptoms.
