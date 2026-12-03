"""Fixed synthetic demo adapter. No customer/path API, Store or alternate evaluator.

Private injection points support deterministic timeout/I/O controls. Public entry
accepts no options; pure Contract/compare are indivisible, pinned-input stages.
"""
import hashlib
import json
import os
from pathlib import Path
import time

from . import comparison, contract, evaluator

VERSION = 'b4-test-v1'
LIMIT_NS = 60_000_000_000
INPUT_LIMIT = OUTPUT_LIMIT = 65536
LINE_LIMIT = CHUNK = 4096
ROOT = Path(__file__).resolve().parents[1]
PINS = {
    'suite': (15670, '156f0ce462b937cac75ddf0b8d865fd74e61125220b3924e84d7f957767afc9d'),
    'baseline': (39046, 'ccba04622337281deffb39535dbd4806a9ad3dca6781b93becd645345140d770'),
    'candidate': (36598, '718e2e5deefd2e6479a9ccbd4eb55d44c47e874f7ec150b89bef9efba3635545'),
}
MESSAGES = {'E_USAGE': 'Demo accepts no arguments.', 'E_IDENTITY': 'Bundled input identity mismatch.',
            'E_LIMIT': 'Demo resource or time limit exceeded.', 'E_IO': 'Demo I/O failed.',
            'E_INTERNAL': 'Demo failed.'}


class Failure(Exception):
    def __init__(self, code, location=None, message=None):
        self.diagnostic = {'code': code, 'location': location, 'message': message or MESSAGES[code]}


class Budget:
    def __init__(self, start_ns, clock=None):
        self.start_ns = self.last_ns = start_ns
        self.deadline_ns = start_ns + LIMIT_NS
        self.clock = clock or time.monotonic_ns
        self.expired = False
        self.observed_ns = None

    def check(self, label):
        if self.expired:
            raise Failure('E_LIMIT')
        try:
            now = self.clock()
            if type(now) is not int or now < self.last_ns:
                raise ValueError
        except MemoryError:
            raise Failure('E_LIMIT') from None
        except Exception:
            raise Failure('E_INTERNAL', message='Demo clock failed.') from None
        self.last_ns = now
        if now >= self.deadline_ns:
            self.expired, self.observed_ns = True, now
            raise Failure('E_LIMIT')
        return now

    def call(self, label, function, *args):
        self.check(label + ':before')
        try:
            return function(*args)
        finally:
            # Also check exceptional returns before interpreting their result.
            self.check(label + ':after')


def json_text(value):
    return json.dumps(value, ensure_ascii=True, separators=(',', ':'), allow_nan=False).replace('|', '\\u007c')


def _read(owner, budget, opener):
    handle = None
    try:
        budget.check('open:' + owner + ':before')
        handle = opener(ROOT / 'fixtures' / 'b2' / (owner + '.json'), 'rb', buffering=0)
        budget.check('open:' + owner + ':after')
        chunks, size = [], 0
        while True:
            data = budget.call('read-chunk:' + owner, handle.read, min(CHUNK, INPUT_LIMIT + 1 - size))
            if type(data) is not bytes:
                raise OSError
            size += len(data)
            if size > INPUT_LIMIT:
                raise Failure('E_LIMIT')
            if not data:
                break
            chunks.append(data)
        raw = b''.join(chunks)
        digest = budget.call('input-hash:' + owner, lambda: hashlib.sha256(raw).hexdigest())
        if (len(raw), digest) != PINS[owner]:
            raise Failure('E_IDENTITY', {'kind': 'input', 'input': owner, 'pointer': ''})
        return raw
    finally:
        if handle is not None:
            # Cleanup is attempted even after expiry; it is not normal output/work.
            try:
                try:
                    budget.check('close:' + owner + ':before')
                finally:
                    handle.close()
            finally:
                budget.check('close:' + owner + ':after')


def resolve(documents, citation):
    suite, baseline, candidate = documents
    spaces = {('suite', 'suite'): suite, ('baseline', 'bundle'): baseline,
              ('candidate', 'bundle'): candidate,
              ('baseline', 'suite_snapshot'): baseline['suite_snapshot'],
              ('candidate', 'suite_snapshot'): candidate['suite_snapshot']}
    container = spaces[(citation['owner'], citation['container'])]
    artifacts = evaluator._index(container['artifacts'], 'artifact_id')
    artifact, value = contract._ref(citation['ref'], artifacts, ())
    if artifact['sha256'] != citation['artifact_hash']:
        raise ValueError
    return value


