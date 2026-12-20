"""Deterministic simulation campaign for dependence-aware block coverage diagnostics."""
from __future__ import annotations

import json
import random
import statistics
import sys
from pathlib import Path
from typing import Callable

from .coverage_audit import (
    CoverageAuditPolicy, audit_coverage_sequence,
    moving_block_bootstrap_interval, newey_west_mean_interval, wilson_interval,
)


def markov_bernoulli(n: int, stationary_p: float, rho: float, rng: random.Random) -> list[int]:
    """Generate a stationary two-state Markov chain with mean p and lag-1 corr rho."""
    if n < 1 or not 0.0 < stationary_p < 1.0 or not 0.0 <= rho < 1.0:
        raise ValueError("invalid Markov parameters")
    p01 = stationary_p * (1.0 - rho)
    p11 = stationary_p + rho * (1.0 - stationary_p)
    seq = [int(rng.random() < stationary_p)]
    for _ in range(1, n):
        transition = p11 if seq[-1] else p01
        seq.append(int(rng.random() < transition))
    return seq


def iid_bernoulli(n: int, p: float, rng: random.Random) -> list[int]:
    return [int(rng.random() < p) for _ in range(n)]


def coverage_summary(successes: int, trials: int, confidence: float) -> dict[str, object]:
    if trials == 0:
        return {"successes": successes, "trials": 0, "rate": None, "wilson_interval": None}
    low, high = wilson_interval(successes, trials, confidence)
    return {"successes": successes, "trials": trials, "rate": successes / trials, "wilson_interval": [low, high]}


def summarize(values: list[float]) -> dict[str, float]:
    return {"mean": statistics.fmean(values), "median": statistics.median(values), "min": min(values), "max": max(values)}


