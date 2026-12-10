"""Performance timing for mst-blitz-solver/main.py on hidden-test-like shapes."""
import random
import subprocess
import time

KIT = "/home/hatch/workspace/makefun/mst-blitz-kit/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-kit"


def time_run(text, label):
    best = None
    for _ in range(3):
        t0 = time.perf_counter()
        p = subprocess.run(["python3", "main.py"], input=text.encode(),
                           capture_output=True)
        dt = time.perf_counter() - t0
        assert p.returncode == 0, p.stderr.decode()[:300]
        best = dt if best is None else min(best, dt)
    print(f"{label}: best wall {best:.3f}s  answer={p.stdout.decode().strip()[:25]}")


def gen(n, edges):
    lines = [f"{n} {len(edges)}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    return "\n".join(lines) + "\n"


random.seed(7)

# 1. Kit practice test (17,600 vertices / 50,600 edges).
with open(f"{KIT}/examples/input/p1-practice.in") as f:
    time_run(f.read(), "practice 17600v/50600e")

# 2. Max-size sparse random: 50,000 vertices / 100,000 edges.
n, m = 50000, 100000
edges = set()
while len(edges) < m - (n - 1):
    u = random.randrange(n); v = random.randrange(n)
    if u != v:
        edges.add((min(u, v), max(u, v)))
tree = [(i, i + 1, random.randint(0, (1 << 62) - 1)) for i in range(n - 1)]
rand_edges = [(u, v, random.randint(0, (1 << 62) - 1)) for u, v in edges]
time_run(gen(n, tree + rand_edges), "sparse-max 50000v/100000e")

# 3. Dense: 390 vertices, all pairs + 2000 repeats + 10 loops.
n = 390
edges = []
for i in range(n):
    for j in range(i + 1, n):
        edges.append((i, j, random.randint(0, (1 << 62) - 1)))
for _ in range(2000):
    u = random.randrange(n); v = random.randrange(n)
    edges.append((u, v, random.randint(0, (1 << 62) - 1)))
for _ in range(10):
    edges.append((random.randrange(n), random.randrange(n), 5))
time_run(gen(n, edges), "dense 390v/77865e")

# 4. Long chain 49,800 vertices + 9,201 extra edges.
n = 49800
perm = list(range(n))
random.shuffle(perm)
edges = [(perm[i], perm[i + 1], random.randint(0, 10**6)) for i in range(n - 1)]
for _ in range(9201):
    u = random.randrange(n); v = random.randrange(n)
    edges.append((u, v, random.randint(0, (1 << 62) - 1)))
time_run(gen(n, edges), "chain 49800v/59000e")

# 5. Star: centre 0 to 39,599 others + 18,480 cross edges.
n = 39600
edges = [(0, i, random.randint(0, (1 << 62) - 1)) for i in range(1, n)]
for _ in range(18480):
    u = random.randrange(1, n); v = random.randrange(1, n)
    edges.append((u, v, random.randint(0, (1 << 62) - 1)))
time_run(gen(n, edges), "star 39600v/58079e")

# 6. Many repeated weights: 27,720 vertices / 87,120 edges, w in {1,2,3}.
n, m = 27720, 87120
edges = [(i, i + 1, random.randint(1, 3)) for i in range(n - 1)]
for _ in range(m - (n - 1)):
    u = random.randrange(n); v = random.randrange(n)
    edges.append((u, v, random.randint(1, 3)))
time_run(gen(n, edges), "repeated-weights 27720v/87120e")

# 7. Disconnected, most vertices: 49,800 vertices / 59,000 edges, two components.
n = 49800
edges = []
for c in (range(0, 24900), range(24900, 49800)):
    c = list(c)
    for i in range(len(c) - 1):
        edges.append((c[i], c[i + 1], random.randint(1, 10**6)))
while len(edges) < 59000:
    a = random.randrange(24900); b = random.randrange(24900)
    edges.append((a, b, random.randint(1, 10**6)))
time_run(gen(n, edges), "disconnected-2comp 49800v/59000e")
