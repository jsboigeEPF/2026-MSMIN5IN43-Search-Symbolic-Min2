"""Offline analysis of frozen real archives. This command never calls an LLM.

python -m src.benchmark --output outputs/benchmark_final
python -m src.benchmark --history --output outputs/benchmark_history
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

from src.analysis import ArchiveError, FINAL_RUNS, load_experiment, load_final, load_history, aggregate
from src.analysis.archives import ROOT


def records_of(experiments):
    return [r for e in experiments for r in e.records]


def analysis_bundle(experiments):
    rows = records_of(experiments)
    summaries = [r for scope in ('primary', 'special', 'all', 'feasible', 'infeasible') for r in aggregate(rows, scope)]
    return {
        'schema_version': 1, 'offline': True, 'final_selection': FINAL_RUNS,
        'evaluation_count': len(rows), 'primary_count': sum(r['primary'] for r in rows),
        'special_count': sum(not r['primary'] for r in rows),
        'experiments': [e.provenance for e in experiments],
        'summary': summaries,
        'limitations': ['Development experiments after observation; not independent evaluation.',
                        'Semantic scores have different definitions across tasks; no pooled mean.',
                        'Latency is descriptive; cache, ordering and load are not controlled.',
                        'First T2 V1 smoke has exact per-attempt prompts but no standalone template/runner copy.'],
    }


def _csv(path, rows):
    if not rows:
        path.write_text('', encoding='utf-8'); return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=keys); writer.writeheader()
        for row in rows:
            # Empty CSV cells mean unknown; JSON/JSONL retain explicit null.
            writer.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in row.items()})


def export_analysis(experiments, output):
    """Export only into a NEW directory outside immutable results/."""
    output = Path(output).resolve()
    if output == (ROOT/'results').resolve() or (ROOT/'results').resolve() in output.parents:
        raise ValueError('Analysis exports must stay outside results/.')
    output.mkdir(parents=True, exist_ok=False)
    rows = records_of(experiments); bundle = analysis_bundle(experiments)
    (output/'analysis.json').write_text(json.dumps(bundle,ensure_ascii=False,indent=2,allow_nan=False)+'\n', encoding='utf-8')
    (output/'records.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False,allow_nan=False)+'\n' for r in rows), encoding='utf-8')
    _csv(output/'summary.csv', bundle['summary'])
    _csv(output/'evaluations.csv', [{k:v for k,v in r.items() if k != 'archive_record'} for r in rows])
    special = [r for r in rows if not r['primary']]
    (output/'special_cases.json').write_text(json.dumps(special,ensure_ascii=False,indent=2,allow_nan=False)+'\n', encoding='utf-8')
    hashes = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(output.iterdir())}
    (output/'export_checksums.json').write_text(json.dumps(hashes,indent=2)+'\n', encoding='utf-8')
    return bundle


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--history', action='store_true', help='All 15 registered experiments, kept separate')
    mode.add_argument('--run', help='Exactly one registered experiment ID')
    parser.add_argument('--output', type=Path, help='New export directory (never overwritten)')
    args = parser.parse_args(argv)
    try:
        experiments = load_history() if args.history else [load_experiment(args.run)] if args.run else load_final()
        bundle = export_analysis(experiments,args.output) if args.output else analysis_bundle(experiments)
        print(f"Offline: {len(experiments)} experiments, {bundle['evaluation_count']} evaluations, "
              f"{bundle['primary_count']} primary, {bundle['special_count']} special.")
        for e in experiments:
            print(f'{e.task}: {e.run_id} ({e.version}, {e.suite}), aggregates verified')
        for s in bundle['summary']:
            if s['scope']=='primary':
                print(f"{s['task']} {s['method']}: syntax {s['syntax_valid_count']}/{s['n']}, "
                      f"operational {s['operational_valid_count']}/{s['n']}, "
                      f"strict {s['strict_success_count']}/{s['strict_success_n']}")
        return 0
    except (ArchiveError, ValueError, OSError) as exc:
        print('Analysis refused: '+str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
