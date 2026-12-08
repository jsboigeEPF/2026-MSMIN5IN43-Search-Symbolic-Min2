
"""
ConstrainAI - Unit tests for shared generation methods.

Tests the four generation strategies using a mocked LLM
client and independent validators.
"""

from unittest.mock import Mock

import pytest

from src.contracts import (
    BenchmarkResult,
    GenerationMethod,
    GenerationResult,
    TaskType,
    TestCase as BenchmarkCase,
    ValidationResult,
)

from src.llm import LLMClient
from src.methods import GenerationEngine


# --------------------------------------------------
# Shared fixtures
# --------------------------------------------------

@pytest.fixture
def case():
    return BenchmarkCase(
        case_id="JSON-TEST-01",
        task=TaskType.JSON,
        prompt="Generate a laptop description.",
        expected={"name": "Laptop"},
    )


@pytest.fixture
def client():
    return Mock(spec=LLMClient)


@pytest.fixture
def engine(client):
    return GenerationEngine(
        client=client,
        max_attempts=3,
    )


@pytest.fixture
def validator():
    return Mock(
        return_value=ValidationResult(
            syntax_valid=True,
            constraints_valid=True,
            semantic_score=1.0,
            errors=[],
        )
    )


@pytest.fixture
def schema():
    return {
        "type": "object",
        "properties": {
            "name": {"type": "string"}
        },
        "required": ["name"],
        "additionalProperties": False,
    }


def make_generation(
    output='{"name": "Laptop"}',
    prompt_tokens=20,
    completion_tokens=10,
    error=None,
):
    return GenerationResult(
        output=output,
        latency_ms=100.0,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        attempts=1,
        error=error,
    )


def invalid_validation():
    return ValidationResult(
        syntax_valid=False,
        constraints_valid=None,
        semantic_score=0.0,
        errors=["Invalid output format."],
    )


# --------------------------------------------------
# M1 - Baseline
# --------------------------------------------------

def test_baseline_generation(
    engine, client, case, validator
):
    client.generate.return_value = make_generation()

    result = engine.run(
        case=case,
        method=GenerationMethod.BASELINE,
        prompt=case.prompt,
        validator=validator,
    )

    client.generate.assert_called_once_with(
        case.prompt
    )

    validator.assert_called_once_with(
        '{"name": "Laptop"}',
        case,
    )

    assert isinstance(result, BenchmarkResult)
    assert result.case_id == case.case_id
    assert result.task == TaskType.JSON
    assert result.method == GenerationMethod.BASELINE
    assert result.validation.valid
    assert result.generation.total_tokens == 30
    assert result.generation.attempts == 1


# --------------------------------------------------
# M2 - Structured outputs
# --------------------------------------------------

def test_structured_generation(
    engine, client, case, validator, schema
):
    client.generate.return_value = make_generation()

    result = engine.run(
        case=case,
        method=GenerationMethod.STRUCTURED,
        prompt=case.prompt,
        validator=validator,
        json_schema=schema,
    )

    client.generate.assert_called_once_with(
        case.prompt,
        json_schema=schema,
    )

    assert result.validation.valid
    assert result.generation.error is None


def test_structured_missing_schema(
    engine, client, case, validator
):
    result = engine.run(
        case=case,
        method=GenerationMethod.STRUCTURED,
        prompt=case.prompt,
        validator=validator,
    )

    assert not result.validation.valid
    assert result.generation.attempts == 0
    assert result.generation.error == (
        "JSON Schema is required for M2."
    )

    client.generate.assert_not_called()
    validator.assert_not_called()


def test_structured_dsl_unwrapping(
    engine, client, validator
):
    case = BenchmarkCase(
        case_id="DSL-TEST-01",
        task=TaskType.DSL,
        prompt="Generate a product search query.",
        expected=["P01"],
    )

    query = "FIND laptop"

    schema = {
        "type": "object",
        "properties": {
            "query": {"type": "string"}
        },
        "required": ["query"],
    }

    client.generate.return_value = make_generation(
        output='{"query": "FIND laptop"}'
    )

    result = engine.run(
        case=case,
        method=GenerationMethod.STRUCTURED,
        prompt=case.prompt,
        validator=validator,
        json_schema=schema,
    )

    args, kwargs = client.generate.call_args

    assert case.prompt in args[0]
    assert '"query"' in args[0]
    assert kwargs["json_schema"] == schema

    assert result.generation.output == query

    validator.assert_called_once_with(query, case)


