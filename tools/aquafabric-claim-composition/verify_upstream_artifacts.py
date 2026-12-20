#!/usr/bin/env python3
"""Verify upstream Git commit and blob identities pinned by the ACCC manifest."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

EXPECTED_REPOSITORY = "Luminous-Dynamics/sol-atlas-leptos"
EXPECTED_ARTIFACTS = {"hsacb", "xswc", "aiob"}
SHA1_RE = re.compile(r"^[0-9a-f]{40}$")
PULL_REF_RE = re.compile(r"^refs/pull/[1-9][0-9]*/head$")


class VerificationError(RuntimeError):
    pass


def git(repo_root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo_root), *args],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise VerificationError(f"git {' '.join(args)} failed: {detail}")
    return result.stdout.strip()


def canonical_repository(remote_url: str) -> str:
    value = remote_url.strip()
    if value.startswith("git@github.com:"):
        value = "https://github.com/" + value.split(":", 1)[1]
    value = value.removesuffix(".git").rstrip("/")
    prefix = "https://github.com/"
    if not value.startswith(prefix):
        raise VerificationError(f"origin is not the expected GitHub HTTPS/SSH repository: {remote_url}")
    return value[len(prefix):]


def validate_manifest_shape(manifest: dict[str, Any]) -> None:
    bundles = manifest.get("upstream_artifacts")
    if not isinstance(bundles, list):
        raise VerificationError("manifest.upstream_artifacts must be an array")
    artifact_ids = [bundle.get("artifact_id") for bundle in bundles]
    if len(artifact_ids) != len(set(artifact_ids)) or set(artifact_ids) != EXPECTED_ARTIFACTS:
        raise VerificationError("manifest must pin exactly one HSACB, XSWC and AIOB bundle")

    for bundle in bundles:
        if bundle.get("repository") != EXPECTED_REPOSITORY:
            raise VerificationError(f"{bundle.get('artifact_id')}: unexpected repository")
        commit_sha = bundle.get("commit_sha")
        if not isinstance(commit_sha, str) or not SHA1_RE.fullmatch(commit_sha):
            raise VerificationError(f"{bundle.get('artifact_id')}: invalid commit SHA")
        pull_request_number = bundle.get("pull_request_number")
        if not isinstance(pull_request_number, int) or pull_request_number < 1:
            raise VerificationError(f"{bundle.get('artifact_id')}: invalid pull request number")
        fetch_ref = bundle.get("fetch_ref")
        expected_fetch_ref = f"refs/pull/{pull_request_number}/head"
        if not isinstance(fetch_ref, str) or not PULL_REF_RE.fullmatch(fetch_ref) or fetch_ref != expected_fetch_ref:
            raise VerificationError(
                f"{bundle.get('artifact_id')}: fetch_ref must match PR #{pull_request_number}"
            )
        files = bundle.get("files")
        if not isinstance(files, list) or not files:
            raise VerificationError(f"{bundle.get('artifact_id')}: files must be non-empty")
        seen_paths: set[str] = set()
        for item in files:
            path = item.get("path")
            blob_sha = item.get("blob_sha")
            if not isinstance(path, str) or not path or path.startswith("/") or ".." in Path(path).parts:
                raise VerificationError(f"{bundle.get('artifact_id')}: unsafe or empty artifact path {path!r}")
            if path in seen_paths:
                raise VerificationError(f"{bundle.get('artifact_id')}: duplicate artifact path {path}")
            seen_paths.add(path)
            if not isinstance(blob_sha, str) or not SHA1_RE.fullmatch(blob_sha):
                raise VerificationError(f"{bundle.get('artifact_id')}:{path}: invalid blob SHA")


def verify_manifest(
    manifest: dict[str, Any],
    repo_root: Path,
    *,
    fetch_missing_commits: bool = True,
) -> dict[str, int]:
    validate_manifest_shape(manifest)
    root = repo_root.resolve()
    origin = git(root, "remote", "get-url", "origin")
    actual_repository = canonical_repository(origin)
    if actual_repository != EXPECTED_REPOSITORY:
        raise VerificationError(
            f"wrong origin repository: expected {EXPECTED_REPOSITORY}, got {actual_repository}"
        )

    checked_commits: set[str] = set()
    checked_blobs = 0
    for bundle in manifest["upstream_artifacts"]:
        commit_sha = bundle["commit_sha"]
        if commit_sha not in checked_commits:
            if fetch_missing_commits:
                destination = f"refs/remotes/accc/{bundle['artifact_id']}"
                git(root, "fetch", "--no-tags", "origin", f"{bundle['fetch_ref']}:{destination}")
                fetched_ref = git(root, "rev-parse", "--verify", f"{destination}^{{commit}}")
                if fetched_ref != commit_sha:
                    raise VerificationError(
                        f"{bundle['artifact_id']}: advertised ref {bundle['fetch_ref']} moved; "
                        f"manifest pins {commit_sha}, remote ref resolves to {fetched_ref}"
                    )
            resolved = git(root, "rev-parse", "--verify", f"{commit_sha}^{{commit}}")
            if resolved != commit_sha:
                raise VerificationError(f"{bundle['artifact_id']}: commit identity mismatch")
            checked_commits.add(commit_sha)

        for item in bundle["files"]:
            path = item["path"]
            try:
                actual_blob = git(root, "rev-parse", "--verify", f"{commit_sha}:{path}")
                object_type = git(root, "cat-file", "-t", f"{commit_sha}:{path}")
            except VerificationError as exc:
                raise VerificationError(
                    f"{bundle['artifact_id']}:{path}: path missing from pinned commit {commit_sha}"
                ) from exc
            if object_type != "blob":
                raise VerificationError(f"{bundle['artifact_id']}:{path}: pinned path is not a blob")
            if actual_blob != item["blob_sha"]:
                raise VerificationError(
                    f"{bundle['artifact_id']}:{path}: expected blob {item['blob_sha']}, got {actual_blob}"
                )
            checked_blobs += 1

    return {"artifact_bundles": len(manifest["upstream_artifacts"]), "commits": len(checked_commits), "blobs": checked_blobs}


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=root / "benchmark/aquafabric-claim-ceiling-composition-manifest-v0.1.json",
    )
    parser.add_argument("--no-fetch", action="store_true", help="verify only objects already present locally")
    args = parser.parse_args()

    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        counts = verify_manifest(manifest, root, fetch_missing_commits=not args.no_fetch)
    except (OSError, json.JSONDecodeError, VerificationError) as exc:
        print(f"AquaFabric upstream artifact verification: FAIL: {exc}", file=sys.stderr)
        return 1

    print(
        "AquaFabric upstream artifact verification: PASS "
        f"({counts['artifact_bundles']} bundles, {counts['commits']} commits, "
        f"{counts['blobs']} exact blob identities)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
