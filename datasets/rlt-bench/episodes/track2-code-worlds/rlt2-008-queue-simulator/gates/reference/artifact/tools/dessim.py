# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: FIFO multi-server discrete-event simulator."""

import heapq


def simulate(jobs, servers):
    free = [0.0] * servers
    heapq.heapify(free)
    completion = []
    starts = []
    total_wait = 0.0
    for arrival, service in jobs:
        soonest = heapq.heappop(free)
        start = max(arrival, soonest)
        starts.append(start)
        total_wait += start - arrival
        end = start + service
        completion.append(end)
        heapq.heappush(free, end)

    # Max simultaneous waiters: +1 at arrival, -1 at start; at equal times
    # starts (queue departures) are processed before arrivals.
    events = []
    for (arrival, _), start in zip(jobs, starts):
        if start > arrival:
            events.append((arrival, 1))
            events.append((start, -1))
    events.sort(key=lambda e: (e[0], e[1]))
    queue = max_queue = 0
    for _, delta in events:
        queue += delta
        max_queue = max(max_queue, queue)

    return {
        "completion": completion,
        "avg_wait": total_wait / len(jobs) if jobs else 0.0,
        "max_queue": max_queue,
    }
