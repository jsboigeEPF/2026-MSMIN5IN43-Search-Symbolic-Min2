"""Task-specific prompt and schema helpers for product JSON generation."""

import json
from pathlib import Path

from src.contracts import TestCase


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
SCHEMA_PATH = DATA_DIR / "product_schema.json"
GRAMMAR_PATH = Path(__file__).resolve().parents[1] / "grammars" / "json_product.gbnf"
PROMPT_VERSION = "json-extract-v2"


def get_schema() -> dict:
    """Return the canonical product JSON Schema used by every method."""
    with SCHEMA_PATH.open(encoding="utf-8") as schema_file:
        return json.load(schema_file)


def load_grammar() -> str:
    """Return the JSON-specific GBNF for the shared M3 generation engine."""
    return GRAMMAR_PATH.read_text(encoding="utf-8")


def build_prompt(case: TestCase) -> str:
    """Strict extraction V2, developed after V1; public request/schema only."""
    schema = json.dumps(get_schema(), ensure_ascii=False, separators=(",", ":"))
    return (
        "Extract only stated facts into one JSON object. Do not create or enrich a product.\n"
        "Keep EVERY supplied fact. Include all ten keys; absent, unknown or inapplicable values are null.\n"
        "Never guess or use defaults. Copy id and name only if supplied, not from a product description.\n"
        "Do not invent prices, hardware, stock, identifiers or names.\n"
        "ports means explicitly listed ports; connection means the stated connector of a peripheral.\n"
        "A connection does not supply ports, and laptop ports do not supply a connection.\n"
        "Normalize stated categories/connectors to the schema vocabulary. Keep stated numbers, including zero.\n"
        "Storage convention: 1 TB = 1024 GB; multiply a stated TB value by 1024. Numbers have no unit suffix.\n"
        "Return raw JSON only, without Markdown or explanation.\n\n"
        f"JSON Schema:\n{schema}\n\n"
        f"User request:\n{case.prompt}"
    )
