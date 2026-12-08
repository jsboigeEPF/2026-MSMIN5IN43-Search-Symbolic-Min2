"""Task-specific prompt and schema helpers for product JSON generation."""

import json
from pathlib import Path

from src.contracts import TestCase


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
SCHEMA_PATH = DATA_DIR / "product_schema.json"
GRAMMAR_PATH = Path(__file__).resolve().parents[1] / "grammars" / "json_product.gbnf"
PROMPT_VERSION = "json-v3"


def get_schema() -> dict:
    """Return the canonical product JSON Schema used by every method."""
    with SCHEMA_PATH.open(encoding="utf-8") as schema_file:
        return json.load(schema_file)


def load_grammar() -> str:
    """Return the JSON-specific GBNF for the shared M3 generation engine."""
    return GRAMMAR_PATH.read_text(encoding="utf-8")


def build_prompt(case: TestCase) -> str:
    """Build a JSON-only instruction without exposing the reference answer."""
    schema = json.dumps(get_schema(), ensure_ascii=False, indent=2)
    return (
        "Convert the user's product request into one JSON product object.\n"
        "Return the object only: no Markdown, prose, or code fence. Follow the "
        "JSON Schema below exactly, including all required keys. Use null for "
        "unknown or inapplicable facts; do not infer missing values. "
        "For storage conversion use the project's catalog convention: 1 TB = 1024 GB. "
        "Use only the categories and connection values permitted by the schema.\n\n"
        f"JSON Schema:\n{schema}\n\n"
        f"User request:\n{case.prompt}"
    )
