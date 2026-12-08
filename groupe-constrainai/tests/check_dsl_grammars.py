"""Optional native language comparison, separate from the pytest suite.

Run from project root: .venv/bin/python tests/check_dsl_grammars.py /tmp/check_dsl_gbnf
The helper uses internal llama.cpp symbols; see docs/DSL.md.
"""
import argparse
import itertools
import json
from pathlib import Path
import subprocess
import sys

# Permit direct execution from the project root without installing the project.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lark import UnexpectedInput
from src.validators.dsl_validator import ROOT, parse_query


def main(executable):
    cases = json.loads((ROOT / 'data/dsl_cases.json').read_text(encoding='utf-8'))
    queries = [c['expected']['query'] for c in cases if 'query' in c['expected']]
    for category, field, op, number in itertools.product(
        ('laptop','monitor','keyboard','mouse'),
        ('price','ram_gb','storage_gb','screen_inches','stock'),
        ('=','!=','<','<=','>','>='), ('0','000.50','800')):
        queries.append(f'FIND {category} WHERE {field}{op}{number}')
    queries += ['FIND laptop WHERE price<=350 OR ram_gb>=32 AND stock>0',
                '\nFIND\tmouse\r\n', 'FIND laptop WHERE price<800 AND stock>0 OR ram_gb=32',
                'FIND laptop WHERE price<800 OR stock>0 AND ram_gb=32 OR price=0',
                'FIND mouse WHERE price<10 AND price>=10',
                'FIND monitor WHERE price=1 OR stock=0 AND screen_inches>24 AND price<2']
    queries += ['', 'find laptop', 'FIND tablet', 'FINDlaptop', 'FIND laptopWHERE price=1',
                'FIND laptop WHERE price=1AND stock=1', 'FIND laptop;',
                'FIND laptop WHERE price==1', 'FIND laptop WHERE price=-1',
                'FIND laptop WHERE price=1e2', 'FIND laptop WHERE price=.5',
                'FIND laptop WHERE price=1.', 'FIND laptop WHERE brand=1',
                'FIND laptop WHERE (price=1)', 'FIND laptop WHERE price=',
                'FIND laptop\u00a0WHERE price=1', 'FIND laptop WHERE price=1 OR',
                'FIND laptop WHERE price=1 ORstock=0', 'FIND laptop WHERE price=NaN']
    for query in queries:
        try:
            parse_query(query)
            accepted = True
        except (UnexpectedInput, ValueError):
            accepted = False
        result = subprocess.run([executable, str(ROOT/'src/grammars/products.gbnf')],
                                input=query, text=True, capture_output=True, timeout=5)
        if result.returncode not in (0, 1):
            raise RuntimeError(f'Native checker failed: {result.returncode}: {result.stderr}')
        if (result.returncode == 0) != accepted:
            raise AssertionError(f'Grammar disagreement: {query!r}')
    print(f'Native llama.cpp GBNF/Lark agreement: {len(queries)}/{len(queries)}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', help='Path to the compiled dsl_gbnf_check helper')
    main(parser.parse_args().executable)
