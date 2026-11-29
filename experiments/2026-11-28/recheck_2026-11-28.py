"""Independent re-check of item 2 of the target lemma in the P vs NP research journal.

Written on 28 Nov 2026 by a second session, without the first session's scripts.
Needs Python 3 and numpy. Run:  python3 recheck_2026-11-28.py        (about 3 minutes)

Setting. Per bit, a four-leg tensor with legs a, b on the upper row and c, d on the lower row:
    I    = delta_ac delta_bd            (two vertical wires)
    P    = 1/2 eps_ab eps_cd            (singlet projector)
    SWAP = delta_ad delta_bc = I - 2P
O_j = sum over the ways of placing P on j of the lam bit positions and I on the rest.
A combination X = sum_j x_j O_j is diagonal on both sides, with eigenvalues
    f(t) = sum_j x_j C(t, j)                           (rows, t = number of singlet bits)
    h(a) = sum_j x_j 2^(lam - 2j) C(a, lam - j)        (columns, a = number of bits on Phi)
each with multiplicity m(t) = C(lam, t) 3^(lam - t).
    row rank of X = sum of m(t) over the support of f, column rank likewise over the support of h.
Cost of a piece = row rank * column rank.  The swap has f(t) = (-1)^t.

Optimum. For supports (S_f, S_h) let V(S_f, S_h) be the combinations with f zero off S_f and h zero
off S_h.  The least cost c such that the swap lies in the sum of all V(S_f, S_h) of cost <= c is the
optimum over all decompositions inside the algebra, with any number of pieces.
"A rank coincidence" below means dim V(S_f, S_h) > max(0, |S_f| + |S_h| - (lam + 1)).
"""
from fractions import Fraction as F
from math import comb, log2
import itertools
import time

import numpy as np


# ----------------------------------------------------------------------------- exact linear algebra
def rref(rows, ncols):
    rows = [r[:] for r in rows]
    piv, r = [], 0
    for c in range(ncols):
        p = next((i for i in range(r, len(rows)) if rows[i][c] != 0), None)
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        inv = 1 / rows[r][c]
        rows[r] = [v * inv for v in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c] != 0:
                fac = rows[i][c]
                rows[i] = [a - fac * b for a, b in zip(rows[i], rows[r])]
        piv.append(c)
        r += 1
        if r == len(rows):
            break
    return rows[:r], piv


def nullspace(rows, n):
    if not rows:
        return [[F(int(i == k)) for i in range(n)] for k in range(n)]
    R, piv = rref(rows, n)
    out = []
    for fc in (c for c in range(n) if c not in piv):
        v = [F(0)] * n
        v[fc] = F(1)
        for row, pc in zip(R, piv):
            v[pc] = -row[fc]
        out.append(v)
    return out


def in_span(basis, v, n):
    if not basis:
        return all(x == 0 for x in v)
    return len(rref(basis, n)[0]) == len(rref(basis + [v], n)[0])


# ----------------------------------------------------------------------------- the algebra
def m(lam, t):
    return comb(lam, t) * 3 ** (lam - t)


def seed_ranks(lam, j):
    row = sum(comb(lam, s) * 3 ** s for s in range(lam - j + 1))
    col = sum(comb(lam, t) * 3 ** t for t in range(j + 1))
    return row, col


def seed(lam):
    return max(r * c for r, c in (seed_ranks(lam, j) for j in range(lam + 1)))


def transform(lam):
    """A_inv: f -> x.  T: f -> h."""
    n = lam + 1
    A_inv = [[F((-1) ** (j - t) * comb(j, t)) for t in range(n)] for j in range(n)]
    B = [[F(2) ** (lam - 2 * j) * comb(a, lam - j) for j in range(n)] for a in range(n)]
    T = [[sum(B[a][j] * A_inv[j][t] for j in range(n)) for t in range(n)] for a in range(n)]
    return A_inv, T


def piece_space(lam, T, Sf, Sh):
    n = lam + 1
    cons = [[F(int(i == t)) for i in range(n)] for t in range(n) if t not in Sf]
    cons += [T[a] for a in range(n) if a not in Sh]
    return nullspace(cons, n)


