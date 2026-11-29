"""
Experiment 2: exact integer check of  R_j * C_j <= 12^lambda  for all 0<=j<=lambda, lambda<=LMAX,
with R_j = sum_{s<=lambda-j} C(lambda,s) 3^s and C_j = sum_{t<=j} C(lambda,t) 3^t.
Also reports the per-bit exponent  max_j log2(R_j C_j)/lambda  (limit 2+log2(3)=3.58496...).
"""
import sys
from math import comb, log2

LMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
worst_ratio = 0.0
report = {1, 2, 3, 4, 8, 16, 32, 64, 128, 256, 512, 1024, LMAX}
for lam in range(1, LMAX + 1):
    A = []
    acc = 0
    for t in range(lam + 1):
        acc += comb(lam, t) * 3 ** t
        A.append(acc)
    bound = 12 ** lam
    best = 0
    for j in range(lam + 1):
        prod = A[j] * A[lam - j]
        if prod > bound:
            print("VIOLATION at lambda=%d j=%d" % (lam, j))
            sys.exit(1)
        if prod > best:
            best = prod
    # log2 of big ints
    expo = (best.bit_length() - 1 + log2(best >> (best.bit_length() - 53)) - 52) / lam if best.bit_length() > 60 else log2(best) / lam
    if lam in report:
        print("lambda=%5d  max_j log2(R_j C_j)/lambda = %.5f   (seed per-level factor gamma = %.5f)" % (lam, expo, expo / 4))
print("no violation of R_j C_j <= 12^lambda for lambda <= %d" % LMAX)
print("limit: 2+log2(3) = %.5f, gamma = %.5f" % (2 + log2(3), (2 + log2(3)) / 4))
