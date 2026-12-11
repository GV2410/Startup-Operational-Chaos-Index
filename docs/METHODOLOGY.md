# Methodology and design choices

## Why a composite index?

A single metric rarely explains operational friction. A team can have an acceptable on-time rate while work is concentrated on two people, or deadlines may be met while tasks sit without updates. OCI places several observable signals side by side.

## Component definitions

All component scores are bounded between 0 and 1.

1. **Delay incidence (30%)** — late completed tasks plus currently overdue open tasks, divided by completed tasks plus overdue open tasks. This denominator focuses on tasks for which lateness can be assessed.
2. **Average delay severity (20%)** — average number of days late among late or overdue tasks, divided by 10 and capped at 1. Ten days is a transparent scaling reference, not an industry standard.
3. **Workload concentration (20%)** — share of open tasks assigned to owners whose open-task count is greater than 1.5 times the median active-owner load. This is a rough proxy; it does not measure effort or complexity.
4. **Deadline miss rate (20%)** — late completed tasks divided by all completed tasks.
5. **Communication gap (10%)** — share of open tasks whose last update is missing or older than five days.

## Composite score

OCI = 100 × (0.30D + 0.20A + 0.20W + 0.20M + 0.10C)

The weights express a starting hypothesis that delivery delays deserve the largest emphasis. They have not been fitted to outcomes. A proper validation exercise would compare component behaviour and total OCI with independent measures such as cycle time, customer escalations, rework, missed launch dates and team feedback.

## Interpretation

- 0–30: lower observed friction
- 31–60: watch list
- 61–100: elevated friction

These are provisional bands for a demonstration. They should be calibrated to the organisation's baseline and should not be used to rank employees or make compensation decisions.

## Date handling

The analysis accepts an optional --as-of YYYY-MM-DD date so that open-task overdue and stale-update calculations can be reproduced. If omitted, the machine's current date is used. The monthly trend uses the same point-in-time date when one is supplied.
