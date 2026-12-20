#!/usr/bin/env python3
"""Validate the AquaFabric Africa hydrological source registry against Draft 2020-12."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


def load_json(path: Path) -> Any:
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def validate_registry(schema_path: Path, registry_path: Path) -> list[str]:
    schema = load_json(schema_path)
    registry = load_json(registry_path)

    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(
        validator.iter_errors(registry),
        key=lambda error: (list(map(str, error.absolute_path)), error.message),
    )

    messages: list[str] = []
    for error in errors:
        location = "$"
        for part in error.absolute_path:
            location += f"[{part}]" if isinstance(part, int) else f".{part}"
        messages.append(f"{location}: {error.message}")
    return messages


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--schema",
        type=Path,
        default=root / "schemas/africa-hydrological-source-record-v0.1.schema.json",
    )
    parser.add_argument(
        "--registry",
        type=Path,
        default=root / "research/water-infrastructure/AFRICA_HYDROLOGICAL_SOURCE_REGISTRY_V0_1.json",
    )
    args = parser.parse_args()

    try:
        errors = validate_registry(args.schema, args.registry)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 2

    if errors:
        print("AquaFabric Africa source registry: FAIL", file=sys.stderr)
        for message in errors:
            print(f"- {message}", file=sys.stderr)
        return 1

    registry = load_json(args.registry)
    print(
        "AquaFabric Africa source registry: PASS "
        f"({len(registry['records'])} records; Draft 2020-12)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
