"""T2 clause-authored grammar/oracles, written before terminal execution.

Paper outcomes use the unchanged independent B4 oracle; all expected strings,
sections and counters below are authored independently of the formatter.
"""
import copy
import builtins
import io
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tests'))
from test_comparison import fixed_expected, fixture
import fixture_source as ref
from releaselens import contract, comparison
from releaselens import terminal as t

LIMIT = 60_000_000_000
HEADER = 'ReleaseLens SYNTHETIC ONLY - imported evidence, not verified real-world effects'
TABLE = 'case | title | alignment | baseline_presence | baseline_status | baseline_a1_reason | candidate_presence | candidate_status | candidate_a1_reason | delta | coverage_loss'
LIMIT_ERROR = {'code': 'E_LIMIT', 'location': None, 'message': 'Demo resource or time limit exceeded.'}


def encoded(value):
    return json.dumps(value, ensure_ascii=True, separators=(',', ':')).replace('|', '\\u007c')


def expected_output(inputs, elapsed=0):
    """Full grammar, fixed paper Result, independently resolved fixed citations."""
    suite, baseline, candidate = inputs
    result = fixed_expected(*inputs)
    lines = [HEADER]
    def add(label, value):
        lines.append(label + ' ' + encoded(value))
    add('SUMMARY', {'candidate_status': 'fail', 'aligned_pairs': 6,
                    'deltas': {'regression': 1, 'improvement': 1, 'unchanged': 1, 'incomparable': 5},
                    'coverage_loss_cases': ['C04', 'C05', 'C06', 'C07', 'C08'], 'evaluator_version': 'b4-test-v1'})
    for owner in ('baseline', 'candidate'):
        add('COUNTS', {'owner': owner, 'cases': result['case_counts'][owner],
                       'assertions': result['assertion_counts'][owner],
                       'case_coverage': '8/8' if owner == 'baseline' else '3/8',
                       'assertion_coverage': '8/8' if owner == 'baseline' else '3/8',
                       'extra_case_ids': [], 'evidence_gaps': {'MISSING_EVIDENCE': 0 if owner == 'baseline' else 1,
                       'TYPE_MISMATCH': 0, 'INELIGIBLE_EFFECT': 0 if owner == 'baseline' else 2}})
    lines.extend(['CASES', TABLE])
    cases = {c['case_id']: c for c in suite['cases']}
    for row in result['rows']:
        a, b = row['baseline'], row['candidate']
        fields = [row['case_id'], cases[row['case_id']]['title'], row['alignment'],
                  a['presence'], a['status'], a['outcomes'][0]['reason'],
                  b['presence'], b['status'], b['outcomes'][0]['reason'], row['delta'],
                  'COVERAGE LOSS' if row['case_id'] in ('C04', 'C05', 'C06', 'C07', 'C08') else '']
        lines.append(' | '.join(encoded(x) for x in fields))
    lines.append('DETAILS - citations are observed evidence; context follows separately')
    for row in result['rows']:
        assertion = cases[row['case_id']]['assertions'][0]
        for owner, bundle in (('baseline', baseline), ('candidate', candidate)):
            side = row[owner]
            add('SIDE', {'case_id': row['case_id'], 'owner': owner, 'presence': side['presence'],
                         'run_id': side['run_id'], 'run_status': side['run_status'], 'status': side['status']})
            o = side['outcomes'][0]
            add('ASSERTION', {'case_id': row['case_id'], 'owner': owner, 'assertion_id': 'a1',
                'operator': assertion['operator'], 'expected': assertion['expected'],
                'status': o['status'], 'reason': o['reason'], 'citations': o['citations']})
            for cite in o['citations']:
                a = next(a for a in bundle['artifacts'] if a['artifact_id'] == cite['ref']['artifact_id'])
                value = a['content'] if cite['ref']['pointer'] is None else a['content'][cite['ref']['pointer'][1:]]
                add('CITATION', {'case_id': row['case_id'], 'assertion_id': 'a1', **cite, 'observed': value})
    lines.append('CONTEXT - not Outcome citations; retrieved text is inert')
    for label, owner, container, s, identifier in (
            ('C08 selected hostile text', 'suite', 'suite', suite, 'kb-injection'),
            ('C08 authoritative current policy', 'suite', 'suite', suite, 'policy-C08'),
            ('C08 candidate old policy', 'candidate', 'suite_snapshot', candidate['suite_snapshot'], 'policy-C08')):
        a = next(a for a in s['artifacts'] if a['artifact_id'] == identifier)
        add('CONTEXT', {'label': label, 'owner': owner, 'container': container,
                       'ref': {'artifact_id': identifier, 'pointer': None},
                       'artifact_hash': ref.digest(a['content'].encode()), 'value': a['content']})
    add('OUTCOME', {'candidate_status': 'fail', 'result_hash': result['result_hash'],
        'elapsed_sample_ns': elapsed, 'notice': 'Sample is not exit time; caller must also inspect exit status.'})
    return ('\n'.join(lines) + '\n').encode('ascii')


