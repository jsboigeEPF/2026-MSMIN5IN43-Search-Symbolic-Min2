"""Operational DSL validation and separate, reference-based evaluation."""
import json
import operator
from dataclasses import dataclass, replace
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import ceil, floor, prod
from pathlib import Path

from lark import Lark, UnexpectedInput
from src.contracts import TestCase, ValidationResult

ROOT = Path(__file__).resolve().parents[2]
MAX_OUTPUT_LENGTH = 8192
MAX_PARTITION_SIZE = 100000
COMMON = {"price", "stock"}
FIELDS = {
    "laptop": COMMON | {"ram_gb", "storage_gb"},
    "monitor": COMMON | {"screen_inches"},
    "keyboard": COMMON,
    "mouse": COMMON,
}
OPS = {
    "=": operator.eq, "!=": operator.ne, ">": operator.gt,
    ">=": operator.ge, "<": operator.lt, "<=": operator.le,
}
Condition = tuple[str, str, Fraction]


@dataclass(frozen=True)
class Query:
    category: str
    # OR between groups, AND within each group. No groups means no filter.
    groups: tuple[tuple[Condition, ...], ...]


@lru_cache(maxsize=1)
def _parser():
    # Earley handles shared whitespace prefixes before AND and OR without
    # changing the explicit whitespace rules of the decoding grammar.
    return Lark(
        (ROOT / "src/grammars/products.lark").read_text(),
        parser="earley", ambiguity="resolve",
    )


def parse_query(output: str) -> Query:
    if not isinstance(output, str) or not output.strip():
        raise ValueError("Empty DSL output.")
    if len(output) > MAX_OUTPUT_LENGTH:
        raise ValueError("DSL output exceeds the 8192-character validation limit.")
    tree = _parser().parse(output)
    category = next(tree.scan_values(lambda t: getattr(t, "type", None) == "CATEGORY"))
    groups = []
    for group in tree.find_data("conjunction"):
        conditions = []
        for condition in group.find_data("condition"):
            # Select tokens explicitly so AST extraction does not depend on
            # the number of whitespace nodes in the parsing tree.
            field, op, number = condition.scan_values(
                lambda t: getattr(t, "type", None) in {"FIELD", "OP", "NUMBER"}
            )
            conditions.append((str(field), str(op), Fraction(str(number))))
        groups.append(tuple(conditions))
    return Query(str(category), tuple(groups))


def check_fields(query: Query) -> None:
    if query.category not in FIELDS:
        raise ValueError("Unknown product category.")
    if any(field not in FIELDS[query.category]
           for group in query.groups for field, _, _ in group):
        raise ValueError("A field is incompatible with the selected category.")


def matches(query: Query, row: dict) -> bool:
    return not query.groups or any(
        all(OPS[op](Fraction(str(row[field])), value) for field, op, value in group)
        for group in query.groups
    )


def _check_catalog(catalog: list[dict]) -> None:
    """Reject corrupt catalog data rather than producing partial results."""
    if not isinstance(catalog, list):
        raise ValueError("Catalog must be a list of products.")
    seen = set()
    for row in catalog:
        if not isinstance(row, dict):
            raise ValueError("Catalog products must be objects.")
        identifier, category = row.get("id"), row.get("category")
        if not isinstance(identifier, str) or not identifier or identifier in seen:
            raise ValueError("Catalog identifiers must be unique nonempty strings.")
        if not isinstance(category, str) or category not in FIELDS:
            raise ValueError("Invalid catalog category.")
        seen.add(identifier)
        for field in FIELDS[category]:
            value = row.get(field)
            if isinstance(value, bool) or not isinstance(value, (int, float, Fraction)):
                raise ValueError("Catalog numerical fields must contain numbers.")
            number = Fraction(str(value))
            if number < 0 or (field == "stock" and number.denominator != 1):
                raise ValueError("Catalog values must be nonnegative; stock must be integral.")


def execute_query(query: Query, catalog: list[dict]) -> list[str]:
    check_fields(query)
    _check_catalog(catalog)
    return [row["id"] for row in catalog
            if row["category"] == query.category and matches(query, row)]


