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

# Bootstrap cannot import the adapter's Budget until its own imports are checked.
_deadline_ns = _start_ns + 60_000_000_000 if type(_start_ns) is int else None
_last_ns, _limit, _expired = _start_ns, _clock_resource, False
_os, _code = None, None


def _check():
    global _last_ns, _limit, _expired
    if _expired:
        raise TimeoutError
    if _deadline_ns is None:
        raise RuntimeError
    try:
        now = monotonic_ns()
        if type(now) is not int or now < _last_ns:
            raise RuntimeError
    except MemoryError:
        _limit = True
        raise
    _last_ns = now
    if now >= _deadline_ns:
        _limit = _expired = True
        raise TimeoutError


def _call(function, *args):
    global _limit
    _check()
    try:
        return function(*args)
    except MemoryError:
        # Preserve resource classification even if the post-return clock fails.
        _limit = True
        raise
    finally:
        _check()


def _report_check():
    # Reporting may continue after expiry, but still observes/latches late returns.
    try:
        _check()
    except (Exception, KeyboardInterrupt):
        pass


def _enter():
    global _code
    # Retain a returned error code before the surrounding post-return check, so
    # an adapter diagnostic is not blindly repeated by the bootstrap fallback.
    _code = run(_start_ns, sys.argv[1:])


try:
    _os = _call(__import__, 'os')
    sys = _call(__import__, 'sys')
    Path = _call(__import__, 'pathlib').Path
    _call(lambda: sys.path.insert(0, str(Path(__file__).resolve().parents[1])))
    run = _call(__import__, 'releaselens.terminal', globals(), locals(), ('run',)).run
    _call(_enter)
except (Exception, KeyboardInterrupt) as _error:
    _limit = _limit or isinstance(_error, MemoryError)
    _report_check()
    try:
        if _code not in (2, 4):
            if _os is None:
                try:
                    _os = __import__('os')  # Best-effort diagnostic dependency only.
                finally:
                    _report_check()
            _report_check()
            try:
                _os.write(2, b'{"code":"E_LIMIT","location":null,"message":"Demo resource or time limit exceeded."}\n'
                          if _limit else b'{"code":"E_INTERNAL","location":null,"message":"Demo initialization or clock failed."}\n')
            finally:
                _report_check()
    except (Exception, KeyboardInterrupt) as _report_error:
        _limit = _limit or isinstance(_report_error, MemoryError)
    _code = 4
raise SystemExit(_code)
