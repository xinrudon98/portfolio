![Clare Dong: full-stack and forward-deployed software engineering for insurance](assets/hero.svg)

I work directly with insurance teams to turn unclear operational problems into tested software: decision engines, data pipelines, models and the full-stack applications around them.

| **241** | **101** | **20,000** | **10+** |
|:---:|:---:|:---:|:---:|
| automated test functions in one application | successful data sync runs logged | simulated fire events per scenario | dashboards and operational tools built |

![End-to-end delivery: discover, prototype, build and test, release, operate](assets/delivery.svg)

## Major workstreams

<table>
<tr>
<td width="50%" valign="top">
<a href="workstreams/geospatial-underwriting.md"><img src="assets/exposure-map.png" alt="Spatial computing and decision engine" width="100%"></a><br> <sub>Demo image, synthetic data</sub><br>
<b><a href="workstreams/geospatial-underwriting.md">Spatial computing and decision engine</a></b> &nbsp;<code>In use</code><br>
H3 decision engine for exposure, renewals and pricing evidence.<br>
<b>241 automated test functions</b>
</td>
<td width="50%" valign="top">
<a href="workstreams/catastrophe-modeling.md"><img src="assets/wildfire-simulation.png" alt="Wildfire simulation and model integration" width="100%"></a><br> <sub>Demo image, synthetic data</sub><br>
<b><a href="workstreams/catastrophe-modeling.md">Wildfire simulation and model integration</a></b> &nbsp;<code>In use</code><br>
Cached model API and portfolio loss simulation.<br>
<b>20,000 simulated events per scenario</b>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="workstreams/financial-analytics.md"><img src="assets/analytics-dashboard.png" alt="Forecasting, regression and reconciliation" width="100%"></a><br> <sub>Demo image, synthetic data</sub><br>
<b><a href="workstreams/financial-analytics.md">Forecasting, regression and reconciliation</a></b> &nbsp;<code>Delivered</code><br>
Credibility-weighted forecasts, premium regression and exact matching.<br>
<b>Control totals matched with no difference</b>
</td>
<td width="50%" valign="top">
<a href="workstreams/workflow-automation.md"><img src="assets/sync-workflow.svg" alt="Data engineering and workflow reliability" width="100%"></a><br><a href="workstreams/workflow-automation.md"><img src="assets/allocation-before-after.svg" alt="Submission allocation before and after" width="100%"></a><br>
<b><a href="workstreams/workflow-automation.md">Data engineering and workflow reliability</a></b> &nbsp;<code>In use</code><br>
Two-way sync, recovery from failure and rules-based assignment.<br>
<b>101 successful logged sync runs</b>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="workstreams/performance-analytics.md"><img src="assets/platform-architecture.svg" alt="Full-stack analytics platform" width="100%"></a><br>
<b><a href="workstreams/performance-analytics.md">Full-stack analytics platform</a></b> &nbsp;<code>In use</code><br>
React, FastAPI and SQL Server, from query to interface.<br>
<b>4 dashboards, 2 tools, 70 weekly reports</b>
</td>
<td width="50%" valign="top">
<a href="workstreams/policy-platform-design.md"><img src="assets/policy-platform-roadmap.svg" alt="Policy platform architecture" width="100%"></a><br>
<b><a href="workstreams/policy-platform-design.md">Policy platform architecture</a></b> &nbsp;<code>In design</code><br>
Data model, decisions and prototypes for a new system.<br>
<b>5 prototypes and a phase 1 data design</b>
</td>
</tr>
</table>

## Skills, real work and demos

The middle column is real work. The right column was created for this portfolio and uses only invented data.

| Focus | In my work | Demos in this repository |
|---|---|---|
| **Software engineering** | React and FastAPI dashboards; cached catastrophe model service; two-way sync with verified, atomic saves; email intake, request tracking and rule-based PDF extraction | [Cached lookup API](demos/risk_lookup.py), [failure-safe sync](demos/safe_sync.py), [intake workflow](demos/intake_workflow.py), [concurrent limits](demos/spatial_engine.py) |
| **Algorithm design** | H3 ring-by-ring rate search; BallTree and DBSCAN; enumeration of ambiguous renewal matches; valid policy form sets, with a colleague | [Decision engine](web/exposure-map.html), [BallTree and DBSCAN](demos/wildfire_model.py), [payment matching](demos/exact_reconciliation.py), [form combinations](demos/form_combinations.py) |
| **Computational modeling** | OLS and Gamma GLM premium models; credibility-weighted forecast; Monte Carlo wildfire loss | [Pricing lab](web/analytics-dashboard.html), [wildfire simulator](web/wildfire-simulation.html), [tested models](demos/risk_models.py) |
| **LLM workflows** | AI agents for development, document review and financial reconciliation, with approval gates and human validation | [LLM document agent](web/document-intelligence.html), [tool loop and validation](demos/document_agent.py), [evaluation](demos/evaluate_agent.py) |

## LLM document intelligence demo

[![Document intelligence agent with synthetic data](assets/document-intelligence.png)](web/document-intelligence.html)

![The model calls read-only tools and returns a structured answer, and code decides](assets/document-agent.svg)

The agent reads a synthetic certificate through tools and returns seven fields in a fixed schema. Code checks each value against its quoted source, the arithmetic, the dates and reference records.

**Measured on 54 labelled synthetic documents:** simple label rules accept 18 of 36 valid documents. The checks catch all 252 planted errors of seven kinds, but none of 5 answers that quote an earlier reinsurer. The Claude integration is built and tested with a stand-in, but it has not been run live, so there is no model accuracy to report yet. **I have not deployed an LLM inside a production system.**

## Run and test

The demos need Python 3.10 or later and no packages. The optional packages compare my implementations with scikit-learn, statsmodels and H3.

```bash
python -m demos.risk_lookup                # run any demo in the demos folder
python -m pip install -r requirements-dev.txt   # optional
python -m unittest                         # 48 tests
python tools/check_repo.py                 # links, demo labels and confidential patterns
```

GitHub shows only the code of web demos, so download the repository and open a page from `web/` in a browser.

| Folder | Contents |
|---|---|
| [workstreams](workstreams) | Six case studies of real work |
| [demos](demos), [tests](tests) | Python demos, with one test file per module |
| [web](web) | Browser demos in plain JavaScript |

[All 27 projects](PROJECTS.md)
