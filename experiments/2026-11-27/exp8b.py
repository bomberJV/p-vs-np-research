import sys, time
import numpy as np
from exp8_two_term import run
rng = np.random.default_rng(11)
d = int(sys.argv[1]); bs = [int(x) for x in sys.argv[2:]]
for b in bs:
    t0 = time.time()
    f = run(d, b, 6, rng, maxiter=4000)
    print("d=%d b=%d best loss %.2e (%s) %.0fs" % (d, b, f, "ZERO" if f < 1e-18 else "no zero found", time.time() - t0), flush=True)
