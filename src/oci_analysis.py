"""Build an interpretable Operational Chaos Index from task-level data."""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

WEIGHTS = {
    "delay_incidence": 0.30,
    "average_delay_severity": 0.20,
    "workload_concentration": 0.20,
    "deadline_miss_rate": 0.20,
    "communication_gap_rate": 0.10,
}

REQUIRED = [
    "task_id",
    "assigned_to",
    "task_created_date",
    "task_due_date",
    "task_completed_date",
    "status",
    "last_update_date",
]


def load_and_clean(path: str | Path) -> pd.DataFrame:
    """Load task data, remove duplicate IDs, parse dates and standardise fields."""
    df = pd.read_csv(path)
    missing = sorted(set(REQUIRED) - set(df.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df.drop_duplicates(subset=["task_id"]).copy()
    for col in [
        "task_created_date",
        "task_due_date",
        "task_completed_date",
        "last_update_date",
    ]:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    df["status"] = df["status"].astype(str).str.strip().str.title()
    df["assigned_to"] = (
        df["assigned_to"].fillna("Unassigned").astype(str).str.strip()
    )
    df = df[
        df["task_created_date"].notna() & df["task_due_date"].notna()
    ].copy()

    allowed = {"Completed", "In Progress", "Blocked", "Not Started"}
    df.loc[~df["status"].isin(allowed), "status"] = "Unknown"
    return df


def calculate_oci(
    df: pd.DataFrame, as_of: str | pd.Timestamp | None = None
) -> dict:
    """Return overall score, component scores and enriched task rows."""
    if df.empty:
        raise ValueError("No valid task rows remain after cleaning.")

    as_of = (
        pd.Timestamp(as_of)
        if as_of is not None
        else pd.Timestamp.today().normalize()
    )
    x = df.copy()

    completed = x["status"].eq("Completed") & x["task_completed_date"].notna()
    open_work = ~completed
    late_completed = completed & (x["task_completed_date"] > x["task_due_date"])
    overdue_open = open_work & (x["task_due_date"] < as_of)
    eligible = completed | overdue_open

    x["days_late"] = 0.0
    x.loc[late_completed, "days_late"] = (
        x.loc[late_completed, "task_completed_date"]
        - x.loc[late_completed, "task_due_date"]
    ).dt.days.clip(lower=0)
    x.loc[overdue_open, "days_late"] = (
        as_of - x.loc[overdue_open, "task_due_date"]
    ).dt.days.clip(lower=0)

    delay_incidence = float(
        (late_completed | overdue_open).sum() / max(1, eligible.sum())
    )
    late_or_overdue = late_completed | overdue_open
    average_delay = (
        float(x.loc[late_or_overdue, "days_late"].mean())
        if late_or_overdue.any()
        else 0.0
    )
    average_delay_severity = min(average_delay / 10.0, 1.0)

    open_tasks = x.loc[open_work].copy()
    owner_load = open_tasks.groupby("assigned_to").size()
    if len(owner_load) and owner_load.median() > 0:
        overloaded_owners = owner_load[
            owner_load > 1.5 * owner_load.median()
        ].index
        workload_concentration = float(
            open_tasks["assigned_to"].isin(overloaded_owners).mean()
        )
    else:
        workload_concentration = 0.0

    deadline_miss_rate = float(
        late_completed.sum() / max(1, completed.sum())
    )
    stale_cutoff = as_of - pd.Timedelta(days=5)
    stale_open = open_work & (
        x["last_update_date"].isna()
        | (x["last_update_date"] < stale_cutoff)
    )
    communication_gap_rate = float(
        stale_open.sum() / max(1, open_work.sum())
    )

    components = {
        "delay_incidence": delay_incidence,
        "average_delay_severity": average_delay_severity,
        "workload_concentration": workload_concentration,
        "deadline_miss_rate": deadline_miss_rate,
        "communication_gap_rate": communication_gap_rate,
    }
    score = 100 * sum(
        components[key] * WEIGHTS[key] for key in WEIGHTS
    )
    band = (
        "Lower observed friction"
        if score <= 30
        else ("Watch list" if score <= 60 else "Elevated friction")
    )

    x["is_late_or_overdue"] = late_or_overdue
    x["is_deadline_miss"] = late_completed
    x["is_communication_gap"] = stale_open

    return {
        "oci_score": round(score, 2),
        "band": band,
        "components": components,
        "weights": WEIGHTS.copy(),
        "as_of": as_of.date().isoformat(),
        "tasks": x,
    }


def monthly_trend(
    tasks: pd.DataFrame, as_of: str | pd.Timestamp | None = None
) -> pd.DataFrame:
    """Summarise created-task cohorts using a consistent point-in-time date."""
    point_in_time = (
        pd.Timestamp(as_of)
        if as_of is not None
        else pd.Timestamp.today().normalize()
    )
    x = tasks.copy()
    x["month"] = x["task_created_date"].dt.to_period("M").astype(str)
    rows = []

    for month, group in x.groupby("month"):
        completed = (
            group["status"].eq("Completed")
            & group["task_completed_date"].notna()
        )
        late = completed & (
            group["task_completed_date"] > group["task_due_date"]
        )
        overdue = (
            (~completed) & (group["task_due_date"] < point_in_time)
        )
        denominator = max(1, int((completed | overdue).sum()))
        rows.append(
            {
                "month": month,
                "tasks_created": len(group),
                "late_or_overdue_rate": round(
                    float((late | overdue).sum() / denominator), 4
                ),
            }
        )
    return pd.DataFrame(rows)


def run(
    input_path: str, output_dir: str, as_of: str | None = None
) -> dict:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    clean = load_and_clean(input_path)
    result = calculate_oci(clean, as_of=as_of)

    result["tasks"].to_csv(output / "cleaned_tasks.csv", index=False)
    pd.DataFrame(
        [
            {
                "component": key,
                "score_0_to_1": value,
                "weight": result["weights"][key],
                "weighted_points": value * result["weights"][key] * 100,
            }
            for key, value in result["components"].items()
        ]
    ).to_csv(output / "oci_component_scorecard.csv", index=False)

    pd.DataFrame(
        [
            {
                "oci_score": result["oci_score"],
                "band": result["band"],
                "as_of": result["as_of"],
            }
        ]
    ).to_csv(output / "oci_summary.csv", index=False)

    monthly_trend(clean, as_of=as_of).to_csv(
        output / "monthly_trend.csv", index=False
    )

    print(
        f"OCI: {result['oci_score']} / 100 — {result['band']}"
    )
    for key, value in result["components"].items():
        print(f"{key}: {value:.1%}")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="data/processed")
    parser.add_argument(
        "--as-of",
        default=None,
        help="Optional fixed date YYYY-MM-DD for reproducible scoring",
    )
    args = parser.parse_args()
    run(args.input, args.output, args.as_of)
