"""Dependence-aware diagnostics for ordered block-coverage sequences.

Research reference only. This is not a conformal validity theorem, independence
test, stationarity certificate, or safety-integrity monitor.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import math
import random
from statistics import NormalDist
from typing import Iterable, Sequence


class CoverageAuditError(ValueError):
    """Invalid input or unsupported inference request."""


def _canonical_digest(value: object) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _validate_binary_sequence(values: Iterable[int | bool]) -> list[int]:
    seq = list(values)
    if not seq:
        raise CoverageAuditError("coverage sequence must not be empty")
    out: list[int] = []
    for index, value in enumerate(seq):
        if isinstance(value, bool):
            out.append(int(value))
        elif isinstance(value, int) and value in (0, 1):
            out.append(value)
        else:
            raise CoverageAuditError(f"coverage[{index}] must be bool or integer 0/1")
    return out


def _quantile(sorted_values: Sequence[float], probability: float) -> float:
    if not sorted_values or not 0.0 <= probability <= 1.0:
        raise CoverageAuditError("invalid quantile input")
    position = probability * (len(sorted_values) - 1)
    low, high = math.floor(position), math.ceil(position)
    if low == high:
        return float(sorted_values[low])
    weight = position - low
    return float(sorted_values[low] * (1.0 - weight) + sorted_values[high] * weight)


def wilson_interval(successes: int, trials: int, confidence: float = 0.95) -> tuple[float, float]:
    """IID-reference Wilson interval; not dependence-robust."""
    if trials <= 0 or not 0 <= successes <= trials or not 0.0 < confidence < 1.0:
        raise CoverageAuditError("invalid Wilson counts or confidence")
    z = NormalDist().inv_cdf(0.5 + confidence / 2.0)
    p = successes / trials
    z2 = z * z
    den = 1.0 + z2 / trials
    center = (p + z2 / (2.0 * trials)) / den
    half = z * math.sqrt(p * (1.0 - p) / trials + z2 / (4.0 * trials * trials)) / den
    return max(0.0, center - half), min(1.0, center + half)


def autocorrelations(sequence: Sequence[int], max_lag: int) -> list[float | None]:
    """Biased-denominator sample ACF; descriptive only, not an independence test."""
    sequence = _validate_binary_sequence(sequence)
    n = len(sequence)
    if not 0 <= max_lag < n:
        raise CoverageAuditError("max_lag must be in [0, n-1]")
    mean = sum(sequence) / n
    centered = [x - mean for x in sequence]
    denom = sum(x * x for x in centered)
    if denom == 0.0:
        return [1.0] + [None] * max_lag
    return [1.0] + [
        sum(centered[i] * centered[i - lag] for i in range(lag, n)) / denom
        for lag in range(1, max_lag + 1)
    ]


def newey_west_mean_interval(
    sequence: Sequence[int], max_lag: int, confidence: float = 0.95
) -> dict[str, float | int | bool | None]:
    """Bartlett-kernel HAC interval; asymptotic and assumption-dependent."""
    sequence = _validate_binary_sequence(sequence)
    n = len(sequence)
    if n < 2 or not 0 <= max_lag < n or not 0.0 < confidence < 1.0:
        raise CoverageAuditError("invalid HAC sample size, lag or confidence")
    mean = sum(sequence) / n
    centered = [float(x) - mean for x in sequence]
    gamma0 = sum(x * x for x in centered) / n
    lrv = gamma0
    for lag in range(1, max_lag + 1):
        gamma = sum(centered[i] * centered[i - lag] for i in range(lag, n)) / n
        lrv += 2.0 * (1.0 - lag / (max_lag + 1.0)) * gamma
    if lrv < -1e-12:
        raise CoverageAuditError("estimated long-run variance is materially negative")
    lrv = max(0.0, lrv)
    degenerate = gamma0 == 0.0 or lrv == 0.0
    if degenerate:
        se = lower = upper = ess = None
    else:
        se = math.sqrt(lrv / n)
        z = NormalDist().inv_cdf(0.5 + confidence / 2.0)
        lower, upper = max(0.0, mean - z * se), min(1.0, mean + z * se)
        ess = min(float(n), max(1.0, n * gamma0 / lrv))
    return {
        "n": n, "mean": mean, "gamma0": gamma0, "long_run_variance": lrv,
        "variance_degenerate": degenerate, "standard_error": se,
        "lower": lower, "upper": upper,
        "effective_sample_size_diagnostic": ess, "max_lag": max_lag,
    }


def moving_block_bootstrap_interval(
    sequence: Sequence[int], block_length: int, replicates: int = 999,
    confidence: float = 0.95, seed: int = 0,
) -> dict[str, float | int]:
    """Circular moving-block-bootstrap percentile interval; approximate only."""
    sequence = _validate_binary_sequence(sequence)
    n = len(sequence)
    if not 1 <= block_length <= n or replicates < 50 or not 0.0 < confidence < 1.0:
        raise CoverageAuditError("invalid block length, replicate count or confidence")
    rng = random.Random(seed)
    blocks_needed = math.ceil(n / block_length)
    extended = list(sequence) + list(sequence[:max(0, block_length - 1)])
    prefix = [0]
    for value in extended:
        prefix.append(prefix[-1] + value)
    means: list[float] = []
    for _ in range(replicates):
        total, remaining = 0, n
        for _block in range(blocks_needed):
            start = rng.randrange(n)
            take = min(block_length, remaining)
            total += prefix[start + take] - prefix[start]
            remaining -= take
            if remaining == 0:
                break
        means.append(total / n)
    means.sort()
    alpha = 1.0 - confidence
    return {
        "block_length": block_length, "replicates": replicates, "seed": seed,
        "mean": sum(sequence) / n,
        "lower": _quantile(means, alpha / 2.0),
        "upper": _quantile(means, 1.0 - alpha / 2.0),
        "median_bootstrap_mean": _quantile(means, 0.5),
    }


def max_split_gap(sequence: Sequence[int], min_segment_size: int = 20) -> dict[str, float | int | None]:
    """Two-segment screening statistic; not a p-value or calibrated change-point test."""
    sequence = _validate_binary_sequence(sequence)
    n = len(sequence)
    if min_segment_size < 2:
        raise CoverageAuditError("min_segment_size must be >= 2")
    if n < 2 * min_segment_size:
        return {
            "max_standardized_gap": None, "split_index": None,
            "absolute_rate_gap": None, "overall_rate": sum(sequence) / n,
        }
    prefix = [0]
    for value in sequence:
        prefix.append(prefix[-1] + value)
    total = prefix[-1]
    pooled = total / n
    best_z, best_split, best_gap = -1.0, None, 0.0
    for split in range(min_segment_size, n - min_segment_size + 1):
        left_n, right_n = split, n - split
        left_rate = prefix[split] / left_n
        right_rate = (total - prefix[split]) / right_n
        gap = abs(left_rate - right_rate)
        variance = pooled * (1.0 - pooled) * (1.0 / left_n + 1.0 / right_n)
        z = gap / math.sqrt(variance) if variance > 0.0 else (0.0 if gap == 0.0 else math.inf)
        if z > best_z:
            best_z, best_split, best_gap = z, split, gap
    return {
        "max_standardized_gap": best_z, "split_index": best_split,
        "absolute_rate_gap": best_gap, "overall_rate": pooled,
    }


@dataclass(frozen=True)
class CoverageAuditPolicy:
    target_coverage: float = 0.95
    confidence: float = 0.95
    hac_max_lag: int = 20
    bootstrap_block_lengths: tuple[int, ...] = (1, 5, 10, 20)
    bootstrap_replicates: int = 999
    seed: int = 20261220
    min_segment_size: int = 20
    split_screen_threshold: float = 3.5
    min_effective_sample_size: float = 30.0
    lineage_status: str = "not_supplied"
    lineage_receipt_digest: str | None = None

    def validate(self, n: int) -> None:
        if not 0.0 < self.target_coverage < 1.0 or not 0.0 < self.confidence < 1.0:
            raise CoverageAuditError("target_coverage and confidence must be in (0,1)")
        if not 0 <= self.hac_max_lag < n:
            raise CoverageAuditError("hac_max_lag must be in [0,n-1]")
        if not self.bootstrap_block_lengths or any(
            isinstance(x, bool) or not isinstance(x, int) or not 1 <= x <= n
            for x in self.bootstrap_block_lengths
        ):
            raise CoverageAuditError("bootstrap block lengths must be unique integers in [1,n]")
        if len(set(self.bootstrap_block_lengths)) != len(self.bootstrap_block_lengths):
            raise CoverageAuditError("bootstrap block lengths must be unique")
        if self.bootstrap_replicates < 50:
            raise CoverageAuditError("at least 50 bootstrap replicates are required")
        if self.min_segment_size < 2 or not math.isfinite(self.split_screen_threshold) or self.split_screen_threshold <= 0:
            raise CoverageAuditError("invalid split-screen policy")
        if not math.isfinite(self.min_effective_sample_size) or self.min_effective_sample_size < 1:
            raise CoverageAuditError("minimum effective sample size must be finite and >= 1")
        if self.lineage_status not in {"not_supplied", "complete_for_declared_scope", "incomplete", "unknown"}:
            raise CoverageAuditError("unsupported lineage status")
        digest = self.lineage_receipt_digest
        if digest is not None and (
            len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest)
        ):
            raise CoverageAuditError("lineage receipt must be lowercase SHA-256 hex")


def audit_coverage_sequence(
    values: Iterable[int | bool],
    policy: CoverageAuditPolicy = CoverageAuditPolicy(),
    *, block_ids: Sequence[str] | None = None,
) -> dict[str, object]:
    """Build a reproducible diagnostic receipt for ordered block outcomes."""
    sequence = _validate_binary_sequence(values)
    n = len(sequence)
    if n < 3:
        raise CoverageAuditError("at least three ordered blocks are required")
    policy.validate(n)
    if block_ids is not None:
        if len(block_ids) != n or any(not isinstance(x, str) or not x for x in block_ids):
            raise CoverageAuditError("block IDs must be non-empty and match sequence length")
        if len(set(block_ids)) != n:
            raise CoverageAuditError("block IDs must be unique")

    successes = sum(sequence)
    iid_low, iid_high = wilson_interval(successes, n, policy.confidence)
    hac = newey_west_mean_interval(sequence, min(policy.hac_max_lag, n - 1), policy.confidence)
    acf = autocorrelations(sequence, min(policy.hac_max_lag, n - 1))
    bootstrap = [
        moving_block_bootstrap_interval(
            sequence, length, policy.bootstrap_replicates, policy.confidence,
            policy.seed + 104729 * length,
        )
        for length in policy.bootstrap_block_lengths
    ]
    under = [item["upper"] < policy.target_coverage for item in bootstrap]
    adequate = [item["lower"] >= policy.target_coverage for item in bootstrap]
    hac_available = hac["lower"] is not None and hac["upper"] is not None
    ess = hac["effective_sample_size_diagnostic"]
    ess_ok = ess is not None and ess >= policy.min_effective_sample_size
    if all(under) and hac_available and ess_ok and hac["upper"] < policy.target_coverage:
        disposition = "UNDERCOVERAGE_SIGNAL_ACROSS_TESTED_BLOCK_LENGTHS"
    elif all(adequate) and hac_available and ess_ok and hac["lower"] >= policy.target_coverage:
        disposition = "NO_UNDERCOVERAGE_SIGNAL_ACROSS_TESTED_BLOCK_LENGTHS"
    elif any(under) and not all(under):
        disposition = "BLOCK_LENGTH_SENSITIVE"
    elif not hac_available or not ess_ok:
        disposition = "INCONCLUSIVE_HAC_VARIANCE_OR_EFFECTIVE_SAMPLE_SIZE_INADEQUATE"
    else:
        disposition = "INCONCLUSIVE"

    split = max_split_gap(sequence, policy.min_segment_size)
    triggered = (
        split["max_standardized_gap"] is not None
        and split["max_standardized_gap"] >= policy.split_screen_threshold
    )
    if policy.lineage_status in {"incomplete", "unknown"}:
        lineage = "LINEAGE_INDETERMINATE"
    elif policy.lineage_status == "complete_for_declared_scope":
        lineage = "DECLARED_LINEAGE_SCOPE_COMPLETE_NOT_STATISTICAL_INDEPENDENCE"
    else:
        lineage = "LINEAGE_NOT_SUPPLIED"

    receipt: dict[str, object] = {
        "profile": "sol-atlas-dependent-coverage-audit-v0.1",
        "n_blocks": n, "successes": successes,
        "empirical_block_coverage": successes / n,
        "target_coverage": policy.target_coverage,
        "confidence": policy.confidence,
        "minimum_effective_sample_size": policy.min_effective_sample_size,
        "iid_wilson_reference": {"lower": iid_low, "upper": iid_high},
        "hac_bartlett_diagnostic": hac,
        "autocorrelation_descriptive_only": acf,
        "effective_sample_size_is_diagnostic_only": True,
        "statistical_independence_established": False,
        "stationarity_established": False,
        "exchangeability_established": False,
        "moving_block_bootstrap": bootstrap,
        "block_length_disposition": disposition,
        "split_screen": {
            **split, "threshold": policy.split_screen_threshold,
            "triggered": triggered,
            "interpretation": "SCREENING_ONLY_NOT_A_P_VALUE_OR_STATIONARITY_TEST",
        },
        "lineage_status": policy.lineage_status,
        "lineage_receipt_digest": policy.lineage_receipt_digest,
        "lineage_interpretation": lineage,
        "block_ids_digest": _canonical_digest(list(block_ids)) if block_ids is not None else None,
        "sequence_digest": _canonical_digest(sequence),
        "policy": asdict(policy),
        "assumption_boundary": [
            "one ordered binary outcome per predeclared block",
            "HAC interval is asymptotic and requires suitable weak dependence and bandwidth conditions",
            "moving-block bootstrap is approximate and depends on stationarity or sufficiently stable local structure",
            "block-length selection is policy input and is not silently optimized on the observed answer",
            "split screen scans multiple candidate split points; threshold is not multiplicity-calibrated and is not a change-point p-value",
            "HAC normal intervals are withheld for degenerate variance and when diagnostic ESS is below the predeclared minimum",
            "no statistic proves independence, stationarity, exchangeability, or physical truth",
            "declared lineage completeness is not statistical independence",
        ],
    }
    receipt["policy_digest"] = _canonical_digest(receipt["policy"])
    receipt["receipt_digest"] = _canonical_digest(receipt)
    return receipt
