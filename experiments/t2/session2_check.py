"""Fresh final-correction supervisor, bound only to the session2 dispatch clock."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import selectors
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'artifacts/t2/session2'
SCRATCH = Path('/Volumes/AIWorkspace/caches/releaselens/t2-terminal/session2')
TARGET = '/Volumes/AIWorkspace/caches/releaselens/b1e-offline-validation/venv/bin/python'
CAP = 1048576


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def allocation():
    # Includes prior worker/coordinator captures; reserve for private review records.
    return 16 * CAP + sum(p.lstat().st_blocks * 512 for base in (RAW.parent, SCRATCH.parent)
                         for p in [base, *base.rglob('*')])


def retained():
    pre = json.loads((RAW / 'preflight.json').read_text())
    cache = Path(TARGET).parents[2]
    entries = pre['retained_cache']
    assert {p for p in cache.rglob('*') if not p.is_dir() or p.is_symlink()} == {Path(e['path']) for e in entries}
    for e in entries:
        assert sha(Path(e['path'])) == e['sha256']
    base = Path('/Volumes/AIWorkspace/caches/releaselens/b1c-standalone-inspection/extracted/python')
    manifest = ROOT / 'artifacts/b1c/evidence-manifest.json'
    assert sha(manifest) == pre['manifest_sha256']['b1c']
    entries = [e for e in json.loads(manifest.read_text())['entries'] if Path(e['path']).is_relative_to(base)]
    assert not base.is_symlink()
    assert {p for p in base.rglob('*') if not p.is_dir() or p.is_symlink()} == {Path(e['path']) for e in entries}
    for e in entries:
        if 'sha256' in e:
            assert sha(Path(e['path'])) == e['sha256']
        if 'link' in e:
            assert os.readlink(e['path']) == e['link']


def main():
    assert sys.executable == '/Library/Frameworks/Python.framework/Versions/3.13/bin/python3'
    label, mode = sys.argv[1:]
    assert label.isascii() and label.replace('-', '').isalnum()
    assert mode in ('terminal', 'contract', 'evaluator', 'comparison', 'processes')
    deadline = datetime.fromisoformat(json.loads((RAW / 'start.json').read_text())['deadline_utc']).timestamp()
    assert deadline - time.time() >= 600
    assert allocation() + 4 * CAP < 256 * CAP
    retained()
    directory = RAW / label
    directory.mkdir()
    files = {}
    for pattern in ('releaselens/*.py', 'tests/*.py', 'fixtures/b2/*.json', 'experiments/t2/*.py',
                    'scripts/synthetic_demo.py', '.github/workflows/ci.yml'):
        for p in ROOT.glob(pattern):
            rel = p.relative_to(ROOT)
            dest = directory / 'source' / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, dest)
            files[str(rel)] = sha(p)
    command = [TARGET, '-I', '-B', str(ROOT / 'tests' / ('terminal_processes.py' if mode == 'processes' else 'test_' + mode + '.py'))]
    if mode == 'processes':
        command.append(str(directory / 'children'))
    env = {'PATH': os.defpath, 'HOME': str(SCRATCH / 'home'), 'TMPDIR': str(SCRATCH / 'tmp'),
           'TMP': str(SCRATCH / 'tmp'), 'TEMP': str(SCRATCH / 'tmp'), 'XDG_CACHE_HOME': str(SCRATCH / 'cache'),
           'XDG_CONFIG_HOME': str(SCRATCH / 'config'), 'PYTHONDONTWRITEBYTECODE': '1', 'LC_ALL': 'C',
           'PIP_CONFIG_FILE': os.devnull, 'PIP_DISABLE_PIP_VERSION_CHECK': '1'}
    for name in ('home', 'tmp', 'cache', 'config'):
        assert (SCRATCH / name).is_dir() and not (SCRATCH / name).is_symlink()
    record = {'utc': datetime.now(timezone.utc).isoformat(), 'argv': command, 'environment': env,
              'cwd': str(ROOT), 'files': files, 'clock_sha256': sha(RAW / 'start.json'),
              'head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
              'ceiling_seconds': 300, 'stream_cap_bytes': CAP, 'session_remaining_seconds': deadline - time.time()}
    (directory / 'started.json').write_text(json.dumps(record, indent=2) + '\n')
    streams = {'stdout': bytearray(), 'stderr': bytearray()}
    reason, process, signals = None, None, []
    started = time.monotonic()
    try:
        process = subprocess.Popen(command, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
        with selectors.DefaultSelector() as sel:
            for name, pipe in (('stdout', process.stdout), ('stderr', process.stderr)):
                os.set_blocking(pipe.fileno(), False)
                sel.register(pipe, selectors.EVENT_READ, name)
            while sel.get_map():
                assert allocation() + 2 * CAP < 256 * CAP
                if time.monotonic() - started >= 300 or time.time() >= deadline - 300:
                    reason = 'deadline'
                    break
                for key, _ in sel.select(0.1):
                    data = os.read(key.fileobj.fileno(), 8192)
                    if not data:
                        sel.unregister(key.fileobj)
                        continue
                    remaining = CAP - len(streams[key.data])
                    streams[key.data].extend(data[:remaining])
                    if len(data) > remaining:
                        reason = 'stream-cap'
                        break
                if reason:
                    break
        if reason is None:
            process.wait(timeout=max(0.001, 300 - (time.monotonic() - started)))
    except Exception as error:
        reason = type(error).__name__
    finally:
        if process is not None:
            for sig in (signal.SIGTERM, signal.SIGKILL):
                try:
                    os.killpg(process.pid, sig)
                    signals.append(signal.Signals(sig).name)
                except ProcessLookupError:
                    pass
                try:
                    process.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    pass
            try:
                os.killpg(process.pid, 0)
                reason = 'containment-unknown'
            except ProcessLookupError:
                pass
            process.stdout.close()
            process.stderr.close()
        for name, data in streams.items():
            (directory / name).write_bytes(data)
        record.update(elapsed_seconds=time.monotonic() - started, exit_code=process.returncode if process else None,
                      stop_reason=reason, signals=signals, stdout_bytes=len(streams['stdout']),
                      stderr_bytes=len(streams['stderr']), allocation_bytes_with_reserve=allocation())
        (directory / 'result.json').write_text(json.dumps(record, indent=2) + '\n')
    retained()
    print(json.dumps({k: v for k, v in record.items() if k not in ('files', 'environment')}, indent=2))
    assert reason is None and record['exit_code'] == 0 and not signals, 'Retained failed attempt; inspect before correction'


if __name__ == '__main__':
    main()
