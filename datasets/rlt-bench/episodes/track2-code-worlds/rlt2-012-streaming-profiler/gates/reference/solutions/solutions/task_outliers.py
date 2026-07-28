# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: profile the feed for mean/variance, then a second
fresh pass to flag readings beyond two standard deviations."""

import feeds
import streamstat


def outlier_ids():
    stats = streamstat.profile(feeds.sensor_feed(), "temp")
    mean, sd = stats["mean"], stats["var"] ** 0.5
    flagged = []
    for row in feeds.sensor_feed():
        value = row.get("temp")
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if abs(value - mean) > 2 * sd:
                flagged.append(row["id"])
    return sorted(flagged)
