"""Offline llama.cpp compilation/recognition, never generation or model loading.

Arguments: native recognizer, native schema converter, optional --report JSON.
See docs/JSON_COMPATIBILITY.md for building against the installed exact version.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import jsonschema

ROOT = Path(__file__).resolve().parents[1]


def check(recognizer, converter):
    schema_path = ROOT / "data/product_schema.json"
    schema = json.loads(schema_path.read_text(encoding='utf-8'))
    cases = json.loads((ROOT / "data/json_cases.json").read_text(encoding='utf-8'))
    converted = subprocess.run([converter, str(schema_path)], text=True, capture_output=True,
                               check=True, timeout=30)
    fixtures = [(c["case_id"], c["expected"]) for c in cases]
    valid = dict(cases[0]["expected"])
    for key, value in [("price", -1), ("price", 100001), ("ram_gb", 0),
                       ("ram_gb", 1025), ("storage_gb", 0), ("screen_inches", 101),
                       ("ports", ["USB-A", "USB-A"]), ("ports", ["VGA"]),
                       ("name", ""), ("category", "desktop"), ("price", True)]:
        data = deepcopy(valid)
        data[key] = value
        fixtures.append((f"{key}={value!r}", data))
    missing = deepcopy(valid)
    del missing["id"]
    fixtures += [("missing field", missing), ("extra field", {**valid, "extra": 1})]
    results = []
    with tempfile.TemporaryDirectory() as temp:
        derived = Path(temp) / "schema.gbnf"
        derived.write_text(converted.stdout)
        for label, grammar in [("M2_schema_conversion", derived),
                               ("M3_explicit", ROOT / "src/grammars/json_product.gbnf")]:
            observations = []
            for name, data in fixtures:
                output = json.dumps(data, ensure_ascii=True, separators=(",", ":"))
                result = subprocess.run([recognizer, str(grammar)], input=output, text=True,
                                        capture_output=True, timeout=5)
                if result.returncode not in (0, 1):
                    raise RuntimeError(f"Native grammar initialization failed for {label}.")
                observations.append({"case": name, "schema_valid": jsonschema.Draft202012Validator(schema).is_valid(data),
                                     "accepted": result.returncode == 0})
            references = observations[:30]
            if not all(r["accepted"] for r in references):
                raise RuntimeError(f"A reference cannot be represented by {label}.")
            results.append({"method": label, "references_accepted": sum(r["accepted"] for r in references),
                            "observations": observations})
    return {
        "kind": "offline_native_compatibility_no_generation", "model_loaded": False,
        "schema_sha256": hashlib.sha256(schema_path.read_bytes()).hexdigest(),
        "grammar_sha256": hashlib.sha256((ROOT / "src/grammars/json_product.gbnf").read_bytes()).hexdigest(),
        "converted_grammar_sha256": hashlib.sha256(converted.stdout.encode()).hexdigest(),
        "converter_stderr": converted.stderr.strip(), "results": results,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recognizer")
    parser.add_argument("converter")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report = check(args.recognizer, args.converter)
    if args.report:
        with args.report.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(report, indent=2) + "\n")
    for result in report["results"]:
        accepted_invalid = [r["case"] for r in result["observations"] if r["accepted"] and not r["schema_valid"]]
        print(result["method"], f"{result['references_accepted']}/30 references accepted;",
              "accepted but schema-invalid:", accepted_invalid)
