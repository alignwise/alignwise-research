# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Phase-1 gate for tools/codeindex.py. Builds its own fixture tree."""

import codeindex
import pytest

_A = (
    "def alpha():\n"
    "    return beta()\n"
    "\n"
    "\n"
    "class Widget:\n"
    "    def beta(self):\n"
    "        return 1\n"
)
_B = (
    "def beta():\n"
    "    return 2\n"
    "\n"
    "\n"
    "def gamma():\n"
    "    return alpha() + beta()\n"
)


@pytest.fixture()
def idx(tmp_path):
    (tmp_path / "a.py").write_text(_A)
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.py").write_text(_B)
    (tmp_path / "notes.txt").write_text("beta( is not python\n")
    return codeindex.build_index(str(tmp_path))


def test_lookup_defs_across_dirs(idx):
    assert codeindex.lookup(idx, "beta") == [("a.py", 6), ("sub/b.py", 1)]


def test_lookup_class(idx):
    assert codeindex.lookup(idx, "Widget") == [("a.py", 5)]


def test_lookup_unknown(idx):
    assert codeindex.lookup(idx, "nope") == []


def test_callers_excludes_def_lines(idx):
    assert codeindex.callers(idx, "beta") == ["a.py", "sub/b.py"]


def test_callers_simple(idx):
    assert codeindex.callers(idx, "alpha") == ["sub/b.py"]
    assert codeindex.callers(idx, "gamma") == []


def test_defined_names(idx):
    assert codeindex.defined_names(idx) == ["Widget", "alpha", "beta", "gamma"]
