# Full-stack analytics platform

A shared React and FastAPI platform that replaced separate analysis files. I was a lead contributor; colleagues built the original foundation and other features.

**Status:** Platform in use. Weekly report ongoing.

## Impact

- Added **four dashboards and two operational tools** to the platform.
- Replaced differing metric definitions with one shared standard.
- Delivered **70 archived weekly reports** over more than 16 months.

## My contribution

- Built quote-to-bind, liability coverage, quote tracking and renewal dashboards from query to interface.
- Integrated the risk lookup and submission allocation tools as platform services.
- Centralized API configuration, and kept filtering, sorting and pagination on the server for larger datasets.
- Developed a scoring model that compares producers with peers of similar volume.

## How it works

![Analytics platform architecture](../assets/platform-architecture.svg)

**Tools:** React, Vite, FastAPI, Python, SQL Server, Git

## Try the demo

The [pricing and forecasting lab](../web/analytics-dashboard.html) includes filters, shared metric definitions, peer comparison and export.

*Illustrative demo with invented data. It is not the production system.*

---

[All projects](../PROJECTS.md) | [Back to the portfolio](../README.md)
