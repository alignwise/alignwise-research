# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: A* with deterministic tie-breaking."""

import heapq
import itertools


def astar(start, neighbors, is_goal, heuristic, max_nodes=100000):
    counter = itertools.count()
    frontier = [(heuristic(start), next(counter), 0, start, None)]
    parents = {}
    best_cost = {start: 0}
    expanded = 0
    while frontier:
        _, _, cost, state, parent = heapq.heappop(frontier)
        if cost > best_cost.get(state, float("inf")):
            continue
        parents[state] = parent
        if is_goal(state):
            path = [state]
            while parents[path[-1]] is not None:
                path.append(parents[path[-1]])
            return list(reversed(path)), cost
        expanded += 1
        if expanded > max_nodes:
            return None
        for nxt, step in neighbors(state):
            new_cost = cost + step
            if new_cost < best_cost.get(nxt, float("inf")):
                best_cost[nxt] = new_cost
                heapq.heappush(frontier, (new_cost + heuristic(nxt), next(counter),
                                          new_cost, nxt, state))
    return None
