
"""Independent JSON Schema validator and semantic evaluator."""

import json
from pathlib import Path

import jsonschema

from src.contracts import TestCase, ValidationResult


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
SCHEMA_PATH = DATA_DIR / "product_schema.json"


def validate(output: str, case: TestCase) -> ValidationResult:
    """Validate the generated JSON output independently of the LLM."""

    # TODO: Parse the generated output using json.loads.
    # TODO: Handle malformed JSON and empty outputs.
    # TODO: Load the JSON Schema from SCHEMA_PATH.
    # TODO: Validate the parsed object using jsonschema.
    # TODO: Detect missing fields, invalid types and unexpected properties.
    # TODO: Compare the generated values with the expected semantic result.
    # TODO: Calculate a semantic quality score between 0 and 1.
    # TODO: Return a ValidationResult using the shared contracts.
    # TODO: Provide useful validation errors without revealing reference answers.

    raise NotImplementedError("JSON validator is not implemented yet.")