@pytest.mark.parametrize(
    "output",
    [
        "not json",
        "{}",
        '{"query": 123}',
        "[]",
    ],
)
def test_invalid_structured_dsl(
    engine, client, validator, output
):
    case = BenchmarkCase(
        case_id="DSL-TEST-02",
        task=TaskType.DSL,
        prompt="Generate a DSL query.",
        expected=[],
    )

    client.generate.return_value = make_generation(
        output=output
    )

    result = engine.run(
        case=case,
        method=GenerationMethod.STRUCTURED,
        prompt=case.prompt,
        validator=validator,
        json_schema={"type": "object"},
    )

    assert not result.validation.valid
    assert result.generation.error == (
        "Invalid structured DSL response."
    )

    validator.assert_not_called()


# --------------------------------------------------
# M3 - Grammar-guided decoding
# --------------------------------------------------

def test_grammar_generation(
    engine, client, case, validator
):
    grammar = 'root ::= "YES" | "NO"'

    client.generate.return_value = make_generation(
        output="YES"
    )

    result = engine.run(
        case=case,
        method=GenerationMethod.GRAMMAR,
        prompt=case.prompt,
        validator=validator,
        grammar=grammar,
    )

    client.generate.assert_called_once_with(
        case.prompt,
        grammar=grammar,
    )

    assert result.generation.output == "YES"
    assert result.validation.valid


def test_grammar_missing_constraint(
    engine, client, case, validator
):
    result = engine.run(
        case=case,
        method=GenerationMethod.GRAMMAR,
        prompt=case.prompt,
        validator=validator,
    )

    assert not result.validation.valid
    assert result.generation.attempts == 0
    assert result.generation.error == (
        "A GBNF grammar is required for M3."
    )

    client.generate.assert_not_called()
    validator.assert_not_called()


# --------------------------------------------------
# M4 - Post-validation and retries
# --------------------------------------------------

def test_post_validation_first_attempt(
    engine, client, case, validator
):
    client.generate.return_value = make_generation()

    result = engine.run(
        case=case,
        method=GenerationMethod.POST_VALIDATION,
        prompt=case.prompt,
        validator=validator,
    )

    assert result.validation.valid
    assert result.generation.attempts == 1
    assert result.generation.total_tokens == 30

    assert client.generate.call_count == 1
    assert validator.call_count == 1


def test_post_validation_retry(
    engine, client, case, validator
):
    client.generate.side_effect = [
        make_generation(
            output="invalid output",
            prompt_tokens=20,
            completion_tokens=5,
        ),
        make_generation(
            prompt_tokens=40,
            completion_tokens=10,
        ),
    ]

    validator.side_effect = [
        invalid_validation(),
        ValidationResult(
            syntax_valid=True,
            constraints_valid=True,
            semantic_score=1.0,
        ),
    ]

    result = engine.run(
        case=case,
        method=GenerationMethod.POST_VALIDATION,
        prompt=case.prompt,
        validator=validator,
    )

    assert result.validation.valid
    assert result.generation.attempts == 2

    assert client.generate.call_count == 2
    assert validator.call_count == 2

    assert result.generation.prompt_tokens == 60
    assert result.generation.completion_tokens == 15
    assert result.generation.total_tokens == 75

    retry_prompt = (
        client.generate.call_args_list[1].args[0]
    )

    assert "invalid output" in retry_prompt
    assert case.prompt in retry_prompt


def test_post_validation_max_attempts(
    engine, client, case, validator
):
    client.generate.return_value = make_generation(
        output="invalid"
    )

    validator.return_value = invalid_validation()

    result = engine.run(
        case=case,
        method=GenerationMethod.POST_VALIDATION,
        prompt=case.prompt,
        validator=validator,
    )

    assert not result.validation.valid
    assert result.generation.attempts == 3

    assert client.generate.call_count == 3
    assert validator.call_count == 3

    assert result.generation.total_tokens == 90


