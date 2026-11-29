"""
Experiment 5: optimal decompositions of SWAP^{(x)lambda} inside the singlet-symmetric algebra
A_lambda = span{O_0..O_lambda}.

An element X = sum_j x_j O_j is diagonalisable in both pictures:
  row picture   : eigenvalue f(t) = sum_j x_j C(t,j)                   on t singlet sites, multiplicity m(t)
  column picture: eigenvalue +-h(a), h(a)=sum_j x_j 2^{lam-2j} C(a,lam-j) on a 'Phi' sites, multiplicity m(a)
  with m(t) = C(lam,t) 3^{lam-t}.
  rowrank(X) = sum_{t in supp f} m(t),   colrank(X) = sum_{a in supp h} m(a).
SWAP^{(x)lam} has x_j = (-2)^j.

V(S,S') = { x : supp f in S, supp h in S' }  (a linear subspace).
For a budget B we ask whether x_SWAP lies in the span of all V(S,S') whose cost is <= B.
  'max' cost (max m on S)*(max m on S'):   gives a rigorous LOWER bound on the true optimum
  'sum' cost over sublevel sets          :  gives a rigorous UPPER bound (an explicit decomposition)
"""
import sys
from fractions import Fraction
from math import comb, log2
import numpy as np

P1 = 2147483647
P2 = 2147483629


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    dd, s = n - 1, 0
    while dd % 2 == 0:
        dd //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, dd, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


assert is_prime(P1) and is_prime(P2)


def setup(lam):
    n = lam + 1
    F = [[comb(t, j) for j in range(n)] for t in range(n)]
    # h scaled by 2^lam to clear denominators: G[a][j] = 2^{2lam-2j} C(a, lam-j)
    G = [[(1 << (2 * lam - 2 * j)) * comb(a, lam - j) for j in range(n)] for a in range(n)]
    m = [comb(lam, t) * 3 ** (lam - t) for t in range(n)]
    x = [(-2) ** j for j in range(n)]
    return F, G, m, x


def rref_mod(M, p):
    M = M.copy() % p
    rows, cols = M.shape
    piv = []
    r = 0
    for c in range(cols):
        if r == rows:
            break
        nz = np.nonzero(M[r:, c])[0]
        if len(nz) == 0:
            continue
        k = r + nz[0]
        if k != r:
            M[[r, k]] = M[[k, r]]
        inv = pow(int(M[r, c]), p - 2, p)
        M[r] = (M[r] * inv) % p
        fac = M[:, c].copy()
        fac[r] = 0
        idx = np.nonzero(fac)[0]
        if len(idx):
            M[idx] = (M[idx] - (fac[idx, None] * M[r][None, :]) % p) % p
        piv.append(c)
        r += 1
    return M[:r], piv


def nullspace_mod(A, n, p):
    if A.shape[0] == 0:
        return np.eye(n, dtype=np.int64)
    Rm, piv = rref_mod(A, p)
    free = [c for c in range(n) if c not in piv]
    basis = np.zeros((len(free), n), dtype=np.int64)
    for i, fc in enumerate(free):
        basis[i, fc] = 1
        for r, pc in enumerate(piv):
            basis[i, pc] = (-Rm[r, fc]) % p
    return basis


def rank_mod(M, p):
    if M.shape[0] == 0:
        return 0
    return rref_mod(M, p)[0].shape[0]


def levels(m, mode):
    """sublevel sets of m, with their cost under `mode`"""
    vals = sorted(set(m))
    out = []
    for v in vals:
        L = [t for t in range(len(m)) if m[t] <= v]
        cost = v if mode == "max" else sum(m[t] for t in L)
        out.append((cost, L))
    return out


def spaces_for_budget(lam, B, mode, p, F, G, m):
    n = lam + 1
    lv = levels(m, mode)
    Fm = np.array([[v % p for v in row] for row in F], dtype=np.int64)
    Gm = np.array([[v % p for v in row] for row in G], dtype=np.int64)
    out = []
    for cost, L in lv:
        # largest partner level with cost*cost' <= B
        partner = None
        for cost2, L2 in lv:
            if cost * cost2 <= B:
                partner = (cost2, L2)
        if partner is None:
            continue
        cost2, L2 = partner
        zf = [t for t in range(n) if t not in L]
        zh = [a for a in range(n) if a not in L2]
        A = np.vstack([Fm[zf], Gm[zh]]) if (zf or zh) else np.zeros((0, n), dtype=np.int64)
        N = nullspace_mod(A, n, p)
        if N.shape[0]:
            out.append((cost, cost2, L, L2, N))
    return out


def member(lam, B, mode, p, F, G, m, x):
    sp = spaces_for_budget(lam, B, mode, p, F, G, m)
    if not sp:
        return False
    W = np.vstack([s[4] for s in sp])
    xv = np.array([[v % p for v in x]], dtype=np.int64)
    return rank_mod(W, p) == rank_mod(np.vstack([W, xv]), p)


def optimum(lam, mode):
    F, G, m, x = setup(lam)
    lv = levels(m, mode)
    cands = sorted(set(c1 * c2 for c1, _ in lv for c2, _ in lv))
    lo, hi = 0, len(cands) - 1
    assert member(lam, cands[hi], mode, P1, F, G, m, x)
    while lo < hi:
        mid = (lo + hi) // 2
        if member(lam, cands[mid], mode, P1, F, G, m, x):
            hi = mid
        else:
            lo = mid + 1
    B = cands[lo]
    # cross-check with a second prime at the threshold and just below it
    assert member(lam, B, mode, P2, F, G, m, x), "prime disagreement (member)"
    if lo > 0:
        assert not member(lam, cands[lo - 1], mode, P2, F, G, m, x), "prime disagreement (non-member)"
    return B


def seed_cost(lam):
    A, acc = [], 0
    for t in range(lam + 1):
        acc += comb(lam, t) * 3 ** t
        A.append(acc)
    return max(A[j] * A[lam - j] for j in range(lam + 1))


def lg(v):
    b = v.bit_length()
    return log2(v) if b < 900 else (b - 60) + log2(v >> (b - 60))


if __name__ == "__main__":
    lams = [int(a) for a in sys.argv[1:]] or [2, 3, 4, 5, 6, 8, 12, 16, 24, 32, 48, 64]
    print("lam | seed max R_jC_j (log2/lam) | optimised decomposition, upper bound (log2/lam) | in-algebra lower bound (log2/lam) | upper/seed")
    for lam in lams:
        s = seed_cost(lam)
        up = optimum(lam, "sum")
        lo = optimum(lam, "max")
        print("%3d | %.4f | %.4f | %.4f | ratio %.4g   %s" % (
            lam, lg(s) / lam, lg(up) / lam, lg(lo) / lam, up / s if lam <= 200 else 2 ** (lg(up) - lg(s)),
            "IMPROVES" if up < s else ("equal" if up == s else "worse")), flush=True)
