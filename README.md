# balancesim-interval-coverage

Technical note on the BalanceSim RTP simulator: the coverage of its 95% interval, measured.

- Report (citable, CC BY 4.0, DOI): https://doi.org/10.5281/zenodo.25115127
- Record: https://zenodo.org/records/25115127
- Audited code: https://github.com/ankushsingh21123-blip/balancesim
- Short version: https://dev.to/ankushsingh21123blip/a-95-interval-that-covered-9-of-the-time-49hm

## What this is

The audited repository reports a 95% confidence interval on return to player for weighted payout tables. Its readme said the simulation should land inside the analytic 95% interval and called that the check a balance designer runs before shipping a table. The test suite backed that with a single seed.

This note counts what the interval actually delivers: the share of independent replications in which it contained the table's exact analytic RTP. Over 5,000 replications per cell, across four synthetic tables and four trial counts:

| Table | Spins | Coverage (nominal 95%) | Zero-width intervals |
|---|---|---|---|
| flat, payouts 0 to 2 | 1,000 | 0.946 | 0% |
| the README's own table, RTP 0.830 | 1,000 | 0.942 | 0% |
| 1 in 1,000 pays 100x, RTP 0.199 | 1,000 | 0.628 | 0% |
| 1 in 10,000 pays 5,000x, RTP 0.500 | 1,000 | 0.093 | 90.4% |
| 1 in 10,000 pays 5,000x, RTP 0.500 | 10,000 | 0.649 | 36.7% |
| 1 in 10,000 pays 5,000x, RTP 0.500 | 100,000 | 0.927 | 0% |

When no jackpot lands the sample standard deviation is zero, so the interval collapses to a point at RTP 0. The tool reports its tightest interval exactly when the sample carries no information about the jackpot. The point estimate itself was unbiased in every cell.

## The fix, measured

Building the interval from the table's exact per-spin variance instead of the sample standard deviation lifts the worst cell from 0.093 to 0.907 and removes every zero-width interval. It does not make the normal approximation valid in that regime: 0.923 at 10,000 spins. Two tests are proposed, one of which fails on the published code in 47 of 50 seeds.

## What this does not claim

It does not claim the analytic RTP is wrong, that the estimate is biased, or that there is a coding error. It does not test the front end, the tune endpoint beyond one target, or the deployment. Four synthetic tables, one machine.

Prepared with AI assistance in the author's own environment, from the repository's own code and measured replications. A self-audit published in the open, not third-party validation. No institutional affiliation.

## Files

`coverage.py` is the harness: it imports `app.simulate` and `app.analytic` from the audited repository and computes the interval exactly as the service does. The PDF report itself is on Zenodo, linked above.
