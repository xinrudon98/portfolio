# Forecasting, regression and reconciliation

Statistical models and exact reconciliations whose results can be traced back to their evidence.

**Status:** Projection and studies completed. Reconciliation complete, with exceptions open for follow-up.

## Impact

- Matched the reinsurer split to accounting control totals with **no difference**.
- Located supporting certificates for **all but one policy** by searching folders and reading PDF text automatically.
- Found and corrected a **monthly double count** before the premium projection was final.

## My contribution

- Built a premium forecast that blends observed retention with prior assumptions using **credibility weighting**, and tested its sensitivity to the weighting.
- Fitted **OLS premium regressions** on four versions of the data to test whether one block of business drove the result, with a **Gamma GLM** as an alternative model.
- Set the matching rules and evidence requirements for the reconciliation, and resolved placement differences.

## How it works

![Reinsurance reconciliation before and after](../assets/reconciliation-before-after.svg)

**Tools:** Python, SQL, statsmodels, pandas, PDF text extraction, Excel

## Try the demo

[![Pricing and forecasting lab with synthetic data](../assets/analytics-dashboard.png)](../web/analytics-dashboard.html)

- [Pricing and forecasting lab](../web/analytics-dashboard.html): adjustable credibility weighting, and OLS and Gamma GLM models checked against known effects.
- [risk_models.py](../demos/risk_models.py): both models and credibility weighting in Python, checked against statsmodels.
- [exact_reconciliation.py](../demos/exact_reconciliation.py): matching to the cent, including payments that cover a combination of invoices.

*Illustrative demo with invented data. It is not the production system.*

---

[All projects](../PROJECTS.md) | [Back to the portfolio](../README.md)
