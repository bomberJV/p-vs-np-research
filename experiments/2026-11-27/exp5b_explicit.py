"""
Experiment 5b: extract an explicit optimised decomposition of SWAP^{(x)lambda} in exact rational
arithmetic, verify it term by term, and (for lambda<=5) confirm the ranks on dense matrices.
Usage: python3 exp5b_explicit.py LAMBDA [dense]
"""
import itertools
import sys
from fractions import Fraction
from math import comb, log2

import numpy as np

from exp5_algebra import setup, levels, optimum, seed_cost


def rref_q(M):
    M = [row[:] for row in M]
    rows, cols = len(M), len(M[0]) if M else 0
    piv, r = [], 0
    for c in range(cols):
        if r == rows:
            break
        k = next((i for i in range(r, rows) if M[i][c] != 0), None)
        if k is None:
            continue
        M[r], M[k] = M[k], M[r]
        inv = 1 / M[r][c]
        M[r] = [v * inv for v in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                fct = M[i][c]
                M[i] = [a - fct * b for a, b in zip(M[i], M[r])]
        piv.append(c)
        r += 1
    return M[:r], piv


def nullspace_q(A, n):
    if not A:
        return [[Fraction(int(i == k)) for i in range(n)] for k in range(n)]
    Rm, piv = rref_q(A)
    free = [c for c in range(n) if c not in piv]
    basis = []
    for fc in free:
        v = [Fraction(0)] * n
        v[fc] = Fraction(1)
        for r, pc in enumerate(piv):
            v[pc] = -Rm[r][fc]
        basis.append(v)
    return basis


def solve_q(cols, b):
    """find c with sum_i c_i cols[i] = b (exact), or None"""
    n = len(b)
    k = len(cols)
    M = [[cols[i][r] for i in range(k)] + [b[r]] for r in range(n)]
    Rm, piv = rref_q(M)
    if k in piv:
        return None
    c = [Fraction(0)] * k
    for r, pc in enumerate(piv):
        c[pc] = Rm[r][k]
    return c


lam = int(sys.argv[1])
dense = len(sys.argv) > 2
n = lam + 1
F, G, m, x = setup(lam)
Fq = [[Fraction(v) for v in row] for row in F]
Gq = [[Fraction(v) for v in row] for row in G]
xq = [Fraction(v) for v in x]
B = optimum(lam, "sum")
seed = seed_cost(lam)
lv = levels(m, "sum")

spaces = []
for cost, L in lv:
    partner = None
    for cost2, L2 in lv:
        if cost * cost2 <= B:
            partner = (cost2, L2)
    if partner is None:
        continue
    cost2, L2 = partner
    A = [Fq[t] for t in range(n) if t not in L] + [Gq[a] for a in range(n) if a not in L2]
    N = nullspace_q(A, n)
    if N:
        spaces.append((L, L2, N))

cols, owner = [], []
for k, (L, L2, N) in enumerate(spaces):
    for v in N:
        cols.append(v)
        owner.append(k)
c = solve_q(cols, xq)
assert c is not None, "exact solve failed: modular answer was wrong"

terms = []
for k in range(len(spaces)):
    y = [Fraction(0)] * n
    for ci, v, o in zip(c, cols, owner):
        if o == k and ci != 0:
            y = [a + ci * b for a, b in zip(y, v)]
    if any(v != 0 for v in y):
        terms.append(y)
tot = [sum(t[i] for t in terms) for i in range(n)]
assert tot == xq, "terms do not sum to SWAP"

print("lambda=%d  seed max cost=%d  optimised budget B=%d  ratio=%.4f" % (lam, seed, B, B / seed))
print("exact check: %d terms sum to SWAP^(x)%d coefficient vector ((-2)^j)_j" % (len(terms), lam))
worst = 0
info = []
for y in terms:
    f = [sum(Fq[t][j] * y[j] for j in range(n)) for t in range(n)]
    h = [sum(Gq[a][j] * y[j] for j in range(n)) for a in range(n)]
    Sf = [t for t in range(n) if f[t] != 0]
    Sh = [a for a in range(n) if h[a] != 0]
    rr = sum(m[t] for t in Sf)
    cr = sum(m[a] for a in Sh)
    worst = max(worst, rr * cr)
    info.append((y, Sf, Sh, rr, cr))
    print("  term: supp f=%s supp h=%s  rowrank=%d colrank=%d  cost=%d" % (Sf, Sh, rr, cr, rr * cr))
print("max term cost = %d  (seed %d)  -> %s ; log2/lambda %.4f vs seed %.4f" % (
    worst, seed, "IMPROVES" if worst < seed else "no improvement", log2(worst) / lam, log2(seed) / lam))

if dense:
    d2 = np.eye(2)
    eps = np.array([[0.0, 1.0], [-1.0, 0.0]])
    I4 = np.einsum("ac,bd->abcd", d2, d2)
    P4 = 0.5 * np.einsum("ab,cd->abcd", eps, eps)

    def kron_all(ms):
        out = np.array([[1.0]])
        for mm in ms:
            out = np.kron(out, mm)
        return out

    def Oj(j, view):
        g = (lambda T: T.reshape(4, 4)) if view == "row" else (lambda T: T.transpose(0, 2, 1, 3).reshape(4, 4))
        tot = np.zeros((4 ** lam, 4 ** lam))
        for S in itertools.combinations(range(lam), j):
            tot += kron_all([g(P4) if i in S else g(I4) for i in range(lam)])
        return tot

    Or = [Oj(j, "row") for j in range(n)]
    Oc = [Oj(j, "col") for j in range(n)]
    accr = np.zeros_like(Or[0])
    ok = True
    for y, Sf, Sh, rr, cr in info:
        # scale to integers to keep the numerical rank clean
        den = 1
        for v in y:
            den = den * v.denominator // np.gcd(den, v.denominator)
        yi = [float(v * den) for v in y]
        Xr = sum(yi[j] * Or[j] for j in range(n)) * 2 ** lam
        Xc = sum(yi[j] * Oc[j] for j in range(n)) * 2 ** lam
        nr = np.linalg.matrix_rank(Xr / np.abs(Xr).max())
        nc = np.linalg.matrix_rank(Xc / np.abs(Xc).max())
        accr += sum(float(y[j]) * Or[j] for j in range(n))
        good = (nr == rr and nc == cr)
        ok &= good
        print("  dense check: numerical rowrank %d (model %d), colrank %d (model %d) %s" % (nr, rr, nc, cr, "ok" if good else "MISMATCH"))
    swr = kron_all([np.einsum("ad,bc->abcd", d2, d2).reshape(4, 4)] * lam)
    err = np.abs(accr - swr).max()
    print("  dense check: sum of terms equals SWAP^(x)%d, max entry error %.2e" % (lam, err))
    print("DENSE CHECKS PASS" if ok and err < 1e-8 else "DENSE CHECK FAILED")
