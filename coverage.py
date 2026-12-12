"""Empirical coverage study of BalanceSim's nominal 95% RTP interval.

Uses app.simulate() unmodified from github.com/ankushsingh21123-blip/balancesim
for a verification subset, and an exact multinomial surrogate for the large grid.
"""
import json
import math
import random
import time

import numpy as np

import app

Z = 1.96

TABLES = {
    # near-uniform, low skew: payouts 0..2, weights equal
    "T1 flat": [("Zero", 20, 0.0), ("A", 20, 0.5), ("B", 20, 1.0), ("C", 20, 1.5), ("D", 20, 2.0)],
    # the table in the repo's own README and test suite
    "T2 repo": [("Cherry", 45, 0.0), ("Lemon", 25, 0.2), ("Bell", 18, 1.0), ("Seven", 10, 3.0), ("Jackpot", 2, 15.0)],
    # rare 100x, 1 in 1000 spins
    "T3 rare100": [("Blank", 9000, 0.0), ("Small", 990, 1.0), ("Big", 10, 100.0)],
    # very rare 5000x, 1 in 10000 spins
    "T4 rare5000": [("Blank", 9999, 0.0), ("Jackpot", 1, 5000.0)],
}


def as_symbols(t):
    return [{"name": n, "weight": float(w), "payout": float(p)} for n, w, p in t]


def exact(syms, cost):
    W = sum(s["weight"] for s in syms)
    probs = np.array([s["weight"] / W for s in syms])
    pay = np.array([s["payout"] for s in syms])
    mean = float((probs * pay).sum())
    var = float((probs * pay * pay).sum() - mean * mean)
    return probs, pay, mean / cost, math.sqrt(var) / cost


def his_reps(syms, cost, trials, reps):
    """Run the repo's own simulate() reps times; return coverage stats."""
    _, _, true_rtp, true_sd = exact(syms, cost)
    cover = 0
    widths = []
    below_zero = 0
    t0 = time.time()
    for r in range(reps):
        out = app.simulate(syms, cost, trials, 1000 + r)
        lo, hi = out["rtp_ci95"]
        widths.append(hi - lo)
        if lo <= true_rtp <= hi:
            cover += 1
        if lo < 0:
            below_zero += 1
    return {
        "reps": reps, "coverage": cover / reps,
        "mean_width": sum(widths) / len(widths),
        "frac_lo_below_zero": below_zero / reps,
        "seconds": round(time.time() - t0, 1),
    }


def surrogate(probs, pay, cost, trials, reps, seed=0):
    rng = np.random.default_rng(seed)
    counts = rng.multinomial(trials, probs, size=reps)
    means = (counts @ pay) / trials
    sq = (counts @ (pay * pay)) / trials
    var = np.maximum(sq - means * means, 0.0)
    half = Z * np.sqrt(var / trials)
    lo = (means - half) / cost
    hi = (means + half) / cost
    true_rtp = float((probs * pay).sum()) / cost
    true_sd = math.sqrt(float((probs * pay * pay).sum() - (probs * pay).sum() ** 2)) / cost
    half_exact = Z * true_sd / math.sqrt(trials)
    cover = float(((lo <= true_rtp) & (true_rtp <= hi)).mean())
    cover_exact = float(((means - half_exact <= true_rtp) & (true_rtp <= means + half_exact)).mean())
    return {
        "trials": trials, "reps": reps,
        "coverage_sample_sd": cover,
        "coverage_exact_sd": cover_exact,
        "mean_width": float((hi - lo).mean()),
        "mean_width_exact_sd": 2 * half_exact,
        "frac_lo_below_zero": float((lo < 0).mean()),
        "mean_est": float(means.mean()) / cost,
        "true_rtp": true_rtp,
    }


def needed_trials(probs, pay, cost, rel=0.01):
    true_rtp = float((probs * pay).sum()) / cost
    sd = math.sqrt(float((probs * pay * pay).sum() - (probs * pay).sum() ** 2)) / cost
    return math.ceil((Z * sd / (rel * true_rtp)) ** 2)


if __name__ == "__main__":
    report = {"his_code": {}, "grid": {}, "needed_trials_1pct": {}}
    # 1. verification subset with the repo's own simulate()
    for name in ("T2 repo", "T4 rare5000"):
        syms = as_symbols(TABLES[name])
        report["his_code"][name] = []
        for trials, reps in ((1000, 1000), (10000, 200), (100000, 30)):
            r = his_reps(syms, 1.0, trials, reps)
            r["trials"] = trials
            report["his_code"][name].append(r)
            print(name, r, flush=True)
    # 2. large grid on the exact multinomial surrogate
    for name, t in TABLES.items():
        syms = as_symbols(t)
        probs, pay, true_rtp, true_sd = exact(syms, 1.0)
        report["grid"][name] = []
        for trials in (1000, 10000, 100000, 200000):
            r = surrogate(probs, pay, 1.0, trials, 5000, seed=trials)
            report["grid"][name].append(r)
            print(name, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
        report["needed_trials_1pct"][name] = needed_trials(probs, pay, 1.0)
    # 3. cost != 1 sanity: interval scales with cost
    syms = as_symbols(TABLES["T2 repo"])
    probs, pay, true_rtp, true_sd = exact(syms, 2.0)
    report["cost2"] = surrogate(probs, pay, 2.0, 20000, 5000, seed=7)
    print("cost2", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in report["cost2"].items()}, flush=True)
    with open("/tmp/audit/coverage.json", "w") as f:
        json.dump(report, f, indent=1)
    print("saved /tmp/audit/coverage.json")
