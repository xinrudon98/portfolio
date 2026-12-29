# Data engineering and workflow reliability

Pipelines and automation that keep operational records consistent, recover from failure and replace repeated manual steps.

**Status:** Allocation and data sync in use. Other tools completed or handed over.

## Impact

- Logged **101 successful sync runs** between spreadsheets and the reporting database.
- Generated about **2,000 policy form sets** from explicit rules, with a colleague.
- Replaced case-by-case submission assignment with a recorded, repeatable process.

## My contribution

- Built the two-way sync, then diagnosed repeated failures in December 2026, restored it and added verified, atomic saves.
- Added H3 cell IDs and data checks to the reporting refresh.
- Developed the allocation rules and a management page with preview and tests.
- Built an email intake script and a request dashboard, starting from a colleague's sample.
- Contributed the data pipeline and queries behind standard claim letters.
- Automated complaint tracking and mapped policy documents to their data.

## How it works

![Failure-safe data synchronization](../assets/sync-workflow.svg)

![From a message to a tracked request and a standard letter](../assets/intake-workflow.svg)

![Submission allocation before and after](../assets/allocation-before-after.svg)

**Tools:** Python, SQL Server, PowerShell, Power Platform, FastAPI, React, Excel, Playwright

## Try the demo

- [safe_sync.py](../demos/safe_sync.py): simulates three failures and shows that both sides recover.
- [workload_balancer.py](../demos/workload_balancer.py): assigns cases toward target workloads.
- [intake_workflow.py](../demos/intake_workflow.py): turns messages into tracked records and standard letters.
- [form_combinations.py](../demos/form_combinations.py): builds every valid document set from rules, and counts very large totals without listing them.

*Illustrative demo with invented data. It is not the production system.*

---

[All projects](../PROJECTS.md) | [Back to the portfolio](../README.md)
