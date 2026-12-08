"""
ConstrainAI - Unit tests for the shared LLM backend.

HTTP requests are mocked to ensure reproducible tests
without requiring a running LLM server.
"""

from unittest.mock import Mock, patch

import pytest
import requests

from src.llm import LLMClient, LLMConfig
from src.contracts import GenerationResult


@pytest.fixture
def client():
    """Create an independent client for testing."""

    config = LLMConfig(
        base_url="http://127.0.0.1:8080/v1",
        model="test-model",
        api_key="",
        timeout=10,
        max_tokens=128,
        temperature=0.0,
        seed=42,
    )

    return LLMClient(config)


def mock_response(
    output="Paris",
    finish_reason="stop",
    usage=None,
):
    """Build a simulated LLM server response."""

    response = Mock()

    response.json.return_value = {
        "choices": [
            {
                "message": {
                    "content": output
                },
                "finish_reason": finish_reason,
            }
        ],
        "usage": usage if usage is not None else {
            "prompt_tokens": 10,
            "completion_tokens": 2,
        },
    }

    return response


def test_successful_generation(client):
    """Check normal generation and returned metrics."""

    with patch(
        "src.llm.requests.post",
        return_value=mock_response(),
    ) as post:

        result = client.generate(
            "What is the capital of France?"
        )

        assert isinstance(result, GenerationResult)
        assert result.output == "Paris"
        assert result.error is None
        assert result.prompt_tokens == 10
        assert result.completion_tokens == 2
        assert result.total_tokens == 12
        assert result.latency_ms >= 0
        assert result.attempts == 1

        post.assert_called_once()


def test_baseline_payload(client):
    """Baseline must not enforce decoding constraints."""

    with patch(
        "src.llm.requests.post",
        return_value=mock_response(),
    ) as post:

        client.generate("Generate a response.")

        payload = post.call_args.kwargs["json"]

        assert "response_format" not in payload
        assert "grammar" not in payload
        assert payload["model"] == "test-model"
        assert payload["temperature"] == 0.0
        assert payload["max_tokens"] == 128
        assert payload["seed"] == 42
        assert payload["stream"] is False


def test_structured_output_payload(client):
    """Check JSON Schema transmission to the backend."""

    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string"}
        },
        "required": ["name"],
        "additionalProperties": False,
    }

    with patch(
        "src.llm.requests.post",
        return_value=mock_response(
            output='{"name": "Laptop"}'
        ),
    ) as post:

        result = client.generate(
            "Generate a product.",
            json_schema=schema,
        )

        payload = post.call_args.kwargs["json"]

        assert result.error is None

        assert (
            payload["response_format"]["type"]
            == "json_schema"
        )

        assert (
            payload["response_format"]
            ["json_schema"]["schema"]
            == schema
        )

        assert (
            payload["response_format"]
            ["json_schema"]["strict"]
            is True
        )

        assert "grammar" not in payload


def test_grammar_payload(client):
    """Check explicit GBNF grammar transmission."""

    grammar = 'root ::= "Laptop"'

    with patch(
        "src.llm.requests.post",
        return_value=mock_response(
            output="Laptop"
        ),
    ) as post:

        result = client.generate(
            "Generate a product category.",
            grammar=grammar,
        )

        payload = post.call_args.kwargs["json"]

        assert result.error is None
        assert payload["grammar"] == grammar
        assert "response_format" not in payload


def test_empty_prompt(client):
    """Reject an empty prompt before sending a request."""

    with patch("src.llm.requests.post") as post:

        result = client.generate("   ")

        assert result.error == "Empty generation prompt."
        assert result.output == ""
        assert result.total_tokens is None

        post.assert_not_called()


def test_conflicting_constraints(client):
    """Reject simultaneous schema and grammar constraints."""

    with patch("src.llm.requests.post") as post:

        result = client.generate(
            "Generate an output.",
            json_schema={"type": "object"},
            grammar='root ::= "test"',
        )

        assert result.error is not None
        assert result.output == ""

        post.assert_not_called()


