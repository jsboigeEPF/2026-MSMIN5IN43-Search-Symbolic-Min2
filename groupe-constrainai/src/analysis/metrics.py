"""Task-specific statistics. No cross-task semantic mean is defined."""
from collections import Counter
import statistics

METHODS = ('baseline', 'structured', 'grammar', 'post_validation')


def mean(values):
    known = [v for v in values if v is not None]
    return statistics.mean(known) if known else None


def total(values):
    values = list(values)
    return None if any(v is None for v in values) else sum(values)


def rate(numerator, denominator):
    return numerator / denominator if denominator else None


def _historical_method(rows, task):
    """Reproduce the export definitions, including conditional-score coverage."""
    n = len(rows)
    ok = [r for r in rows if r['generation']['error'] is None]
    retried = [r for r in rows if len(r['attempts']) > 1]
    operational_key = 'validation' if task == 'config' else 'operational'
    scores = [(r[operational_key]['semantic_score'] if task == 'config' else r['semantic_score'])
              if r['generation']['error'] is None else None for r in rows]
    result = {
        'runs': n,
        'syntax_valid': sum(r[operational_key]['syntax_valid'] for r in ok),
        'mean_engine_latency_ms': mean([r['generation']['latency_ms'] for r in rows]),
        'mean_wall_ms': mean([r['engine_wall_ms'] for r in rows]),
        'prompt_tokens': total(r['generation']['prompt_tokens'] for r in rows),
        'completion_tokens': total(r['generation']['completion_tokens'] for r in rows),
        'total_tokens': total(r['total_tokens'] for r in rows),
        'attempts': sum(r['generation']['attempts'] for r in rows),
        'scored_runs': sum(s is not None for s in scores),
        'measurement_audit_passed': all(r['measurement_audit']['all_passed'] for r in rows),
    }
    valid = sum(r['operational_valid'] for r in ok)
    if task == 'json':
        fully = sum(r['operational_valid'] and r['exact_match'] is True for r in ok)
        result.update(
            schema_valid=sum(r['operational']['constraints_valid'] is True for r in ok),
            operational_valid=valid, fully_correct=fully, semantic_score_mean=mean(scores),
            explicit_field_score_mean=mean([r['evaluation']['explicit_field_score'] for r in ok]),
            explicit_scored_runs=sum(r['evaluation']['explicit_field_score'] is not None for r in ok),
            mean_latency_ms=result['mean_wall_ms'], llm_calls=sum(len(r['attempts']) for r in rows),
            retried_runs=len(retried), recovered_by_retry=sum(r['operational_valid'] and r['generation']['error'] is None for r in retried),
            failed_after_retry=sum(not r['operational_valid'] or r['generation']['error'] is not None for r in retried),
            generation_failures=sum(r['generation']['error'] is not None for r in rows),
            evaluation_failures=sum(r['evaluation']['status'] == 'evaluation_error' for r in rows), failures=n-valid)
        for k in ('syntax_valid', 'schema_valid', 'operational_valid', 'fully_correct'):
            result[k+'_rate'] = rate(result[k], n)
        result['failure_rate'] = rate(n-valid, n)
    elif task == 'dsl':
        # Preserve the historical report's F1 availability (invalid DSL has no F1).
        result.update(operational_valid=valid,
                      semantic_valid=sum(r['evaluation']['semantic_valid'] is True for r in ok),
                      exact_match=sum(r['evaluation']['exact_match'] is True for r in rows),
                      mean_semantic_score=mean(scores),
                      conditions_equivalent=sum(r['evaluation']['conditions_equivalent'] is True for r in rows),
                      generation_errors=sum(r['generation']['error'] is not None for r in rows),
                      evaluation_errors=sum(r['evaluation']['status'] == 'evaluation_error' for r in rows))
        for k in ('f1', 'precision', 'recall'):
            values = [r['evaluation'][k] for r in rows]
            result['mean_'+k] = mean(values)
            result[k+'_available_runs'] = sum(v is not None for v in values)
    else:
        statuses = Counter(r['details']['status'] for r in rows)
        violations = Counter(code for r in rows for code in set(r['details']['violations']))
        result.update(syntax_rate=rate(result['syntax_valid'], n),
                      structure_valid=sum(r['details']['structure_valid'] is True for r in ok),
                      constraints_satisfied=valid, constraint_rate=rate(valid, n),
                      valid_configurations=statuses['valid'], invalid_configurations=statuses['invalid_configuration'],
                      correct_refusals=statuses['correct_refusal'], wrong_refusals=statuses['wrong_refusal'],
                      solver_unknown=statuses['unknown'], evaluation_errors=statuses['evaluation_error'],
                      generation_errors=statuses['generation_error'], mean_semantic_score=mean(scores),
                      llm_calls=sum(len(r['attempts']) for r in rows), retried_runs=len(retried),
                      recovered_by_retry=sum(r['operational_valid'] for r in retried),
                      failed_after_retry=sum(not r['operational_valid'] for r in retried), violations=dict(violations))
        result['structure_rate'] = rate(result['structure_valid'], n)
    return result


