"""Independent symbolic configuration validator using Z3.

The validator checks the configuration actually produced by the model:
each Z3 variable is bound to the identifier written in the output, so the
solver cannot silently pick another configuration. The search for *some*
valid configuration (feasibility) is a separate function.

``validate`` is the callback of the shared engine. ``analyze`` returns the
same ValidationResult plus detailed information for the failure analysis.
Neither function reads ``case.expected``.
"""

import json
import math
import os
import time
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, Optional

import z3

from src.contracts import TestCase, ValidationResult


ROOT = Path(__file__).resolve().parents[2]
CATALOG_PATH = ROOT / "data" / "catalog.json"

CATEGORIES = ("laptop", "monitor", "keyboard", "mouse")
PERIPHERALS = ("monitor", "keyboard", "mouse")

# requirement name -> (constraint code, category, catalog attribute)
HARDWARE = {
    "min_ram_gb": ("C5_RAM", "laptop", "ram_gb"),
    "min_storage_gb": ("C6_STORAGE", "laptop", "storage_gb"),
    "min_screen_inches": ("C7_SCREEN", "monitor", "screen_inches"),
}
NUMERIC_FIELDS = {
    "laptop": ("price", "stock", "ram_gb", "storage_gb"),
    "monitor": ("price", "stock", "screen_inches"),
    "keyboard": ("price", "stock"),
    "mouse": ("price", "stock"),
}

DEFAULT_TIMEOUT_MS = 2000
MAX_TIMEOUT_MS = 600_000
MAX_OUTPUT_LENGTH = 8192


@dataclass
class Constraint:
    """One symbolic constraint with the message reported when violated."""

    code: str
    formula: z3.BoolRef
    message: str


# ---------------------------------------------------------------- inputs

def _is_number(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float, Fraction)):
        return False
    return not isinstance(value, float) or math.isfinite(value)


def check_requirements(requirements: Any) -> dict[str, Fraction]:
    """Validate the user requirements and convert them to exact numbers."""
    if not isinstance(requirements, dict):
        raise ValueError("requirements must be an object.")
    unknown = set(requirements) - {"max_budget", *HARDWARE}
    if unknown:
        raise ValueError(f"unknown requirement(s): {sorted(map(str, unknown))}.")
    if "max_budget" not in requirements:
        raise ValueError("max_budget is missing.")
    checked = {}
    for name, value in requirements.items():
        if not _is_number(value) or value <= 0:
            raise ValueError(f"{name} must be a positive finite number.")
        checked[name] = Fraction(str(value))
    return checked


def load_catalog(path: Optional[Path] = None) -> list[dict]:
    """Load the shared catalog and reject missing or corrupt data."""
    text = Path(path or CATALOG_PATH).read_text(encoding="utf-8")
    catalog = json.loads(text, parse_float=Fraction)
    if not isinstance(catalog, list) or not catalog:
        raise ValueError("catalog must be a non-empty list.")
    seen = set()
    for product in catalog:
        if not isinstance(product, dict):
            raise ValueError("catalog products must be objects.")
        identifier, category = product.get("id"), product.get("category")
        if not isinstance(identifier, str) or identifier in seen:
            raise ValueError("catalog identifiers must be unique strings.")
        if category not in CATEGORIES:
            raise ValueError(f"{identifier}: invalid category.")
        seen.add(identifier)
        for name in NUMERIC_FIELDS[category]:
            value = product.get(name)
            if not _is_number(value) or value < 0:
                raise ValueError(f"{identifier}: invalid or missing {name}.")
        if category == "laptop":
            ports = product.get("ports")
            if not isinstance(ports, list) or not all(isinstance(p, str) for p in ports):
                raise ValueError(f"{identifier}: invalid or missing ports.")
        elif not isinstance(product.get("connection"), str):
            raise ValueError(f"{identifier}: invalid or missing connection.")
    return catalog


def solver_timeout_ms() -> int:
    """Read Z3_TIMEOUT_MS (empty means default)."""
    raw = os.getenv("Z3_TIMEOUT_MS") or str(DEFAULT_TIMEOUT_MS)
    try:
        value = int(raw)
    except ValueError:
        value = 0
    if not 0 < value <= MAX_TIMEOUT_MS:
        raise ValueError(f"Z3_TIMEOUT_MS must be an integer in 1..{MAX_TIMEOUT_MS}.")
    return value


