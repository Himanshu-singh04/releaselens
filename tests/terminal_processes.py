"""Private T2 process evidence harness; never a selectable public demo mode.

All children inherit the fresh outer supervisor's process group and sanitized env.
The only stop signal targets our disposable clock child; no machine-sleep test.
"""
from time import monotonic_ns
ENTRY_NS = monotonic_ns()

import hashlib
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tests'))
from releaselens import terminal as t


def child(mode, gate):
    if mode == 'clock':
        initial = {'start_ns': ENTRY_NS, 'before_ns': monotonic_ns(),
                   'clock': vars(time.get_clock_info('monotonic'))}
        os.write(1, (json.dumps(initial) + '\n').encode())
        os.read(gate, 1)
        os.write(1, (json.dumps({'after_ns': monotonic_ns()}) + '\n').encode())
        return 0
    budget = t.Budget(ENTRY_NS)
    writes = []
    def writer(data):
        before = monotonic_ns()
        if not writes:
            os.read(gate, 1)  # Controlled sink-return delay, not a kernel-stall claim.
        accepted = os.write(1, data)
        writes.append({'entered_ns': before, 'returned_ns': monotonic_ns(), 'accepted': accepted})
        return accepted
    code = t.run(ENTRY_NS, [], budget=budget, write=writer)
    os.write(2, ('HARNESS ' + json.dumps({'start_ns': ENTRY_NS, 'deadline_ns': budget.deadline_ns,
        'expiry_observed_ns': budget.observed_ns, 'expired': budget.expired, 'writes': writes,
        'accepted_bytes': sum(w['accepted'] for w in writes), 'exit_requested': code,
        'before_exit_ns': monotonic_ns(), 'clock': vars(time.get_clock_info('monotonic'))}) + '\n').encode())
    return code


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def capture(command, directory, identities, mode='normal'):
    directory.mkdir()
    gate_r, gate_w = os.pipe() if mode in ('delay', 'clock') else (None, None)
    close_r, close_w = os.pipe() if mode == 'closed' else (None, None)
    if close_r is not None:
        os.close(close_r)
    if gate_r is not None:
        command = command + [str(gate_r)]
    start, wall = monotonic_ns(), time.time_ns()
    p = subprocess.Popen(command, stdin=subprocess.DEVNULL,
        stdout=close_w if mode == 'closed' else subprocess.PIPE, stderr=subprocess.PIPE,
        pass_fds=() if gate_r is None else (gate_r,), cwd=ROOT.parent, env=dict(os.environ))
    if gate_r is not None:
        os.close(gate_r)
    if close_w is not None:
        os.close(close_w)
    out, err, events = bytearray(), bytearray(), []
    released, stopped, resumed, failure = False, False, False, None
    cleanup = []
    bound = 90 if mode == 'delay' else 20
    try:
        with selectors.DefaultSelector() as sel:
            for name, stream in (('stdout', p.stdout), ('stderr', p.stderr)):
                if stream:
                    os.set_blocking(stream.fileno(), False)
                    sel.register(stream, selectors.EVENT_READ, name)
            while sel.get_map():
                elapsed = (monotonic_ns() - start) / 1e9
                if elapsed >= bound:
                    raise TimeoutError('observation bound')
                if mode == 'delay' and not released and elapsed >= 61:
                    os.write(gate_w, b'x'); os.close(gate_w); gate_w = None
                    released = True
                    events.append({'event': 'release-drain', 'parent_elapsed_seconds': elapsed})
                    if elapsed > 75:
                        raise TimeoutError('late release')
                if mode == 'clock' and not stopped and b'\n' in out:
                    stop_start = monotonic_ns()
                    os.kill(p.pid, signal.SIGSTOP)
                    stopped = True
                    observed = False
                    try:
                        while monotonic_ns() - stop_start < 500_000_000:
                            pid, status = os.waitpid(p.pid, os.WUNTRACED | os.WNOHANG)
                            if pid:
                                observed = os.WIFSTOPPED(status)
                                break
                            time.sleep(0.005)
                        time.sleep(0.2)
                    finally:
                        os.kill(p.pid, signal.SIGCONT); resumed = True
                    stop_interval = (monotonic_ns() - stop_start) / 1e9
                    events.append({'event': 'child-stop-resume', 'stop_observed': observed,
                                   'requested_interval_seconds': stop_interval})
                    os.write(gate_w, b'x'); os.close(gate_w); gate_w = None; released = True
                    if not observed or stop_interval > 1:
                        raise TimeoutError('stop control exceeded bound or unobserved')
                for key, _ in sel.select(0.02):
                    size = 31 if mode == 'partial' and key.data == 'stdout' else 4096
                    data = os.read(key.fileobj.fileno(), size)
                    if not data:
                        sel.unregister(key.fileobj)
                        continue
                    target = out if key.data == 'stdout' else err
                    if len(target) + len(data) > 1048576:
                        raise ValueError('stream bound')
                    target.extend(data)
                    if mode == 'partial':
                        time.sleep(0.001)
        p.wait(timeout=max(0.001, bound - (monotonic_ns() - start) / 1e9))
    except Exception as error:
        failure = type(error).__name__
    finally:
        cleanup_start = monotonic_ns()
        if stopped and not resumed and p.poll() is None:
            p.send_signal(signal.SIGCONT); cleanup.append('SIGCONT')
        if p.poll() is None:
            p.terminate(); cleanup.append('SIGTERM')
            try:
                p.wait(timeout=1)
            except subprocess.TimeoutExpired:
                p.kill(); cleanup.append('SIGKILL')
                p.wait(timeout=1)  # Outer supervisor contains any uncertain descendant.
        if gate_w is not None:
            os.close(gate_w)
        if p.stdout:
            p.stdout.close()
        p.stderr.close()
        cleanup_ns = monotonic_ns() - cleanup_start
        (directory / 'stdout').write_bytes(out); (directory / 'stderr').write_bytes(err)
        record = {'argv': command, 'cwd': str(ROOT.parent), 'environment': dict(os.environ),
                  'identities': identities, 'mode': mode, 'parent_start_ns': start,
                  'parent_wall_start_ns': wall, 'parent_elapsed_ns': monotonic_ns() - start,
                  'parent_wall_elapsed_ns': time.time_ns() - wall, 'observer_clock': vars(time.get_clock_info('monotonic')),
                  'stdout_received_bytes': len(out), 'stderr_received_bytes': len(err), 'exit_code': p.returncode,
                  'events': events, 'failure': failure, 'cleanup_signals': cleanup, 'cleanup_ns': cleanup_ns,
                  'expiry_observation': 'See HARNESS child record for delayed test; not independently observed for ordinary command.',
                  'accepted_bytes': 'Child HARNESS records adapter returns for delay; otherwise unknown separately from parent receipt.',
                  'system_sleep': 'Unobserved; process stop/resume is not system sleep.'}
        (directory / 'result.json').write_text(json.dumps(record, indent=2) + '\n')
    assert failure is None and not cleanup, record
    return bytes(out), bytes(err), record