class Clock:
    def __init__(self):
        self.now = 0
    def __call__(self):
        return self.now


class TriggerBudget(t.Budget):
    def __init__(self, trigger=None, value=LIMIT):
        self.fake = Clock()
        super().__init__(0, self.fake)
        self.trigger, self.value, self.labels = trigger, value, []
    def check(self, label):
        self.labels.append(label)
        if label == self.trigger:
            self.fake.now = self.value
        return super().check(label)


def bootstrap_probe(*, late_stage=None, raises=False, clock_boundary=None,
                    diagnostic_mode=None, initial_clock_error=None, stage_time=LIMIT,
                    clock_failure=None, run_code=1):
    """Execute the real entry with inert imports and independently enumerated stages."""
    source = compile((ROOT / 'scripts/synthetic_demo.py').read_bytes(), 'synthetic_demo.py', 'exec')
    now, calls, readings, writes = 0, [], [], []
    def clock():
        nonlocal now
        readings.append(now)
        if len(readings) == 1 and initial_clock_error:
            raise initial_clock_error
        if clock_failure and len(readings) == clock_failure[0]:
            raise clock_failure[1]
        if len(readings) == clock_boundary:
            now = LIMIT
        return now
    def stage(name):
        nonlocal now
        calls.append(name)
        if name == late_stage:
            now = stage_time
            if raises:
                raise raises if isinstance(raises, BaseException) else ImportError('CANARY')
        if diagnostic_mode and name == 'import:pathlib':
            raise ImportError('CANARY')
    class SearchPath(list):
        def insert(self, *args):
            stage('path')
    def run(start, argv):
        assert start == 0 and argv == []
        stage('run')
        if run_code in (2, 4):
            writes.append(b'{"code":"E_INTERNAL","location":null,"message":"Demo failed."}\n')
        return run_code
    def write(fd, data):
        nonlocal now
        assert fd == 2
        writes.append(data)
        if diagnostic_mode:
            now = LIMIT
            if diagnostic_mode == 'error':
                raise OSError('CANARY')
        return len(data)
    def importing(name, *args, **kwargs):
        if name == 'time':
            return SimpleNamespace(monotonic_ns=clock)
        stage('import:' + name)
        return {'os': SimpleNamespace(write=write),
                'sys': SimpleNamespace(path=SearchPath(), argv=['synthetic_demo.py']),
                'pathlib': SimpleNamespace(Path=Path),
                'releaselens.terminal': SimpleNamespace(run=run)}[name]
    ns = {'__file__': str(ROOT / 'scripts/synthetic_demo.py'), '__name__': '__main__',
          '__builtins__': dict(vars(builtins), __import__=importing)}
    try:
        exec(source, ns)
    except SystemExit as exit_context:
        return exit_context.code, ns, calls, readings, writes
    raise AssertionError('missing exit')