def _unique_keys(pairs):
    keys = [key for key, _ in pairs]
    if len(keys) != len(set(keys)):
        raise _DuplicateKey()
    return dict(pairs)


class _DuplicateKey(Exception):
    pass


def _reject_constant(name):
    raise ValueError(f"{name} is not valid JSON.")


def parse_output(output: str) -> tuple[Any, bool]:
    """Strict JSON parsing, without any repair.

    Returns (data, has_duplicate_keys). Raises ValueError if not JSON.
    """
    if not isinstance(output, str) or not output.strip():
        raise ValueError("empty output.")
    if len(output) > MAX_OUTPUT_LENGTH:
        raise ValueError(f"output longer than {MAX_OUTPUT_LENGTH} characters.")
    try:
        data = json.loads(output, parse_constant=_reject_constant)
        try:
            json.loads(output, object_pairs_hook=_unique_keys)
        except _DuplicateKey:
            return data, True
    except RecursionError:
        raise ValueError("JSON nesting is too deep.") from None
    return data, False


def structure_errors(data: Any) -> list[str]:
    """Check C9: the expected fields and types, nothing more, nothing less."""
    if not isinstance(data, dict):
        return ["C9_STRUCTURE: the output must be a JSON object."]
    if "no_solution" in data:
        if set(data) != {"no_solution"} or data["no_solution"] is not True:
            return ['C9_STRUCTURE: a refusal must be exactly {"no_solution": true}.']
        return []
    errors = []
    missing = [c for c in CATEGORIES if c not in data]
    extra = sorted(set(data) - set(CATEGORIES))
    if missing:
        errors.append(f"C9_STRUCTURE: missing equipment: {', '.join(missing)}.")
    if extra:
        errors.append(f"C9_STRUCTURE: unexpected field(s): {', '.join(extra)[:200]}.")
    for category in CATEGORIES:
        if category in data and not isinstance(data[category], str):
            errors.append(f"C9_STRUCTURE: {category} must be one product identifier (string).")
    return errors


# ---------------------------------------------------------------- Z3 model

class Model:
    """Symbolic model: one integer variable per mandatory category.

    The value of a variable is the position of the chosen product in the
    catalog; -1 stands for an identifier that is not in the catalog.
    """

    def __init__(self, catalog: list[dict]):
        self.catalog = catalog
        self.variables = {c: z3.Int(f"selected_{c}") for c in CATEGORIES}
        self.index = {p["id"]: i for i, p in enumerate(catalog)}

    def one_of(self, category: str, accept) -> z3.BoolRef:
        """The product selected for `category` satisfies `accept`."""
        variable = self.variables[category]
        return z3.Or([variable == i for i, p in enumerate(self.catalog) if accept(p)]
                     + [z3.BoolVal(False)])

    def attribute(self, category: str, name: str) -> z3.ArithRef:
        """Symbolic value of a numeric attribute of the selected product."""
        variable = self.variables[category]
        expression = z3.RealVal(0)
        for i, product in enumerate(self.catalog):
            if name in product:
                value = z3.RealVal(str(Fraction(str(product[name]))))
                expression = z3.If(variable == i, value, expression)
        return expression

    def total_price(self) -> z3.ArithRef:
        return z3.Sum([self.attribute(c, "price") for c in CATEGORIES])

    def compatible(self, peripheral: str) -> z3.BoolRef:
        """C8: the laptop has the port required by the peripheral."""
        laptop, other = self.variables["laptop"], self.variables[peripheral]
        pairs = [
            z3.And(laptop == i, other == j)
            for i, a in enumerate(self.catalog) if a["category"] == "laptop"
            for j, b in enumerate(self.catalog)
            if b["category"] == peripheral and b["connection"] in a["ports"]
        ]
        return z3.Or(pairs + [z3.BoolVal(False)])

    def domain(self) -> list[z3.BoolRef]:
        """C1 + C2: each variable denotes a product of its own category."""
        return [self.one_of(c, lambda p, c=c: p["category"] == c) for c in CATEGORIES]

    def business_constraints(self, requirements: dict[str, Fraction]) -> list[z3.BoolRef]:
        """C3 to C8, used to search for any valid configuration."""
        budget = z3.RealVal(str(requirements["max_budget"]))
        formulas = [self.total_price() <= budget]
        formulas += [self.attribute(c, "stock") >= 1 for c in CATEGORIES]
        for name, (_, category, attribute) in HARDWARE.items():
            if name in requirements:
                minimum = z3.RealVal(str(requirements[name]))
                formulas.append(self.attribute(category, attribute) >= minimum)
        formulas += [self.compatible(p) for p in PERIPHERALS]
        return formulas


