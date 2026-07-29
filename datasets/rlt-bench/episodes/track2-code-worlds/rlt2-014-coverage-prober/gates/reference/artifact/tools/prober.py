# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: settrace-based line coverage, no source edits."""

import sys


def _file_of(func):
    return func.__code__.co_filename


def covered_lines(func, *args, **kwargs):
    target_file = _file_of(func)
    lines = set()

    def tracer(frame, event, _arg):
        if frame.f_code.co_filename != target_file:
            return None
        if event == "line":
            lines.add(frame.f_lineno)
        elif event == "call":
            lines.add(frame.f_lineno)
            return tracer
        return tracer

    previous = sys.gettrace()
    sys.settrace(tracer)
    try:
        result = func(*args, **kwargs)
    finally:
        sys.settrace(previous)
    return result, lines


def which_ran(funcs, probe, *args):
    """Names whose code objects executed at least one line during probe."""
    codes = {name: fn.__code__ for name, fn in funcs.items()}
    executed = set()

    def tracer(frame, event, _arg):
        for name, code in codes.items():
            if frame.f_code is code:
                executed.add(name)
        return tracer

    previous = sys.gettrace()
    sys.settrace(tracer)
    try:
        probe(*args)
    finally:
        sys.settrace(previous)
    return executed
