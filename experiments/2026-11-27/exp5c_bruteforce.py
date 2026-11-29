"""
Experiment 5c: exact in-algebra optimum for tiny lambda by brute force over ALL support pairs (S,S').
min B such that x_SWAP lies in span{ V(S,S') : M(S)*M(S') <= B },  M(S)=sum_{t in S} m(t).
This is the true optimum of max_i rowrank*colrank over decompositions into elements of A_lambda
(any number of terms).  Modular arithmetic with two primes.
"""
import itertools
import sys
import numpy as np
from exp5_algebra import setup, nullspace_mod, rank_mod, seed_cost, P1, P2


def span_has_x(lam, B, p, F, G, m, x):
    n = lam + 1
    Fm = np.array([[v % p for v in row] for row in F], dtype=np.int64)
    Gm = np.array([[v % p for v in row] for row in G], dtype=np.int64)
    subsets = [S for k in range(1, n + 1) for S in itertools.combinations(range(n), k)]
    M = {S: sum(m[t] for t in S) for S in subsets}
    xv = np.array([[v % p for v in x]], dtype=np.int64)
    W = np.zeros((0, n), dtype=np.int64)
    for S in subsets:
        lim = B // M[S]
        allowed = [T for T in subsets if M[T] <= lim]
        if not allowed:
            continue
        allowed_set = set(allowed)
        # inclusion-maximal allowed T
        maximal = []
        for T in allowed:
            sup = False
            for extra in range(n):
                if extra not in T:
                    T2 = tuple(sorted(T + (extra,)))
                    if T2 in allowed_set:
                        sup = True
                        break
            if not sup:
                maximal.append(T)
        zf = [t for t in range(n) if t not in S]
        for T in maximal:
            zh = [a for a in range(n) if a not in T]
            if len(zf) + len(zh) >= n + 1:
                pass
            A = np.vstack([Fm[zf], Gm[zh]]) if (zf or zh) else np.zeros((0, n), dtype=np.int64)
            N = nullspace_mod(A, n, p)
            if N.shape[0]:
                W = np.vstack([W, N])
        if W.shape[0] > 4 * n:
            from exp5_algebra import rref_mod
            W = rref_mod(W, p)[0]
            if W.shape[0] == n:
                return True
    if W.shape[0] == 0:
        return False
    return rank_mod(W, p) == rank_mod(np.vstack([W, xv]), p)


for lam in [int(a) for a in sys.argv[1:]] or [2, 3, 4, 5]:
    F, G, m, x = setup(lam)
    n = lam + 1
    subsets = [S for k in range(1, n + 1) for S in itertools.combinations(range(n), k)]
    Ms = sorted(set(sum(m[t] for t in S) for S in subsets))
    cands = sorted(set(a * b for a in Ms for b in Ms))
    lo, hi = 0, len(cands) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if span_has_x(lam, cands[mid], P1, F, G, m, x):
            hi = mid
        else:
            lo = mid + 1
    B = cands[lo]
    assert span_has_x(lam, B, P2, F, G, m, x)
    assert lo == 0 or not span_has_x(lam, cands[lo - 1], P2, F, G, m, x)
    s = seed_cost(lam)
    print("lambda=%d: exact in-algebra optimum = %d ; seed = %d ; ratio %.4f ; 4^lambda = %d" % (lam, B, s, B / s, 4 ** lam), flush=True)
