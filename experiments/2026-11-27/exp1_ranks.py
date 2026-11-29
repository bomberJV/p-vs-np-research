"""
Experiment 1: per-bit identity SWAP = I - 2*singlet, the grouped operators O_j,
and their exact row/column ranks.

Leg convention for a rectangle with rows r1<r2 and columns c1<c2:
  a = leg at (r1,c1), b = leg at (r1,c2), c = leg at (r2,c1), d = leg at (r2,c2)
  diagonals  : a--d and b--c      -> SWAP[a,b,c,d] = delta(a,d) delta(b,c)
  verticals  : a--c and b--d      -> I[a,b,c,d]    = delta(a,c) delta(b,d)
  horizontals: (a,b) and (c,d)    -> P[a,b,c,d]    = eps(a,b) eps(c,d) / 2   (singlet projector)
row rank    = rank across {a,b} | {c,d}   (bond between the two rows)
column rank = rank across {a,c} | {b,d}   (bond between the two columns)
"""
import itertools
from math import comb
import numpy as np

d2 = np.eye(2)
eps = np.array([[0.0, 1.0], [-1.0, 0.0]])
I4 = np.einsum("ac,bd->abcd", d2, d2)
SW = np.einsum("ad,bc->abcd", d2, d2)
P4 = 0.5 * np.einsum("ab,cd->abcd", eps, eps)

assert np.array_equal(SW, I4 - 2 * P4), "per-bit identity fails"
print("per-bit identity SWAP = I - 2*singlet: exact on all 16 entries")


def rowmat(T):
    return T.reshape(4, 4)


def colmat(T):
    return T.transpose(0, 2, 1, 3).reshape(4, 4)


def kron_all(ms):
    out = np.array([[1.0]])
    for m in ms:
        out = np.kron(out, m)
    return out


def O_j(lam, j, view):
    f = rowmat if view == "row" else colmat
    A, B = f(P4), f(I4)
    tot = np.zeros((4 ** lam, 4 ** lam))
    for S in itertools.combinations(range(lam), j):
        tot += kron_all([A if i in S else B for i in range(lam)])
    return tot


def R_formula(lam, j):
    return sum(comb(lam, s) * 3 ** s for s in range(0, lam - j + 1))


def C_formula(lam, j):
    return sum(comb(lam, t) * 3 ** t for t in range(0, j + 1))


ok = True
for lam in range(1, 6):
    sw_row = kron_all([rowmat(SW)] * lam)
    sw_col = kron_all([colmat(SW)] * lam)
    acc_r = np.zeros_like(sw_row)
    acc_c = np.zeros_like(sw_col)
    rows = []
    for j in range(lam + 1):
        Mr, Mc = O_j(lam, j, "row"), O_j(lam, j, "col")
        acc_r += (-2.0) ** j * Mr
        acc_c += (-2.0) ** j * Mc
        # entries are multiples of 2^-lam: scale to integers before rank
        rr = np.linalg.matrix_rank(Mr * 2 ** lam)
        cr = np.linalg.matrix_rank(Mc * 2 ** lam)
        good = (rr == R_formula(lam, j)) and (cr == C_formula(lam, j))
        ok &= good
        rows.append((j, rr, R_formula(lam, j), cr, C_formula(lam, j), rr * cr, 12 ** lam))
    e1 = np.abs(acc_r - sw_row).max()
    e2 = np.abs(acc_c - sw_col).max()
    ok &= (e1 < 1e-9 and e2 < 1e-9)
    print(f"lambda={lam}: sum_j (-2)^j O_j == SWAP^(x)lambda  (max err row {e1:.1e}, col {e2:.1e})")
    for r in rows:
        print("   j=%d  rowrank %d (formula %d)  colrank %d (formula %d)  product %d  <= 12^lam=%d : %s"
              % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[5] <= r[6]))
print("ALL CHECKS PASS" if ok else "SOME CHECK FAILED")
