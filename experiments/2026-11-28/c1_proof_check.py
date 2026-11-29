"""Computer checks for the proof of conjecture C1 (in-algebra optimum of the ETH seed's crossing pieces).

Written 28 Nov 2026 by the second session.  Needs Python 3 only.  Run:  python3 c1_proof_check.py

MODEL.  The algebra is span{O_0..O_lam}.  Send x = (x_j) to the linear functional L on polynomials in y
of degree <= lam given by L(y^t) = f(t) = sum_j x_j C(t, j).  Then
    h(a) = 2^-lam * L( (y+3)^a (y-1)^(lam-a) ),
so the f -> h transform is 2^-lam times the eigenmatrix of the Hamming scheme H(lam, 4) (quaternary
Krawtchouk polynomials), and the swap is evaluation at y = -1.
    f = 0 on an interval [r1, r2]  <=>  L kills the forms with order >= r1 at 0 and >= lam - r2 at infinity
    h = 0 on an interval [s1, s2]  <=>  L kills the forms with order >= s1 at -3 and >= lam - s2 at 1

LEMMA 1.  If Z_f and Z_h are intervals, the pieces with f = 0 on Z_f and h = 0 on Z_h form a space of
          dimension exactly max(0, lam + 1 - |Z_f| - |Z_h|).            (a degree-lam form has lam zeros)
LEMMA 2.  If I, J are intervals with |I| + |J| >= lam + 2, the swap is not in {f = 0 on I} + {h = 0 on J}.
          (the form y^r1 (y+3)^s1 (y-1)^(lam-s2) is killed by both spaces and is nonzero at y = -1)

THEOREM.  With m(t) = C(lam,t) 3^(lam-t), mu(1) >= mu(2) >= ... its values sorted, and
          M(lam) = max over w1 + w2 = lam + 2 of mu(w1) mu(w2):
              M(lam) <= OPT(lam) <= max_w cost(L_w) <= ((lam+2)/2)^2 M(lam),
          where L_w is the unique piece with f = 0 on the w heaviest values of t and h = 0 on the
          lam - w heaviest values of a.  Hence log2 OPT(lam) / lam -> 2 L*, where {tau : H(tau) +
          (1 - tau) log2 3 > L*} has width 1/2.   2 L* = 3.4774, rho = 0.8694.
"""
from fractions import Fraction as F
from math import comb, log2
import importlib.util
import itertools
import time

spec = importlib.util.spec_from_file_location("rc", "recheck_2026-11-28.py")
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)
rref, nullspace, in_span, transform, m = rc.rref, rc.nullspace, rc.in_span, rc.transform, rc.m


def intervals(n):
    """All intervals of {0..n-1}, including the empty one."""
    out = [()]
    for lo in range(n):
        for hi in range(lo, n):
            out.append(tuple(range(lo, hi + 1)))
    return out


def piece_space_zero(lam, T, Zf, Zh):
    """Pieces (in f-coordinates) with f = 0 on Zf and h = 0 on Zh."""
    n = lam + 1
    cons = [[F(int(i == t)) for i in range(n)] for t in Zf] + [T[a] for a in Zh]
    return nullspace(cons, n)


def nested_windows(lam):
    """W[w] = the w heaviest indices of m, as nested intervals (m is unimodal)."""
    w_ = [m(lam, t) for t in range(lam + 1)]
    mode = max(range(lam + 1), key=lambda t: w_[t])
    lo = hi = mode
    W = [(), (mode,)]
    while len(W[-1]) < lam + 1:
        left = w_[lo - 1] if lo > 0 else -1
        right = w_[hi + 1] if hi < lam else -1
        if left >= right:
            lo -= 1
        else:
            hi += 1
        W.append(tuple(range(lo, hi + 1)))
    return W


def M_bound(lam):
    mu = sorted((m(lam, t) for t in range(lam + 1)), reverse=True)  # mu[k-1] = k-th largest
    return max(mu[w1 - 1] * mu[lam + 2 - w1 - 1] for w1 in range(1, lam + 2))


def U_bound(lam):
    """Cost of the window decomposition if no piece has extra zeros (an upper bound on its true cost)."""
    mu = sorted((m(lam, t) for t in range(lam + 1)), reverse=True)
    tot = 4 ** lam
    top = [0]  # top[w] = total weight of the w heaviest indices
    for v in mu:
        top.append(top[-1] + v)
    return max((tot - top[w]) * (tot - top[lam - w]) for w in range(lam + 1))