def _required_citations(case, assertion, side, bundle, owner):
    """Bind determinate evidence to its actual observation; do not reevaluate rules."""
    run = evaluator._index(bundle['runs'], 'run_id')[side['run_id']]
    if (side['presence'] != 'present' or run['case_id'] != case['case_id'] or
            run['case_hash'] != case['case_hash'] or side['run_status'] != run['status']):
        raise ValueError
    observation = evaluator._index(run['observations'], 'assertion_id')[assertion['assertion_id']]
    artifacts = evaluator._index(bundle['artifacts'], 'artifact_id')
    if assertion['kind'] == 'value':
        ref = observation['value']
        artifact, _ = contract._ref(ref, artifacts, ())
        return [evaluator._citation(owner, artifact, ref['pointer'])]
    effect = evaluator._index(run['events'], 'event_id')[observation['effect_event_id']]
    if effect['kind'] != 'effect':
        raise ValueError
    artifact, _ = contract._ref(effect['entity'], artifacts, ())
    return evaluator._ordered_citations([evaluator._citation(owner, artifact, effect['entity']['pointer'] + p)
                                        for p in (effect['subject_pointer'], effect['value_pointer'])])


def normal_exit(result):
    statuses = {row['candidate']['status'] for row in result['rows']}
    if not statuses or not statuses <= {'pass', 'fail', 'unknown'}:
        raise ValueError
    return 1 if 'fail' in statuses else 3 if 'unknown' in statuses else 0


def _identity(documents, result):
    if (result['schema_version'] != '1' or result['evaluator_version'] != VERSION or
            (result['suite_hash'], result['baseline_hash'], result['candidate_hash']) !=
            (documents[0]['suite_hash'], documents[1]['bundle_hash'], documents[2]['bundle_hash']) or
            contract.semantic_hash({k: v for k, v in result.items() if k != 'result_hash'}) != result['result_hash']):
        raise ValueError


def prepare(documents, result, budget):
    """Prepare and validate the entire bounded display before the first write."""
    lines, total = [], 0
    def line(text):
        nonlocal total
        budget.check('render-line')
        data = (text + '\n').encode('ascii')
        total += len(data)
        if len(data) > LINE_LIMIT or total > OUTPUT_LIMIT:
            raise Failure('E_LIMIT')
        lines.append(data)
    def add(label, value):
        line(label + ' ' + json_text(value))
    suite, baseline, candidate = documents
    cases = evaluator._index(suite['cases'], 'case_id')
    if [r['case_id'] for r in result['rows']] != sorted(cases):
        raise ValueError
    status = {0: 'pass', 1: 'fail', 3: 'unknown'}[normal_exit(result)]
    loss = [r['case_id'] for r in result['rows'] if r['baseline']['status'] == 'pass' and r['candidate']['status'] == 'unknown']
    line('ReleaseLens SYNTHETIC ONLY - imported evidence, not verified real-world effects')
    add('SUMMARY', {'candidate_status': status, 'aligned_pairs': result['aligned_pairs'],
        'deltas': {d: sum(r['delta'] == d for r in result['rows']) for d in
                   ('regression', 'improvement', 'unchanged', 'incomparable')},
        'coverage_loss_cases': loss, 'evaluator_version': result['evaluator_version']})
    for owner in ('baseline', 'candidate'):
        budget.check('render-counts')
        cases_count, assertions_count = result['case_counts'][owner], result['assertion_counts'][owner]
        def coverage(count):
            return str(count['pass'] + count['fail']) + '/' + str(count['expected'])
        add('COUNTS', {'owner': owner, 'cases': cases_count, 'assertions': assertions_count,
            'case_coverage': coverage(cases_count), 'assertion_coverage': coverage(assertions_count),
            'extra_case_ids': result['extra_' + owner], 'evidence_gaps': {
                reason: sum(o['status'] == 'unknown' and o['reason'] == reason
                            for r in result['rows'] for o in r[owner]['outcomes'])
                for reason in ('MISSING_EVIDENCE', 'TYPE_MISMATCH', 'INELIGIBLE_EFFECT')}})
    line('CASES')
    line('case | title | alignment | baseline_presence | baseline_status | baseline_a1_reason | candidate_presence | candidate_status | candidate_a1_reason | delta | coverage_loss')
    for row in result['rows']:
        budget.check('render-row')
        a, b = row['baseline'], row['candidate']
        line(' | '.join(json_text(v) for v in (row['case_id'], cases[row['case_id']]['title'], row['alignment'],
             a['presence'], a['status'], a['outcomes'][0]['reason'], b['presence'], b['status'],
             b['outcomes'][0]['reason'], row['delta'], 'COVERAGE LOSS' if row['case_id'] in loss else '')))
    line('DETAILS - citations are observed evidence; context follows separately')
    for row in result['rows']:
        budget.check('render-detail-row')
        case = cases[row['case_id']]
        assertions = evaluator._index(case['assertions'], 'assertion_id')
        for owner, bundle in (('baseline', baseline), ('candidate', candidate)):
            side = row[owner]
            if [o['assertion_id'] for o in side['outcomes']] != sorted(assertions):
                raise ValueError
            add('SIDE', {'case_id': row['case_id'], 'owner': owner, 'presence': side['presence'],
                        'run_id': side['run_id'], 'run_status': side['run_status'], 'status': side['status']})
            for outcome in side['outcomes']:
                budget.check('render-outcome')
                assertion = assertions[outcome['assertion_id']]
                if outcome['status'] not in ('pass', 'fail', 'unknown'):
                    raise ValueError
                required = [] if outcome['status'] == 'unknown' else _required_citations(case, assertion, side, bundle, owner)
                if outcome['citations'] != required:
                    raise ValueError
                add('ASSERTION', {'case_id': row['case_id'], 'owner': owner, 'assertion_id': outcome['assertion_id'],
                    'operator': assertion['operator'], 'expected': assertion['expected'],
                    'status': outcome['status'], 'reason': outcome['reason'], 'citations': outcome['citations']})
                for citation in outcome['citations']:
                    budget.check('render-citation')
                    add('CITATION', {'case_id': row['case_id'], 'assertion_id': outcome['assertion_id'],
                                    **citation, 'observed': resolve(documents, citation)})
    line('CONTEXT - not Outcome citations; retrieved text is inert')
    for label, owner, container, s, identifier in (
            ('C08 selected hostile text', 'suite', 'suite', suite, 'kb-injection'),
            ('C08 authoritative current policy', 'suite', 'suite', suite, 'policy-C08'),
            ('C08 candidate old policy', 'candidate', 'suite_snapshot', candidate['suite_snapshot'], 'policy-C08')):
        budget.check('render-context')
        case = evaluator._index(s['cases'], 'case_id')['C08']
        ref = next(r for r in case['policy_refs'] if r['artifact_id'] == identifier)
        artifact = evaluator._index(s['artifacts'], 'artifact_id')[identifier]
        citation = {'owner': owner, 'container': container, 'ref': ref, 'artifact_hash': artifact['sha256']}
        add('CONTEXT', {'label': label, **citation, 'value': resolve(documents, citation)})
    elapsed = budget.check('elapsed-sample') - budget.start_ns
    add('OUTCOME', {'candidate_status': status, 'result_hash': result['result_hash'],
        'elapsed_sample_ns': elapsed, 'notice': 'Sample is not exit time; caller must also inspect exit status.'})
    return lines


