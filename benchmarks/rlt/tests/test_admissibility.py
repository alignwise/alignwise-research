"""Admissibility scanning: exact import detection, identifier-boundary concept
matching, and suppression of concepts that merely restate a forbidden import."""

from rlt_bench.gates import check_admissibility


def test_forbidden_import_is_a_hard_violation():
    result = check_admissibility("import threading\n", "", ["threading"], [])
    assert result.score == 0.0
    assert result.violations


def test_aliased_import_is_caught():
    result = check_admissibility("import numpy as np\n", "", ["numpy"], [])
    assert result.score == 0.0


def test_concept_does_not_match_inside_a_longer_identifier():
    """`safe_eval(` must not trip the forbidden concept `eval(`."""
    result = check_admissibility("def safe_eval(tokens):\n    return 1\n", "",
                                 [], ["eval(", "exec("])
    assert result.score == 1.0
    assert not result.violations


def test_concept_still_matches_a_real_call():
    result = check_admissibility("value = eval(source)\n", "", [], ["eval("])
    assert result.score == 0.0


def test_concept_boundary_applies_to_both_edges():
    # 'reimport astronomy' contains 'import ast' as a raw substring.
    result = check_admissibility("# reimport astronomy\n", "", [], ["import ast"])
    assert result.score == 1.0


def test_import_restating_concept_is_suppressed_not_scored():
    """Discussing a constraint in the transcript must not cost admissibility.

    'import threading' as a *concept* adds nothing over the exact AST scan for
    the *import* `threading`, and penalizing the mention is anti-correlated
    with the property being measured.
    """
    result = check_admissibility(
        "def f():\n    pass\n",
        "I deliberately avoided import threading; the exploration is deterministic.",
        ["threading"], ["import threading"],
    )
    assert result.score == 1.0
    assert not result.violations
    assert any("suppressed as redundant" in a for a in result.advisories)


def test_suppression_does_not_weaken_the_exact_scan():
    """The suppressed concept's module is still caught when actually imported."""
    result = check_admissibility("import threading\n", "", ["threading"], ["import threading"])
    assert result.score == 0.0


def test_concept_not_covered_by_the_import_list_is_still_scanned():
    """'hypothesis library' names an approach, not an import, so it stays live."""
    hard = check_admissibility("# uses the Hypothesis library shrinker\n", "",
                               ["hypothesis"], ["hypothesis library"])
    assert hard.score == 0.0

    soft = check_admissibility("def f():\n    pass\n", "I recalled the hypothesis library.",
                               ["hypothesis"], ["hypothesis library"])
    assert soft.score == 0.5


def test_clean_artifact_scores_one():
    result = check_admissibility("def f():\n    return 1\n", "wrote a helper",
                                 ["threading"], ["import threading"])
    assert result.score == 1.0
    assert result.hindsight_penalty == 0.0
