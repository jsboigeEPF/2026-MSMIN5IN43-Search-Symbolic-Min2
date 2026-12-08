"""Explicit-action live integration. References are evaluated only after ALL calls.

No experiment directory is written. This service is injectable for offline tests.
"""
from copy import deepcopy
from dataclasses import asdict,replace
from datetime import datetime,timezone
import json
import time
import requests
from src.contracts import TestCase,TaskType,GenerationMethod
from src.methods import GenerationEngine
from src.llm import LLMClient,LLMConfig
from src.check_dsl_live import RecordingClient,audit_run,preflight
from src.tasks import json_task,dsl_task,config_task
from src.validators import json_validator,dsl_validator,z3_validator
from src.analysis.archives import _normalize

PROTOCOL={'temperature':0.0,'seed':42,'max_tokens':512,'timeout':120.0}


def configuration():
    config=LLMConfig.from_env()
    if config.model!='qwen2.5-1.5b-instruct' or any(getattr(config,k)!=v for k,v in PROTOCOL.items()):
        raise ValueError('Local settings differ from the documented model/protocol. Check your environment; the app does not edit it.')
    return config


def check_server(config=None):
    config=config or configuration()
    try:
        server=preflight(config)
        if 'q4_k_m' not in server.get('model_filename','').lower():
            raise ValueError('The server does not confirm the expected Q4_K_M model.')
        return server
    except (requests.RequestException,OSError) as exc:
        raise RuntimeError('Local llama.cpp is unavailable. Use Experiments for the complete offline demonstration.') from exc


def public_case(case):
    context={'requirements':deepcopy(case.context.get('requirements'))} if case.task==TaskType.CONFIG else {}
    return replace(case,expected=None,context=context)


def resources(task):
    if task==TaskType.JSON:return json_task.build_prompt,json_task.get_schema(),json_task.load_grammar(),json_validator.validate
    if task==TaskType.DSL:return dsl_task.build_prompt,dsl_task.QUERY_SCHEMA,dsl_task.load_grammar(),dsl_validator.validate
    return config_task.build_prompt,config_task.CONFIG_SCHEMA,config_task.load_grammar(),z3_validator.validate


def interpret(task,output,operational_valid,case):
    """Use existing parsers/catalog execution; never remove fences or repair text."""
    result={}
    try:
        if task==TaskType.DSL and operational_valid:
            query=dsl_validator.parse_query(output)
            ids=dsl_validator.execute_query(query,config_task.load_catalog())
            result['parsed_query']={'category':query.category,'groups':[[{'field':f,'operator':op,'value':str(v)} for f,op,v in g] for g in query.groups]}
            result['products']=[p for p in config_task.load_catalog() if p['id'] in ids]
        elif task!=TaskType.DSL:
            obj=json.loads(output)
            result['object']=obj
            if task==TaskType.CONFIG and isinstance(obj,dict):
                result['products']=[p for p in config_task.load_catalog() if p['id'] in obj.values()]
    except (ValueError,TypeError,KeyError) as exc:
        result['interpretation_error']=str(exc)
    return result


