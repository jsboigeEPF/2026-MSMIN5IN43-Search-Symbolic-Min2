
# ConstrainAI - Dataset

## Provenance

The dataset is entirely synthetic and was created for the ConstrainAI academic project.

It represents a fictional catalog of computer equipment: laptops, monitors, keyboards and mice.

Product names, prices, specifications and stock values are fictional.

## Files

- catalog.json: shared product catalog.
- product_schema.json: JSON Schema for product generation.
- json_cases.json: JSON generation benchmark cases.
- dsl_cases.json: mini-DSL benchmark cases.
- config_cases.json: constrained configuration cases.

## License

The synthetic dataset is intended to be distributed under the MIT license, subject to team agreement.

## Download

No external dataset or download script is required.

## Usage

The catalog is used for DSL query execution and independent Z3 configuration validation.

Out-of-stock products and different connection types are included to test failure scenarios and constraints.

All prices are expressed in euros.
