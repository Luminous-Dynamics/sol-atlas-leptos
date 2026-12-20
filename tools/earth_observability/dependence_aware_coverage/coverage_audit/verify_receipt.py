"""Digest/input binding checker; it does not validate statistical assumptions."""
from __future__ import annotations

import hashlib
import json
from typing import Iterable, Sequence


class ReceiptVerificationError(ValueError):
    pass


def _digest(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def verify_receipt_integrity(
    receipt: dict[str, object],
    sequence: Iterable[int | bool],
    *,
    block_ids: Sequence[str] | None = None,
) -> dict[str, object]:
    """Check content binding and counts only; unkeyed digests do not authenticate producers."""
    values = list(sequence)
    normalized: list[int] = []
    for index, item in enumerate(values):
        if isinstance(item, bool):
            normalized.append(int(item))
        elif isinstance(item, int) and item in (0, 1):
            normalized.append(item)
        else:
            raise ReceiptVerificationError(f"sequence[{index}] is not binary")
    if len(normalized) < 3:
        raise ReceiptVerificationError("at least three ordered blocks are required")
    if receipt.get("profile") != "sol-atlas-dependent-coverage-audit-v0.1":
        raise ReceiptVerificationError("unsupported receipt profile")
    policy = receipt.get("policy")
    if not isinstance(policy, dict):
        raise ReceiptVerificationError("receipt policy is missing")
    if receipt.get("policy_digest") != _digest(policy):
        raise ReceiptVerificationError("policy digest mismatch")
    if (
        receipt.get("target_coverage") != policy.get("target_coverage")
        or receipt.get("confidence") != policy.get("confidence")
        or receipt.get("minimum_effective_sample_size") != policy.get("min_effective_sample_size")
    ):
        raise ReceiptVerificationError("top-level settings disagree with pinned policy")
    if receipt.get("sequence_digest") != _digest(normalized):
        raise ReceiptVerificationError("sequence digest mismatch")
    if block_ids is not None:
        if any(not isinstance(x, str) or not x for x in block_ids) or len(set(block_ids)) != len(block_ids):
            raise ReceiptVerificationError("block IDs must be unique non-empty strings")
    expected_ids = _digest(list(block_ids)) if block_ids is not None else None
    if receipt.get("block_ids_digest") != expected_ids:
        raise ReceiptVerificationError("block ID order digest mismatch")
    if receipt.get("n_blocks") != len(normalized) or receipt.get("successes") != sum(normalized):
        raise ReceiptVerificationError("block/success counts mismatch")
    if receipt.get("empirical_block_coverage") != sum(normalized) / len(normalized):
        raise ReceiptVerificationError("empirical coverage mismatch")
    if receipt.get("statistical_independence_established") is not False:
        raise ReceiptVerificationError("receipt must explicitly leave independence unestablished")
    unsigned = dict(receipt)
    declared = unsigned.pop("receipt_digest", None)
    if not isinstance(declared, str) or declared != _digest(unsigned):
        raise ReceiptVerificationError("receipt digest mismatch")
    return {
        "status": "INTEGRITY_AND_INPUT_BINDING_VERIFIED_ONLY",
        "statistical_validity": "NOT_VERIFIED",
        "physical_truth": "NOT_VERIFIED",
        "statistical_independence_established": False,
        "receipt_digest": declared,
    }