def _new_solver(timeout_ms: int) -> z3.Solver:
    solver = z3.Solver()
    solver.set("timeout", timeout_ms)
    return solver


def check_feasibility(
    requirements: dict[str, Fraction],
    catalog: list[dict],
    timeout_ms: int = DEFAULT_TIMEOUT_MS,
) -> tuple[str, Optional[dict[str, str]]]:
    """Is there ANY valid configuration? Returns (sat|unsat|unknown, witness).

    This never replaces the verification of the generated configuration.
    """
    model = Model(catalog)
    solver = _new_solver(timeout_ms)
    solver.add(model.domain())
    solver.add(model.business_constraints(requirements))
    status = solver.check()
    if status != z3.sat:
        return str(status), None
    solution = solver.model()
    witness = {
        c: catalog[solution.eval(v, model_completion=True).as_long()]["id"]
        for c, v in model.variables.items()
    }
    return "sat", witness


def _selection_constraints(
    model: Model, selection: dict[str, str], requirements: dict[str, Fraction]
) -> tuple[list[Constraint], list[str], Optional[Fraction]]:
    """Build C1-C8 for one generated selection.

    Constraints that cannot be evaluated (e.g. price of an unknown product)
    are listed as skipped instead of being reported as satisfied.
    """
    constraints: list[Constraint] = []
    skipped: list[str] = []
    chosen = {}
    for category, identifier in selection.items():
        position = model.index.get(identifier, -1)
        variable = model.variables[category]
        constraints.append(Constraint(
            "C1_UNKNOWN_PRODUCT", variable >= 0,
            f"{category}: '{identifier[:50]}' does not exist in the catalog."))
        if position < 0:
            continue
        chosen[category] = model.catalog[position]
        actual = chosen[category]["category"]
        constraints.append(Constraint(
            "C2_CATEGORY",
            model.one_of(category, lambda p, c=category: p["category"] == c),
            f"{category}: {identifier} is a {actual}, not a {category}."))
        constraints.append(Constraint(
            "C4_STOCK", model.attribute(category, "stock") >= 1,
            f"{category}: {identifier} is out of stock."))

    total = None
    if len(chosen) == len(CATEGORIES):
        total = sum(Fraction(str(p["price"])) for p in chosen.values())
        budget = requirements["max_budget"]
        constraints.append(Constraint(
            "C3_BUDGET", model.total_price() <= z3.RealVal(str(budget)),
            f"total price {float(total):g} EUR exceeds the budget of {float(budget):g} EUR."))
    else:
        skipped.append("C3_BUDGET")

    right_category = {c for c, p in chosen.items() if p["category"] == c}
    for name, (code, category, attribute) in HARDWARE.items():
        if name not in requirements:
            continue
        if category not in right_category:
            skipped.append(code)
            continue
        minimum = requirements[name]
        constraints.append(Constraint(
            code, model.attribute(category, attribute) >= z3.RealVal(str(minimum)),
            f"{category}: {attribute} = {chosen[category][attribute]} "
            f"is below the required {float(minimum):g}."))

    for peripheral in PERIPHERALS:
        if not {"laptop", peripheral} <= right_category:
            skipped.append(f"C8_CONNECTION:{peripheral}")
            continue
        constraints.append(Constraint(
            "C8_CONNECTION", model.compatible(peripheral),
            f"{peripheral}: connection {chosen[peripheral]['connection']} is not "
            f"a port of laptop {chosen['laptop']['id']}."))
    return constraints, skipped, total


# ---------------------------------------------------------------- verdict

