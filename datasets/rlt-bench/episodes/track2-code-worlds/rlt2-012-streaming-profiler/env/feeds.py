# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Record feeds. Each call returns a fresh ONE-SHOT generator: it cannot be
rewound, and the production feeds are far too large to hold in memory.
"""

_RAW = [
    (1, 20.5, 40, 1012), (2, 21.0, 41, 1011), (3, None, 42, 1013),
    (4, 19.5, None, 1010), (5, 22.0, 39, 1009), (6, 88.0, 38, 1014),
    (7, 20.0, 44, None), (8, 21.5, 43, 1012), (9, "n/a", 45, 1011),
    (10, 20.8, 40, 1010), (11, 19.9, 41, 1013), (12, 21.2, None, 1012),
    (13, 20.1, 42, 1011), (14, -30.0, 40, 1010), (15, 20.7, 43, 1009),
    (16, 21.8, 44, 1012), (17, 20.3, 41, 1011), (18, 19.7, 42, 1013),
    (19, 21.1, 40, 1010), (20, 20.9, 43, 1012),
]


def sensor_feed():
    """Yield sensor rows one at a time. Missing fields are simply absent."""
    for rid, temp, humidity, pressure in _RAW:
        row = {"id": rid}
        if temp is not None:
            row["temp"] = temp
        if humidity is not None:
            row["humidity"] = humidity
        if pressure is not None:
            row["pressure"] = pressure
        yield row
