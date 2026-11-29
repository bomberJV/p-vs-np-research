"""
Experiment 3: whole-network check of the grid expansion.

Take a complete graph on an R x C grid of nodes, lambda bits per edge, random integer node tensors.
Z_full   = contraction of the complete-graph network.
Z_expand = sum over a choice j_rho in {0..lambda} for every rectangle rho of
           prod_rho (-2)^{j_rho} * contraction of the network in which the two diagonals of rho
           are replaced by the 4-leg tensor O_{j_rho}.
The argument needs Z_full == Z_expand exactly.  This tests that the diagonal edges of the grid
pair up into rectangles with consistent leg assignment (a place where a sign or leg error would hide).
"""
import itertools
import sys
import numpy as np

rng = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 0)
R, C, lam = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
D = 2 ** lam

d2 = np.eye(2)
eps = np.array([[0.0, 1.0], [-1.0, 0.0]])
I4 = np.einsum("ac,bd->abcd", d2, d2)
P4 = 0.5 * np.einsum("ab,cd->abcd", eps, eps)


def site_power(mats):
    """tensor product over sites of 4-leg per-bit tensors -> 4-leg tensor with legs of dim 2^lam"""
    T = np.ones((1, 1, 1, 1))
    for m in mats:
        T = np.einsum("abcd,efgh->aebfcgdh", T, m).reshape(
            T.shape[0] * 2, T.shape[1] * 2, T.shape[2] * 2, T.shape[3] * 2)
    return T


O = []
for j in range(lam + 1):
    tot = np.zeros((D, D, D, D))
    for S in itertools.combinations(range(lam), j):
        tot += site_power([P4 if i in S else I4 for i in range(lam)])
    O.append(tot)
SWAPD = np.einsum("ad,bc->abcd", np.eye(D), np.eye(D))
assert np.allclose(sum((-2.0) ** j * O[j] for j in range(lam + 1)), SWAPD)

nodes = [(r, c) for r in range(R) for c in range(C)]
# node tensor: one leg per other node, in the order of `nodes`
legs = {u: [v for v in nodes if v != u] for u in nodes}
T = {u: rng.integers(-2, 3, size=(D,) * (len(nodes) - 1)).astype(float) for u in nodes}


def contract(tensors):
    """tensors: list of (array, labels). Greedy pairwise contraction; labels are hashable; each label
    appears on exactly two tensors."""
    ts = [(a, list(l)) for a, l in tensors]
    while len(ts) > 1:
        best = None
        for i in range(len(ts)):
            for k in range(i + 1, len(ts)):
                shared = set(ts[i][1]) & set(ts[k][1])
                if not shared:
                    continue
                size = len(set(ts[i][1]) ^ set(ts[k][1]))
                if best is None or size < best[0]:
                    best = (size, i, k)
        if best is None:  # disconnected pieces: outer product of scalars
            i, k = 0, 1
        else:
            _, i, k = best
        a, la = ts[i]
        b, lb = ts[k]
        shared = [x for x in la if x in lb]
        ax_a = [la.index(x) for x in shared]
        ax_b = [lb.index(x) for x in shared]
        c = np.tensordot(a, b, axes=(ax_a, ax_b))
        lc = [x for x in la if x not in shared] + [x for x in lb if x not in shared]
        ts = [t for n, t in enumerate(ts) if n not in (i, k)] + [(c, lc)]
    return float(ts[0][0])


def edge(u, v):
    return ("e",) + tuple(sorted([u, v]))


# full network
full = [(T[u], [edge(u, v) for v in legs[u]]) for u in nodes]
Z_full = contract(full)

rects = [(r1, r2, c1, c2) for r1 in range(R) for r2 in range(r1 + 1, R)
         for c1 in range(C) for c2 in range(c1 + 1, C)]


def is_diag(u, v):
    return u[0] != v[0] and u[1] != v[1]


Z_exp = 0.0
nterms = 0
for choice in itertools.product(range(lam + 1), repeat=len(rects)):
    tens = []
    for u in nodes:
        labs = []
        for v in legs[u]:
            labs.append(("leg", u, v) if is_diag(u, v) else edge(u, v))
        tens.append((T[u], labs))
    coef = 1.0
    for (r1, r2, c1, c2), j in zip(rects, choice):
        A, B, Cn, Dn = (r1, c1), (r1, c2), (r2, c1), (r2, c2)
        # a = A's leg toward D, b = B's leg toward C, c = C's leg toward B, d = D's leg toward A
        tens.append((O[j], [("leg", A, Dn), ("leg", B, Cn), ("leg", Cn, B), ("leg", Dn, A)]))
        coef *= (-2.0) ** j
    Z_exp += coef * contract(tens)
    nterms += 1

print("grid %dx%d, lambda=%d: %d rectangles, %d expansion terms" % (R, C, lam, len(rects), nterms))
print("Z_full   = %.6f" % Z_full)
print("Z_expand = %.6f" % Z_exp)
print("relative difference = %.2e" % (abs(Z_full - Z_exp) / max(1.0, abs(Z_full))))
