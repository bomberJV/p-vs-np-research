"""
Experiment 9: is rho = 1/sqrt(2) optimal inside the paper's own Appendix B family?

Model (from AppHalfPiecesStatement.lean, displays (48), (54), (55)):
  Q_s = sum_i (-1)^i a^<i>[s-h+i] b[h-s-i],  a^<i> = sum_{h'} C(h'+h, i) a_{h'}.
  With w = s+i, a combination X = sum_s x_s Q_s has coefficient
      alpha(w,h') = (Delta^{h+h'} x)(w)           (finite difference)
  on the term a_{h'}[w-h] b[h-w]; rows factor through weight w, columns through weight 2h-w.
  Put y = Delta^h x.  The w-support of X is [min supp y, max supp y + h], so under the paper's own
  accounting  column bits ~ sqrt(2h - a),  row bits ~ sqrt(b + h)   with [a,b] the hull of supp y.
  y has h vanishing moments, and Q_s = 0 as an operator for |s| > 2h, so x is free outside [-2h,2h].
Question: can sum_{|s|<=2h} Q_s be split into pieces none of whose y starts at a = 0
(every piece with a<=-1 obeying the same cost cap as the cheapest a=-1 piece)?
Claim: no (so a piece with cost exponent sqrt(2h)+sqrt(2h), i.e. rho = 1/sqrt 2, is forced).
Exact rational linear algebra.
"""
from fractions import Fraction as Fr
from math import comb, sqrt, floor

def rref(M):
    M = [r[:] for r in M]; piv = []; r = 0
    rows, cols = len(M), len(M[0]) if M else 0
    for c in range(cols):
        if r == rows: break
        k = next((i for i in range(r, rows) if M[i][c] != 0), None)
        if k is None: continue
        M[r], M[k] = M[k], M[r]
        inv = 1 / M[r][c]; M[r] = [v * inv for v in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                f = M[i][c]; M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        piv.append(c); r += 1
    return M[:r], piv

def rank(M):
    return len(rref(M)[0]) if M else 0

def nullspace(A, n):
    if not A: return [[Fr(int(i == k)) for i in range(n)] for k in range(n)]
    R, piv = rref(A); free = [c for c in range(n) if c not in piv]; out = []
    for fc in free:
        v = [Fr(0)] * n; v[fc] = Fr(1)
        for r_, pc in enumerate(piv): v[pc] = -R[r_][fc]
        out.append(v)
    return out

def run(h, allow_zero):
    pad = h
    lo, hi = -2 * h - pad, 3 * h + pad          # window for y
    N = hi - lo + 1
    idx = lambda w: w - lo
    def delta_h(xs):                             # xs: dict s -> value ; returns y on window
        y = [Fr(0)] * N
        for s, v in xs.items():
            for j in range(h + 1):
                w = s + j
                if lo <= w <= hi: y[idx(w)] += v * (-1) ** j * comb(h, j)
        return y
    target = delta_h({s: Fr(1) for s in range(-2 * h, 2 * h + 1)})
    free = [delta_h({s: Fr(1)}) for s in range(lo, hi - h + 1) if abs(s) > 2 * h]
    f = lambda a, b: sqrt(max(0, 2 * h - a)) + sqrt(max(0, b + h))
    cap = f(-1, -1 + h) + 1e-9                   # cheapest piece that starts at a = -1 (same as a = +1)
    span = []
    for a in range(lo, hi - h + 1):
        if a == 0 and not allow_zero: continue
        if a == 0:
            b = h                                # the paper's own piece Q_0: y supported on [0, h]
        else:
            if f(a, a + h) > cap: continue
            b = a + h
            while b + 1 <= hi and f(a, b + 1) <= cap: b += 1
        pts = list(range(a, b + 1))
        A = [[Fr(w) ** k for w in pts] for k in range(h)]     # h vanishing moments
        for v in nullspace(A, len(pts)):
            vec = [Fr(0)] * N
            for w, val in zip(pts, v): vec[idx(w)] = val
            span.append(vec)
    S = span + free
    return rank(S) == rank(S + [target]), len(span)

for h in range(2, 9):
    without, n1 = run(h, False)
    with0, n2 = run(h, True)
    print("h=%d  decomposition avoiding a=0: %-5s   allowing the a=0 piece: %-5s" % (h, without, with0))
