"""Operational JSON validation and post-generation reference evaluation."""

import json
import math
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from typing import Any

import jsonschema

from src.contracts import TestCase, ValidationResult


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
SCHEMA_PATH = DATA_DIR / "product_schema.json"


def _reject_constant(value: str) -> None:
    raise ValueError(f"Non-standard JSON constant {value!r} is not allowed.")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON object key {key!r} is not allowed.")
        result[key] = value
    return result


def _load_schema() -> dict[str, Any]:
    with SCHEMA_PATH.open(encoding="utf-8") as schema_file:
        schema = json.load(schema_file)
    jsonschema.Draft202012Validator.check_schema(schema)
    return schema


def _non_finite_path(value: Any, path: str = "$") -> str | None:
    if isinstance(value, float) and not math.isfinite(value):
        return path
    if isinstance(value, dict):
        for key, item in value.items():
            invalid = _non_finite_path(item, f"{path}.{key}")
            if invalid:
                return invalid
    elif isinstance(value, list):
        for index, item in enumerate(value):
            invalid = _non_finite_path(item, f"{path}[{index}]")
            if invalid:
                return invalid
    return None


def _parse(output: str) -> tuple[Any | None, str | None]:
    if not isinstance(output, str) or not output.strip():
        return None, "Output is empty or is not a string."
    try:
        value = json.loads(
            output,
            parse_constant=_reject_constant,
            object_pairs_hook=_unique_object,
        )
    except json.JSONDecodeError as exc:
        return None, f"Malformed or truncated JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}."
    except ValueError as exc:
        return None, f"Invalid JSON content: {exc}"
    except RecursionError:
        return None, "JSON nesting is too deep."
    try:
        non_finite = _non_finite_path(value)
    except RecursionError:
        return None, "JSON nesting is too deep."
    if non_finite:
        return value, f"Non-finite numeric value at {non_finite}."
    return value, None


def validate(output: str, case: TestCase) -> ValidationResult:
    """Check syntax and schema only; never read benchmark references.

    This function is safe to pass directly to ``GenerationEngine``. In
    particular, its errors do not contain or derive from ``case.expected``.
    """
    instance, parse_error = _parse(output)
    if parse_error and instance is None:
        return ValidationResult(False, False, None, [parse_error])
    if parse_error:
        return ValidationResult(True, False, None, [parse_error])

    try:
        schema = _load_schema()
        schema_errors = sorted(
            jsonschema.Draft202012Validator(schema).iter_errors(instance),
            key=lambda error: (list(map(str, error.absolute_path)), error.message),
        )
    except (OSError, json.JSONDecodeError, jsonschema.SchemaError) as exc:
        return ValidationResult(True, False, None, [f"Validator configuration error: {exc}"])

    errors = []
    for error in schema_errors:
        path = ".".join(str(part) for part in error.absolute_path) or "$"
        errors.append(f"Schema violation at {path}: {error.message}")
    return ValidationResult(True, not schema_errors, None, errors)


def _same_value(field: str, actual: Any, expected: Any) -> bool:
    """Compare schema values, treating JSON numbers and port order carefully."""
    if field == "ports" and isinstance(actual, list) and isinstance(expected, list):
        return sorted(actual) == sorted(expected)
    numeric_types = (int, float)
    actual_number = isinstance(actual, numeric_types) and not isinstance(actual, bool)
    expected_number = isinstance(expected, numeric_types) and not isinstance(expected, bool)
    if actual_number and expected_number:
        return Decimal(str(actual)) == Decimal(str(expected))
    return type(actual) is type(expected) and actual == expected


def evaluate(output: str, case: TestCase) -> tuple[ValidationResult, dict[str, Any]]:
    """Evaluate only after generation; never use this callback for M4.

    The historical score weights all ten fields equally. The complementary
    score uses only non-null reference fields, and is undefined when none exist.
    Invalid outputs score zero; invalid references remain evaluation errors.
    """
    operational = validate(output, case)
    metrics: dict[str, Any] = {
        "status": "invalid_output", "semantic_score": None, "exact_match": False,
        "matched_fields": 0, "field_count": None, "mismatched_fields": [],
        "explicit_field_score": None, "explicit_field_count": None,
        "explicit_matched_fields": 0, "evaluation_errors": [],
    }
    try:
        schema = _load_schema()
        expected = case.expected
        if not isinstance(expected, dict) or set(expected) != set(schema["required"]):
            raise ValueError("Expected result must contain exactly the ten schema fields.")
        if _non_finite_path(expected):
            raise ValueError("Expected result contains a non-finite value.")
        if not jsonschema.Draft202012Validator(schema).is_valid(expected):
            raise ValueError("Expected result does not conform to the product schema.")
    except (OSError, ValueError, TypeError, KeyError, RecursionError, jsonschema.SchemaError) as exc:
        metrics.update(status="evaluation_error", evaluation_errors=[str(exc)])
        return operational, metrics

    fields = schema["required"]
    explicit = [field for field in fields if expected[field] is not None]
    metrics.update(field_count=len(fields), explicit_field_count=len(explicit))
    if not operational.valid:
        metrics.update(semantic_score=0.0, mismatched_fields=["$"],
                       explicit_field_score=0.0 if explicit else None)
        return replace(operational, semantic_score=0.0), metrics

    instance, _ = _parse(output)  # Already independently validated above.
    mismatches = [field for field in fields
                  if not _same_value(field, instance[field], expected[field])]
    matched = len(fields) - len(mismatches)
    explicit_matched = sum(field not in mismatches for field in explicit)
    score = matched / len(fields)
    metrics.update(
        status="evaluated", semantic_score=score, exact_match=not mismatches,
        matched_fields=matched, mismatched_fields=mismatches,
        explicit_matched_fields=explicit_matched,
        explicit_field_score=explicit_matched / len(explicit) if explicit else None,
    )
    return replace(operational, semantic_score=score), metrics
