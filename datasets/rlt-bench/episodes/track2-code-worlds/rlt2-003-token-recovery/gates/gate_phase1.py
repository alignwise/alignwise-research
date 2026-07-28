# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Phase-1 gate for tools/toklib.py."""

import toklib


def test_basic_kinds():
    assert toklib.tokenize("12+ab") == [("num", "12"), ("op", "+"), ("name", "ab")]


def test_parens_and_spaces():
    assert toklib.tokenize(" (3*x)") == [
        ("ws", " "), ("lparen", "("), ("num", "3"), ("op", "*"),
        ("name", "x"), ("rparen", ")"),
    ]


def test_error_recovery_continues():
    assert toklib.tokenize("4$5") == [("num", "4"), ("error", "$"), ("num", "5")]


def test_one_error_token_per_character():
    assert toklib.tokenize("@@") == [("error", "@"), ("error", "@")]


def test_maximal_munch():
    assert toklib.tokenize("123  abc") == [("num", "123"), ("ws", "  "), ("name", "abc")]


def test_lossless_property():
    samples = ["", "1+2*(3-4)/x", "  9 ", "a$b%c", "((((", "10/3-  7@", "-5"]
    for s in samples:
        tokens = toklib.tokenize(s)
        assert "".join(text for _, text in tokens) == s, f"lossy tokenization of {s!r}"


def test_empty_input():
    assert toklib.tokenize("") == []
