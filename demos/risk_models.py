"""Premium regression (OLS and Gamma GLM) and credibility weighting.

Illustrative demo: all data and settings are invented. The data is generated from
known effects, so the tests can check that both models recover them.
"""
from __future__ import annotations

import math
import random

Row = list[float]

TRUE_EFFECTS = [1.2, 0.8, 0.35]  # intercept, log of insured value, high-risk flag


def dot(a: Row, b: Row) -> float:
    return sum(x * y for x, y in zip(a, b))


def least_squares(rows: list[Row], target: Row) -> Row:
    """Ordinary least squares, solving the normal equations with partial pivoting."""
    size = len(rows[0])
    a = [[sum(r[i] * r[j] for r in rows) for j in range(size)] + [sum(r[i] * y for r, y in zip(rows, target))]
         for i in range(size)]
    for col in range(size):
        pivot = max(range(col, size), key=lambda i: abs(a[i][col]))
        if abs(a[pivot][col]) < 1e-9:
            raise ValueError("Predictors are not independent")
        a[col], a[pivot] = a[pivot], a[col]
        for i in range(size):
            if i != col:
                factor = a[i][col] / a[col][col]
                a[i] = [v - factor * p for v, p in zip(a[i], a[col])]
    return [a[i][size] / a[i][i] for i in range(size)]


def gamma_glm(rows: list[Row], target: Row, tolerance: float = 1e-10, max_steps: int = 50) -> Row:
    """Gamma GLM with a log link, fitted by iteratively reweighted least squares.

    For this family and link every weight is 1, so each step is one least-squares
    fit to the working response: eta + (y - mu) / mu.
    """
    if min(target) <= 0:
        raise ValueError("A Gamma model needs positive amounts")
    beta = least_squares(rows, [math.log(y) for y in target])  # start from the log-scale fit
    for _ in range(max_steps):
        eta = [dot(beta, r) for r in rows]
        new = least_squares(rows, [e + y / math.exp(e) - 1 for e, y in zip(eta, target)])
        done = max(abs(a - b) for a, b in zip(new, beta)) < tolerance
        beta = new
        if done:
            return beta
    raise ArithmeticError("The model did not converge")


def pricing_data(count: int, seed: int = 3, shape: float = 4.0) -> tuple[list[Row], Row]:
    """Premiums that vary around their mean with a Gamma distribution."""
    rng = random.Random(seed)
    rows = [[1.0, math.log(rng.uniform(1, 20)), float(rng.random() < 0.4)] for _ in range(count)]
    return rows, [math.exp(dot(TRUE_EFFECTS, r)) * rng.gammavariate(shape, 1 / shape) for r in rows]


def compare_models(count: int = 4000) -> dict[str, float]:
    """Predicted over actual total premium on unseen rows, minus 1, for each model."""
    rows, target = pricing_data(count)
    cut = count // 2
    fits = {"OLS on log premium": least_squares(rows[:cut], [math.log(y) for y in target[:cut]]),
            "Gamma GLM": gamma_glm(rows[:cut], target[:cut])}
    return {name: sum(math.exp(dot(b, r)) for r in rows[cut:]) / sum(target[cut:]) - 1 for name, b in fits.items()}


def credibility(successes: int, trials: int, prior: float, k: float) -> float:
    """Blend observed and prior rates with Z = n / (n + k), so small samples move less."""
    if k <= 0 or not 0 <= successes <= trials:
        raise ValueError("Need k > 0 and 0 <= successes <= trials")
    z = trials / (trials + k)
    return z * (successes / trials if trials else 0) + (1 - z) * prior


def renewal_forecast(segments: list[tuple[int, int, float]], prior: float, k: float) -> float:
    """segments: (observed renewals, observed terms, expiring premium). Returns expected renewed premium."""
    return sum(premium * credibility(renewed, terms, prior, k) for renewed, terms, premium in segments)


def main() -> None:
    rows, target = pricing_data(4000)
    print("True effects:      ", TRUE_EFFECTS)
    print("OLS on log premium:", [round(b, 3) for b in least_squares(rows, [math.log(y) for y in target])])
    print("Gamma GLM:         ", [round(b, 3) for b in gamma_glm(rows, target)])
    for name, error in compare_models().items():
        print(f"{name}: predicted total premium {error:+.1%} against unseen data")
    segments = [(3, 3, 100), (160, 200, 100)]
    for k in (15, 30, 60):
        print(f"Renewal forecast at K={k}: {renewal_forecast(segments, prior=0.7, k=k):.1f} of 200 expiring")


if __name__ == "__main__":
    main()
