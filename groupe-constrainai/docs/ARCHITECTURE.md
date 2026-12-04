
# ConstrainAI - Architecture

## 1. Project overview

ConstrainAI is an intelligent assistant for searching and configuring computer equipment using constrained LLM generation.

The project investigates how different generation methods affect output validity, semantic quality, latency and token consumption.

The objective is to compare four generation methods across three constrained generation tasks, using independent validators to evaluate the generated outputs.

## 2. Generation tasks

### Task 1 - JSON generation

Transform a natural language product description into a structured JSON object that respects a predefined JSON Schema.

The generated output is independently validated using jsonschema.

### Task 2 - Mini-DSL generation

Transform a natural language product search request into a query that respects a formal grammar.

The query is parsed using Lark and executed against the synthetic product catalog. The returned product identifiers are compared with the expected results.

### Task 3 - Configuration under constraints

Generate a computer equipment configuration that satisfies the user's requirements, including budget, stock availability, RAM, screen size, mandatory equipment and connection compatibility.

The generated configuration is independently verified using Z3. The solver must verify the actual products selected by the LLM instead of silently replacing them with another valid configuration.

## 3. Generation methods

### M1 - Baseline

Generate an output using a simple prompt without enforcing a schema or grammar during generation.

### M2 - Structured Outputs

Use JSON Schema-based structured generation to enforce the expected output structure. For the mini-DSL task, the query is returned inside a structured JSON object and its grammar is independently validated.

### M3 - Grammar-guided decoding

Use an explicit grammar to restrict the tokens that the model can generate. The planned implementation uses llama.cpp and GBNF grammars.

### M4 - Post-validation

Generate an output, validate it independently and retry with validation feedback when the output is invalid. The maximum number of attempts is limited to three.

## 4. Shared pipeline

1. Load a benchmark test case.
2. Build the task-specific prompt.
3. Select one of the four generation methods.
4. Generate the LLM output.
5. Apply the independent task validator.
6. Evaluate semantic correctness.
7. Record latency, token consumption, attempts and errors.
8. Export the benchmark results.
9. Analyze and visualize the results in a Jupyter notebook.

## 5. Shared interfaces

All team members must use the data structures defined in src/contracts.py.

Each task module must provide a function with the following signature:

    def build_prompt(case: TestCase) -> str:

Each validator must provide a function with the following signature:

    def validate(output: str, case: TestCase) -> ValidationResult:

The expected result is reserved for evaluation and must not be included in the generation prompt.

The shared generation engine is responsible for implementing the four generation methods. Task modules must not implement separate LLM engines.

## 6. Shared dataset

The synthetic product catalog is stored in data/catalog.json.

The catalog contains 16 fictional products divided into four categories: laptop, monitor, keyboard and mouse.

All prices are expressed in euros.

Compatibility is simplified to connection-type compatibility. Physical port counts and detailed hardware compatibility are outside the initial project scope.

## 7. Benchmark metrics

The benchmark compares the following metrics:

- Syntax validity rate.
- Constraint satisfaction rate.
- Overall validity rate.
- Semantic quality score between 0 and 1.
- Total generation latency in milliseconds.
- Prompt token consumption.
- Completion token consumption.
- Total token consumption.
- Number of generation attempts.
- Generation and validation failures.

For post-validation, latency and token consumption must include all generation attempts.

Unavailable measurements must be represented by null values instead of invented results.

All generation methods should use the same model, test cases and comparable generation parameters.

## 8. Testing strategy

Each team member is responsible for implementing and testing their own task.

Tests must cover valid outputs, invalid outputs, missing fields, unexpected values, boundary conditions and relevant failure scenarios.

The configuration task must also cover infeasible requirements and solver failures.

The shared engine must handle model unavailability, timeouts and generation errors.

Integration tests must verify that the three tasks work with the shared pipeline.

## 9. Project deliverables

- Python source code.
- Independent validators.
- Synthetic datasets and benchmark cases.
- Executable pytest tests.
- Benchmark results.
- Jupyter notebook with comparative analysis and visualizations.
- Functional demonstration.
- Complete README.
- Presentation slides.
- Reproducible installation and execution instructions.

## 10. Reproducibility and security

Dependencies and model versions must be documented and fixed once validated.

API keys, credentials, real environment files, model weights, virtual environments and caches must never be committed.

The project must include an alternative demonstration plan in case the model or an external service is unavailable.

Any mocked demonstration must be clearly identified and must not be presented as a real experimental result.

## 11. References

- Course notebook: 03c_Constrained_Decoding_Python.ipynb.
- Course notebook: 03_Structured_Outputs.ipynb.
- Willard and Louf, Efficient Guided Generation for LLMs, arXiv:2307.09702.
- llama.cpp and GBNF documentation.
- JSON Schema documentation.
- Lark documentation.
- Z3 documentation.
