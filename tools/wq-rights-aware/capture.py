#!/usr/bin/env python3
"""Hash a local water-quality artifact and append a rights-qualified snapshot receipt."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from validate import load_json, validate_manifest


def build_snapshot(metadata: dict[str, Any], artifact_path: Path) -> dict[str, Any]:
    """Build a snapshot record from operator-supplied metadata and exact local bytes."""
    if not artifact_path.is_file():
        raise ValueError(f"artifact is not a regular file: {artifact_path}")
    forbidden = {"sha256", "artifact_size_bytes"}.intersection(metadata)
    if forbidden:
        raise ValueError(
            "metadata must not supply computed fields: " + ", ".join(sorted(forbidden))
        )

    digest = hashlib.sha256()
    with artifact_path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)

    return {
        **metadata,
        "sha256": digest.hexdigest(),
        "artifact_size_bytes": artifact_path.stat().st_size,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, required=True,
                        help="JSON snapshot metadata; must omit sha256 and artifact_size_bytes")
    parser.add_argument("--artifact", type=Path, required=True,
                        help="Exact local source bytes to hash; this tool does not download")
    parser.add_argument("--schema", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True,
                        help="New manifest path; existing inputs are never overwritten")
    args = parser.parse_args()

    try:
        if args.output.resolve() in {args.manifest.resolve(), args.metadata.resolve()}:
            raise ValueError("output must differ from manifest and metadata input paths")
        manifest = load_json(args.manifest)
        metadata = load_json(args.metadata)
        schema = load_json(args.schema)
        snapshot = build_snapshot(metadata, args.artifact)
        manifest["snapshots"].append(snapshot)
        errors = validate_manifest(schema, manifest)
        if errors:
            for error in errors:
                print(f"- {error}", file=sys.stderr)
            return 1
        args.output.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"WQ-RDDB capture: ERROR: {exc}", file=sys.stderr)
        return 2

    print(
        "WQ-RDDB capture: PASS "
        f"(snapshot={snapshot['snapshot_id']}; bytes={snapshot['artifact_size_bytes']}; "
        f"sha256={snapshot['sha256']}; rights=validated)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