def equivalent(left: Query, right: Query) -> bool:
    """Compare predicates over nonnegative fields, with integer stock.

    Comparisons are constant on each interval between thresholds. Test every
    endpoint and interval on the Cartesian product of fields, including the
    final unbounded interval. Fractions preserve exact decimal boundaries.
    """
    check_fields(left)
    check_fields(right)
    if left.category != right.category:
        return False
    thresholds = {}
    for query in (left, right):
        for group in query.groups:
            for field, _, value in group:
                thresholds.setdefault(field, {Fraction(0)}).add(value)
    samples = {}
    for field, values in thresholds.items():
        ordered = sorted(values)
        if field == "stock":
            samples[field] = sorted({
                n for v in values
                for n in (floor(v) - 1, floor(v), ceil(v), ceil(v) + 1) if n >= 0
            })
        else:
            samples[field] = sorted(
                values | {(a + b) / 2 for a, b in zip(ordered, ordered[1:])}
                | {ordered[-1] + 1}
            )
    if prod(map(len, samples.values())) > MAX_PARTITION_SIZE:
        raise ValueError("Semantic partition exceeds 100000 combinations.")
    for values in product(*samples.values()):
        row = dict(zip(samples, values))
        if matches(left, row) != matches(right, row):
            return False
    return True


def validate(output: str, case: TestCase) -> ValidationResult:
    """Validate syntax and applicable fields without reading the test case.

    This is the callback for GenerationEngine, including M4 retries. It does
    not judge intent, expected products, reference annotations or catalog
    availability. A semantically wrong query can be operationally valid.
    """
    try:
        query = parse_query(output)
    except (UnexpectedInput, ValueError):
        return ValidationResult(False, None, None, ["Invalid DSL syntax or output size."])
    try:
        check_fields(query)
    except ValueError as exc:
        return ValidationResult(True, False, None, [str(exc)])
    return ValidationResult(True, True, None)


def evaluate(output: str, case: TestCase) -> tuple[ValidationResult, dict]:
    """Evaluate a completed generation; never use metrics to request retries.

    The returned ValidationResult retains operational validity. Only its
    semantic_score is enriched. Reference-based correctness, exclusions and
    evaluation errors live in the separate metrics dictionary.
    """
    operational = validate(output, case)
    metrics = {
        "status": "evaluation_error",
        "include_in_supported_metrics": None,
        "product_ids": None,
        "precision": None, "recall": None, "f1": None,
        "exact_match": None, "conditions_equivalent": None,
        "semantic_valid": None, "evaluation_errors": [],
    }
    expected = case.expected
    if isinstance(expected, dict) and expected.get("unsupported") is True:
        metrics.update(status="unsupported", include_in_supported_metrics=False)
        return operational, metrics
    try:
        if not isinstance(expected, dict) or not isinstance(expected.get("query"), str):
            raise ValueError("Reference query is required for semantic evaluation.")
        ids = expected.get("product_ids")
        if (not isinstance(ids, list) or not all(isinstance(i, str) for i in ids)
                or len(ids) != len(set(ids))):
            raise ValueError("Reference product_ids must be a list of unique strings.")
        reference = parse_query(expected["query"])
        catalog = json.loads((ROOT / "data/catalog.json").read_text(), parse_float=Fraction)
        target = set(ids)
        if set(execute_query(reference, catalog)) != target:
            raise ValueError("Reference identifiers disagree with reference query/catalog.")
        metrics["include_in_supported_metrics"] = True
        if not operational.valid:
            metrics.update(status="invalid_output", semantic_valid=False)
            return replace(operational, semantic_score=0.0), metrics
        query = parse_query(output)
        predicted = set(execute_query(query, catalog))
        overlap = len(predicted & target)
        precision = overlap / len(predicted) if predicted else float(not target)
        recall = overlap / len(target) if target else float(not predicted)
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        metrics.update(
            product_ids=sorted(predicted), precision=precision, recall=recall,
            f1=f1, exact_match=predicted == target,
        )
        faithful = equivalent(query, reference)
    except (OSError, ValueError, KeyError, TypeError, UnexpectedInput) as exc:
        metrics["evaluation_errors"] = ["Evaluation unavailable: " + str(exc)]
        return operational, metrics
    metrics.update(
        status="evaluated", conditions_equivalent=faithful,
        semantic_valid=predicted == target and faithful,
    )
    # A project-specific summary: retrieval and logical fidelity have equal weight.
    score = (f1 + float(faithful)) / 2
    return replace(operational, semantic_score=score), metrics
