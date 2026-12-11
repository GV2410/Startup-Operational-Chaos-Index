import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from oci_analysis import calculate_oci, load_and_clean

st.set_page_config(
    page_title="Operational Chaos Index",
    page_icon="📊",
    layout="wide",
)
st.title("Operational Chaos Index")
st.caption(
    "A task-data view of delivery friction, workload concentration "
    "and communication gaps."
)
st.info(
    "The included demo data is synthetic. Replace it with a real task export "
    "before drawing conclusions."
)

uploaded = st.file_uploader("Upload a task CSV", type=["csv"])
default_path = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "raw"
    / "sample_tasks_synthetic.csv"
)

if uploaded:
    raw = pd.read_csv(uploaded)
else:
    raw = pd.read_csv(default_path)

try:
    temp_path = Path("uploaded_tasks_temp.csv")
    raw.to_csv(temp_path, index=False)
    tasks = load_and_clean(temp_path)
    result = calculate_oci(tasks)

    score_col, band_col, count_col = st.columns(3)
    score_col.metric("OCI score", f"{result['oci_score']:.1f} / 100")
    band_col.metric("Interpretation", result["band"])
    count_col.metric("Tasks analysed", f"{len(tasks):,}")

    components = pd.DataFrame(
        [
            {
                "Component": key.replace("_", " ").title(),
                "Component score": value * 100,
                "Weight": result["weights"][key] * 100,
                "Weighted points": (
                    value * result["weights"][key] * 100
                ),
            }
            for key, value in result["components"].items()
        ]
    )

    st.subheader("What is contributing to the score?")
    st.dataframe(
        components.style.format(
            {
                "Component score": "{:.1f}",
                "Weight": "{:.0f}%",
                "Weighted points": "{:.1f}",
            }
        ),
        use_container_width=True,
    )
    st.plotly_chart(
        px.bar(
            components,
            x="Component",
            y="Weighted points",
            title="Contribution to total OCI (points)",
            text_auto=".1f",
        ),
        use_container_width=True,
    )

    st.subheader("Task-level view")
    st.dataframe(result["tasks"], use_container_width=True)
    st.caption(
        "OCI is an exploratory composite indicator, not a validated "
        "industry benchmark or an employee-performance score."
    )
except Exception as error:
    st.error(f"Could not analyse this file: {error}")
finally:
    if Path("uploaded_tasks_temp.csv").exists():
        Path("uploaded_tasks_temp.csv").unlink()