def evaluate_process(
    name: str, true_mean: float, generator: Callable[[random.Random], list[int]], *,
    trials: int, n: int, confidence: float, block_lengths: tuple[int, ...],
    bootstrap_replicates: int, seed: int, hac_max_lag: int,
) -> dict[str, object]:
    rng = random.Random(seed)
    iid_hits = 0
    iid_widths: list[float] = []
    hac_hits = 0
    hac_available = 0
    hac_widths: list[float] = []
    ess_values: list[float] = []
    mbb_hits = {length: 0 for length in block_lengths}
    mbb_widths = {length: [] for length in block_lengths}
    split_triggers = 0
    lag1_values: list[float] = []
    empirical_means: list[float] = []

    for trial in range(trials):
        seq = generator(rng)
        empirical_means.append(sum(seq) / n)
        lo, hi = wilson_interval(sum(seq), n, confidence)
        iid_hits += int(lo <= true_mean <= hi)
        iid_widths.append(hi - lo)
        policy = CoverageAuditPolicy(
            target_coverage=true_mean, confidence=confidence, hac_max_lag=hac_max_lag,
            bootstrap_block_lengths=block_lengths, bootstrap_replicates=bootstrap_replicates,
            seed=seed + trial * 1009, min_segment_size=max(20, n // 10),
            split_screen_threshold=3.5, min_effective_sample_size=30.0,
        )
        receipt = audit_coverage_sequence(seq, policy)
        split_triggers += int(receipt["split_screen"]["triggered"])
        acf = receipt["autocorrelation_descriptive_only"]
        if len(acf) > 1 and acf[1] is not None:
            lag1_values.append(float(acf[1]))
        hac = newey_west_mean_interval(seq, hac_max_lag, confidence)
        ess = hac["effective_sample_size_diagnostic"]
        if ess is not None:
            ess_values.append(float(ess))
        if hac["lower"] is not None and hac["upper"] is not None and ess is not None and ess >= 30.0:
            hac_available += 1
            hac_hits += int(hac["lower"] <= true_mean <= hac["upper"])
            hac_widths.append(float(hac["upper"] - hac["lower"]))
        for length in block_lengths:
            ci = moving_block_bootstrap_interval(
                seq, length, replicates=bootstrap_replicates, confidence=confidence,
                seed=seed + trial * 1_000_003 + length * 104_729,
            )
            mbb_hits[length] += int(ci["lower"] <= true_mean <= ci["upper"])
            mbb_widths[length].append(ci["upper"] - ci["lower"])

    return {
        "process": name, "true_mean_block_coverage": true_mean, "trials": trials,
        "blocks_per_trial": n, "confidence": confidence,
        "iid_wilson_reference": {
            "interval_coverage": coverage_summary(iid_hits, trials, confidence),
            "average_width": statistics.fmean(iid_widths),
        },
        "hac_bartlett_asymptotic": {
            "available_fraction": hac_available / trials,
            "interval_coverage_when_available": coverage_summary(hac_hits, hac_available, confidence) if hac_available else None,
            "average_width_when_available": statistics.fmean(hac_widths) if hac_widths else None,
            "effective_sample_size_diagnostic": summarize(ess_values) if ess_values else None,
        },
        "moving_block_bootstrap": {
            str(length): {
                "interval_coverage": coverage_summary(mbb_hits[length], trials, confidence),
                "average_width": statistics.fmean(mbb_widths[length]),
            } for length in block_lengths
        },
        "split_screen_trigger_rate": coverage_summary(split_triggers, trials, confidence),
        "mean_lag1_autocorrelation_diagnostic": statistics.fmean(lag1_values) if lag1_values else None,
        "empirical_sample_mean_distribution": summarize(empirical_means),
        "interpretation": (
            "Stationary processes are compared to their stationary mean. The change-point process is compared "
            "only to the full-window mean; this does not establish regime-conditional coverage. "
            "Results are Monte Carlo diagnostics, not theorem guarantees."
        ),
    }


def main() -> int:
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("reports/dependence-coverage-campaign.json")
    trials, n, confidence = 80, 500, 0.95
    lengths = (1, 10, 30, 60, 100)
    bootstrap_replicates, seed, hac_lag = 199, 20261220, 75
    scenarios = [
        evaluate_process(
            "iid_bernoulli_p0_90", 0.90, lambda rng: iid_bernoulli(n, 0.90, rng),
            trials=trials, n=n, confidence=confidence, block_lengths=lengths,
            bootstrap_replicates=bootstrap_replicates, seed=seed + 1, hac_max_lag=hac_lag,
        )
    ]
    for rho in (0.60, 0.85):
        scenarios.append(evaluate_process(
            f"stationary_markov_p0_90_rho_{rho:.2f}", 0.90,
            lambda rng, rho=rho: markov_bernoulli(n, 0.90, rho, rng),
            trials=trials, n=n, confidence=confidence, block_lengths=lengths,
            bootstrap_replicates=bootstrap_replicates, seed=seed + int(rho * 1000), hac_max_lag=hac_lag,
        ))
    def change_point(rng: random.Random) -> list[int]:
        return iid_bernoulli(n // 2, 0.98, rng) + iid_bernoulli(n - n // 2, 0.78, rng)
    scenarios.append(evaluate_process(
        "iid_with_midpoint_rate_shift_0_98_to_0_78", 0.88, change_point,
        trials=trials, n=n, confidence=confidence, block_lengths=lengths,
        bootstrap_replicates=bootstrap_replicates, seed=seed + 4, hac_max_lag=hac_lag,
    ))
    result = {
        "profile": "sol-atlas-dependence-aware-coverage-campaign-v0.1",
        "seed": seed, "trials_per_scenario": trials, "blocks_per_trial": n,
        "confidence": confidence, "predeclared_block_lengths": list(lengths),
        "bootstrap_replicates": bootstrap_replicates, "hac_max_lag": hac_lag,
        "scenarios": scenarios,
        "claim_boundary": [
            "Seeded synthetic benchmark; not real sensor or field validation.",
            "HAC intervals are asymptotic and reported only when variance is estimable and diagnostic ESS >= 30.",
            "Moving-block bootstrap requires stationarity or sufficiently stable local structure; the change-point row is a stress test, not a validity claim.",
            "The split screen is not multiplicity-calibrated and is not a p-value.",
            "No result proves independence, stationarity, exchangeability, or physical truth.",
        ],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(out_path),
        "scenarios": [{
            "process": s["process"],
            "iid_coverage": s["iid_wilson_reference"]["interval_coverage"],
            "hac_available": s["hac_bartlett_asymptotic"]["available_fraction"],
            "hac_coverage": s["hac_bartlett_asymptotic"]["interval_coverage_when_available"],
            "mbb": s["moving_block_bootstrap"],
            "split_screen": s["split_screen_trigger_rate"],
        } for s in scenarios]
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