def run_demo(case,methods,client=None,config=None,verify_server=True):
    """Run one explicitly requested demonstration batch, not a benchmark."""
    methods=[GenerationMethod(m) for m in methods]
    if len(methods) not in (1,4) or len(set(methods))!=len(methods):raise ValueError('Select one method or the four different methods.')
    if not case.prompt.strip():raise ValueError('Enter a non-empty request.')
    if case.task==TaskType.CONFIG:
        z3_validator.check_requirements(case.context.get('requirements'))
    config=config or configuration()
    server=check_server(config) if verify_server else {'verification':'simulated client; no network'}
    recorder=RecordingClient(client or LLMClient(config))
    engine=GenerationEngine(client=recorder,max_attempts=3)
    public=public_case(case);builder,schema,grammar,validator=resources(case.task)
    prompt=builder(public);pending=[]
    for method in methods:
        recorder.attempts=[]
        start=time.perf_counter()
        result=engine.run(public,method,prompt,validator,json_schema=schema,grammar=grammar)
        wall=(time.perf_counter()-start)*1000
        raw={'sequence':len(pending)+1,'case_id':case.case_id,'request':case.prompt,'method':method.value,
             'generation':asdict(result.generation),'total_tokens':result.generation.total_tokens,
             'operational_valid':result.generation.error is None and result.validation.valid,
             'engine_wall_ms':wall,'attempt_count':len(recorder.attempts),'attempts':deepcopy(recorder.attempts),
             'measurement_audit':audit_run(result.generation,recorder.attempts,method,wall)}
        raw['validation' if case.task==TaskType.CONFIG else 'operational']=asdict(result.validation)
        pending.append(raw)
    # The reference is deliberately not accessed anywhere in the generation loop.
    output=[]
    for raw in pending:
        g=raw['generation'];available=case.expected is not None
        details=None
        if case.task==TaskType.CONFIG and g['error'] is None:
            validation,details=z3_validator.analyze(g['output'],public)
            raw.update(details=details,validation=asdict(validation),operational_valid=validation.valid,
                       expected_feasible=case.expected['feasible'] if available else None,
                       evaluable=(case.expected.get('feasible') is not None) if available else False,
                       attempt_statuses=[z3_validator.analyze(a['generation']['output'],public)[1]['status'] if a['generation']['error'] is None else 'generation_error' for a in raw['attempts']])
        elif case.task==TaskType.CONFIG:
            raw.update(details={'status':'generation_error','structure_valid':None,'violations':[],'skipped':[],
                                'solver_status':None,'feasibility':None,'total_price':None},
                       expected_feasible=case.expected['feasible'] if available else None,
                       evaluable=(case.expected.get('feasible') is not None) if available else False,
                       attempt_statuses=['generation_error']*len(raw['attempts']))
        elif available:
            evaluator=json_validator.evaluate if case.task==TaskType.JSON else dsl_validator.evaluate
            scored,metrics=evaluator(g['output'],case)
            if g['error'] is not None:
                metrics.update(status='generation_error',semantic_score=None,explicit_field_score=None,exact_match=False,semantic_valid=False)
            raw.update(evaluation=metrics,semantic_score=scored.semantic_score if g['error'] is None else None)
            if case.task==TaskType.JSON:raw['exact_match']=metrics['exact_match'] if g['error'] is None else False
        if available:
            normalized=_normalize(raw,case.task.value,'live-demo','active','demo',{case.case_id:asdict(case)})
        else:
            op=raw['validation' if case.task==TaskType.CONFIG else 'operational']
            normalized={'task':case.task.value,'case_id':case.case_id,'method':raw['method'],'request':case.prompt,
                        'archive_record':raw,'syntax_valid':op['syntax_valid'],'structure_valid':op['constraints_valid'],
                        'operational_valid':raw['operational_valid'],'strict_success':None,'semantic_score':None,
                        'explicit_field_score':None,'status':raw.get('details',{}).get('status','no_reference'),
                        'total_tokens':raw['total_tokens'],'wall_ms':raw['engine_wall_ms'],'llm_calls':len(raw['attempts']),
                        'primary':False,'group':'custom_no_reference','generation_error':g['error']}
        normalized.update(reference_available=available,origin='Live Demo — not an experimental result',
                          interpretation=interpret(case.task,g['output'],raw['operational_valid'],public),
                          reference=deepcopy(case.expected),public_requirements=public.context.get('requirements'))
        output.append(normalized)
    return {'origin':'Live Demo — not an experimental result','created_utc':datetime.now(timezone.utc).isoformat(),
            'configuration':{k:getattr(config,k) for k in ('base_url','model',*PROTOCOL)},'max_attempts':3,
            'server':server,'results':output}
