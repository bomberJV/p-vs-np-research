"""
Experiment 6: counterexample search outside the symmetric algebra, lambda=2 (d=4).
Question: is there a 3-term decomposition SWAP_4 = O_1+O_2+O_3 of arbitrary 4-leg tensors with
max_i rowrank(O_i)*colrank(O_i) < 49 (the seed value, which exp5c shows is optimal inside the algebra)?
Method: for a rank profile ((r_i,c_i)) minimise  sum_i tail_row(O_i,r_i) + tail_col(O_i,c_i)
with O_3 = SWAP - O_1 - O_2, by L-BFGS from random starts.  A zero is a decomposition.
A failure to find a zero is evidence only, not a proof.
"""
import itertools
import sys
import time
import numpy as np
from scipy.optimize import minimize

D = 4
SW = np.einsum("ad,bc->abcd", np.eye(D), np.eye(D))


def row(T):
    return T.reshape(D * D, D * D)


def col(T):
    return T.transpose(0, 2, 1, 3).reshape(D * D, D * D)


def unrow(M):
    return M.reshape(D, D, D, D)


def uncol(M):
    return M.reshape(D, D, D, D).transpose(0, 2, 1, 3)


def tail(M, r):
    U, s, Vt = np.linalg.svd(M, full_matrices=False)
    if r >= len(s):
        return 0.0, np.zeros_like(M)
    return float(np.sum(s[r:] ** 2)), 2 * (U[:, r:] * s[r:]) @ Vt[r:, :]


def loss_grad(v, prof):
    O1 = v[:256].reshape(D, D, D, D)
    O2 = v[256:].reshape(D, D, D, D)
    O3 = SW - O1 - O2
    L = 0.0
    gs = []
    for O, (r, c) in zip((O1, O2, O3), prof):
        lr, gr = tail(row(O), r)
        lc, gc = tail(col(O), c)
        L += lr + lc
        gs.append(unrow(gr) + uncol(gc))
    g = np.concatenate([(gs[0] - gs[2]).ravel(), (gs[1] - gs[2]).ravel()])
    return L, g


def attempt(prof, rng, scale):
    v0 = rng.normal(size=512) * scale
    res = minimize(loss_grad, v0, args=(prof,), jac=True, method="L-BFGS-B",
                   options={"maxiter": 4000, "ftol": 1e-30, "gtol": 1e-13, "maxcor": 30})
    return res.fun, res.x


def search(prof, tries, rng):
    best = np.inf
    for k in range(tries):
        f, x = attempt(prof, rng, [1.0, 0.3, 0.1][k % 3])
        best = min(best, f)
        if f < 1e-18:
            return f, x
    return best, None


if __name__ == "__main__":
    rng = np.random.default_rng(1)
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else 420.0
    t0 = time.time()
    # calibration: the known decomposition profile must be found from random starts
    f, x = search([(16, 1), (7, 7), (1, 16)], 12, rng)
    print("calibration profile (16,1),(7,7),(1,16): best loss %.3e -> %s" % (f, "FOUND" if x is not None else "not found"), flush=True)
    f, x = search([(16, 1), (6, 16), (16, 16)], 6, rng)
    print("calibration (two-term-like, feasible: I + (SWAP-I)): best loss %.3e" % f, flush=True)
    maxpairs = [(16, 3), (12, 4), (9, 5), (8, 6), (6, 8), (5, 9), (4, 12), (3, 16)]
    profs = []
    seen = set()
    for tri in itertools.combinations_with_replacement(maxpairs, 3):
        if sum(p[0] for p in tri) < 16 or sum(p[1] for p in tri) < 16:
            continue
        dual = tuple(sorted((c, r) for r, c in tri))
        key = min(tuple(sorted(tri)), dual)
        if key in seen:
            continue
        seen.add(key)
        profs.append(list(key))
    print("%d profiles with every term's rank product <= 48 (up to row/column duality)" % len(profs), flush=True)
    found = []
    done = 0
    for prof in profs:
        if time.time() - t0 > budget:
            break
        f, x = search(prof, 4, rng)
        done += 1
        tag = "ZERO FOUND" if x is not None else ""
        print("  %s  best loss %.3e %s" % (prof, f, tag), flush=True)
        if x is not None:
            found.append((prof, x))
            np.save("exp6_found_%d.npy" % len(found), x)
    print("profiles tried: %d of %d ; zeros found: %d ; elapsed %.0fs" % (done, len(profs), len(found), time.time() - t0))
