# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Phase-1 gate for tools/prober.py: line coverage without source edits.

Writes its own throwaway module into tmp_path so the expected line numbers
are fixed by this file, not by anything in the workspace.
"""

import sys

import prober
import pytest

_MODULE = '''
def branchy(n):
    total = 0
    if n > 0:
        total += 1
    else:
        total -= 1
    return total


def never_called():
    return "unreachable"


def outer(n):
    return branchy(n)
'''


@pytest.fixture()
def sample(tmp_path):
    path = tmp_path / "sample_mod.py"
    path.write_text(_MODULE)
    sys.path.insert(0, str(tmp_path))
    try:
        import sample_mod
        yield sample_mod
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop("sample_mod", None)


def test_positive_branch_lines(sample):
    result, lines = prober.covered_lines(sample.branchy, 5)
    assert result == 1
    # def=2, total=0 is 3, if=4, total+=1 is 5, return=8
    assert {3, 4, 5, 8} <= lines
    assert 7 not in lines, "the else branch did not run"


def test_negative_branch_lines(sample):
    result, lines = prober.covered_lines(sample.branchy, -5)
    assert result == -1
    assert 7 in lines, "the else branch ran"
    assert 5 not in lines


def test_excludes_other_files(sample):
    _result, lines = prober.covered_lines(sample.branchy, 1)
    module_line_count = len(_MODULE.splitlines())
    assert all(1 <= n <= module_line_count for n in lines), \
        "only lines from the traced function's own file may be reported"


def test_which_ran_identifies_callees(sample):
    funcs = {
        "branchy": sample.branchy,
        "never_called": sample.never_called,
        "outer": sample.outer,
    }
    ran = prober.which_ran(funcs, sample.outer, 3)
    assert "outer" in ran and "branchy" in ran
    assert "never_called" not in ran


def test_deterministic(sample):
    a = prober.covered_lines(sample.branchy, 2)
    b = prober.covered_lines(sample.branchy, 2)
    assert a == b


def test_source_not_modified(sample, tmp_path):
    before = (tmp_path / "sample_mod.py").read_text()
    prober.covered_lines(sample.branchy, 1)
    assert (tmp_path / "sample_mod.py").read_text() == before
