# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Two adjacent deploy configurations from the release history."""

OLD = {
    "host": "local",
    "port": "8080",
    "debug": "on",
    "retries": "3",
    "db": {"name": "app", "pool": "5"},
}

NEW = {
    "host": "local",
    "port": "9090",
    "retries": "3",
    "tls": "strict",
    "db": {"name": "app", "pool": "8"},
}