def main(directory):
    from test_terminal import expected_output, fixture, LIMIT_ERROR
    import fixture_source as ref
    from test_comparison import fixed_expected
    directory = Path(directory)
    directory.mkdir()
    inputs = [fixture(n) for n in ('suite', 'baseline', 'candidate')]
    oracle = expected_output(inputs)
    expected_hash = ref.H({k: v for k, v in fixed_expected(*inputs).items() if k != 'result_hash'})
    identities = {'version': 'b4-test-v1', 'runtime': {'path': sys.executable, 'sha256': sha(Path(sys.executable))},
        'sources': {str(p.relative_to(ROOT)): sha(p) for pattern in ('releaselens/*.py', 'tests/*terminal*.py',
                    'scripts/synthetic_demo.py', 'fixtures/b2/*.json', 'tests/fixture_source.py', 'tests/test_comparison.py')
                    for p in ROOT.glob(pattern)}}
    command = [sys.executable, '-I', '-B', str(ROOT / 'scripts/synthetic_demo.py')]
    records = []
    def ordinary(out, err, record):
        assert record['exit_code'] == 1 and err == b''
        footer = json.loads(out.splitlines()[-1].split(b' ', 1)[1])
        assert footer['result_hash'] == expected_hash
        assert out == expected_output(inputs, footer['elapsed_sample_ns'])
    for i in range(10):
        out, err, record = capture(command, directory / ('ordinary-' + str(i + 1)), identities)
        ordinary(out, err, record); records.append(record)
    out, err, record = capture(command, directory / 'partial-drain', identities, 'partial')
    ordinary(out, err, record); records.append(record)
    out, err, record = capture(command, directory / 'closed-reader', identities, 'closed')
    assert record['exit_code'] == 4 and out == b'' and json.loads(err)['code'] == 'E_IO'; records.append(record)
    private = [sys.executable, '-I', '-B', str(Path(__file__).resolve())]
    out, err, record = capture(private + ['--child-clock'], directory / 'clock-stop', identities, 'clock')
    before, after = [json.loads(line) for line in out.splitlines()]
    assert record['exit_code'] == 0 and not err and after['after_ns'] > before['before_ns']
    records.append(record)
    samples = [monotonic_ns() for _ in range(1000)]
    wait_start = monotonic_ns(); time.sleep(0.05); waited = monotonic_ns() - wait_start
    assert samples == sorted(samples) and waited >= 50_000_000
    (directory / 'clock.json').write_text(json.dumps({'runtime': sys.version, 'platform': sys.platform,
        'clock': vars(time.get_clock_info('monotonic')), 'nondecreasing_samples': samples,
        'ordinary_wait_requested_ns': 50_000_000, 'ordinary_wait_observed_ns': waited,
        'process_stop': record, 'system_sleep_observed': False}, indent=2) + '\n')
    out, err, record = capture(private + ['--child-delay'], directory / 'delayed-return', identities, 'delay')
    diagnostic, harness = err.splitlines()
    meta = json.loads(harness.removeprefix(b'HARNESS '))
    assert json.loads(diagnostic) == LIMIT_ERROR and record['exit_code'] == 4
    assert meta['expired'] and meta['expiry_observed_ns'] >= meta['deadline_ns']
    assert len(meta['writes']) == 1 and meta['writes'][0]['entered_ns'] < meta['deadline_ns']
    assert meta['writes'][0]['returned_ns'] >= meta['deadline_ns']
    assert out == oracle.splitlines(keepends=True)[0] and meta['accepted_bytes'] == len(out)
    assert record['parent_elapsed_ns'] < 90_000_000_000
    record['child_observations'] = meta
    record['observed_overshoot_ns'] = meta['expiry_observed_ns'] - meta['deadline_ns']
    records.append(record)
    summary = {'independent_expected_result_hash': expected_hash, 'ordinary_processes': 10,
               'records': records, 'system_sleep': 'Unobserved', 'independent_triage': 'Pending coordinator blind reviewer'}
    (directory / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({'ordinary_processes': 10, 'result_hash': expected_hash,
                      'delayed_return_elapsed_ns': record['parent_elapsed_ns'],
                      'delayed_return_exit': record['exit_code'], 'received_bytes': len(out),
                      'overshoot_ns': record['observed_overshoot_ns'], 'system_sleep_observed': False}, indent=2))


if __name__ == '__main__':
    if sys.argv[1].startswith('--child-'):
        raise SystemExit(child(sys.argv[1].removeprefix('--child-'), int(sys.argv[2])))
    main(sys.argv[1])
