# Power BI implementation guide

The project currently ships with a Streamlit dashboard so the prototype can run without a Power BI licence. The processed CSV outputs can also be loaded into Power BI Desktop.

## Suggested model

Import:
- cleaned_tasks.csv as Tasks
- oci_component_scorecard.csv as OCI Components
- oci_summary.csv as OCI Summary
- monthly_trend.csv as Monthly Trend

## Suggested report pages

1. **Overview:** OCI score, interpretation band, task volume and component contribution.
2. **Delivery health:** late/overdue tasks, deadline miss rate and delay severity.
3. **Capacity:** open tasks by assignee and workload concentration.
4. **Communication:** stale open tasks and last-update age.

## Starter DAX

    Total Tasks = COUNTROWS(Tasks)

    Completed Tasks =
    CALCULATE([Total Tasks], Tasks[status] = "Completed")

    Late Completed Tasks =
    CALCULATE(
        [Total Tasks],
        FILTER(
            Tasks,
            Tasks[status] = "Completed"
                && NOT ISBLANK(Tasks[task_completed_date])
                && Tasks[task_completed_date] > Tasks[task_due_date]
        )
    )

    Deadline Miss Rate =
    DIVIDE([Late Completed Tasks], [Completed Tasks], 0)

Date columns should be typed as Date in Power BI. Validate the DAX against the Python output before publishing a report. No .pbix file is included in this rebuild.
