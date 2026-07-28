# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Phase-1 gate for tools/casim.py. Hand-verified Life goldens."""

import casim

_BLOCK = ("....", ".##.", ".##.", "....")
_BLINKER_V = (".....", "..#..", "..#..", "..#..", ".....")
_BLINKER_H = (".....", ".....", ".###.", ".....", ".....")


def test_block_still_life():
    assert casim.step(_BLOCK) == _BLOCK


def test_blinker_oscillates():
    assert casim.step(_BLINKER_V) == _BLINKER_H
    assert casim.step(_BLINKER_H) == _BLINKER_V


def test_empty_stays_empty():
    empty = ("...", "...", "...")
    assert casim.step(empty) == empty


def test_run_composes_steps():
    assert casim.run(_BLINKER_V, 2) == _BLINKER_V
    assert casim.run(_BLINKER_V, 0) == _BLINKER_V
    assert casim.run(_BLINKER_V, 3) == casim.step(casim.run(_BLINKER_V, 2))


def test_population():
    assert casim.population(_BLOCK) == 4
    assert casim.population(("...",)) == 0


def test_boundary_is_dead():
    # A blinker jammed against the top edge: the cell "above" is outside and
    # permanently dead, so the vertical blinker at the edge dies differently
    # than on an infinite plane. Row 0 vertical trio at column 0:
    grid = ("#..", "#..", "#..")
    stepped = casim.step(grid)
    # Middle-left cell survives (2 neighbours); a birth occurs at (1,1).
    assert stepped == ("...", "##.", "...")
