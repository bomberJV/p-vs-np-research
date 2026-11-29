P vs NP research journal - experiment files, session of 2026-11-27
Python 3.13, numpy 2.5, scipy 1.18. No Lean was run.
exp1_ranks.py        per-bit identity, O_j rank formulas on dense matrices, lambda<=5      -> rerun_exp1.log
exp2_bound.py N      exact integer check of R_j*C_j <= 12^lambda for lambda<=N
exp3_network.py R C lambda seed   grid expansion identity on a complete-graph network        -> exp3.log
exp5_algebra.py ...  optimal decompositions inside the singlet-symmetric algebra (two primes) -> exp5_small.log, exp5_large.log
exp5b_explicit.py L [dense]  explicit optimised decomposition in exact rationals             -> exp5b_lam5.log, exp5b_lam16.log
exp5c_bruteforce.py  exact in-algebra optimum for lambda<=5                                  -> rerun_exp5c.log
exp6_general_search.py  3-term search outside the algebra at lambda=2                        -> exp6.log
exp7_cube.py         cube body diagonals vs axis-parallel pairings (negative result)        -> exp7.log
exp8_two_term.py, exp8b.py  two-term swap number b(d) by L-BFGS                               -> exp8b.log, exp8c.log, exp8e.log
check_d4.log         hand construction for d=4 and the 48<49 splitting example
Numerical "not found" lines are evidence only; see the journal.
