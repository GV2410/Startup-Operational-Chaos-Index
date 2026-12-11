# Data dictionary

The demonstration file is data/raw/sample_tasks_synthetic.csv.

| Field | Meaning | Expected format |
|---|---|---|
| task_id | Unique task identifier | Text |
| assigned_to | Person currently responsible | Text |
| team | Functional team | Text |
| project | Workstream or project label | Text |
| task_created_date | Date task entered the workflow | YYYY-MM-DD |
| task_due_date | Agreed due date | YYYY-MM-DD |
| task_completed_date | Completion date; blank if not completed | YYYY-MM-DD or blank |
| status | Completed, In Progress, Blocked, Not Started | Category |
| last_update_date | Most recent recorded task update | YYYY-MM-DD |
| priority | Low, Medium or High | Category |

The dataset is synthetic, created for demonstration. Names are fictional. It contains no real employee or company information.
