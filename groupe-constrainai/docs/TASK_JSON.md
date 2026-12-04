
# Task 1 - Structured JSON Generation

## 1. Objective

Transform a natural language description of computer equipment into a valid JSON object that respects a predefined JSON Schema.

This task evaluates whether constrained generation improves JSON validity without reducing the semantic quality of the generated content.

## 2. Example

User input:

"Create a product description for a laptop with 16 GB of RAM, a 512 GB SSD and a price of 799 euros."

Expected output:

A JSON object containing the requested product information and respecting the schema defined in data/product_schema.json.

The generated values must preserve the information provided by the user.

## 3. Files to implement

| File | Responsibility |
|---|---|
| data/product_schema.json | Define the JSON Schema and its constraints. |
| data/json_cases.json | Create synthetic benchmark cases with expected results. |
| src/tasks/json_task.py | Implement the task-specific prompt builder. |
| src/validators/json_validator.py | Implement independent JSON validation and semantic evaluation. |
| tests/test_json.py | Implement executable unit tests. |
| notebooks/benchmark_analysis.ipynb | Analyze and visualize the benchmark results of the three tasks. |

## 4. JSON Schema

Define a JSON Schema consistent with the shared computer equipment catalog.

The schema must specify the expected fields, required properties, data types, allowed categories, numerical constraints and rules for unexpected properties.

Product categories must remain consistent with data/catalog.json.

Do not modify the shared catalog or contracts without discussing the changes with the other team members.

## 5. Benchmark dataset

Create approximately 30 synthetic test cases, starting with a small subset for initial integration tests.

Include simple product descriptions, detailed descriptions, different product categories, missing information, ambiguous requests and boundary cases.

Each benchmark case must contain a unique identifier, a natural language prompt and an expected result compatible with src/contracts.py.

Expected results must never be included in the generation prompt.

For ambiguous or incomplete requests, define an explicit evaluation policy instead of expecting the model to invent missing information.

## 6. Prompt builder

Implement the following function in src/tasks/json_task.py:

    def build_prompt(case: TestCase) -> str:

The function must construct the task-specific prompt using the information provided by the benchmark case.

The shared generation engine will apply the selected generation method.

Do not implement a separate LLM engine inside this module.

## 7. Independent validator

Implement the following function in src/validators/json_validator.py:

    def validate(output: str, case: TestCase) -> ValidationResult:

The validator must independently perform the following operations:

- Parse the generated output using the Python json module.
- Detect malformed JSON.
- Validate the parsed object using jsonschema.
- Detect missing required fields.
- Detect incorrect data types and unauthorized properties.
- Check numerical constraints and allowed categories.
- Compare generated information with the expected semantic result.
- Return a ValidationResult compatible with src/contracts.py.
- Provide useful error messages when validation fails.

The validator must not silently repair invalid outputs or use another LLM to decide whether the JSON is valid.

A syntactically valid JSON object can still contain incorrect information. Structural validity and semantic correctness must therefore be evaluated separately.

## 8. Generation methods

The JSON task must support the four shared generation methods:

- M1: Baseline generation using a simple prompt.
- M2: Structured Outputs using JSON Schema.
- M3: Grammar-guided decoding using an explicit grammar.
- M4: Generation followed by independent validation and limited retries.

The common generation engine will be implemented in src/llm.py and src/methods.py.

The same independent JSON validator must be used for all four methods.

## 9. Unit tests

Implement executable pytest tests in tests/test_json.py.

Required test scenarios:

- Valid JSON respecting the schema.
- Malformed JSON.
- Missing required property.
- Incorrect data type.
- Invalid product category.
- Negative price.
- Unauthorized additional property.
- Boundary values.
- Valid JSON containing semantically incorrect information.
- Empty output.

Run the tests from the groupe-constrainai directory using:

    python -m pytest tests/test_json.py -v

Document the actual test results and correct any detected failures.

## 10. Benchmark analysis

Once the shared benchmark results are available, create notebooks/benchmark_analysis.ipynb.

The notebook must compare the four generation methods across the three project tasks.

Include the following analyses:

- Syntax validity rate.
- Overall validity rate.
- Constraint satisfaction rate where applicable.
- Semantic quality.
- Average generation latency.
- Average token consumption.
- Number of generation attempts.
- Failure analysis.
- Trade-offs between validity, semantic quality and computational cost.

Use pandas and matplotlib to create clear comparative tables and visualizations.

All graphs must use actual benchmark measurements. Do not invent experimental results or replace missing measurements with zero.

## 11. Git workflow

Work on a dedicated branch named feature/json-task.

Make regular commits with descriptive messages.

Only modify files inside groupe-constrainai.

Review the shared contracts before implementing the task.

Coordinate any modification of shared interfaces with the other team members.

Do not commit credentials, environment files, model weights, virtual environments or caches.

## 12. Expected deliverables

- Complete JSON Schema.
- Synthetic JSON benchmark dataset.
- Functional prompt builder.
- Independent JSON validator.
- Executable unit tests and documented results.
- Integration with the four shared generation methods.
- Comparative benchmark notebook.
- Documentation of limitations and observed failures.
- Visible Git contributions.
- Contribution to the presentation slides.

## 13. References

- Course notebook: 03_Structured_Outputs.ipynb.
- Course notebook: 03c_Constrained_Decoding_Python.ipynb.
- JSON Schema documentation: https://json-schema.org/
- Python jsonschema documentation: https://python-jsonschema.readthedocs.io/
- pytest documentation: https://docs.pytest.org/
