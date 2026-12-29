# Wildfire simulation and model integration

A risk lookup service and a set of simulations that turn single-property wildfire scores into a portfolio loss.

**Status:** Lookup application in use. Modeling studies completed.

## Impact

- Gives analysts **self-service model results** with a searchable history.
- Avoids repeat calls to the external model when a location is already stored.
- Ran **20,000 simulated fire events** for each scenario to estimate extreme loss.
- Shows how **clustering** drives extreme loss, which a single property score cannot.

## My contribution

- Built the lookup application alone: API integration, location cache, database, interface and packaging.
- Developed the ignition, distance-weighted spread and extreme-loss Monte Carlo simulation through three map versions.
- Used **BallTree** searches to find neighbors within a radius and **DBSCAN** to group nearby locations.
- Designed a tiered method for missing scores that labels every estimate.

## How it works

![Cached risk lookup service](../assets/lookup-service.svg)

![From an address to a portfolio view](../assets/risk-modeling-pipeline.svg)

**Tools:** Python, FastAPI, REST API, SQL Server, scikit-learn, GeoPandas

## Try the demo

[![Wildfire concentration simulator with synthetic data](../assets/wildfire-simulation.png)](../web/wildfire-simulation.html)

- [Wildfire concentration simulator](../web/wildfire-simulation.html): BallTree search, DBSCAN clusters, Monte Carlo loss and a 95% interval.
- [wildfire_model.py](../demos/wildfire_model.py): BallTree search, DBSCAN and Monte Carlo written from scratch, and checked against scikit-learn.
- [risk_lookup.py](../demos/risk_lookup.py): a cached lookup API with retries, request history and one model call for simultaneous requests.

*Illustrative demo with invented data. It is not the production system.*

---

[All projects](../PROJECTS.md) | [Back to the portfolio](../README.md)
