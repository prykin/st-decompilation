"""Bounded subprocesses with owned-process-group cleanup (POSIX runners).

Timeout is a failed check, never an empty diagnostic set. Budgets are per child,
not polling intervals or a licence to weaken compiler/proof checks.
"""
import os
import signal
import subprocess
import threading
from functools import wraps

_active = set()
_lock = threading.RLock()
_interrupted = False


def _kill(process):
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def supervised(function):
    """Own worker cleanup at CLI/audit boundaries, including SIGTERM."""
    @wraps(function)
    def invoke(*args, **kwargs):
        global _interrupted
        if threading.current_thread() is not threading.main_thread():
            return function(*args, **kwargs)
        previous = {}
        def interrupted(signum, frame):
            global _interrupted
            _interrupted = True
            with _lock:
                for child in _active: _kill(child)
            raise SystemExit(128 + signum)
        try:
            for signum in (signal.SIGTERM, signal.SIGINT):
                previous[signum] = signal.signal(signum, interrupted)
            return function(*args, **kwargs)
        finally:
            with _lock:
                for child in _active: _kill(child)
            for signum, handler in previous.items(): signal.signal(signum, handler)
            _interrupted = False
    return invoke


def budget(name="ST_TOOL_TIMEOUT_SECONDS", default=900):
    value = float(os.environ.get(name, default))
    if not 0 < value <= 86400:
        raise ValueError(f"{name} must be > 0 and <= 86400 seconds")
    return value


def run(args, *, timeout=None, check=False, input=None, capture_output=False, **kwargs):
    if _interrupted:
        raise InterruptedError('tool execution cancelled')
    if capture_output:
        if "stdout" in kwargs or "stderr" in kwargs:
            raise ValueError("capture_output and stdout/stderr are mutually exclusive")
        kwargs.update(stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if input is not None:
        kwargs["stdin"] = subprocess.PIPE
    with subprocess.Popen(args, start_new_session=True, **kwargs) as process:
        with _lock:
            _active.add(process)
            if _interrupted: _kill(process)
        try:
            stdout, stderr = process.communicate(input, timeout=budget() if timeout is None else timeout)
        except BaseException:
            # Kill the complete owned group, including compiler descendants.
            # No preexec_fn: this helper is also called from worker threads.
            _kill(process)
            process.communicate()
            raise
        finally:
            with _lock: _active.discard(process)
        result = subprocess.CompletedProcess(args, process.returncode, stdout, stderr)
        if check:
            result.check_returncode()
        return result
