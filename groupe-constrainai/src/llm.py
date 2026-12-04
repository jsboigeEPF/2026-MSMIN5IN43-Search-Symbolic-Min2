"""
ConstrainAI - Shared LLM backend.

Communicates with a llama.cpp server through its
OpenAI-compatible HTTP API.

Supports free generation, JSON Schema and GBNF grammars.
"""

import os
import time
from dataclasses import dataclass
from typing import Any, Optional

import requests
from dotenv import load_dotenv

from src.contracts import GenerationResult


load_dotenv()


@dataclass
class LLMConfig:
    """Configuration of the shared LLM backend."""

    base_url: str = "http://127.0.0.1:8080/v1"
    model: str = "qwen2.5-1.5b-instruct"
    api_key: str = ""
    timeout: float = 120.0
    max_tokens: int = 512
    temperature: float = 0.0
    seed: int = 42

    @classmethod
    def from_env(cls):
        """Load configuration from environment variables."""

        return cls(
            base_url=os.getenv(
                "LLM_BASE_URL",
                "http://127.0.0.1:8080/v1"
            ),
            model=os.getenv(
                "LLM_MODEL",
                "qwen2.5-1.5b-instruct"
            ),
            api_key=os.getenv("LLM_API_KEY", ""),
            timeout=float(os.getenv("LLM_TIMEOUT") or "120"),
            max_tokens=int(os.getenv("LLM_MAX_TOKENS") or "512"),
            temperature=float(
                os.getenv("LLM_TEMPERATURE") or "0.0"
            ),
            seed=int(os.getenv("LLM_SEED") or "42"),
        )


class LLMClient:
    """Common generation client for all project tasks."""

    def __init__(self, config: Optional[LLMConfig] = None):
        self.config = config or LLMConfig.from_env()

    def generate(
        self,
        prompt: str,
        json_schema: Optional[dict[str, Any]] = None,
        grammar: Optional[str] = None,
    ) -> GenerationResult:
        """Generate an output with optional decoding constraints."""

        start_time = time.perf_counter()

        def elapsed_ms() -> float:
            return (time.perf_counter() - start_time) * 1000

        def failure(message: str) -> GenerationResult:
            return GenerationResult(
                output="",
                latency_ms=elapsed_ms(),
                prompt_tokens=None,
                completion_tokens=None,
                attempts=1,
                error=message,
            )

        if not prompt.strip():
            return failure("Empty generation prompt.")

        if json_schema is not None and grammar is not None:
            return failure(
                "JSON Schema and grammar cannot be used together."
            )

        url = (
            self.config.base_url.rstrip("/")
            + "/chat/completions"
        )

        headers = {
            "Content-Type": "application/json"
        }

        if self.config.api_key:
            headers["Authorization"] = (
                f"Bearer {self.config.api_key}"
            )

        payload = {
            "model": self.config.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
            "seed": self.config.seed,
            "stream": False,
        }

        # M2 - JSON Schema-based structured generation
        if json_schema is not None:
            payload["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "constrainai_output",
                    "strict": True,
                    "schema": json_schema,
                },
            }

        # M3 - Explicit grammar-guided generation
        if grammar is not None:
            payload["grammar"] = grammar

        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=self.config.timeout,
            )

            response.raise_for_status()

            data = response.json()

            choice = data["choices"][0]
            output = choice["message"]["content"]

            if not isinstance(output, str):
                return failure("Invalid response content.")

            usage = data.get("usage") or {}

            error = None

            if choice.get("finish_reason") == "length":
                error = "Generation reached the token limit."
            elif not output.strip():
                error = "The model returned an empty output."

            return GenerationResult(
                output=output,
                latency_ms=elapsed_ms(),
                prompt_tokens=usage.get("prompt_tokens"),
                completion_tokens=usage.get("completion_tokens"),
                attempts=1,
                error=error,
            )

        except requests.exceptions.Timeout:
            return failure("LLM request timed out.")

        except requests.exceptions.ConnectionError:
            return failure("LLM server is unavailable.")

        except requests.exceptions.HTTPError as exc:
            status = (
                exc.response.status_code
                if exc.response is not None
                else "unknown"
            )
            return failure(f"LLM HTTP error: {status}")

        except requests.exceptions.RequestException:
            return failure("LLM request failed.")

        except (ValueError, KeyError, IndexError, TypeError, AttributeError):
            return failure("Invalid LLM server response.")