def optimum(lam, allow_coincidences=True):
    n = lam + 1
    _, T = transform(lam)
    w = [m(lam, t) for t in range(n)]
    subsets = [tuple(i for i in range(n) if mask >> i & 1) for mask in range(1, 2 ** n)]
    R = {S: sum(w[t] for t in S) for S in subsets}
    target = [F((-1) ** t) for t in range(n)]
    cap = seed(lam)  # the seed is itself a decomposition, so the optimum is at most this
    cands = sorted((R[Sf] * R[Sh], Sf, Sh) for Sf in subsets for Sh in subsets if R[Sf] * R[Sh] <= cap)
    basis, used = [], []
    for cost, Sf, Sh in cands:
        generic = max(0, len(Sf) + len(Sh) - n)
        if not allow_coincidences and generic == 0:
            continue
        V = piece_space(lam, T, Sf, Sh)
        if not V or (not allow_coincidences and len(V) > generic):
            continue
        new = rref(basis + V, n)[0]
        if len(new) > len(basis):
            basis = new
            used.append((cost, Sf, Sh, len(V) - generic))
            if in_span(basis, target, n):
                return cost, used
    return None, used


# ----------------------------------------------------------------------------- dense tensors
EPS = np.array([[0.0, 1.0], [-1.0, 0.0]])
I4 = np.einsum("ac,bd->abcd", np.eye(2), np.eye(2))
P4 = 0.5 * np.einsum("ab,cd->abcd", EPS, EPS)
S4 = np.einsum("ad,bc->abcd", np.eye(2), np.eye(2))


def row_view(t):  # (a b) x (c d)
    return t.reshape(4, 4)


def col_view(t):  # (a c) x (b d)
    return t.transpose(0, 2, 1, 3).reshape(4, 4)


def kron_all(ms):
    out = np.array([[1.0]])
    for M in ms:
        out = np.kron(out, M)
    return out


def dense_O(lam, view):
    out = []
    for j in range(lam + 1):
        tot = np.zeros((4 ** lam, 4 ** lam))
        for S in itertools.combinations(range(lam), j):
            tot += kron_all([view(P4) if i in S else view(I4) for i in range(lam)])
        out.append(tot)
    return out


