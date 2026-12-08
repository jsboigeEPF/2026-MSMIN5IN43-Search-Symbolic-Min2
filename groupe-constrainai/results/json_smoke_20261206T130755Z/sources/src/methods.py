
"""
ConstrainAI - Shared generation strategies.

Implements four generation methods:
M1: Baseline.
M2: JSON Schema structured outputs.
M3: Explicit GBNF grammar.
M4: Independent post-validation and retries.
"""

import json
import os
import time

from dataclasses import replace
from typing import Any, Callable, Optional

from src.contracts import (
    BenchmarkResult,
    GenerationMethod,
    GenerationResult,
    TaskType,
    TestCase,
    ValidationResult,
)

from src.llm import LLMClient


Validator = Callable[[str, TestCase], ValidationResult]


class GenerationEngine:
    """Shared generation engine for the three tasks."""

    def __init__(
        self,
        client: Optional[LLMClient] = None,
        max_attempts: Optional[int] = None,
    ):
        self.client = client or LLMClient()

        self.max_attempts = (
            max_attempts
            if max_attempts is not None
            else int(os.getenv("MAX_RETRIES") or "3")
        )

        if not 1 <= self.max_attempts <= 3:
            raise ValueError(
            "max_attempts must be between 1 and 3."
        )

    @staticmethod
    def _validate(
        generation: GenerationResult,
        case: TestCase,
        validator: Validator,
    ) -> ValidationResult:
        """Evaluate the generated output independently."""

        if generation.error is not None:
            return ValidationResult(
                syntax_valid=False,
                constraints_valid=None,
                semantic_score=None,
                errors=[generation.error],
            )

        return validator(generation.output, case)

    @staticmethod
    def _failure(message: str) -> GenerationResult:
        """Represent a generation configuration error."""

        return GenerationResult(
            output="",
            latency_ms=0.0,
            prompt_tokens=None,
            completion_tokens=None,
            attempts=0,
            error=message,
        )

    @staticmethod
    def _unwrap_dsl(
        generation: GenerationResult,
    ) -> GenerationResult:
        """Extract a DSL query from a structured JSON output."""

        if generation.error is not None:
            return generation

        try:
            data = json.loads(generation.output)
            query = data["query"]

            if not isinstance(query, str):
                raise TypeError("Query must be a string.")

            return replace(
                generation,
                output=query,
            )

        except (ValueError, KeyError, TypeError):
            return replace(
                generation,
                error="Invalid structured DSL response.",
            )

    def run(
        self,
        case: TestCase,
        method: GenerationMethod,
        prompt: str,
        validator: Validator,
        json_schema: Optional[dict[str, Any]] = None,
        grammar: Optional[str] = None,
    ) -> BenchmarkResult:
        """Run one generation method on one test case."""

        if method == GenerationMethod.BASELINE:

            generation = self.client.generate(prompt)

        elif method == GenerationMethod.STRUCTURED:

            if json_schema is None:
                generation = self._failure(
                    "JSON Schema is required for M2."
                )
            else:
                structured_prompt = prompt

                if case.task == TaskType.DSL:
                    structured_prompt += (
                        '\nReturn the DSL query inside a JSON '
                        'object with a string field named "query".'
                    )

                generation = self.client.generate(
                    structured_prompt,
                    json_schema=json_schema,
                )

                if case.task == TaskType.DSL:
                    generation = self._unwrap_dsl(
                        generation
                    )

        elif method == GenerationMethod.GRAMMAR:

            if not grammar:
                generation = self._failure(
                    "A GBNF grammar is required for M3."
                )
            else:
                generation = self.client.generate(
                    prompt,
                    grammar=grammar,
                )

        elif method == GenerationMethod.POST_VALIDATION:

            return self._post_validation(
                case,
                prompt,
                validator,
            )

        else:
            raise ValueError(
                f"Unknown generation method: {method}"
            )

        validation = self._validate(
            generation,
            case,
            validator,
        )

        return BenchmarkResult(
            case_id=case.case_id,
            task=case.task,
            method=method,
            generation=generation,
            validation=validation,
        )

    def _post_validation(
        self,
        case: TestCase,
        prompt: str,
        validator: Validator,
    ) -> BenchmarkResult:
        """Generate, validate and retry when necessary."""

        start_time = time.perf_counter()

        current_prompt = prompt

        total_prompt_tokens = 0
        total_completion_tokens = 0

        prompt_tokens_known = True
        completion_tokens_known = True

        for attempt in range(1, self.max_attempts + 1):

            generation = self.client.generate(
                current_prompt
            )

            if generation.prompt_tokens is None:
                prompt_tokens_known = False
            else:
                total_prompt_tokens += (
                    generation.prompt_tokens
                )

            if generation.completion_tokens is None:
                completion_tokens_known = False
            else:
                total_completion_tokens += (
                    generation.completion_tokens
                )

            validation = self._validate(
                generation,
                case,
                validator,
            )

            # Stop if syntax and business constraints
            # have been independently validated.
            if (
                generation.error is None
                and validation.valid
            ):
                break

            # Do not retry an unavailable backend.
            if generation.error is not None:
                break

            # Do not expose expected benchmark answers.
            # Only provide generic validation feedback.
            current_prompt = (
                prompt
                + "\n\nYour previous output was invalid."
                + "\nPrevious output:\n"
                + generation.output
                + "\nCorrect the output format and "
                + "respect all stated constraints."
                + "\nReturn only the corrected output."
            )

        generation = replace(
            generation,
            latency_ms=(
                time.perf_counter() - start_time
            ) * 1000,
            prompt_tokens=(
                total_prompt_tokens
                if prompt_tokens_known
                else None
            ),
            completion_tokens=(
                total_completion_tokens
                if completion_tokens_known
                else None
            ),
            attempts=attempt,
        )

        return BenchmarkResult(
            case_id=case.case_id,
            task=case.task,
            method=GenerationMethod.POST_VALIDATION,
            generation=generation,
            validation=validation,
        )
