
"""
ConstrainAI - Shared contracts.

Common data structures for the three tasks and the four
generation methods.

All team members must respect these interfaces.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class TaskType(str, Enum):
    JSON = "json"
    DSL = "dsl"
    CONFIG = "config"


class GenerationMethod(str, Enum):
    BASELINE = "baseline"
    STRUCTURED = "structured"
    GRAMMAR = "grammar"
    POST_VALIDATION = "post_validation"


@dataclass
class TestCase:
    """Input and expected result for a benchmark case."""

    case_id: str
    task: TaskType
    prompt: str
    expected: Any
    context: dict[str, Any] = field(default_factory=dict)


@dataclass
class ValidationResult:
    """Result returned by an independent validator."""

    syntax_valid: bool
    constraints_valid: Optional[bool]
    semantic_score: Optional[float]
    errors: list[str] = field(default_factory=list)

    @property
    def valid(self) -> bool:
        return (
            self.syntax_valid
            and self.constraints_valid is not False
        )


@dataclass
class GenerationResult:
    """LLM output and generation metrics."""

    output: str
    latency_ms: float
    prompt_tokens: Optional[int]
    completion_tokens: Optional[int]
    attempts: int = 1
    error: Optional[str] = None

    @property
    def total_tokens(self) -> Optional[int]:
        if (
            self.prompt_tokens is None
            or self.completion_tokens is None
        ):
            return None

        return self.prompt_tokens + self.completion_tokens


@dataclass
class BenchmarkResult:
    """Evaluation of one test case with one method."""

    case_id: str
    task: TaskType
    method: GenerationMethod
    generation: GenerationResult
    validation: ValidationResult
