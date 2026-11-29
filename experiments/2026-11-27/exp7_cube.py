"""
Experiment 7 (exploratory): per-bit resolution of the 4 body diagonals of a 3-cube into
axis-parallel pairings.  Corners (x,y,z) in {0,1}^3, one 2-dim leg per corner.
B = prod over antipodal pairs delta(u, u-bar).
Candidates: for each perfect matching M of the cube graph Q3 and each choice of delta/epsilon per edge,
tau = prod_{(u,v) in M} t(u,v).   Is B in their span?
A matching with k_i edges parallel to axis i has cut-rank 2^{k_i} across the axis-i cut (k1+k2+k3=4),
whereas B has cut-rank 2^4 across every axis.
"""
import itertools
import numpy as np

corners = list(itertools.product((0, 1), repeat=3))
idx = {c: i for i, c in enumerate(corners)}
delta = np.eye(2)
eps = np.array([[0.0, 1.0], [-1.0, 0.0]])

def pair_tensor(pairs_with_t):
    # build 8-leg tensor as einsum of 2-leg tensors
    letters = "abcdefgh"
    sub = ",".join(letters[idx[u]] + letters[idx[v]] for (u, v, t) in pairs_with_t)
    return np.einsum(sub + "->" + letters, *[t for (_, _, t) in pairs_with_t])

anti = [(c, tuple(1 - x for x in c)) for c in corners if c < tuple(1 - x for x in c)]
B = pair_tensor([(u, v, delta) for u, v in anti])

edges = [(u, v) for u in corners for v in corners if u < v and sum(a != b for a, b in zip(u, v)) == 1]
def matchings(rem, cur):
    if not rem:
        yield list(cur); return
    u = min(rem)
    for (a, b) in edges:
        if a == u and b in rem:
            yield from matchings(rem - {a, b}, cur + [(a, b)])
Ms = list(matchings(frozenset(corners), []))
print("perfect matchings of Q3:", len(Ms))

def axis(e):
    return [i for i in range(3) if e[0][i] != e[1][i]][0]

cols, meta = [], []
for M in Ms:
    for signs in itertools.product((0, 1), repeat=4):
        T = pair_tensor([(u, v, eps if s else delta) for (u, v), s in zip(M, signs)])
        cols.append(T.ravel())
        k = [sum(1 for e in M if axis(e) == i) for i in range(3)]
        meta.append((tuple(k), signs))
A = np.array(cols).T
coef, res, rank, sv = np.linalg.lstsq(A, B.ravel(), rcond=None)
resid = np.linalg.norm(A @ coef - B.ravel())
print("span dimension of the %d candidate tensors: %d ; residual of B: %.3e" % (A.shape[1], rank, resid))
# restricted families
for name, sel in (("delta only", lambda m: sum(m[1]) == 0), ("epsilon only", lambda m: sum(m[1]) == 4),
                  ("even number of epsilons", lambda m: sum(m[1]) % 2 == 0)):
    ix = [i for i, m in enumerate(meta) if sel(m)]
    c2 = np.linalg.lstsq(A[:, ix], B.ravel(), rcond=None)[0]
    r2 = np.linalg.norm(A[:, ix] @ c2 - B.ravel())
    print("  family %-24s: %3d tensors, residual %.3e" % (name, len(ix), r2))
# cut ranks of B
def cut_rank(T, ax):
    side0 = [idx[c] for c in corners if c[ax] == 0]
    side1 = [idx[c] for c in corners if c[ax] == 1]
    return np.linalg.matrix_rank(T.reshape((2,) * 8).transpose(side0 + side1).reshape(16, 16))
print("cut ranks of B across the three axes:", [cut_rank(B, a) for a in range(3)])
if resid < 1e-9:
    # look for a sparse exact solution by greedy pruning
    active = list(range(A.shape[1]))
    c = coef.copy()
    improved = True
    while improved:
        improved = False
        order = sorted(active, key=lambda i: abs(c[active.index(i)]))
        for i in order:
            trial = [j for j in active if j != i]
            ct = np.linalg.lstsq(A[:, trial], B.ravel(), rcond=None)[0]
            if np.linalg.norm(A[:, trial] @ ct - B.ravel()) < 1e-9:
                active, c, improved = trial, ct, True
                break
    print("a sparse exact resolution with %d terms:" % len(active))
    for i, ci in zip(active, c):
        print("   coef %+.4f  edges per axis %s  eps pattern %s" % (ci, meta[i][0], meta[i][1]))