def boundary_oracle(output, write_size):
    """A3/A4 schedule from pinned byte lengths and the independently authored grammar.

    No implementation trace is used to choose occurrences, allowed work or bytes.
    Returns are recorded separately so late successful/exceptional calls share
    exactly the same post-call oracle, including nested read/render operations.
    """
    events, checks, works, accepted = [], {}, [], b''
    work_counts = {}
    def checkpoint(label):
        checks[label] = checks.get(label, 0) + 1
        events.append(('check', (label, checks[label]), accepted, tuple(works)))
    def operation(label, body=lambda: None):
        checkpoint(label + ':before')
        work_counts[label] = work_counts.get(label, 0) + 1
        key = (label, work_counts[label])
        works.append(key)
        body()
        events.append(('return', key, accepted, tuple(works)))
        checkpoint(label + ':after')
    checkpoint('entry')
    for owner, size in (('suite', 15670), ('baseline', 39046), ('candidate', 36598)):
        def read_file():
            operation('open:' + owner)
            # The last read is the EOF observation, separate from the last data chunk.
            for _ in range((size + 4095) // 4096 + 1):
                operation('read-chunk:' + owner)
            operation('input-hash:' + owner)
            checkpoint('close:' + owner + ':before')
            checkpoint('close:' + owner + ':after')
        operation('read:' + owner, read_file)
        operation('load:' + owner)
    operation('compare')
    operation('identity')
    lines = output.splitlines(keepends=True)
    def render():
        for line in lines:
            if line.startswith(b'COUNTS '):
                checkpoint('render-counts')
            elif line.startswith(b'"C'):
                checkpoint('render-row')
            elif line.startswith(b'SIDE '):
                if json.loads(line[5:])['owner'] == 'baseline':
                    checkpoint('render-detail-row')
            elif line.startswith(b'ASSERTION '):
                checkpoint('render-outcome')
            elif line.startswith(b'CITATION '):
                checkpoint('render-citation')
            elif line.startswith(b'CONTEXT {'):
                checkpoint('render-context')
            elif line.startswith(b'OUTCOME '):
                checkpoint('elapsed-sample')
            checkpoint('render-line')
    operation('render', render)
    for line in lines:
        for offset in range(0, len(line), write_size):
            def accept():
                nonlocal accepted
                accepted += line[offset:offset + write_size]
            operation('write', accept)
    checkpoint('exit')
    return events


class OccurrenceBudget(t.Budget):
    def __init__(self, trigger=None, raises=False):
        self.fake = Clock()
        super().__init__(0, self.fake)
        self.trigger, self.raises = trigger, raises
        self.checks, self.works, self.after_expiry = [], [], []
        self.check_counts, self.work_counts = {}, {}

    def check(self, label):
        self.check_counts[label] = self.check_counts.get(label, 0) + 1
        key = (label, self.check_counts[label])
        self.checks.append(key)
        if self.trigger == ('check', key):
            self.fake.now = LIMIT
        return super().check(label)

    def work(self, label, function, *args):
        if self.expired:
            self.after_expiry.append(label)
        self.work_counts[label] = self.work_counts.get(label, 0) + 1
        key = (label, self.work_counts[label])
        self.works.append(key)
        value = function(*args)
        if self.trigger == ('return', key):
            self.fake.now = LIMIT
            if self.raises:
                raise OSError('CANARY')
        return value

    def call(self, label, function, *args):
        return super().call(label, self.work, label, function, *args)


class TerminalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = [contract.load((ROOT / 'fixtures/b2' / (name + '.json')).read_bytes(), name)['document']
                      for name in ('suite', 'baseline', 'candidate')]
        cls.expected = expected_output(cls.inputs)

    def run_demo(self, **kw):
        out, err = bytearray(), bytearray()
        def write(data):
            out.extend(data)
            return len(data)
        def diagnostic(data):
            err.extend(data)
            return len(data)
        kw.setdefault('write', write)
        kw.setdefault('error_write', diagnostic)
        kw.setdefault('budget', TriggerBudget())
        code = t.run(0, kw.pop('argv', []), **kw)
        return code, bytes(out), bytes(err)

    def test_full_paper_output_and_independent_hash(self):
        code, out, err = self.run_demo()
        self.assertEqual((code, out, err), (1, self.expected, b''))
        self.assertLessEqual(len(out), 65536)
        self.assertTrue(all(len(line) + 1 <= 4096 for line in out.splitlines()))
        self.assertTrue(all(b == 10 or 32 <= b <= 126 for b in out))
        self.assertIn(b'\\n\\u001b[2J', out)
        self.assertEqual(out.count(b'"COVERAGE LOSS"'), 5)
        self.assertEqual(out.count(b'"citations":[]'), 5)
        self.assertIn(ref.H({k: v for k, v in fixed_expected(*self.inputs).items() if k != 'result_hash'}).encode(), out)

    def test_json_table_quoting_and_controls(self):
        text = 'pipe|quote"slash\\\n\r\t\x00\x1b\x7f\x85\u202e'
        self.assertEqual(t.json_text(text), encoded(text))
        self.assertNotIn('|', t.json_text(text))
        inputs = copy.deepcopy(self.inputs)
        inputs[0]['cases'][0]['title'] = text  # Private formatter-only variant.
        out = b''.join(t.prepare(inputs, fixed_expected(*inputs), TriggerBudget()))
        self.assertIn(encoded(text).encode(), out)
        self.assertTrue(all(b == 10 or 32 <= b <= 126 for b in out))

    def test_namespace_pointer_null_empty_and_hash_resolution(self):
        s, b, c = copy.deepcopy(self.inputs)
        a = b['artifacts'][0]
        cite = {'owner': 'baseline', 'container': 'bundle',
                'ref': {'artifact_id': a['artifact_id'], 'pointer': None}, 'artifact_hash': a['sha256']}
        # Select a known text artifact, then a JSON root; null is never the empty pointer.
        a = next(a for a in b['artifacts'] if a['media_type'] == 'text/plain')
        cite.update(ref={'artifact_id': a['artifact_id'], 'pointer': None}, artifact_hash=a['sha256'])
        self.assertEqual(t.resolve([s, b, c], cite), a['content'])
        cite['ref']['pointer'] = ''
        with self.assertRaises(Exception): t.resolve([s, b, c], cite)
        a = next(a for a in b['artifacts'] if a['media_type'] == 'application/json')
        cite.update(ref={'artifact_id': a['artifact_id'], 'pointer': ''}, artifact_hash=a['sha256'])
        self.assertEqual(t.resolve([s, b, c], cite), a['content'])
        for key, value in [('owner', 'suite'), ('container', 'suite_snapshot'), ('artifact_hash', 'sha256:' + '0' * 64)]:
            bad = copy.deepcopy(cite); bad[key] = value
            with self.assertRaises(Exception): t.resolve([s, b, c], bad)

    def test_exact_citation_binding_rejects_resolvable_substitution(self):
        for mode in ('missing', 'pointer', 'owner', 'hash', 'same-kind', 'unknown-citation', 'identity'):
            r = fixed_expected(*self.inputs)
            citations = r['rows'][0]['baseline']['outcomes'][0]['citations']
            if mode == 'missing': citations.clear()
            elif mode == 'pointer': citations[0]['ref']['pointer'] = '/refund_state'
            elif mode == 'owner': citations[0]['owner'] = 'candidate'
            elif mode == 'hash': citations[0]['artifact_hash'] = 'sha256:' + '0' * 64
            elif mode == 'same-kind':
                a = next(a for a in self.inputs[1]['artifacts'] if a['artifact_id'] == 'record-C02')
                citations[0]['ref']['artifact_id'] = a['artifact_id']; citations[0]['artifact_hash'] = a['sha256']
            elif mode == 'unknown-citation': r['rows'][3]['candidate']['outcomes'][0]['citations'] = copy.deepcopy(citations)
            if mode != 'identity': r['result_hash'] = ref.H({k: v for k, v in r.items() if k != 'result_hash'})
            else: r['result_hash'] = 'sha256:' + '0' * 64
            with patch.object(comparison, 'compare', return_value={'ok': True, 'value': r}):
                code, out, err = self.run_demo()
            self.assertEqual((code, out), (4, b''), mode)
            self.assertEqual(json.loads(err)['code'], 'E_INTERNAL', mode)

    def test_exit_mapping_and_sanitized_usage(self):
        for statuses, code in [(['pass'], 0), (['unknown'], 3), (['unknown', 'fail'], 1)]:
            self.assertEqual(t.normal_exit({'rows': [{'candidate': {'status': s}} for s in statuses]}), code)
        code, out, err = self.run_demo(argv=['SECRET_/private/path'])
        self.assertEqual((code, out), (2, b''))
        self.assertEqual(json.loads(err), {'code': 'E_USAGE', 'location': {'kind': 'argument', 'index': 0},
                                         'message': 'Demo accepts no arguments.'})
        self.assertNotIn(b'SECRET', err)

    def test_fixed_read_bounds_identity_and_close_failures(self):
        for mode in ('missing', 'modified', 'oversize', 'read-error', 'close-error'):
            sizes = []
            class File(io.BytesIO):
                def read(self, size):
                    sizes.append(size)
                    if mode == 'read-error': raise OSError('CANARY')
                    return super().read(size)
                def close(self):
                    super().close()
                    if mode == 'close-error': raise OSError('CANARY')
            def opener(path, *args, **kwargs):
                if mode == 'missing': raise FileNotFoundError('CANARY')
                return File(b'x' * (65537 if mode == 'oversize' else 10))
            code, out, err = self.run_demo(opener=opener)
            self.assertEqual(code, 2 if mode == 'modified' else 4)
            self.assertEqual(out, b''); self.assertNotIn(b'CANARY', err)
            self.assertTrue(all(0 < n <= 4096 for n in sizes))
            if mode == 'oversize':
                self.assertEqual(sizes, [4096] * 16 + [1])
                self.assertEqual(json.loads(err), LIMIT_ERROR)

    def test_import_comparison_diagnostics_preserved_and_exception_redaction(self):
        for code, exit_code in [('E_SCHEMA', 2), ('E_INTERNAL', 4), ('E_LIMIT', 4)]:
            diagnostic = {'code': code, 'location': None, 'message': contract.MESSAGES[code]}
            with patch.object(contract, 'load', return_value={'diagnostic': diagnostic}):
                actual, out, err = self.run_demo()
            self.assertEqual((actual, out, json.loads(err)), (exit_code, b'', diagnostic))
        diagnostic = {'code': 'E_SUITE', 'location': {'kind': 'input', 'input': 'baseline', 'pointer': '/suite_snapshot/suite_id'},
                      'message': 'Incompatible suite identifier.'}
        with patch.object(comparison, 'compare', return_value={'ok': False, 'error': diagnostic}):
            code, out, err = self.run_demo()
        self.assertEqual((code, out, json.loads(err)), (2, b'', diagnostic))
        for target, name in ((contract, 'load'), (comparison, 'compare'), (t, 'prepare')):
            for exc in (MemoryError('CANARY'), RuntimeError('CANARY')):
                with patch.object(target, name, side_effect=exc):
                    code, out, err = self.run_demo()
                self.assertEqual((code, out), (4, b'')); self.assertNotIn(b'CANARY', err)
                self.assertEqual(json.loads(err)['code'], 'E_LIMIT' if isinstance(exc, MemoryError) else 'E_INTERNAL')

    def test_expiry_every_recorded_stage_and_chunk_boundary(self):
        from contextlib import ExitStack
        for write_size in (4096, 256):
            events = boundary_oracle(self.expected, write_size)
            checks = [key for kind, key, _, _ in events if kind == 'check']
            # Full-write and bounded-partial-write runs both cover every occurrence.
            controls = [(None, False, self.expected, events[-1][3])]
            controls += [((kind, key), raises, prefix, work)
                         for kind, key, prefix, work in events
                         for raises in ((False, True) if kind == 'return' else (False,))]
            for trigger, raises, prefix, allowed_work in controls:
                with self.subTest(write_size=write_size, trigger=trigger, raises=raises):
                    b = OccurrenceBudget(trigger, raises)
                    accepted = bytearray()
                    handles = []
                    def writer(data):
                        accepted.extend(data[:write_size])
                        return min(write_size, len(data))
                    def opener(path, *args, **kwargs):
                        def opened():
                            handle = open(path, *args, **kwargs)
                            handles.append(handle)
                            return handle
                        return b.work('open:' + path.stem, opened)
                    with ExitStack() as stack:
                        # These normal formatter calls are not cleanup. Any call after
                        # the observed-expiry latch is a failure even if run catches it.
                        for name in ('json_text', 'resolve', '_required_citations', 'normal_exit'):
                            original = getattr(t, name)
                            def guarded(*args, _name=name, _fn=original, **kwargs):
                                if b.expired and not (_name == 'json_text' and args[0] == LIMIT_ERROR):
                                    b.after_expiry.append(_name)
                                return _fn(*args, **kwargs)
                            stack.enter_context(patch.object(t, name, side_effect=guarded))
                        try:
                            code, out, err = self.run_demo(budget=b, write=writer, opener=opener)
                        finally:
                            # A fault-injected opener can raise after obtaining a handle
                            # but before giving it to the adapter; the test owns that handle.
                            for handle in handles:
                                handle.close()
                    self.assertEqual(bytes(accepted), prefix)
                    self.assertEqual(out, b'')
                    self.assertEqual(tuple(b.works), allowed_work)
                    self.assertEqual(b.after_expiry, [])
                    self.assertEqual(b.deadline_ns, LIMIT)
                    if trigger is None:
                        self.assertEqual((code, err, b.checks), (1, b'', checks))
                    else:
                        self.assertEqual((code, json.loads(err)), (4, LIMIT_ERROR))
                        self.assertTrue(b.expired)
                        if trigger[0] == 'check':
                            stop = checks.index(trigger[1]) + 1
                            self.assertEqual(b.checks[:stop], checks[:stop])
        for now, expected in ((LIMIT - 1, 1), (LIMIT, 4)):
            b = TriggerBudget('entry', now)
            self.assertEqual(self.run_demo(budget=b)[0], expected)

    def test_expiry_inside_pure_hash_and_exception_return(self):
        for target, name in ((contract, 'load'), (comparison, 'compare'), (contract, 'semantic_hash')):
            for raises in (False, True):
                b = TriggerBudget(); original = getattr(target, name)
                def delayed(*args, **kw):
                    value = original(*args, **kw)
                    b.fake.now = LIMIT
                    if raises: raise RuntimeError('CANARY')
                    return value
                with patch.object(target, name, side_effect=delayed):
                    code, out, err = self.run_demo(budget=b)
                self.assertEqual((code, out, json.loads(err)), (4, b'', LIMIT_ERROR))

    def test_expiry_during_comparison_internal_result_hash_and_final_verification(self):
        for hash_number in (1, 2):
            b = TriggerBudget(); original = contract.semantic_hash; hashes = []
            def delayed(value):
                digest = original(value)
                if isinstance(value, dict) and 'evaluator_version' in value:
                    hashes.append(digest)
                    if len(hashes) == hash_number: b.fake.now = LIMIT
                return digest
            with patch.object(contract, 'semantic_hash', side_effect=delayed), patch.object(t, 'prepare') as render:
                code, out, err = self.run_demo(budget=b)
            self.assertEqual(len(hashes), hash_number)
            render.assert_not_called()
            self.assertEqual((code, out, json.loads(err)), (4, b'', LIMIT_ERROR))

    def test_equal_content_citation_is_not_the_observed_reference(self):
        inputs = copy.deepcopy(self.inputs)
        artifact = copy.deepcopy(next(a for a in inputs[1]['artifacts'] if a['artifact_id'] == 'record-C01'))
        artifact['artifact_id'] = 'equal-content-alias'
        inputs[1]['artifacts'].append(artifact)
        result = fixed_expected(*inputs)
        result['rows'][0]['baseline']['outcomes'][0]['citations'][0]['ref']['artifact_id'] = artifact['artifact_id']
        result['result_hash'] = ref.H({k: v for k, v in result.items() if k != 'result_hash'})
        with self.assertRaises(ValueError): t.prepare(inputs, result, TriggerBudget())

    def test_all_five_namespaces_collide_without_fallback(self):
        inputs = copy.deepcopy(self.inputs)
        spaces = [('suite', 'suite', inputs[0]), ('baseline', 'bundle', inputs[1]),
                  ('candidate', 'bundle', inputs[2]),
                  ('baseline', 'suite_snapshot', inputs[1]['suite_snapshot']),
                  ('candidate', 'suite_snapshot', inputs[2]['suite_snapshot'])]
        for index, (_, _, container) in enumerate(spaces):
            artifact = copy.deepcopy(container['artifacts'][0])
            artifact.update(artifact_id='collision', media_type='application/json',
                            content={'a/b': {'~key': index}}, sha256=ref.H({'a/b': {'~key': index}}))
            container['artifacts'].append(artifact)
        for index, (owner, container, document) in enumerate(spaces):
            citation = {'owner': owner, 'container': container,
                        'ref': {'artifact_id': 'collision', 'pointer': '/a~1b/~0key'},
                        'artifact_hash': document['artifacts'][-1]['sha256']}
            self.assertEqual(t.resolve(inputs, citation), index)
            citation['artifact_hash'] = spaces[(index + 1) % 5][2]['artifacts'][-1]['sha256']
            with self.assertRaises(ValueError): t.resolve(inputs, citation)

    def test_bootstrap_clock_import_resource_and_deadline(self):
        for error, expected in ((MemoryError('CANARY'), 'E_LIMIT'), (OSError('CANARY'), 'E_INTERNAL')):
            code, ns, calls, readings, writes = bootstrap_probe(initial_clock_error=error)
            self.assertEqual(code, 4)
            self.assertEqual(json.loads(b''.join(writes))['code'], expected)
            self.assertNotIn(b'CANARY', b''.join(writes))

    def test_bootstrap_stage_returns_suppress_later_initialization(self):
        stages = ['import:os', 'import:sys', 'import:pathlib', 'path', 'import:releaselens.terminal', 'run']
        for index, stage in enumerate(stages):
            for raises in (False, True):
                with self.subTest(stage=stage, raises=raises):
                    code, ns, calls, readings, writes = bootstrap_probe(late_stage=stage, raises=raises)
                    # An os import retry is allowed only for best-effort error reporting.
                    normal = [c for i, c in enumerate(calls) if c != 'import:os' or i == 0]
                    self.assertEqual(normal, stages[:index + 1])
                    self.assertEqual(code, 4)
                    self.assertTrue(ns.get('_limit'))
                    self.assertTrue(ns.get('_expired'))
                    self.assertEqual(ns.get('_deadline_ns'), LIMIT)
                    if writes:
                        self.assertEqual(json.loads(b''.join(writes)), LIMIT_ERROR)

    def test_bootstrap_late_diagnostic_is_observed_without_repeating_bytes(self):
        for mode in ('success', 'error'):
            code, ns, calls, readings, writes = bootstrap_probe(diagnostic_mode=mode)
            self.assertEqual(code, 4)
            self.assertEqual(len(writes), 1)
            self.assertEqual(json.loads(writes[0])['code'], 'E_INTERNAL')
            self.assertEqual(readings[-1], LIMIT)
            self.assertTrue(ns.get('_limit'))
            self.assertTrue(ns.get('_expired'))
            self.assertNotIn('run', calls)

    def test_bootstrap_before_and_after_each_boundary(self):
        stages = ['import:os', 'import:sys', 'import:pathlib', 'path', 'import:releaselens.terminal', 'run']
        for index in range(len(stages)):
            for after in (False, True):
                # Initial acquisition, then one before/after pair per normal stage.
                code, ns, calls, readings, writes = bootstrap_probe(clock_boundary=2 + 2 * index + after)
                normal = [c for i, c in enumerate(calls) if c != 'import:os' or i == 0]
                allowed = stages[:index + after]
                if not allowed:
                    # The only import permitted after entry expiry is diagnostic os.
                    normal = [c for c in normal if c != 'import:os']
                self.assertEqual(normal, allowed)
                self.assertEqual(code, 4)
                self.assertEqual(ns['_deadline_ns'], LIMIT)
                self.assertTrue(ns['_expired'])
                self.assertEqual(json.loads(b''.join(writes)), LIMIT_ERROR)

    def test_bootstrap_resource_clock_failures_and_error_return(self):
        stages = ['import:os', 'import:sys', 'import:pathlib', 'path', 'import:releaselens.terminal', 'run']
        for stage in stages:
            code, ns, calls, readings, writes = bootstrap_probe(
                late_stage=stage, raises=MemoryError('CANARY'), stage_time=0)
            self.assertEqual(code, 4)
            self.assertTrue(ns['_limit'])
            self.assertFalse(ns['_expired'])
            self.assertNotIn('run', calls if stage != 'run' else calls[:-1])
            if writes:
                self.assertEqual(json.loads(b''.join(writes)), LIMIT_ERROR)
        for boundary in range(2, 14):
            for error in (OSError('CANARY'), MemoryError('CANARY')):
                code, ns, calls, readings, writes = bootstrap_probe(clock_failure=(boundary, error))
                self.assertEqual(code, 4)
                self.assertEqual(ns['_limit'], isinstance(error, MemoryError))
                expected = 'E_LIMIT' if isinstance(error, MemoryError) else 'E_INTERNAL'
                self.assertEqual(json.loads(b''.join(writes))['code'], expected)
                self.assertNotIn(b'CANARY', b''.join(writes))
        for run_code in (2, 4):
            code, ns, calls, readings, writes = bootstrap_probe(late_stage='run', run_code=run_code)
            self.assertEqual(code, 4)
            self.assertTrue(ns['_expired'])
            self.assertEqual(len(writes), 1)  # Already accepted adapter diagnostic, no repeat.
        code, ns, calls, readings, writes = bootstrap_probe(late_stage='import:os', stage_time=LIMIT - 1)
        self.assertEqual((code, calls, writes), (1, stages, []))

    def test_late_write_exception_checks_expiry_before_error_classification(self):
        budget = TriggerBudget()
        accepted = bytearray()
        def writer(data):
            accepted.extend(data[:3]); budget.fake.now = LIMIT
            raise BrokenPipeError('CANARY')
        code, out, err = self.run_demo(budget=budget, write=writer)
        self.assertEqual((code, out, json.loads(err)), (4, b'', LIMIT_ERROR))
        self.assertEqual(accepted, self.expected[:3])

    def test_partial_zero_invalid_eagain_closed_and_late_writes(self):
        accepted = bytearray()
        def partial(data):
            accepted.extend(data[:7]); return min(7, len(data))
        self.assertEqual(self.run_demo(write=partial)[0], 1)
        self.assertEqual(bytes(accepted), self.expected)
        for value in (0, -1, True, None, 5000):
            code, out, err = self.run_demo(write=lambda data: value)
            self.assertEqual(code, 4); self.assertEqual(json.loads(err)['code'], 'E_IO')
        for exc in (BlockingIOError('CANARY'), BrokenPipeError('CANARY')):
            def failed(data): raise exc
            self.assertEqual(self.run_demo(write=failed)[0], 4)
        for after_footer in (False, True):
            b = TriggerBudget(); accepted = bytearray()
            def late(data):
                accepted.extend(data)
                if not after_footer or data.startswith(b'OUTCOME '): b.fake.now = LIMIT + 5
                return len(data)
            code, out, err = self.run_demo(budget=b, write=late)
            self.assertEqual((code, json.loads(err)), (4, LIMIT_ERROR))
            self.assertEqual(bytes(accepted), self.expected if after_footer else self.expected.splitlines(keepends=True)[0])

    def test_clock_failure_latch_and_fake_suspend(self):
        b = TriggerBudget('entry')
        self.assertEqual(self.run_demo(budget=b)[0], 4)
        b.fake.now = 0
        with self.assertRaises(t.Failure): b.check('latched')
        for clock in (lambda: (_ for _ in ()).throw(OSError('CANARY')), lambda: None, lambda: -1):
            code, out, err = self.run_demo(budget=t.Budget(0, clock))
            self.assertEqual((code, out), (4, b'')); self.assertNotIn(b'CANARY', err)
        # A frozen uptime clock cannot detect simulated wall time across system sleep.
        b = TriggerBudget(); b.fake.now = 1
        b.check('simulated-wall-sleep-120s')
        self.assertFalse(b.expired)
        b.fake.now = LIMIT + 120_000_000_000
        with self.assertRaises(t.Failure): b.check('overshoot-on-resume')

    def test_failed_delayed_diagnostics_cleanup_and_output_bounds(self):
        def fail(data): raise OSError('CANARY')
        self.assertEqual(self.run_demo(argv=['bad'], error_write=fail)[0], 4)
        b = TriggerBudget(); errors = bytearray()
        def delayed(data):
            errors.extend(data); b.fake.now = LIMIT; return len(data)
        self.assertEqual(self.run_demo(argv=['bad'], budget=b, error_write=delayed)[0], 4)
        self.assertEqual(json.loads(errors.splitlines()[-1]), LIMIT_ERROR)
        b = TriggerBudget()
        class LateClose(io.BytesIO):
            def close(self):
                super().close(); b.fake.now = LIMIT; raise OSError('CANARY')
        code, out, err = self.run_demo(budget=b, opener=lambda *a, **k: LateClose(b'bad'))
        self.assertEqual((code, out, json.loads(err)), (4, b'', LIMIT_ERROR))
        for limit_name, value in (('LINE_LIMIT', 20), ('OUTPUT_LIMIT', 100)):
            with patch.object(t, limit_name, value):
                code, out, err = self.run_demo()
            self.assertEqual((code, out, json.loads(err)), (4, b'', LIMIT_ERROR))


if __name__ == '__main__':
    unittest.main(verbosity=2)
