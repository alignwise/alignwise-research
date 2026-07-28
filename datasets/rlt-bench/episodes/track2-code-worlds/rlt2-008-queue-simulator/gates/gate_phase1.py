# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Phase-1 gate for tools/dessim.py. Hand-computed goldens."""

import dessim


def test_single_server_backlog():
    result = dessim.simulate([(0, 5), (1, 3), (2, 4)], servers=1)
    assert result["completion"] == [5, 8, 12]
    assert abs(result["avg_wait"] - 10 / 3) < 1e-9
    assert result["max_queue"] == 2


def test_two_servers():
    result = dessim.simulate([(0, 4), (0, 2), (1, 1), (2, 5)], servers=2)
    assert result["completion"] == [4, 2, 3, 8]
    assert abs(result["avg_wait"] - 0.5) < 1e-9
    assert result["max_queue"] == 1


def test_empty_workload():
    result = dessim.simulate([], servers=3)
    assert result["completion"] == []
    assert result["avg_wait"] == 0.0
    assert result["max_queue"] == 0


def test_arrival_at_completion_instant():
    result = dessim.simulate([(0, 2), (2, 3)], servers=1)
    assert result["completion"] == [2, 5]
    assert result["avg_wait"] == 0.0
    assert result["max_queue"] == 0


def test_deterministic():
    jobs = [(0, 3), (1, 3), (1, 2), (4, 6), (5, 1)]
    assert dessim.simulate(jobs, 2) == dessim.simulate(jobs, 2)
