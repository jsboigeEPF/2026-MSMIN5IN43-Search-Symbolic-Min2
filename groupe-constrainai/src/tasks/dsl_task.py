"""Prompt and decoding resources for T2; evaluation data stays private."""
from pathlib import Path
from src.contracts import TestCase

QUERY_SCHEMA = {
    "type": "object", "properties": {"query": {"type": "string"}},
    "required": ["query"], "additionalProperties": False,
}


def load_grammar() -> str:
    return (Path(__file__).resolve().parents[1] / "grammars/products.gbnf").read_text()


def build_prompt(case: TestCase) -> str:
    # Deliberately use neither expected nor arbitrary context fields.
    return """Translate the request into ONE complete product-search DSL query.
The query MUST start with FIND followed by exactly one of:
laptop, monitor, keyboard, mouse. Use the actual product type, never a placeholder.
Without explicit filters, stop after the product type: do not add WHERE.
With filters, append WHERE followed by comparisons joined with AND or OR.
Fields: price and stock for all categories; ram_gb and storage_gb only for
laptop; screen_inches only for monitor. Product types and fields are lowercase.

Translate precisely:
maximum / au plus -> <= ; minimum / au moins -> >= ;
moins de -> < ; plus de -> > ; exactement -> = ; different de -> !=.
disponible / en stock -> stock > 0 ; sans stock / rupture -> stock = 0.
Add stock conditions ONLY when requested. Preserve EVERY requested condition.
Never invent price, size, stock or other filters. A missing filter means no filter.
AND means both conditions; OR means either. AND has priority over OR:
A OR B AND C means A OR (B AND C). Parentheses are forbidden in the output.
Use only = != < <= > >=, AND, OR. Numeric values contain digits and optionally
a decimal point: NO euro sign, EUR, euros, GB, Go, inches or other units;
no negative numbers, exponents, colons, sorting or unsupported fields.

Generic examples (illustrations only; do not reuse their filters):
Request: Claviers sans stock a moins de 73 euros.
FIND keyboard WHERE stock = 0 AND price < 73
Request: Souris a exactement 17 euros ou a plus de 61 euros.
FIND mouse WHERE price = 17 OR price > 61
Request: Moniteurs a au plus 177 euros, ou de 29 pouces minimum et disponibles.
FIND monitor WHERE price <= 177 OR screen_inches >= 29 AND stock > 0

The query text itself must contain only DSL: no label, Markdown, code fence,
or explanation. Keep the complete query intact in the requested response format.
If no other response format is specified, output the query text alone.
For ambiguous or unsupported requests, clarification is needed; do not silently
drop requirements or invent a threshold. The DSL has no clarification statement.

Request:\n""" + case.prompt
