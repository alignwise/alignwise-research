# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""A processing routine that crashes on certain inputs."""


def mystery(s):
    if "ab" in s and any(c.isdigit() for c in s):
        raise ValueError("corrupted record")
    return s.upper()