# ----------------------------------------------------------------------------- checks
def main():
    ok = True

    print("1. Seed costs from Lemma A's rank formulas")
    got = [seed(lam) for lam in range(2, 6)]
    print("   lam = 2..5:", got, "| journal: [49, 370, 4489, 39856]")
    ok &= got == [49, 370, 4489, 39856]
    bound = all(seed(lam) <= 12 ** lam for lam in range(1, 301))
    print("   rowrank * colrank <= 12^lam for every j, lam <= 300:", bound)
    ok &= bound
    col = [round(log2(seed(lam)) / lam, 3) for lam in (16, 64, 128, 256)]
    print("   log2(seed)/lam at 16, 64, 128, 256:", col, "| journal: [3.35, 3.498, 3.534, 3.556]")
    ok &= col == [3.35, 3.498, 3.534, 3.556]

    print("2. Dense check of the per-bit identity and of Lemma A's rank formulas, lam = 1..5")
    ok &= bool(np.allclose(S4, I4 - 2 * P4))
    for lam in range(1, 6):
        Or, Oc = dense_O(lam, row_view), dense_O(lam, col_view)
        match = all(
            (np.linalg.matrix_rank(Or[j]), np.linalg.matrix_rank(Oc[j])) == seed_ranks(lam, j)
            for j in range(lam + 1)
        )
        total = sum((-2.0) ** j * Or[j] for j in range(lam + 1))
        sums = bool(np.allclose(total, kron_all([row_view(S4)] * lam)))
        print(f"   lam={lam}: ranks of every O_j match the formulas: {match}; sum (-2)^j O_j = swap: {sums}")
        ok &= match and sums

    print("3. Exact optimum inside the algebra (brute force over supports, rational arithmetic)")
    expect = {2: 49, 3: 370, 4: 4489, 5: 31759}
    results = {}
    for lam in range(2, 11):
        t0 = time.time()
        c, used = optimum(lam, True)
        g, _ = optimum(lam, False)
        results[lam] = (c, g, used)
        top = "; ".join(f"f{sf} h{sh} coincidence={d}" for cost, sf, sh, d in used if cost == c)
        note = f" | journal: {expect[lam]}" if lam in expect else ""
        print(
            f"   lam={lam}: optimum {c}, without rank coincidences {g}, seed {seed(lam)}{note}\n"
            f"           top piece(s): {top}   [{time.time() - t0:.0f}s]",
            flush=True,
        )
        if lam in expect:
            ok &= c == expect[lam]

    print("4. Dense 1024 x 1024 check of a lam = 5 decomposition built from the optimum's pieces")
    lam, n = 5, 6
    A_inv, T = transform(lam)
    c, _, used = results[5]
    vecs = []
    for cost, Sf, Sh, _d in used:
        V = piece_space(lam, T, Sf, Sh)
        assert len(V) == 1
        vecs.append(V[0])
    target = [F((-1) ** t) for t in range(n)]
    aug = [[vecs[k][t] for k in range(len(vecs))] + [target[t]] for t in range(n)]
    Rr, piv = rref(aug, len(vecs) + 1)
    assert piv == list(range(len(vecs)))
    coef = [Rr[k][len(vecs)] for k in range(len(vecs))]
    pieces_x = [
        [sum(A_inv[j][t] * coef[k] * vecs[k][t] for t in range(n)) for j in range(n)] for k in range(len(vecs))
    ]
    exact_sum = [sum(p[j] for p in pieces_x) for j in range(n)]
    print("   pieces:", len(pieces_x), "| exact sum equals the swap vector:", exact_sum == [F((-2) ** j) for j in range(n)])
    ok &= exact_sum == [F((-2) ** j) for j in range(n)]
    Or, Oc = dense_O(lam, row_view), dense_O(lam, col_view)
    acc, worst = np.zeros((4 ** lam, 4 ** lam)), 0
    for (cost, Sf, Sh, _d), x in zip(used, pieces_x):
        xf = [float(v) for v in x]
        Xr = sum(cf * M for cf, M in zip(xf, Or))
        Xc = sum(cf * M for cf, M in zip(xf, Oc))
        rr, rc = int(np.linalg.matrix_rank(Xr)), int(np.linalg.matrix_rank(Xc))
        acc += Xr
        worst = max(worst, rr * rc)
        pred = (sum(m(lam, t) for t in Sf), sum(m(lam, t) for t in Sh))
        print(f"   f-support {Sf}, h-support {Sh}: dense ranks {rr} x {rc} = {rr * rc}, predicted {pred[0]} x {pred[1]}")
        ok &= (rr, rc) == pred
    err = float(np.abs(acc - kron_all([row_view(S4)] * lam)).max())
    print(f"   largest product {worst} | max abs error of the dense sum against the swap: {err}")
    ok &= worst == 31759 and err < 1e-9

    print("5. Constant in conjecture C1")
    H = lambda x: 0.0 if x <= 0 or x >= 1 else -x * log2(x) - (1 - x) * log2(1 - x)
    g = lambda x: H(x) + (1 - x) * log2(3)

    def bis(fn, lo, hi):
        for _ in range(200):
            mid = (lo + hi) / 2
            if (fn(lo) > 0) == (fn(mid) > 0):
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    def width(L):
        left = 0.0 if g(0.0) >= L else bis(lambda x: g(x) - L, 0.0, 0.25)
        return bis(lambda x: g(x) - L, 0.25, 1.0) - left

    L = bis(lambda L: width(L) - 0.5, log2(3), 2.0 - 1e-12)
    print(f"   2L = {2 * L:.4f}, rho = {2 * L / 4:.4f} | journal: 3.4774, 0.8694")
    ok &= round(2 * L, 4) == 3.4774 and round(2 * L / 4, 4) == 0.8694

    print("ALL JOURNAL FIGURES REPRODUCED" if ok else "MISMATCH: see above")


if __name__ == "__main__":
    main()