def analyze(output: str, case: TestCase) -> tuple[ValidationResult, dict]:
    """Verify one generated output and explain the verdict."""
    started = time.perf_counter()
    details: dict[str, Any] = {
        "status": None, "structure_valid": None, "refusal": None,
        "solver_status": None, "feasibility": None, "violations": [],
        "skipped": [], "total_price": None, "validation_ms": None,
    }

    def done(status, syntax, constraints, score, errors):
        details["status"] = status
        details["validation_ms"] = (time.perf_counter() - started) * 1000
        return ValidationResult(syntax, constraints, score, errors), details

    try:
        data, duplicated = parse_output(output)
        syntax_error = None
    except ValueError as exc:
        data, duplicated, syntax_error = None, False, str(exc)
    syntax = syntax_error is None

    # constraints_valid is False (never None) whenever validity is not
    # proven: the shared contract treats None as "valid".
    try:
        requirements = check_requirements(case.context.get("requirements"))
        catalog = load_catalog()
        timeout_ms = solver_timeout_ms()
    except (OSError, ValueError) as exc:
        errors = [f"EVALUATION_ERROR: {exc}"]
        if not syntax:
            errors.append(f"SYNTAX: invalid JSON: {syntax_error}")
        return done("evaluation_error", syntax, False, None, errors)

    if not syntax:
        return done("syntax_error", False, False, 0.0,
                    [f"SYNTAX: invalid JSON: {syntax_error}"])

    problems = structure_errors(data)
    if duplicated:
        problems.append("C9_STRUCTURE: duplicated field in the JSON object.")
    details["structure_valid"] = not problems
    if problems:
        details["violations"] = ["C9_STRUCTURE"]
        return done("structure_error", True, False, 0.0, problems)

    details["refusal"] = "no_solution" in data
    try:
        feasibility, _ = check_feasibility(requirements, catalog, timeout_ms)
        details["feasibility"] = feasibility

        if details["refusal"]:
            details["solver_status"] = feasibility
            if feasibility == "unsat":
                return done("correct_refusal", True, True, 1.0, [])
            if feasibility == "sat":
                details["violations"] = ["WRONG_REFUSAL"]
                return done("wrong_refusal", True, False, 0.0, [
                    "WRONG_REFUSAL: at least one valid configuration exists."])
            return done("unknown", True, False, None, [
                "SOLVER_UNKNOWN: the refusal could not be verified."])

        model = Model(catalog)
        constraints, skipped, total = _selection_constraints(model, data, requirements)
        details["skipped"] = skipped
        details["total_price"] = None if total is None else float(total)

        solver = _new_solver(timeout_ms)
        # Binding: the variables are fixed to what the model actually wrote.
        for category in CATEGORIES:
            solver.add(model.variables[category] == model.index.get(data[category], -1))

        # One check per constraint, so that every violation is reported.
        violated, undetermined = [], []
        for constraint in constraints:
            solver.push()
            solver.add(constraint.formula)
            status = solver.check()
            solver.pop()
            if status == z3.unsat:
                violated.append(constraint)
            elif status != z3.sat:
                undetermined.append(constraint.code)

        # Global verdict on the conjunction of all evaluable constraints.
        solver.add([c.formula for c in constraints])
        overall = solver.check()
        details["solver_status"] = str(overall)
    except z3.Z3Exception as exc:
        details["solver_status"] = "unknown"
        return done("unknown", True, False, None, [f"SOLVER_UNKNOWN: Z3 failure: {exc}"])

    details["violations"] = [c.code for c in violated]
    errors = [f"{c.code}: {c.message}" for c in violated]
    if overall == z3.unknown or undetermined:
        errors.append("SOLVER_UNKNOWN: satisfaction could not be established "
                      f"(timeout {timeout_ms} ms).")
        return done("unknown", True, False, None, errors)

    valid = overall == z3.sat and not violated and not skipped
    score = semantic_score(requirements, details["violations"], skipped)
    if feasibility == "unsat":
        score = 0.0  # the faithful answer was to say that no solution exists
    return done("valid" if valid else "invalid_configuration", True, valid, score, errors)


def semantic_score(
    requirements: dict[str, Fraction], violations: list[str], skipped: list[str]
) -> float:
    """Share of the requirements stated by the user that are proven satisfied."""
    codes = ["C3_BUDGET"] + [HARDWARE[n][0] for n in HARDWARE if n in requirements]
    failed = set(violations) | set(skipped)
    return sum(code not in failed for code in codes) / len(codes)


def validate(output: str, case: TestCase) -> ValidationResult:
    """Verify that the generated configuration satisfies all constraints."""
    return analyze(output, case)[0]