def historical_summary(rows, task):
    def by_method(group):
        return {m: _historical_method([r for r in group if r['method'] == m], task) for m in METHODS}
    if task == 'config':
        groups = {'evaluable': [r for r in rows if r['evaluable']],
                  'feasible': [r for r in rows if r['expected_feasible'] is True],
                  'infeasible': [r for r in rows if r['expected_feasible'] is False],
                  'invalid_requirements': [r for r in rows if not r['evaluable']]}
        return {k: by_method(v) for k, v in groups.items() if v}
    supported = [r for r in rows if r['evaluation']['include_in_supported_metrics']] if task == 'dsl' else rows
    return by_method(supported)


def aggregate(records, scope='primary'):
    """One row per run/task/method/scope. Unknown values retain None and n_known."""
    if scope not in ('primary', 'special', 'all', 'feasible', 'infeasible'):
        raise ValueError('Unknown analysis scope: '+scope)
    selected = [r for r in records if scope == 'all' or
                (scope == 'primary' and r['primary']) or
                (scope == 'special' and not r['primary']) or r['group'] == scope]
    keys = sorted({(r['run_id'], r['task'], r['method']) for r in selected})
    output = []
    for run_id, task, method in keys:
        rows = [r for r in selected if (r['run_id'], r['task'], r['method']) == (run_id, task, method)]
        n = len(rows)
        d = dict(run_id=run_id, task=task, method=method, version=rows[0]['version'], suite=rows[0]['suite'], scope=scope, n=n)
        for key in ('syntax_valid', 'operational_valid', 'strict_success', 'structure_valid', 'conditions_equivalent', 'exact_match'):
            values = [r[key] for r in rows]
            known = [v for v in values if v is not None]
            d[key+'_count'] = sum(v is True for v in known)
            d[key+'_n'] = len(known)
            d[key+'_rate'] = rate(d[key+'_count'], len(known))
        # Failures to produce an evaluable DSL are not silently dropped from main rates.
        d['structure_valid_all_rate'] = rate(d['structure_valid_count'], n)
        d['conditions_equivalent_all_rate'] = rate(d['conditions_equivalent_count'], n) if task == 'dsl' else None
        d['exact_match_all_rate'] = rate(d['exact_match_count'], n) if task == 'dsl' else None
        for key in ('semantic_score', 'explicit_field_score', 'f1', 'precision', 'recall', 'wall_ms', 'engine_ms'):
            values = [r[key] for r in rows]
            d[key+'_mean'] = mean(values)
            d[key+'_n'] = sum(v is not None for v in values)
        d['wall_ms_median'] = statistics.median(r['wall_ms'] for r in rows) if all(r['wall_ms'] is not None for r in rows) else None
        for key in ('prompt_tokens', 'completion_tokens', 'total_tokens'):
            values = [r[key] for r in rows]
            d[key] = total(values)
            d[key+'_n'] = sum(v is not None for v in values)
            # Missing usage prevents an apparently precise per-request mean.
            d[key+'_mean'] = d[key] / n if d[key] is not None else None
        for key in ('llm_calls', 'retried', 'operational_recovery', 'semantic_recovery', 'retry_failed', 'generation_error', 'evaluation_error'):
            d[key] = sum(r[key] if key == 'llm_calls' else bool(r[key]) for r in rows)
        for key in ('hallucinations', 'null_analyzed', 'null_total', 'provided_correct', 'provided_analyzed', 'provided_total', 'provided_erased'):
            values = [r[key] for r in rows]
            d[key] = total(values)
        d['hallucination_rate'] = rate(d['hallucinations'], d['null_analyzed']) if d['null_analyzed'] is not None else None
        d['fact_accuracy_valid_coverage'] = rate(d['provided_correct'], d['provided_analyzed']) if d['provided_analyzed'] is not None else None
        for status in ('valid', 'correct_refusal', 'wrong_refusal', 'unknown', 'invalid_configuration', 'evaluation_error'):
            d[status+'_count'] = sum(r['status'] == status for r in rows) if task == 'config' else None
        output.append(d)
    return output
