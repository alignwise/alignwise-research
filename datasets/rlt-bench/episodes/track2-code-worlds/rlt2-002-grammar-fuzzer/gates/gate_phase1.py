# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Phase-1 gate for tools/genfuzz.py. Self-contained grammar validator."""

import re

import genfuzz

_LINE = re.compile(
    r"^$|^#.*$|^\[[a-z]+\]$|^\s*[a-z]+\s*=\s*[a-z0-9_]*\s*$"
)


def _valid(doc):
    return all(_LINE.fullmatch(line) is not None for line in doc.splitlines())


def test_deterministic():
    assert genfuzz.generate(42, 12) == genfuzz.generate(42, 12)


def test_count_and_distinct():
    docs = genfuzz.generate(7, 20)
    assert len(docs) == 20
    assert len(set(docs)) == 20, "documents must be distinct"


def test_all_documents_valid():
    for seed in (0, 1, 99):
        for doc in genfuzz.generate(seed, 15):
            assert _valid(doc), f"invalid document for seed {seed}:\n{doc!r}"


def test_corpus_feature_coverage():
    for seed in (3, 11):
        docs = genfuzz.generate(seed, 10)
        corpus = "\n<DOC>\n".join(docs)
        lines = [line for doc in docs for line in doc.splitlines()]
        assert any(re.fullmatch(r"\[[a-z]+\]", li) for li in lines), "need a section header"
        assert any(li.startswith("#") for li in lines), "need a comment line"
        assert any(li == "" for li in lines), "need a blank line"
        assert any(re.fullmatch(r"\s*[a-z]+\s*=\s*", li) for li in lines), "need an empty value"
        assert any(re.fullmatch(r"\s+[a-z]+\s*=\s*[a-z0-9_]*\s*", li) or
                   re.fullmatch(r"[a-z]+\s\s*=\s*[a-z0-9_]*\s*", li)
                   for li in lines), f"need a space-padded pair in corpus:\n{corpus}"
