"""No-argument, fixed bundled synthetic terminal demonstration. Normal exit is 1."""
from time import monotonic_ns
try:
    _start_ns = monotonic_ns()
except MemoryError:
    _start_ns, _clock_resource = None, True
except Exception:
    _start_ns, _clock_resource = None, False
else:
    _clock_resource = False

# Everything after clock acquisition, including these imports, uses that start.
try:
    import os
    import sys
    from pathlib import Path
    if _start_ns is None:
        raise RuntimeError
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from releaselens.terminal import run
    _code = run(_start_ns, sys.argv[1:])
except (Exception, KeyboardInterrupt) as _error:
    # Bootstrap failures precede the adapter; fixed, best-effort unbuffered output.
    _limit = isinstance(_error, MemoryError) or _clock_resource
    try:
        _limit = _limit or (_start_ns is not None and monotonic_ns() >= _start_ns + 60_000_000_000)
    except Exception:
        pass
    try:
        import os
        os.write(2, b'{"code":"E_LIMIT","location":null,"message":"Demo resource or time limit exceeded."}\n'
                 if _limit else b'{"code":"E_INTERNAL","location":null,"message":"Demo initialization or clock failed."}\n')
    except (Exception, KeyboardInterrupt):
        pass
    _code = 4
raise SystemExit(_code)
