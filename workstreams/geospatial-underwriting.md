# Spatial computing and decision engine

A full-stack application that decides whether a property fits within geographic exposure limits, and shows the calculation and pricing evidence behind each result.

**Status:** Local application in use. Enterprise platform version in code review.

## Impact

- Puts location, exposure, renewal and pricing checks in **one place**, with a reason for every decision.
- Protects the rules with **241 automated test functions**.
- Splits the enterprise version into **11 smaller pull requests**. None had been merged as of December 23, 2026.

## My contribution

- Led development from prototype to release 2.1.1: rules engine, API, SQL data access, map interface and packaging.
- Designed the **H3 rate search**, which starts with one cell and widens ring by ring until there is enough evidence.
- Found and corrected a calculation that could deduct a replaced policy twice, and enumerated ambiguous renewal matches so that none is resolved by an arbitrary choice.
- Rebuilt the engine for the enterprise platform with exact decimals and parity tests against the original.

## How it works

![A submission is located, checked and then passed, declined or sent for review](../assets/geospatial-architecture.svg)

**Tools:** Python, SQL Server, H3, JavaScript, Leaflet, Node.js, Git

## Try the demo

[![Spatial decision engine with synthetic data](../assets/exposure-map.png)](../web/exposure-map.html)

- [Spatial decision engine](../web/exposure-map.html): interactive map with a rule trace and API response.
- [spatial_engine.py](../demos/spatial_engine.py): hexagon rings, S2-style curve indexing, and limits that hold under concurrent requests. My work applications use H3; the S2-style index exists only in this demo.

*Illustrative demo with invented data. It is not the production system.*

---

[All projects](../PROJECTS.md) | [Back to the portfolio](../README.md)