def main():
    ok = True

    print("0. The transform is 2^-lam times the quaternary Krawtchouk eigenmatrix (exact, lam <= 14)")

    def kraw(n, k, x, q=4):
        return sum((-1) ** j * (q - 1) ** (k - j) * comb(x, j) * comb(n - x, k - j) for j in range(k + 1))

    good = True
    for lam in range(1, 15):
        _, T = transform(lam)
        good &= all(T[a][t] * 2 ** lam == kraw(lam, lam - t, lam - a) for a in range(lam + 1) for t in range(lam + 1))
        good &= all(sum(T[a][t] * (-1) ** t for t in range(lam + 1)) in (1, -1) for a in range(lam + 1))
    print("   ", good)
    ok &= good

    print("1. Lemma 1: every pair of interval zero sets has the generic dimension (exhaustive)")
    for lam in range(1, 13):
        _, T = transform(lam)
        n, bad, cnt = lam + 1, 0, 0
        for Zf in intervals(n):
            for Zh in intervals(n):
                cnt += 1
                if len(piece_space_zero(lam, T, Zf, Zh)) != max(0, n - len(Zf) - len(Zh)):
                    bad += 1
        print(f"    lam={lam}: {cnt} pairs, exceptions: {bad}")
        ok &= bad == 0

    print("2. Lemma 2: swap not in {f=0 on I} + {h=0 on J} when |I|+|J| >= lam+2 (exhaustive);")
    print("   and it IS in the sum for every pair with |I|+|J| = lam+1")
    for lam in range(1, 11):
        _, T = transform(lam)
        n = lam + 1
        target = [F((-1) ** t) for t in range(n)]
        bad = sharp_bad = cnt = 0
        for I in intervals(n):
            A = piece_space_zero(lam, T, I, ())
            for J in intervals(n):
                if len(I) + len(J) < n:
                    continue
                B = piece_space_zero(lam, T, (), J)
                inside = in_span(A + B, target, n)
                if len(I) + len(J) >= n + 1:
                    cnt += 1
                    bad += inside
                else:
                    sharp_bad += not inside
        print(f"    lam={lam}: {cnt} pairs with |I|+|J| >= lam+2, swap inside the sum: {bad}; "
              f"pairs at lam+1 where it is not inside: {sharp_bad}")
        ok &= bad == 0 and sharp_bad == 0

    print("3. The window decomposition, exact rational arithmetic")
    for lam in list(range(2, 17)) + [20, 24]:
        t0 = time.time()
        _, T = transform(lam)
        n = lam + 1
        W = nested_windows(lam)
        vecs = []
        for w in range(n):
            V = piece_space_zero(lam, T, W[w], W[lam - w])
            assert len(V) == 1, (lam, w, len(V))
            vecs.append(V[0])
        target = [F((-1) ** t) for t in range(n)]
        aug = [[vecs[k][t] for k in range(n)] + [target[t]] for t in range(n)]
        Rr, piv = rref(aug, n + 1)
        indep = piv == list(range(n))
        coef = [Rr[k][n] for k in range(n)]
        worst = 0
        for k in range(n):
            if coef[k] == 0:
                continue
            f = vecs[k]
            h = [sum(T[a][t] * f[t] for t in range(n)) for a in range(n)]
            cost = sum(m(lam, t) for t in range(n) if f[t] != 0) * sum(m(lam, a) for a in range(n) if h[a] != 0)
            worst = max(worst, cost)
        Mb, Ub = M_bound(lam), U_bound(lam)
        chain = Mb <= worst <= Ub <= ((lam + 2) ** 2 * Mb) // 4 + 1
        print(f"    lam={lam}: {n} pieces independent: {indep}; cost of decomposition {worst}; "
              f"M={Mb}; log2/lam: M {log2(Mb)/lam:.3f}, decomposition {log2(worst)/lam:.3f}, seed {log2(rc.seed(lam))/lam:.3f}; "
              f"M <= cost <= U <= ((lam+2)/2)^2 M: {chain}  [{time.time()-t0:.0f}s]", flush=True)
        ok &= indep and chain

    print("4. Against the exact optima found by brute force (recheck_2026-11-28.py)")
    opt = {2: 49, 3: 370, 4: 4489, 5: 31759, 6: 481636, 7: 3864508, 8: 55636681, 9: 416960434, 10: 6357670225}
    for lam, o in opt.items():
        Mb = M_bound(lam)
        good = Mb <= o <= ((lam + 2) ** 2 * Mb) // 4
        print(f"    lam={lam}: M = {Mb} <= OPT = {o} <= ((lam+2)/2)^2 M = {((lam + 2) ** 2 * Mb) // 4}: {good}")
        ok &= good

    print("5. The journal's table: log2/lam of the lower bound M and of the window decomposition's cost bound U")
    jt = {16: (3.270, 3.182), 64: (3.398, 3.376), 128: (3.431, 3.421), 256: (3.451, 3.447)}
    for lam in (16, 64, 128, 256, 1024, 4096):
        Mb, Ub = M_bound(lam), U_bound(lam)
        note = f" | journal: optimised {jt[lam][0]}, lower bound {jt[lam][1]}" if lam in jt else ""
        print(f"    lam={lam}: lower bound {log2(Mb)/lam:.4f}, window decomposition <= {log2(Ub)/lam:.4f}{note}")

    print("6. Limit: max over omega of l(omega) + l(1 - omega), l = level whose superlevel set has width omega")
    H = lambda x: 0.0 if x <= 0 or x >= 1 else -x * log2(x) - (1 - x) * log2(1 - x)
    g = lambda x: H(x) + (1 - x) * log2(3)

    def bis(fn, lo, hi):
        for _ in range(100):
            mid = (lo + hi) / 2
            if (fn(lo) > 0) == (fn(mid) > 0):
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    def width(L):
        left = 0.0 if g(0.0) >= L else bis(lambda x: g(x) - L, 0.0, 0.25)
        return bis(lambda x: g(x) - L, 0.25, 1.0) - left

    def level(om):
        if om <= 0:
            return 2.0
        if om >= 1:
            return 0.0
        return bis(lambda L: width(L) - om, 1e-12, 2.0 - 1e-12)

    grid = [i / 400 for i in range(0, 401)]
    vals = [(level(om) + level(1 - om), om) for om in grid]
    best = max(vals)
    conc = all(level((a + b) / 2) >= (level(a) + level(b)) / 2 - 1e-9 for a in grid[::8] for b in grid[::8])
    print(f"    max = {best[0]:.4f} at omega = {best[1]:.3f}; l concave on the grid: {conc}; 2 l(1/2) = {2*level(0.5):.4f}")
    ok &= abs(best[1] - 0.5) < 1e-9 and conc and round(best[0], 4) == 3.4774

    print("ALL CHECKS PASSED" if ok else "A CHECK FAILED: see above")


if __name__ == "__main__":
    main()
