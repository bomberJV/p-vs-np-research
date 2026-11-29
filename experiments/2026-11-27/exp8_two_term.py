"""
Experiment 8 (exploratory): two-term version of the crossing problem for general d.
b(d) = least b such that SWAP_d = X + Y with column rank (operator-Schmidt rank) of X <= b
and row rank of Y <= b.   Equivalent form: the transpose map M -> M^T agrees with an elementary
operator M -> sum_{k<=b} V_k M U_k^T on a subspace of codimension <= b.
Pieces with parameter rho force b(2^lam) <= poly(lam) * 2^{2 rho lam}; the trivial solution X = I gives
b(d) <= d(d-1)/2.  We search numerically (L-BFGS, random restarts) for smaller b.
"""
import sys, time
import numpy as np
from scipy.optimize import minimize

def run(d, b, tries, rng, maxiter=3000):
    n = d * d
    SW = np.einsum("ad,bc->abcd", np.eye(d), np.eye(d)).reshape(n, n)  # rows (a,b), cols (c,d)
    def fg(v):
        U = v[: b * n].reshape(b, d, d)
        V = v[b * n:].reshape(b, d, d)
        # X[a,b,c,d] = sum_k U_k[a,c] V_k[b,d]  (column rank <= b)
        X = np.einsum("kac,kbd->abcd", U, V).reshape(n, n)
        Z = SW - X
        Uz, s, Vt = np.linalg.svd(Z)
        L = float(np.sum(s[b:] ** 2))
        G = (2 * (Uz[:, b:] * s[b:]) @ Vt[b:, :]).reshape(d, d, d, d)   # dL/dZ
        gU = -np.einsum("abcd,kbd->kac", G, V)
        gV = -np.einsum("abcd,kac->kbd", G, U)
        return L, np.concatenate([gU.ravel(), gV.ravel()])
    best = np.inf
    for t in range(tries):
        v0 = rng.normal(size=2 * b * n) * [1.0, 0.5, 0.2][t % 3]
        r = minimize(fg, v0, jac=True, method="L-BFGS-B", options={"maxiter": maxiter, "ftol": 1e-30, "gtol": 1e-13})
        best = min(best, r.fun)
        if best < 1e-18:
            break
    return best

if __name__ == "__main__":
    rng = np.random.default_rng(7)
    for d in [int(a) for a in sys.argv[1:]] or [2, 3, 4, 5]:
        t0 = time.time()
        out = []
        found = None
        for b in range(1, d * (d - 1) // 2 + 1):
            f = run(d, b, 8 if d <= 5 else 5, rng)
            out.append("b=%d: %.1e" % (b, f))
            if f < 1e-18:
                found = b
                break
            if time.time() - t0 > 240:
                break
        print("d=%d  trivial bound d(d-1)/2=%d  smallest b with a numerical zero: %s   [%s]  (%.0fs)" % (
            d, d * (d - 1) // 2, found, "; ".join(out), time.time() - t0), flush=True)
