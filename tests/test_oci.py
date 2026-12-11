import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.oci_analysis import WEIGHTS, calculate_oci


def test_score_is_bounded():
    rows = pd.DataFrame(
        {
            "task_id": ["1", "2"],
            "assigned_to": ["A", "A"],
            "task_created_date": pd.to_datetime(
                ["2026-01-01", "2026-01-02"]
            ),
            "task_due_date": pd.to_datetime(
                ["2026-01-03", "2026-01-04"]
            ),
            "task_completed_date": pd.to_datetime(
                ["2026-01-05", None]
            ),
            "status": ["Completed", "In Progress"],
            "last_update_date": pd.to_datetime(
                ["2026-01-05", "2026-01-01"]
            ),
        }
    )
    result = calculate_oci(rows, as_of="2026-01-10")
    assert 0 <= result["oci_score"] <= 100
    assert set(result["components"]) == set(result["weights"])


def test_weights_sum_to_one():
    assert abs(sum(WEIGHTS.values()) - 1.0) < 1e-9
