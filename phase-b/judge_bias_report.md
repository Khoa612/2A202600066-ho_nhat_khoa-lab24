# Judge Bias Report

## Summary Table

| Bias | Measurement | Result | Interpretation |
|---|---:|---:|---|
| Position bias | A wins when listed first | 10.0% | Values above 55% require swap mitigation |
| Length bias | Longer answer wins | 10.0% | High values indicate verbosity preference |

## Cohen Kappa

- Kappa: 1.000
- Interpretation: substantial agreement

## Mitigation Strategy

- Keep swap-and-average for all pairwise judging.
- Penalize unsupported verbosity in the absolute rubric.
- Calibrate with at least 10 human labels for lab submission and 50+ labels before production use.
