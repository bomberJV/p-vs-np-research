# Experiment scripts

The Python scripts behind the computed claims in the journal, with the logs of the runs the journal cites. Python 3 with numpy; the 27 November scripts also use scipy.

## `2026-11-28/`: rerun for this repository

All three were rerun on 29 November 2026 from these copies, and each reproduced its recorded result.

| Script | What it checks | Run time |
| --- | --- | --- |
| `recheck_2026-11-28.py` | Independent recomputation of Lemma A's rank formulas, the in-algebra optima for λ = 2 to 10 and the constant 3.4774. Log: `recheck_2026-11-28.log` | about 3 minutes |
| `c1_proof_check.py` | The computer checks of Theorem C1. It loads `recheck_2026-11-28.py` from the current directory, so run it from this folder. Log: `c1_proof_check.log` | about 3 minutes |
| `exp9_appendixB_family.py` | Tightness of the paper's Appendix B family, exact for h = 2 to 8. Output: `exp9_appendixB_family.log` | 2 seconds |

## `2026-11-27/`: first session, not rerun here

The first session's scripts and logs as it delivered them. `README.txt` in that folder maps each script to its log. They cover Lemma A, the grid expansion, the in-algebra optimisation, the cube-diagonal failure and the swap-number search. Lines of the form "not found" in the numerical searches are evidence only, not lower bounds.
