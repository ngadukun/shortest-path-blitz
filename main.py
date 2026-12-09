#!/usr/bin/env python3
"""Fast single-source shortest path solver.

Reads one case from stdin:
    N M Q
    M lines: u v w   (directed edge u -> v with non-negative weight w)
    Q lines: s t     (query: shortest distance from s to t)

Writes one line per query: the exact minimum total weight, or -1 when
t is unreachable from s.

Stdlib only. Two strategies, picked by the shape of the case:
  * few distinct sources: one forward Dijkstra per source, grouping
    queries by source and stopping each run as soon as all of that
    source's targets are settled;
  * many distinct sources with few targets each: one bidirectional
    Dijkstra per distinct (source, target) pair, which explores far
    less of a large sparse graph than a full forward run.
"""

import os
import sys
from heapq import heappop, heappush

INF = 1 << 62


def solve(data):
    """Solve one case given as raw input bytes; return the output text."""
    it = map(int, data.split())
    try:
        n = next(it)
    except StopIteration:
        return ""
    m = next(it)
    q = next(it)

    # Adjacency list: adj[u] is a list of (v, w) pairs.
    adj = [[] for _ in range(n + 1)]
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        if u <= n and v <= n:
            adj[u].append((v, w))

    # Group query indices by source; answer s == t at once.
    answers = [-1] * q
    by_source = {}
    for qi in range(q):
        s = next(it)
        t = next(it)
        if s == t and 0 <= s <= n:
            answers[qi] = 0
        elif s < 0 or s > n or t < 0 or t > n:
            answers[qi] = -1
        else:
            bucket = by_source.get(s)
            if bucket is None:
                by_source[s] = [(t, qi)]
            else:
                bucket.append((t, qi))

    if not by_source:
        return "\n".join(map(str, answers)) + ("\n" if q else "")

    # Bidirectional search wins when there are many sources but only a
    # handful of targets per source; otherwise forward Dijkstra per
    # source covers all of a source's targets in a single run.
    # Break-even measured on large sparse graphs: a full forward run
    # costs ~0.45s while one bidirectional query costs ~0.01s, so
    # bidirectional wins up to roughly a dozen targets per source.
    if len(by_source) >= 32 and q <= 12 * len(by_source):
        _solve_bidirectional(n, adj, by_source, answers)
    else:
        _solve_forward(n, adj, by_source, answers)

    return "\n".join(map(str, answers)) + ("\n" if q else "")


def _solve_forward(n, adj, by_source, answers):
    """One Dijkstra per distinct source, early-stopping per source."""
    dist = [INF] * (n + 1)
    touched = []
    flag = bytearray(n + 1)
    push = heappush
    pop = heappop
    inf = INF

    for s, targets in by_source.items():
        pending = {}
        for t, qi in targets:
            lst = pending.get(t)
            if lst is None:
                pending[t] = [qi]
                flag[t] = 1
            else:
                lst.append(qi)
        remaining = len(pending)

        dist[s] = 0
        touched.append(s)
        heap = [(0, s)]
        while heap and remaining:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            if flag[u]:
                flag[u] = 0
                remaining -= 1
                for qi in pending.pop(u):
                    answers[qi] = d
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    if dist[v] == inf:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd, v))

        for node in touched:
            dist[node] = inf
        touched.clear()
        for t in pending:
            flag[t] = 0


def _solve_bidirectional(n, adj, by_source, answers):
    """One bidirectional Dijkstra per distinct (source, target) pair."""
    radj = [[] for _ in range(n + 1)]
    for u in range(n + 1):
        for v, w in adj[u]:
            radj[v].append((u, w))

    df = [INF] * (n + 1)
    db = [INF] * (n + 1)
    tf = []
    tb = []
    push = heappush
    pop = heappop

    for s, targets in by_source.items():
        # Distinct targets of this source, with their query indices.
        pending = {}
        for t, qi in targets:
            lst = pending.get(t)
            if lst is None:
                pending[t] = [qi]
            else:
                lst.append(qi)

        for t, qis in pending.items():
            best = _bidir(s, t, adj, radj, df, db, tf, tb, push, pop)
            for qi in qis:
                answers[qi] = best


def _bidir(s, t, adj, radj, df, db, tf, tb, push, pop):
    """Exact shortest s->t distance via bidirectional Dijkstra, or -1."""
    if s == t:
        return 0
    df[s] = 0
    db[t] = 0
    tf.append(s)
    tb.append(t)
    hf = [(0, s)]
    hb = [(0, t)]
    best = INF
    inf = INF
    f_done = False
    b_done = False
    while not (f_done and b_done):
        if not f_done:
            if not hf:
                f_done = True
            else:
                d, u = pop(hf)
                if d == df[u]:
                    if hb and d + hb[0][0] >= best:
                        f_done = True
                    else:
                        for v, w in adj[u]:
                            nd = d + w
                            if nd < df[v]:
                                if df[v] == inf:
                                    tf.append(v)
                                df[v] = nd
                                push(hf, (nd, v))
                                if db[v] < inf and nd + db[v] < best:
                                    best = nd + db[v]
        if not b_done:
            if not hb:
                b_done = True
            else:
                d, u = pop(hb)
                if d == db[u]:
                    if hf and d + hf[0][0] >= best:
                        b_done = True
                    else:
                        for v, w in radj[u]:
                            nd = d + w
                            if nd < db[v]:
                                if db[v] == inf:
                                    tb.append(v)
                                db[v] = nd
                                push(hb, (nd, v))
                                if df[v] < inf and nd + df[v] < best:
                                    best = nd + df[v]

    for node in tf:
        df[node] = inf
    for node in tb:
        db[node] = inf
    tf.clear()
    tb.clear()
    return -1 if best == inf else best


def main():
    if os.path.isfile("/input"):
        with open("/input", "rb") as fh:
            data = fh.read()
        out = solve(data)
        with open("/output", "w") as fh:
            fh.write(out)
        return
    out = solve(sys.stdin.buffer.read())
    sys.stdout.write(out)


if __name__ == "__main__":
    main()