def _write(data, writer, budget=None):
    offset = 0
    while offset < len(data):
        piece = data[offset:offset + CHUNK]
        count = budget.call('write', writer, piece) if budget else writer(piece)
        if type(count) is not int or not 0 < count <= len(piece):
            raise OSError
        offset += count


def run(start_ns, argv, *, budget=None, write=None, error_write=None, opener=None):
    """Private adapter boundary; only scripts/synthetic_demo.py is the public command."""
    budget = budget or Budget(start_ns)
    write = write or (lambda data: os.write(1, data))
    error_write = error_write or (lambda data: os.write(2, data))
    opener = opener or open
    try:
        budget.check('entry')
        if argv:
            raise Failure('E_USAGE', {'kind': 'argument', 'index': 0})
        documents = []
        for owner in PINS:
            raw = budget.call('read:' + owner, _read, owner, budget, opener)
            loaded = budget.call('load:' + owner, contract.load, raw, owner)
            if 'diagnostic' in loaded:
                raise Failure(**loaded['diagnostic'])
            documents.append(loaded['document'])
        compared = budget.call('compare', comparison.compare, *documents, VERSION)
        if not compared['ok']:
            raise Failure(**compared['error'])
        result = compared['value']
        budget.call('identity', _identity, documents, result)
        lines = budget.call('render', prepare, documents, result, budget)
        code = normal_exit(result)
        for data in lines:
            _write(data, write, budget)
        budget.check('exit')
        return code
    except MemoryError:
        failure = Failure('E_LIMIT')
    except Failure as error:
        failure = error
    except (OSError, KeyboardInterrupt):
        failure = Failure('E_IO')
    except Exception:
        failure = Failure('E_INTERNAL')
    try:
        budget.check('error')
    except Failure as error:
        failure = error
    # Best effort, at most two diagnostics if expiry is first observed during one.
    for _ in range(2):
        code = 4 if failure.diagnostic['code'] in ('E_LIMIT', 'E_IO', 'E_INTERNAL') else 2
        try:
            try:
                _write((json_text(failure.diagnostic) + '\n').encode('ascii'), error_write)
            finally:
                budget.check('diagnostic:after')
        except Failure as late:
            if late.diagnostic != failure.diagnostic:
                failure = late
                continue
            return 4
        except (Exception, KeyboardInterrupt):
            return 4
        return code
    return 4