def test_server_unavailable(client):
    """Handle an unavailable LLM server."""

    with patch(
        "src.llm.requests.post",
        side_effect=requests.exceptions.ConnectionError,
    ):

        result = client.generate("Test prompt.")

        assert result.error == "LLM server is unavailable."
        assert result.output == ""
        assert result.total_tokens is None


def test_request_timeout(client):
    """Handle a request exceeding its timeout."""

    with patch(
        "src.llm.requests.post",
        side_effect=requests.exceptions.Timeout,
    ):

        result = client.generate("Test prompt.")

        assert result.error == "LLM request timed out."
        assert result.output == ""


def test_http_error(client):
    """Handle HTTP errors returned by the server."""

    response = Mock()
    response.status_code = 500

    response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError(
            response=response
        )
    )

    with patch(
        "src.llm.requests.post",
        return_value=response,
    ):

        result = client.generate("Test prompt.")

        assert result.error == "LLM HTTP error: 500"
        assert result.output == ""


def test_invalid_server_response(client):
    """Handle an unexpected response structure."""

    response = Mock()
    response.json.return_value = {
        "unexpected": "value"
    }

    with patch(
        "src.llm.requests.post",
        return_value=response,
    ):

        result = client.generate("Test prompt.")

        assert (
            result.error
            == "Invalid LLM server response."
        )


def test_missing_token_metrics(client):
    """Missing metrics must not be invented."""

    with patch(
        "src.llm.requests.post",
        return_value=mock_response(usage={}),
    ):

        result = client.generate("Test prompt.")

        assert result.error is None
        assert result.prompt_tokens is None
        assert result.completion_tokens is None
        assert result.total_tokens is None


def test_token_limit_reached(client):
    """Detect truncated generation."""

    with patch(
        "src.llm.requests.post",
        return_value=mock_response(
            output='{"name":',
            finish_reason="length",
        ),
    ):

        result = client.generate("Generate JSON.")

        assert (
            result.error
            == "Generation reached the token limit."
        )

        assert result.output == '{"name":'


def test_empty_model_output(client):
    """Detect an empty model response."""

    with patch(
        "src.llm.requests.post",
        return_value=mock_response(output=""),
    ):

        result = client.generate("Test prompt.")

        assert (
            result.error
            == "The model returned an empty output."
        )


def test_invalid_content_type(client):
    """Reject non-text response content."""

    with patch(
        "src.llm.requests.post",
        return_value=mock_response(
            output={"name": "Laptop"}
        ),
    ):

        result = client.generate("Test prompt.")

        assert result.error == "Invalid response content."

@pytest.mark.parametrize('value',[None,''])
def test_empty_or_absent_text_configuration_keeps_historical_defaults(monkeypatch,value):
    for key in ('LLM_BASE_URL','LLM_MODEL'):
        if value is None:monkeypatch.delenv(key,raising=False)
        else:monkeypatch.setenv(key,value)
    config=LLMConfig.from_env()
    assert config.base_url=='http://127.0.0.1:8080/v1'
    assert config.model=='qwen2.5-1.5b-instruct'


def test_empty_env_example_keeps_all_historical_configuration(monkeypatch):
    from pathlib import Path
    from dotenv import dotenv_values
    example=Path(__file__).resolve().parents[1]/'.env.example'
    for key,value in dotenv_values(example).items():
        assert value==''
        monkeypatch.setenv(key,value)
    assert LLMConfig.from_env()==LLMConfig()


def test_explicit_nonempty_configuration_is_preserved(monkeypatch):
    values={'LLM_BASE_URL':'http://localhost:8080/v1','LLM_MODEL':'explicit-test-model',
            'LLM_API_KEY':'example-only','LLM_TIMEOUT':'30','LLM_MAX_TOKENS':'256',
            'LLM_TEMPERATURE':'0.2','LLM_SEED':'7'}
    for key,value in values.items():monkeypatch.setenv(key,value)
    assert LLMConfig.from_env()==LLMConfig(base_url=values['LLM_BASE_URL'],model=values['LLM_MODEL'],
        api_key='example-only',timeout=30,max_tokens=256,temperature=.2,seed=7)
