# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""A 3x3 sliding puzzle. Tuples are row-major; 0 is the blank tile.

A move is one of 'U', 'D', 'L', 'R' and slides the BLANK in that
direction (swapping it with the tile there).
"""

START = (1, 5, 2, 3, 0, 6, 4, 7, 8)
GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
