"""Task-specific prompt and schema helpers for product JSON generation."""

import json
from pathlib import Path

from src.contracts import TestCase


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
SCHEMA_PATH = DATA_DIR / "product_schema.json"
GRAMMAR_PATH = Path(__file__).resolve().parents[1] / "grammars" / "json_product.gbnf"
PROMPT_VERSION = "json-extract-v3"


def get_schema() -> dict:
    """Return the canonical product JSON Schema used by every method."""
    with SCHEMA_PATH.open(encoding="utf-8") as schema_file:
        return json.load(schema_file)


def load_grammar() -> str:
    """Return the JSON-specific GBNF for the shared M3 generation engine."""
    return GRAMMAR_PATH.read_text(encoding="utf-8")


def build_prompt(case: TestCase) -> str:
    """V3 development prompt after V1/V2; no private annotations are used."""
    schema = json.dumps(get_schema(), ensure_ascii=False, separators=(",", ":"))
    return (
        "Extract the stated facts, not a new product description. Preserve every supplied value.\n"
        "category is the stated product type, normalized to the schema vocabulary; do not omit a stated type.\n"
        "id and name require an explicit identifier or product/model name, not a descriptive title.\n"
        "For absent, unknown or inapplicable facts use JSON null, not a quoted word or placeholder.\n"
        "Never guess identifiers, names, stock or specifications; use no defaults.\n"
        "ports lists stated ports; connection is a stated peripheral connector. Neither implies the other.\n"
        "Keep stated numbers, including zero. Storage: 1 TB = 1024 GB; multiply TB by 1024. No units in numbers.\n\n"
        f"JSON Schema:\n{schema}\n\n"
        f"User request:\n{case.prompt}\n\n"
        "Return exactly one raw JSON object with all ten keys. First character: { . Last character: } .\n"
        "No Markdown, code fences, backticks, prefix or explanation."
    )