def test_post_validation_constraint_failure(
    engine, client, case, validator
):
    client.generate.return_value = make_generation()

    validator.side_effect = [
        ValidationResult(
            syntax_valid=True,
            constraints_valid=False,
            semantic_score=0.0,
            errors=["Constraint violation."],
        ),
        ValidationResult(
            syntax_valid=True,
            constraints_valid=True,
            semantic_score=1.0,
        ),
    ]

    result = engine.run(
        case=case,
        method=GenerationMethod.POST_VALIDATION,
        prompt=case.prompt,
        validator=validator,
    )

    assert result.validation.valid
    assert result.generation.attempts == 2


def test_post_validation_backend_error(
    engine, client, case, validator
):
    client.generate.return_value = make_generation(
        output="",
        prompt_tokens=None,
        completion_tokens=None,
        error="LLM server is unavailable.",
    )

    result = engine.run(
        case=case,
        method=GenerationMethod.POST_VALIDATION,
        prompt=case.prompt,
        validator=validator,
    )

    assert not result.validation.valid
    assert result.generation.attempts == 1
    assert result.generation.total_tokens is None

    assert result.generation.error == (
        "LLM server is unavailable."
    )

    assert client.generate.call_count == 1
    validator.assert_not_called()


def test_post_validation_missing_metrics(
    engine, client, case, validator
):
    client.generate.side_effect = [
        make_generation(
            output="invalid",
            prompt_tokens=None,
            completion_tokens=5,
        ),
        make_generation(
            prompt_tokens=40,
            completion_tokens=10,
        ),
    ]

    validator.side_effect = [
        invalid_validation(),
        ValidationResult(
            syntax_valid=True,
            constraints_valid=True,
            semantic_score=1.0,
        ),
    ]

    result = engine.run(
        case=case,
        method=GenerationMethod.POST_VALIDATION,
        prompt=case.prompt,
        validator=validator,
    )

    assert result.validation.valid
    assert result.generation.attempts == 2
    assert result.generation.prompt_tokens is None
    assert result.generation.completion_tokens == 15
    assert result.generation.total_tokens is None


def test_post_validation_latency(
    engine, client, case, validator, monkeypatch
):
    times = iter([10.0, 10.25])

    monkeypatch.setattr(
        "src.methods.time.perf_counter",
        lambda: next(times),
    )

    client.generate.return_value = make_generation()

    result = engine.run(
        case=case,
        method=GenerationMethod.POST_VALIDATION,
        prompt=case.prompt,
        validator=validator,
    )

    assert result.generation.latency_ms == (
        pytest.approx(250.0)
    )


def test_retry_does_not_expose_expected_answer(
    engine, client, case, validator
):
    secret = "EXPECTED_ANSWER_FOR_EVALUATION"

    case.expected = secret

    client.generate.side_effect = [
        make_generation(output="invalid"),
        make_generation(),
    ]

    validator.side_effect = [
        ValidationResult(
            syntax_valid=False,
            constraints_valid=None,
            semantic_score=0.0,
            errors=[secret],
        ),
        ValidationResult(
            syntax_valid=True,
            constraints_valid=True,
            semantic_score=1.0,
        ),
    ]

    engine.run(
        case=case,
        method=GenerationMethod.POST_VALIDATION,
        prompt=case.prompt,
        validator=validator,
    )

    for call in client.generate.call_args_list:
        assert secret not in call.args[0]


# --------------------------------------------------
# Error handling and configuration
# --------------------------------------------------

def test_baseline_generation_error(
    engine, client, case, validator
):
    client.generate.return_value = make_generation(
        output="",
        error="LLM request timed out.",
    )

    result = engine.run(
        case=case,
        method=GenerationMethod.BASELINE,
        prompt=case.prompt,
        validator=validator,
    )

    assert not result.validation.valid
    assert result.validation.semantic_score is None

    assert result.validation.errors == [
        "LLM request timed out."
    ]

    validator.assert_not_called()


@pytest.mark.parametrize("max_attempts", [0, -1, 4])
def test_invalid_max_attempts(
    client, max_attempts
):
    with pytest.raises(ValueError):
        GenerationEngine(
            client=client,
            max_attempts=max_attempts,
        )


def test_unknown_generation_method(
    engine, client, case, validator
):
    with pytest.raises(ValueError):
        engine.run(
            case=case,
            method="unknown",
            prompt=case.prompt,
            validator=validator,
        )

    client.generate.assert_not_called()
