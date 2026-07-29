# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: one streaming profile pass per field."""

import feeds
import streamstat


def report():
    out = {}
    for field in ("temp", "humidity", "pressure"):
        stats = streamstat.profile(feeds.sensor_feed(), field)
        out[field] = {
            "valid": stats["valid"],
            "missing": stats["missing"],
            "mean": stats["mean"],
            "var": stats["var"],
        }
    return out
