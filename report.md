---
title: "A 95% interval that covered 9% of the time"
subtitle: "An empirical coverage check of the BalanceSim RTP simulator"
---

<div class="byline">

Ankush Singh · 12 December 2026

Repository audited: github.com/ankushsingh21123-blip/balancesim

</div>

## 1. What the project is, and what it claims

BalanceSim is a small Flask service that simulates a weighted payout table: you give it symbols with weights and payouts, a spin cost, a trial count and a seed, and it returns a simulated return to player (RTP), hit frequency, variance, standard deviation, a 95% confidence interval on RTP, the maximum observed win, a payout histogram, and each symbol's observed versus expected share. A second endpoint, `/api/tune`, binary-searches the weight of the highest-paying symbol to move a table to a target RTP. There is a single-page front end at `/`.

The repository's README makes one claim a reader can check:

> The simulation should land inside the analytic 95% interval, which is exactly the check a balance designer runs before shipping a table.

The test suite backs that claim with one test, `test_simulated_rtp_lands_in_interval`. It draws one sample (seed 11, 20,000 spins, the README's five-symbol table) and asserts that the analytic RTP lies inside the returned interval. All eight tests in the suite pass on the code as published, verified here in 0.38 s. The test is not wrong. It is a single draw, and a single draw from a correct 95% interval passes 95% of the time even when the interval is right, and passes often when it is badly wrong. A one-seed assertion cannot tell those cases apart. That is the gap this note measures.

## 2. What was run

The repository was cloned at its published state and its `app.py` was imported unmodified. The interval under test is the one the code computes: the sample mean of the payout, plus and minus 1.96 times the sample standard deviation divided by the square root of the trial count, with both bounds divided by the spin cost. That is the textbook normal-approximation interval for a mean.

Two evidence paths were used.

**His code, directly.** `app.simulate()` was called repeatedly with consecutive seeds: 1,000 replications at 1,000 spins, 200 at 10,000 spins and 30 at 100,000 spins, for two of the four tables.

**An exact multinomial surrogate.** The sampler draws independent categorical outcomes, so the per-symbol hit counts in one run are multinomial with the table's weights as probabilities. Drawing those counts directly (numpy 2.2.6, `default_rng().multinomial`) gives the same estimator under the same interval formula without a Python loop per spin, which allowed 5,000 replications for every cell of a grid of four tables and four trial counts. The two paths agree within Monte Carlo error: on the README table at 1,000 spins, coverage was 0.946 over 1,000 replications of his code and 0.942 over 5,000 surrogate replications; on the rare-jackpot table at 1,000 spins, 0.103 and 0.093.

Four synthetic tables were used, chosen to span the range a balance designer would work in:

| Table | What it is | RTP | Hit rate | Per-spin sd | Spins for +/-1% |
|---|---|---|---|---|---|
| T1 flat | five symbols, equal weights, payouts 0 to 2 | 1.000 | 0.8 | 0.707 | 19,208 |
| T2 repo | the README and test-suite table | 0.830 | 0.55 | 2.214 | 273,307 |
| T3 rare100 | 90% blank, 9.9% pay 1x, 0.1% pay 100x | 0.199 | 0.1 | 3.172 | 9,758,387 |
| T4 rare5000 | 99.99% blank, 0.01% pay 5,000x | 0.500 | 0.0001 | 49.997 | 384,121,584 |

## 3. What the checks measure

The "95%" is a nominal coverage. If the interval procedure were correct, the exact analytic RTP would fall inside the interval in 95% of independent replications of the same experiment. That is the quantity counted here: the fraction of replications in which the interval contained the table's exact RTP, which is arithmetic from the weights and payouts and does not depend on the simulation.

Four other quantities were counted per cell: the mean interval width, the share of intervals with width exactly zero, the share whose lower bound fell below zero (a return rate cannot be negative), and the number of spins needed for a plus-or-minus 1% interval computed from the table's exact per-spin variance rather than from a sample.

## 4. Results

| Table | Spins | Coverage | Coverage, exact variance | Mean width | Zero width | Lower bound < 0 |
|---|---|---|---|---|---|---|
| T1 flat | 1,000 | 0.946 | 0.945 | 0.088 | 0.0% | 0.0% |
| T1 flat | 10,000 | 0.952 | 0.952 | 0.028 | 0.0% | 0.0% |
| T1 flat | 100,000 | 0.950 | 0.950 | 0.009 | 0.0% | 0.0% |
| T1 flat | 200,000 | 0.947 | 0.947 | 0.006 | 0.0% | 0.0% |
| T2 repo | 1,000 | 0.942 | 0.950 | 0.273 | 0.0% | 0.0% |
| T2 repo | 10,000 | 0.950 | 0.951 | 0.087 | 0.0% | 0.0% |
| T2 repo | 100,000 | 0.951 | 0.952 | 0.027 | 0.0% | 0.0% |
| T2 repo | 200,000 | 0.942 | 0.942 | 0.019 | 0.0% | 0.0% |
| T3 rare100 | 1,000 | 0.628 | 0.939 | 0.316 | 0.0% | 14.4% |
| T3 rare100 | 10,000 | 0.929 | 0.960 | 0.123 | 0.0% | 0.0% |
| T3 rare100 | 100,000 | 0.951 | 0.951 | 0.039 | 0.0% | 0.0% |
| T3 rare100 | 200,000 | 0.943 | 0.946 | 0.028 | 0.0% | 0.0% |
| T4 rare5000 | 1,000 | 0.093 | 0.907 | 1.878 | 90.4% | 9.3% |
| T4 rare5000 | 10,000 | 0.649 | 0.923 | 1.542 | 36.7% | 63.3% |
| T4 rare5000 | 100,000 | 0.927 | 0.964 | 0.612 | 0.0% | 1.0% |
| T4 rare5000 | 200,000 | 0.956 | 0.950 | 0.435 | 0.0% | 0.0% |

| Table | Spins | Replications of his code | Coverage | Mean width |
|---|---|---|---|---|
| T2 repo | 1,000 | 1,000 | 0.946 | 0.274 |
| T2 repo | 10,000 | 200 | 0.960 | 0.087 |
| T2 repo | 100,000 | 30 | 0.967 | 0.027 |
| T4 rare5000 | 1,000 | 1,000 | 0.103 | 2.081 |
| T4 rare5000 | 10,000 | 200 | 0.625 | 1.509 |
| T4 rare5000 | 100,000 | 30 | 1.000 | 0.609 |

Read as a designer would read it:

- For the low-skew tables the interval behaves as advertised. T1 covers 0.946 to 0.952 across every trial count. The README table covers 0.942 to 0.951.
- For tables with a rare large payout it fails, and it fails in the direction that matters: it undercovers. T3, where 1 spin in 1,000 pays 100x, covers 62.8% of the time at 1,000 spins instead of 95%. T4, where 1 spin in 10,000 pays 5,000x, covers 9.3% of the time at 1,000 spins.
- The failure does not vanish quickly. T4 still covers 64.9% at 10,000 spins and 92.7% at 100,000, reaching nominal coverage around 200,000 spins, which is the service's own `MAX_TRIALS`.
- The mechanism is visible in the zero-width column. When no jackpot lands, every observed payout is zero, the sample standard deviation is zero, and the interval collapses to a point at RTP 0. In T4 at 1,000 spins that happened in 90.4% of replications. The tool reports its tightest interval precisely when the sample carries no information about the jackpot.
- At 10,000 spins on T4, 63.3% of intervals had a lower bound below zero and 36.7% had zero width.

One cell separates the interval from the estimator. The simulated RTP itself was unbiased in every cell: T2 returned 0.8296 to 0.8301 against an analytic 0.830, T4 returned 0.497 to 0.503 against 0.500. What is wrong is the stated precision, not the estimate.

## 5. Why it fails, and what a fix would have to do

A normal-approximation interval assumes the sample mean is close to normal, which requires the payouts that dominate the variance to appear many times in the sample. In T4, 1,000 spins expect 0.1 jackpots, so the sample mean is a mixture that is zero 90% of the time and about 5,000/n the rest of the time. That distribution is not normal, and its sample standard deviation is usually zero. The interval is then not a conservative approximation of the truth. It is a confident statement about a quantity the sample never observed.

From the data, the condition for the interval to be honest is roughly that the rarest paid symbol is expected at least about twenty times: T4 at 200,000 spins expects 20 jackpots and covers 95.6%; at 100,000 it expects 10 and covers 92.7%; at 10,000 it expects 1 and covers 64.9%. Below a handful of expected hits the interval means nothing.

Two fixes are cheap enough to measure, and were measured.

**Use the table's exact per-spin variance instead of the sample standard deviation.** A payout table's variance is closed-form, so the interval half-width can be computed without the sample at all. That cannot collapse to zero. In the worst cell, T4 at 1,000 spins, coverage rises from 9.3% to 90.7% and zero-width intervals disappear. It is one line of code and strictly better than what is there.

**State the condition, and test it.** A coverage test that runs a few hundred seeds and asserts coverage above 90% on a low-skew table, plus a test asserting the interval is never zero-width, would have caught this.

Neither fix makes the normal interval valid in the rare-jackpot regime. With the exact variance, T4 at 10,000 spins still covers only 92.3%, because the shape of the sampling distribution is wrong, not just its width. A correct interval there needs the distribution of the payout sum, for example binomial or Poisson quantiles on the count of the rare payout. That is a design change, not a patch.

The practical number a designer needs is the last column of the first table: spins required for a plus-or-minus 1% interval from the exact variance. T1 needs about 19,000 spins. The README's own table needs about 273,000, which is above the service's 200,000-trial cap, so the API as configured cannot state that table's RTP to 1%. T3 needs about 9.8 million spins and T4 about 384 million, which is the honest reason a jackpot-heavy table cannot be validated by simulation at the trial counts this tool allows.

## 6. What was fixed, and what was not

Nothing in the repository was changed. The clone was read and run, and this environment has no write access to the repository. Two changes are prepared as a patch and not applied:

1. Compute the interval from the table's exact per-spin variance instead of the sample standard deviation. Measured effect: 9.3% to 90.7% in the worst cell on the surrogate (0.897 over 1,000 direct replications of the patched code), and no zero-width intervals anywhere.
2. Add two tests: a coverage test over 200 seeds on T1 asserting coverage of at least 0.90, and a test asserting that no returned interval has zero width. The coverage test passes on the unpatched code, as it should for a low-skew table; the zero-width test fails on the unpatched code in 47 of 50 seeds, so it is the one that catches this. Both pass with the patch applied, and the suite is 10 tests.

The README sentence quoted in section 1 should be rewritten. It currently reads as a general claim about the tool. The measurements support it for low-skew tables at any trial count, and for skewed tables only above roughly twenty expected hits of the rarest paid symbol.

Not fixed, and named as a limit: the normal approximation itself. The endpoint will keep returning a normal interval for tables where it is invalid, and that interval can still have a lower bound below zero at moderate trial counts (63.3% of T4 runs at 10,000 spins).

## 7. What this note does not claim

- It does not claim the analytic RTP is wrong. It is exact arithmetic, it matches the closed form to 1e-4 in the repository's own test, and it is the reference the intervals were scored against.
- It does not claim the simulated RTP is biased. The point estimates matched the analytic value in every cell.
- It does not claim a coding error. The interval is the textbook z-interval, correctly implemented, including the division by spin cost, which was checked separately at a cost of 2 and covers 94.8% on the README table.
- It does not claim to have tested the front end, the `/api/tune` endpoint beyond one target (0.94, reached exactly), the Vercel deployment, or any other repository.
- It does not claim the tool is useless. It claims that its interval is not a 95% interval for the case its own README points at, a table with a rare large payout, and that the sentence presenting the interval as the shipping check overstates what it establishes.
- Four synthetic tables, one machine. The results are a property of the estimator, not of particular seeds, but no other tables were tested.

## 8. Reproducing

```
git clone https://github.com/ankushsingh21123-blip/balancesim
pip install flask pytest numpy
python -m pytest -q                 # 8 passed
python coverage.py                  # the grid in section 4, 21 s on one core
```

The harness imports `app.simulate` and `app.analytic` from the clone and computes the interval exactly as the service does. Surrogate seeds are the trial count of each cell; seeds for the direct runs start at 1000. Table definitions are in the harness and restated in the first table of section 2.

## 9. AI-assistance disclosure

This note was researched, executed and written by an AI assistant (Instinct) working in Ankush Singh's environment on 12 December 2026. Every number in it comes from running the repository's own code, plus the disclosed multinomial surrogate, on the machine that wrote the note. The repository was not modified, the patch in section 6 was not applied, and the coverage figures are replications actually run, not estimates from a formula. The author line carries his name because the repository is his and the audit is of his own work. It should be read as a self-audit published in the open, not as independent third-party validation.

No institutional affiliation is claimed. The work used no funding and no external data: all four tables are synthetic.
