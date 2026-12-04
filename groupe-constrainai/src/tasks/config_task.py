
"""Task 3 - Computer equipment configuration generation."""

import json
from pathlib import Path

from src.contracts import TestCase


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
CATALOG_PATH = DATA_DIR / "catalog.json"


def build_prompt(case: TestCase) -> str:
    """Build the prompt for the constrained configuration task."""

    # TODO: Load the shared product catalog from CATALOG_PATH.
    # TODO: Extract the user requirements from the test case.
    # TODO: Describe the mandatory equipment categories.
    # TODO: Include budget, RAM, storage, screen size and compatibility requirements.
    # TODO: Instruct the LLM to select existing product identifiers.
    # TODO: Define the expected JSON configuration format.
    # TODO: Handle infeasible requests using the agreed response format.
    # TODO: Return the complete prompt without revealing reference solutions.

    raise NotImplementedError("Configuration prompt builder is not implemented yet.")
