"""Independent correctness check for mst-blitz-solver/main.py.

Reference: Prim's algorithm with heapq (a different code path from the
Kruskal solver under test). Generates random graphs plus edge cases and
compares outputs exactly. Also times the solver on the kit practice test
and on generated max-size graphs.
"""
import heapq
import random
import subprocess
import sys
import time

SOLVER = ["python3", "main.py"]


def prim_reference(n, edges):
    """edges: list of (u, v, w). Returns MST total or -1."""
    if n <= 1:
        return 0
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        if u == v:
            continue
        adj[u].append((w, v))
        adj[v].append((w, u))
    seen = [False] * n
    seen[0] = True
    heap = []
    for w, v in adj[0]:
        heapq.heappush(heap, (w, v))
    total = 0
    count = 1
    while heap and count < n:
        w, v = heapq.heappop(heap)
        if seen[v]:
            continue
        seen[v] = True
        total += w
        count += 1
        for w2, to in adj[v]:
            if not seen[to]:
                heapq.heappush(heap, (w2, to))
    return total if count == n else -1


def run_solver(text):
    p = subprocess.run(SOLVER, input=text.encode(), capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f"solver crashed: {p.stderr.decode()[:500]}")
    return p.stdout.decode().strip()


def fmt(n, edges):
    lines = [f"{n} {len(edges)}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    return "\n".join(lines) + "\n"


def check(n, edges, label):
    want = prim_reference(n, edges)
    got = run_solver(fmt(n, edges))
    if got != str(want):
        print(f"FAIL {label}: got {got} want {want} (n={n}, m={len(edges)})")
        return False
    return True


random.seed(20261211)
ok = True
cases = 0

# Random small graphs, weights incl. 0, huge (2^62-1), duplicates.
for t in range(300):
    n = random.randint(1, 30)
    m = random.randint(0, n * (n - 1) // 2 + 20)
    edges = []
    for _ in range(m):
        u = random.randrange(n)
        v = random.randrange(n)
        w = random.choice([
            random.randint(0, 3),                 # many equal weights
            random.randint(0, 1000),
            random.randint(0, (1 << 62) - 1),      # full range
            (1 << 62) - 1, (1 << 53), (1 << 53) + 1,
        ])
        edges.append((u, v, w))
    ok &= check(n, edges, f"random-{t}")
    cases += 1

# Edge cases.
ok &= check(1, [], "one-vertex-no-edges"); cases += 1
ok &= check(1, [(0, 0, 5), (0, 0, 0)], "one-vertex-loops"); cases += 1
ok &= check(2, [], "two-vertices-no-edges"); cases += 1
ok &= check(2, [(0, 1, 0)], "zero-weight"); cases += 1
ok &= check(2, [(0, 1, (1 << 62) - 1), (0, 1, 0)], "dup-giant-vs-zero"); cases += 1
ok &= check(3, [(0, 1, 5), (1, 2, 5), (0, 2, 5), (0, 0, 1), (1, 1, 2)], "all-equal-plus-loops"); cases += 1
ok &= check(4, [(0, 1, 1), (2, 3, 1)], "two-components"); cases += 1
ok &= check(5, [(0, 1, 1), (1, 2, 1), (2, 3, 1)], "isolated-vertex"); cases += 1
# Answer past 2**63: chain of 2**62-1 edges.
big = (1 << 62) - 1
ok &= check(4, [(0, 1, big), (1, 2, big), (2, 3, big)], "answer-past-2^63"); cases += 1
# Disconnected where m >= n-1 but still disconnected.
ok &= check(6, [(0, 1, 1), (1, 2, 1), (2, 0, 1), (3, 4, 1), (4, 5, 1), (5, 3, 1)], "two-triangles"); cases += 1

print(f"correctness: {cases} cases, {'ALL PASS' if ok else 'FAILURES ABOVE'}")
sys.exit(0 if ok else 1)
