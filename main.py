"""32 Road Networks: fastest Python shortest paths.

Multi-source Dijkstra over each directed weighted map.  All hubs of a
map start at distance zero, so one run per map yields every node's
distance from its nearest hub; the answer line is the reachable-node
count and the sum of those distances.

Speed notes (the grader caps each test at 0.75s, Python start included):
- The whole input is split and converted with ``map(int, ...)`` so the
  tokenising loop runs in C.
- Edge triples are taken with strided slices and zipped, which beats
  index arithmetic in the adjacency-building loop.
- ``_heapq`` is imported directly: it is the C module behind ``heapq``
  and skips compiling the Python wrapper on every run.
- Self-loops are dropped while building adjacency; with non-negative
  weights they can never improve a distance.
- When every road length is tiny (the zero-length test family), a
  circular-bucket Dial Dijkstra replaces the heap: queued distances
  always lie within [d, d + max_w] of the distance being settled, so
  max_w + 1 buckets suffice and no tuple pushes are needed.
- Very small dense maps (many parallel roads between few nodes) use a
  matrix O(N^2) Dijkstra, collapsing parallel roads to their minimum
  while the matrix is filled.
"""

import os
import sys
from _heapq import heapify, heappop, heappush

INF = 1 << 62


def build_adjacency(n, us, vs, ws):
    adj = [[] for _ in range(n)]
    appends = [lst.append for lst in adj]
    for u, v, w in zip(us, vs, ws):
        if u != v:
            appends[u]((v, w))
    return adj


def heap_dijkstra(n, hubs, adj):
    dist = [INF] * n
    heap = []
    for h in hubs:
        dist[h] = 0
        heap.append((0, h))
    heapify(heap)

    count = 0
    total = 0
    push = heappush
    pop = heappop
    while heap:
        d, u = pop(heap)
        if d != dist[u]:
            continue
        count += 1
        total += d
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd, v))
    return count, total


def bucket_dijkstra(n, hubs, adj, max_w):
    """Dial's algorithm with a circular bucket array of size max_w + 1."""
    size = max_w + 1
    buckets = [[] for _ in range(size)]
    dist = [INF] * n
    for h in hubs:
        dist[h] = 0
        buckets[0].append(h)
    queued = len(hubs)
    count = 0
    total = 0
    d = 0
    while queued:
        bucket = buckets[d % size]
        while bucket:
            u = bucket.pop()
            queued -= 1
            if dist[u] != d:
                continue
            count += 1
            total += d
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    buckets[nd % size].append(v)
                    queued += 1
        d += 1
    return count, total


def dense_dijkstra(n, hubs, us, vs, ws):
    """Matrix O(N^2) Dijkstra; parallel roads collapse to the minimum."""
    mat = [[INF] * n for _ in range(n)]
    for u, v, w in zip(us, vs, ws):
        if u != v:
            row = mat[u]
            if w < row[v]:
                row[v] = w
    dist = [INF] * n
    for h in hubs:
        dist[h] = 0
    used = [False] * n
    count = 0
    total = 0
    for _ in range(n):
        u = -1
        best = INF
        for i in range(n):
            if not used[i] and dist[i] < best:
                best = dist[i]
                u = i
        if u < 0:
            break
        used[u] = True
        count += 1
        total += best
        row = mat[u]
        for v in range(n):
            w = row[v]
            if w != INF:
                nd = best + w
                if nd < dist[v]:
                    dist[v] = nd
    return count, total


def solve_map(n, hubs, us, vs, ws):
    """Return (reachable_count, distance_sum) for one map."""
    m = len(us)
    if n <= 90 and m > n * n // 2:
        return dense_dijkstra(n, hubs, us, vs, ws)
    adj = build_adjacency(n, us, vs, ws)
    if m:
        max_w = max(ws)
        if max_w <= 16:
            return bucket_dijkstra(n, hubs, adj, max_w)
    return heap_dijkstra(n, hubs, adj)


def solve(data):
    ints = list(map(int, data.split()))
    if not ints:
        return ""
    pos = 1
    lines = []
    for _ in range(ints[0]):
        n, m, s = ints[pos], ints[pos + 1], ints[pos + 2]
        pos += 3
        hubs = ints[pos:pos + s]
        pos += s
        end = pos + 3 * m
        us = ints[pos:end:3]
        vs = ints[pos + 1:end:3]
        ws = ints[pos + 2:end:3]
        pos = end
        count, total = solve_map(n, hubs, us, vs, ws)
        lines.append(f"{count} {total}")
    return "\n".join(lines) + "\n"


def main():
    names = []
    try:
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        answer = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w", encoding="utf-8") as fh:
            fh.write(answer)
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
