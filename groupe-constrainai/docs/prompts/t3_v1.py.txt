"""Task 3 - Computer equipment configuration generation.

This module only prepares the inputs of the shared generation engine
(prompt, JSON Schema for M2, GBNF grammar for M3). It contains no LLM
engine and never reads ``case.expected``.
"""

import json
from pathlib import Path

from src.contracts import TestCase


ROOT = Path(__file__).resolve().parents[2]
CATALOG_PATH = ROOT / "data" / "catalog.json"
GRAMMAR_PATH = ROOT / "src" / "grammars" / "config.gbnf"

# Mandatory equipment (constraint C9), in the order used by the grammar.
CATEGORIES = ("laptop", "monitor", "keyboard", "mouse")


def load_catalog() -> list[dict]:
    """Load the shared synthetic catalog."""
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def build_schema(catalog: list[dict]) -> dict:
    """Build the M2 JSON Schema: a configuration OR an explicit refusal.

    The schema restricts identifiers to those of the right category
    (structure). It deliberately says nothing about budget, stock,
    hardware requirements or connection compatibility.
    """
    properties = {
        category: {
            "type": "string",
            "enum": [p["id"] for p in catalog if p["category"] == category],
        }
        for category in CATEGORIES
    }
    return {
        "anyOf": [
            {
                "type": "object",
                "properties": properties,
                "required": list(CATEGORIES),
                "additionalProperties": False,
            },
            {
                "type": "object",
                "properties": {"no_solution": {"type": "boolean", "enum": [True]}},
                "required": ["no_solution"],
                "additionalProperties": False,
            },
        ]
    }


CONFIG_SCHEMA = build_schema(load_catalog())


def load_grammar() -> str:
    """Return the explicit GBNF grammar used by M3."""
    return GRAMMAR_PATH.read_text(encoding="utf-8")


def _describe(product: dict) -> str:
    """One compact catalog line."""
    return json.dumps(
        {key: value for key, value in product.items() if key != "name"},
        separators=(",", ":"),
    )


def build_prompt(case: TestCase) -> str:
    """Build the prompt shared by the four generation methods.

    Only the natural language request and the public requirements stored
    in ``case.context["requirements"]`` are used.
    """
    requirements = case.context.get("requirements", {})
    catalog = "\n".join(_describe(product) for product in load_catalog())

    return f"""You configure a computer workstation from a product catalog.

Choose exactly one laptop, one monitor, one keyboard and one mouse.

Rules (all mandatory):
1. Use only identifiers that exist in the catalog, each in its own category.
2. The sum of the four catalog prices must be <= max_budget (euros).
3. Every selected product must have stock >= 1.
4. The laptop must have ram_gb >= min_ram_gb, if given.
5. The laptop must have storage_gb >= min_storage_gb, if given.
6. The monitor must have screen_inches >= min_screen_inches, if given.
7. The "connection" of the monitor, of the keyboard and of the mouse must each
   appear in the "ports" list of the selected laptop.

Output format: return ONE JSON object and nothing else (no Markdown, no text).
If a valid configuration exists, use exactly these four keys:
{{"laptop": "<id>", "monitor": "<id>", "keyboard": "<id>", "mouse": "<id>"}}
Only if NO combination of the catalog can satisfy all the rules, return:
{{"no_solution": true}}

Catalog (one product per line):
{catalog}

Requirements: {json.dumps(requirements, sort_keys=True)}

User request:
{case.prompt}"""
