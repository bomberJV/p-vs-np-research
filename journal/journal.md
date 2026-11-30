# P vs NP research journal

> **Snapshot.** Exported on 29 November 2026 from the live research journal at revision 72. Only two things were changed for GitHub: display formulas are written for GitHub's math renderer, and the interactive dependency graph is replaced by a note. The journal was written by Claude for Brandon, so "your PC" means Brandon's and "I" means Claude. On 30 November the result of the OpenAI kernel replays was added. Later work is not reflected here.

Nov 27, 2026 · @Brandon

## Status

P versus NP is not resolved here, and nothing in this journal closes it. This first session produced a source register, a proved reconstruction of the Anthropic ETH seed lemma, one modest improvement to that lemma, a two-piece reduction with numerical data for small cases, eight recorded failures, and one precisely stated open target.

Search date: 27 November 2026 (US Eastern). No earlier P versus NP project was found in saved notes or past chats, so this is treated as the starting entry.

| Item | State |
| --- | --- |
| Source register (10 sources) | Done from primary pages where they opened; gaps listed below |
| ETH seed lemma, rank formulas and the 12^λ bound | Proved here; checked on dense matrices for λ ≤ 5 and in exact integers for λ ≤ 1500 |
| Grid expansion identity | Checked numerically on 2×2, 2×3 and 3×3 complete-graph networks |
| Better pieces inside the seed's own algebra | Found; exact for λ = 5 and 16, two-prime modular for λ ≤ 192; the asymptotic constant 3.4774 was proved on 28 Nov (Theorem C1) and awaits review |
| Comparison with the full paper | Done from the Hexagon copy; my improvement is dominated by the paper's Theorem B |
| Lean builds, axiom audits, kernel re-checks | Lean 4.33.1 installed on your PC on 28 Nov 2026. Both Anthropic proofs rebuilt from source there with exit 0 and only the three standard axioms: ETH (9,768 jobs) and VP ≠ VNP (9,032 jobs). The first kernel replay of both ended without a verdict (cause in the Lean plan); the corrected one passed for both that evening: every module replayed, exit 0 (ETH 1,050 modules, VP ≠ VNP 323). A statement comparison of Challenge against Solution passed for the ETH proof. No independent kernel has run. OpenAI's repository was cloned and read on 28 Nov; its ETH proof was rebuilt that night in a minimal workspace with the same Lean and Mathlib pins (exit 0, the three standard axioms, statement identical to OpenAI's challenge file), and its VP ≠ VNP proof was rebuilt the same way early on 29 Nov, with OpenAI's patches for the three third-party packages it imports (exit 0, the same three axioms, statement identical to the challenge file). Kernel replays of both OpenAI proofs passed on the second attempt (the first was cut off by a restart): every module replayed, exit 0 (VP ≠ VNP 3,247 modules on 29 Nov, including the 58 modules of the three patched packages; ETH 3,091 modules on 30 Nov). Comparator and a second kernel have run on none of the four proofs |
| Lean formalization of new material | One statement machine-checked: the per-bit crossing identity (core Lean, axiom propext only, kernel replay passed). Nothing else is formalized |
| Independent review by a separate agent | Partial. On 28 Nov 2026 a second session recomputed Lemma A's rank formulas and item 2 of the target lemma with its own code, and the figures matched. The sources, items 3 to 5 and the Lean file have had no independent check |
| Two-piece reduction and swap numbers b(d) for d ≤ 9 | Reduction proved; values are numerical upper bounds, smaller values not excluded rigorously |

Sources I could not open: the ECCC TR26-260 page (blocked; the bound is taken from two papers that cite it), the OpenAI ETH manuscript PDF, and the OpenAI manuscript on Valiant's hierarchy. Claims from those are marked second-hand in the register. The Anthropic VP–VNP README, which failed on 27 Nov, was read from the clone on 28 Nov: it says both paper and formalization were written by AI models and that no human mathematician has checked the proof.

## Source register

None of the new lab results has a reported human proof check; machine checking and human review are tracked separately in the third column.

| Source and version read | Exact claim | Checking status | Bearing on P vs NP |
| --- | --- | --- | --- |
| [Anthropic ETH README](https://github.com/anthropics/formal-math/blob/main/eth/README.md) (main) and [paper, Hexagon 2610.00577v1](https://hexagonmath.org/pdf/2610.00577v1) | Theorem 1: deterministic #k-SAT in time 2^O(min{k² n log log n/√log n, k m/√log m}). Theorem A: pieces with parameter ρ give 2^O(km/(log m)^log₂(1/ρ)). Theorem B: pieces with ρ = 1/√2 | Lean v4.33.1 with matching Mathlib; axioms propext, Classical.choice, Quot.sound; Comparator plus second kernel nanoda in CI. Lean statement is on Mathlib multi-stack machines with an existential constant. Appendix E says AI models, not a mechanical check, compared Lean and printed proofs. No human check reported. Rebuilt on your PC on 28 Nov: exit 0, same three axioms | Refutes ETH if correct. Still exponential; README says it does not settle P vs NP |
| OpenAI, The Exponential Time Hypothesis is False (17 Oct, rev. 25 Oct 2026). Read first-hand on 28 Nov in a clone of openai/math at commit 3344da5: abstract, Theorem 1, circuit corollary, tensor-contraction appendix and the Lean statement (see the section below this table). Sections 2 to 6 not read. Earlier read through [Dias–Lima 2611.00517](https://arxiv.org/pdf/2611.00517) | Theorem 1, confirmed first-hand, for each fixed k ≥ 2: deterministic #k-SAT, polynomial space, time (n+m)^O(1) · 2^O(n log log n/√log n), and 2^O(n/√log n) when m ≤ Dn | Lean-checked bound is weaker, confirmed first-hand in lean/docs/378.md: exponent n (log log n)²/√log n, for one fixed multi-tape machine with polynomially many visited cells. The sharper bounds of Theorem 1 come from the tensor-contraction appendix, which is not formalized. Lean v4.34.1, Mathlib d13f23b; the Comparator configuration permits the three standard axioms and has the second kernel (nanoda) switched off. Rebuilt here on 28 Nov in a minimal workspace with the same pins: exit 0 in 12,467 s, the three standard axioms, statement identical to the challenge file by my comparison script. Comparator and a second kernel have not run. A working group led by Impagliazzo, Paturi and Williams is named in OpenAI's history file. That [history file](https://github.com/openai/math/blob/main/history.md) also records three papers withdrawn on 7 Oct 2026 over a sign error | Same as above |
| [Anthropic VP ≠ VNP, Statement.lean](https://github.com/anthropics/formal-math/blob/main/vp-vnp/Statement.lean) (main) | MainTheorem: ∃ c > 0, ∀ characteristic p, ∃ m₀, ∀ fields F of characteristic p, ∀ m ≥ m₀: every circuit for the Hamiltonian cycle polynomial hc\_m has more than m^(c (log₂ m)^(1/3)) gates; same for perm\_m when p ≠ 2. Approximate-circuit version. Separation: VP ⊂ VNP over every field | Circuits are straight-line programs with +, ×, variables and arbitrary constants; every gate counts. The lower bound holds for any circuit computing the polynomial; the degree bound sits only in the class VP. [Kim Morrison's fork](https://github.com/kim-em/vp-vnp) of commit 918c8e2 moves to Lean v4.37.0-rc1 and adds CI with two more kernels plus nanoda; the page shows the CI design, not run results. No human check, as the README says outright. Rebuilt on your PC on 28 Nov: exit 0, five theorems on the same three axioms | A formal-polynomial bound. No transfer to Boolean circuits is proved; see Directions |
| [OpenAI docs/379.md](https://github.com/openai/math/blob/main/lean/docs/379.md) | Lean: VP ≠ VNP over every field for exact circuits with +, −, ×; an explicit VNP-complete family whose exact size exceeds n^C for every C; superpolynomial bounds for directed Hamiltonian cycle, and permanent outside characteristic 2. Marked unformalized in docs/379.md as of 24 Nov: the n^Ω((log n)^(1/12)) bound for the n×n grid family and the exp(c (log N)²/(log log N)²) bound for circuits that only approximate the top-degree coefficients. A 2^(c (log₂ n)^(5/4)) bound for a signed path-count polynomial is listed without that mark. The Comparator theorem vp\_ne\_vnp states that the predicates IsVP and IsVNP differ over every field; it does not say in which direction | Read first-hand on 28 Nov in the clone at commit 3344da5: docs/379.md, VPVNP.lean and its JSON configuration. Lean v4.34.1, Mathlib d13f23b; three standard axioms permitted, nanoda off. The standalone VP ≠ VNP proof is 3,189 files and 472,948 lines and imports complexitylib, cslib and ZIB-IOL lemmata (FockCircuits); the hierarchy proof (VF ⊊ VBP ⊊ VP ⊊ VNP) is 21,408 files and 2.49 million lines. Static scan of the first: no axiom, sorry or native\_decide. The standalone VP ≠ VNP proof was rebuilt here on 29 Nov in a minimal workspace with the same pins and OpenAI's patches for those three packages: exit 0 in 7,405 s, the three standard axioms, statement identical to the challenge file by my comparison script. Comparator and a second kernel have not run, and the hierarchy proof is not rebuilt. None of the seven manuscripts has been read | Same as the row above |
| Mishra–Santhanam, [ECCC TR26-260](https://eccc.weizmann.ac.il/report/2026/260/), rev. 1 of 3 Nov 2026 (page not opened) | 4n − O(log n) gates over the full binary basis for an explicit function in P; rev. 0 had 3.5n − o(n) | Taken from [a paper citing rev. 1](https://arxiv.org/html/2611.30887) and from CGGM citing rev. 0. Preprint | The best explicit general-circuit bound is still linear |
| Chukhin–Gajulapalli–Golovnev–Mihajlin, [arXiv 2611.07972v1](https://arxiv.org/abs/2611.07972) (ECCC TR26-313) | Theorem 1, unconditional: NE has a language needing circuits of size 2^n/(2n), or VP⁰ ≠ VNP⁰ over the integers. Proposition 8.7: VP ≠ VNP over any one field implies the constant-free separation | Human-authored preprint. I read the first half; whether the Boolean side is infinitely-often or almost-everywhere is not confirmed | If either lab's VP ≠ VNP holds, the second alternative is true and Theorem 1 yields no Boolean bound |
| Reitwießner, [ECCC TR26-330](https://eccc.weizmann.ac.il/report/2026/330/) (22 Nov 2026) | Andreev's function on depth-two threshold circuits: exact circuit with (5/16+o(1))n² gates; lower bounds Ω(n^1.5/log² n) gates and Ω(n^2.5/log^2.5 n) wires; Ω(n²/log³ n) for sign-coherent circuits | Abstract only | Restricted model; no argument lifts it to general circuits |
| [Dias–Lima 2611.00517](https://arxiv.org/pdf/2611.00517) | Limits for one route in OpenAI's paper (clause-product interpolation): cost at least 2^Ω(√treewidth), so 2^Ω(√n) on random 3-CNF | Authors take OpenAI's proofs at face value | Shows that one route cannot be polynomial; says nothing about the sharper routes |
| [Majdoddin 2610.41622](https://arxiv.org/pdf/2610.41622) (30 Oct 2026) | Restates Anthropic's recursion; every grid algorithm in its rewrite-and-merge class has exponent at least 1/log₂ K per edge bit | Introduction-level read; written with Claude models | Caps this whole method family at about 2^(m/log m) |
| [Alpöge–Claude RH/GRH formalization and the shortened version](https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/) | 17 million lines cut to about 300,000 and 76,000 for the same five theorems | Independent kernel replays reported by Rubinstein and Sutherland | Used here for verification practice only. Which form of GRH the conditional link from VP = VNP to Boolean collapse needs has not been matched against what was proved |
| ZIB-IOL lemmata, commit a2dd430f283febd755a6ee6932d0b0fdabfb330c, folder lean/Lemmata/FockCircuits. File list and the first 40 lines of CrossingCircuit.lean only | Not read, so no claim recorded. More than 80 Lean files on crossing circuits over a Fock space | Unaudited. Lean v4.35.0 upstream; OpenAI pins this commit and patches it back to v4.34.1. OpenAI's VP ≠ VNP proof imports BasisAction, Duality, FiniteIdentity, PartitionAnalysis and SignedKernel from it | None directly. Bears on the growth-exponent question for the ETH method, and it is a third-party dependency of OpenAI's VP ≠ VNP proof that an audit of that proof has to cover |

### OpenAI's repository, read first-hand on 28 Nov 2026

Clone of openai/math at commit 3344da59991ed94f9ba711217b29c1d760badfa6 (13 commits, last one 24 Nov 2026) in `%USERPROFILE%\pnp-lean\oam`. Read: README.md, history.md, lean/README.md, lean/docs/378.md and 379.md, the Comparator statements SubexponentialSAT.lean and VPVNP.lean with their JSON configurations, lean/lakefile.lean, and from the ETH manuscript the abstract, Theorem 1, the circuit corollary and the tensor-contraction appendix. Not read: Sections 2 to 6 of the ETH manuscript, the seven family-379 manuscripts, and every Lean proof file.

The README describes the collection as 730 manuscripts in 375 families produced by an unreleased model, about 42% of top-line results formalized, and warns that "Some of the unformalized results could have issues." history.md records the three withdrawals of 7 Oct and fourteen repaired manuscripts.

**What Lean states for ETH.** Theorem `exact_count_and_sat` in ComparatorChallenges/SubexponentialSAT.lean: for each k ≥ 2 there is one deterministic multi-tape machine (alphabet blank, 0, 1; one head acts per step) and positive constants C, A, S, d, e such that on the encoding of any CNF of width at most k on n variables it halts with the number of satisfying assignments in binary on one tape and the yes/no answer on another, within C·(L+1)^d·2^(A·n·(ln ln(n+16))²/√ln(n+16)) steps, and has visited at most S·(L+1)^e cells at every point of the run. L is the length of the encoding, which writes variable indices in unary. One reading found no vacuity: the machine and constants are fixed before n and the formula, and the run must end in a halting state. The file does not define ETH. Anthropic's MainResults.lean defines s\_k, states ETHIsFalse and uses Mathlib's multi-stack machines, so the two Lean statements are not the same statement and neither has been derived from the other.

**Formalized and not.** Lean covers the exponent n (log log n)²/√log n, which the manuscript attributes to the rational-interpolation argument of its main text. Theorem 1 claims n log log n/√log n in general and n/√log n when m ≤ Dn, proved in an appendix by tensor contraction. That appendix is not formalized. The limits of Dias and Lima concern the main-text route.

**Mechanism of the appendix.** My reading, one reader, not checked by anyone:

1. The network is bipartite with M edges of one bit each; the answer is the contraction through the identity wiring between row ports and column ports.
2. The identity is deformed to a Cauchy-type kernel W(T) on the integer grid S = {−L, …, L−1} with W(0) = I. The contraction becomes a polynomial F(T) of degree at most M(2L−1), and F(0) is the answer.
3. Vertices carry labels in \[64\]^a. At a nonzero grid point t, W(t) only joins vertices with the same symbol in coordinate v₂(t), so the network falls into 64 groups. At T = t + 2^(a+1)·ζ the cross-group terms reappear, each divisible by a power of 2 that grows with its order.
4. All arithmetic is modulo 2^p, so only products of cross terms of total weight below p survive. Counting them is a partition count: at most 6M/D variables of each weight and budget p = O(MD/u) give exp(O(√(M·p/D))) = exp(O(M/√u)) products, with u = Θ(log s) at the root. Each product fixes the interaction between groups, which leaves 64 independent networks of at most M/8 edges.
5. F(0) modulo 2^p is recovered from Taylor coefficients at the grid points by Hermite interpolation whose multiplicities taper with v₂(t). The taper keeps the loss of 2-adic precision at O(MD/u), which is what makes the count in step 4 small.
6. Recursion depth is O(log log s) and leaves are summed directly over 2^(s/√log s) assignments. Total exp(O(s/√log s)) calls, polynomial space by depth-first traversal.

**The two ETH proofs side by side.**

|  | Anthropic | OpenAI, appendix |
| --- | --- | --- |
| What replaces the wiring between two halves | An exact identity over ℚ: the swap is a sum of pieces with small row and column rank | A polynomial deformation of the identity, evaluated at grid points and interpolated back over a 2-adic ring |
| Why there are few terms | Rank of each piece, 2^(2ρλ) on each side | Terms divisible by 2^p vanish; the rest are counted by partitions |
| Where √log enters | Rate (log m)^(−log₂(1/ρ)) with ρ = 1/√2 | exp(O(√(M·p/D))) with p/D = O(M/u) |
| Exponent claimed | k·m/√log m and k² n log log n/√log n | n/√log n for m ≤ Dn, n log log n/√log n in general |
| Exponent in Lean | As claimed (rebuilt here, exit 0) | n (log log n)²/√log n, by a different route (not rebuilt here) |

**Shared cause of the two √log savings (checked on Anthropic's side, 28 Nov 21:20 local).** Anthropic's Lean statement file AppHalfPiecesStatement.lean settles what I had flagged here as a guess. Edge values are indexed by partitions of h, where h is the least integer with p(h) ≥ 2^λ (`hOf`) and p is the partition function. Piece s, for −2h ≤ s ≤ 2h, has row rank at most Σ\_{i=0}^{2h} p(s+i) and column rank at most Σ\_{i=0}^{2h} p(2h−s−i) (`Rrow`, `Rcol`). The worst piece is s = 0, where both ranks are about p(2h) up to a factor 2h+1. Since log p(n) \~ π√(2n/3), log p(2h) = √2·log p(h), so c\_row + c\_col ≈ 2√2·λ = 4ρλ with ρ = 1/√2. My first wording, "half of the total weight", was wrong. The correct statement is

```math
\rho\;=\;\lim_{h\to\infty}\frac{\log p(2h)}{2\,\log p(h)}\;=\;\frac{1}{\sqrt2}.
```

So Anthropic's constant is the Hardy–Ramanujan square root, and OpenAI's count in step 4 is a partition count with several variables per weight. Both proofs get √log from the growth rate exp(C√n) of partition numbers. This is an observation about two proofs, read from one statement file and one appendix. It is not a theorem about the method.

**Growth-exponent heuristic (conjectural, no proof).** Suppose edge values are indexed by the weight-h part of a graded space with g(n) basis elements of weight n, and the swap splits into pieces that factor through weights up to 2h as above. Then ρ = lim log g(2h)/(2 log g(h)). For g(n) = exp(C·n^α) this is 2^(α−1), whatever C is. Partitions have α = 1/2. The floor ρ = 1/2, which would bring the method to about 2^(O(m/log m)) and meet Majdoddin's cap, needs α → 0, that is polynomial growth, as for partitions with at most r parts. A rough count with r ≈ √(λ/2) parts, charging log₂ of the number of pieces to the cost, gives ρ ≈ 1/2 + 1/√(2λ).

What is missing is the identity. Lemma Q has the shape of the locality relation between two fields of the free-boson (Heisenberg) vertex algebra: alternating binomial sums over pairs of modes with fixed total index. That is my reading of the formula, not something the paper says in the part I read. It uses every mode, and cutting to r generators breaks the commutation relations it rests on. The standard vertex algebras (free bosons, free fermions, lattice and affine ones) all have characters growing like exp(C√n), so each would give 1/√2 again. Open question, and now the sharpest form of Direction 1: is there a graded structure with growth exponent below 1/2 that carries an exact swap decomposition of this type? The tightness result of 28 Nov says no inside the span of the Q\_s over the full Fock space. It says nothing about other structures.

**Read before working on this.** Both items are unread beyond file lists and one scope page.

1. OpenAI's family 379 (24 Nov, lean/docs/379.md) claims that the exponent 1/2 on the logarithm is optimal in two neighbouring settings: linear circuits for finite Fourier transforms (lower bound Ω(n√log n), upper bound n(log n)^(1/2+ε)) and multitape integer multiplication under a weak form of ETH. Its "Euclidean tensor geometry", in which a bit shared by two sites costs their distance, resembles the grid cost model of the two ETH algorithms. If its lower-bound method covers swap decompositions, it may answer the open question above with no. The same family claims that the matrix multiplication exponent is exactly 9/4. I have audited none of it.
2. ZIB-IOL's lemmata library, which OpenAI's VP ≠ VNP proof imports, has a folder FockCircuits of more than 80 Lean files on crossing circuits (CrossingCircuit, Duality, Wick, PartitionAnalysis, Exponent, PermanentBound). The one file I opened sums energies 2j+1 over subsets, which looks like a fermionic Fock space. Free fermions have the same growth exponent 1/2, so this would not beat 1/√2 by itself, but it is a second treatment of the identity.

## Barrier audit

The target statement is Cook's: P is the class of languages accepted by a deterministic Turing machine in polynomial time, NP the class with polynomial-time checkable certificates, and the question is whether they are equal. The three classical barriers restrict proof methods, not the answer.

| Barrier | What it rules out | Depends on | Applies to this journal's directions |
| --- | --- | --- | --- |
| Relativization (Baker–Gill–Solovay 1975) | Any argument that stays valid when every machine gets the same oracle. Oracles exist making P = NP and others making P ≠ NP | Nothing | Pure simulation or diagonalization cannot decide either way |
| Natural proofs (Razborov–Rudich 1997) | A lower-bound proof against P/poly whose hardness property is both constructive (checkable in time polynomial in the truth table) and large (holds for a 2^(−O(n)) fraction of functions) | Existence of pseudorandom functions of hardness 2^(n^ε) in P/poly | Any Boolean transfer of a rank-based arithmetic bound (Direction 3) must fail one of the two conditions |
| Algebrization (Aaronson–Wigderson 2008) | Arguments that survive replacing the oracle by a low-degree extension on one side | Nothing | Arithmetization alone is not enough, for either answer |

Three further limits are specific to the new results and are not general barriers.

- Grid tensor-contraction algorithms: exponent at least 1/log₂ K per edge bit (Majdoddin, unreviewed). This family cannot reach 2^(n^(1−ε)).
- OpenAI's clause-product route: cost at least 2^Ω(√treewidth) (Dias–Lima).
- Arithmetic lower bounds: the algebraic natural proofs barrier of Forbes–Shpilka–Volk and Grochow–Kumar–Saks–Saraf is conditional on succinct hitting sets. Whether either lab's VP ≠ VNP proof is algebraically natural has not been audited here.

Restricted settings where separations are proved, for calibration: monotone circuits (exponential, Razborov 1985), de Morgan formulas (n^(3−o(1)), Håstad 1998), ACC⁰ against NEXP and NQP (Williams 2011, Murray–Williams 2018, the one line of work known to avoid all three barriers), depth-two threshold circuits (n^1.5, Kane–Williams; TR26-330 above), constant-depth arithmetic circuits (Limaye–Srivastava–Tavenas 2021). For general Boolean circuits and an explicit function in P the record is 4n. These older results are stated from memory, not re-read this session.

## Five directions, ranked

Ranked by how specific and checkable the next mathematical step is. None has a known route to P versus NP; the last line of each entry says what would still be missing.

1. **Crossing-piece exponent (algorithmic; worked this session).**
   - Start: Anthropic Theorems A and B (claimed, Lean-checked main theorem, no human review).
   - Lemma: pieces with parameter ρ below 1/√2 exist, or a proof that they do not.
   - Would give: #k-SAT in 2^O(km/(log m)^log₂(1/ρ)), by Theorem A as stated.
   - Still missing: the definition forces ρ ≥ 1/2, so the best case is 2^O(km/log m). P = NP needs polynomial time, and the grid family is capped near that rate. This direction measures the ceiling of the method; it cannot reach P = NP.
2. **SAT algorithms to circuit lower bounds for E^NP.**
   - Start: Williams's connection, in the form "3-SAT in 2^o(n) implies E^NP has no linear-size circuits" (from memory, not re-read). A secondary source reports OpenAI stating order n√log n.
   - Lemma: a satisfiability algorithm beating 2^n by a superpolynomial factor for general circuits of size n^(1+ε).
   - Would give: a lower bound of n^(1+ε) for NEXP or E^NP against general circuits.
   - Still missing: the hard language sits in E^NP, not NP, and the bound is fixed-polynomial. The method avoids relativization and natural proofs but is not known to descend to NP.
3. **Functional form of VP ≠ VNP over the two-element field.**
   - Start: Anthropic MainTheorem for hc\_m in characteristic 2 (claimed).
   - Fact (elementary, proved): a size-s circuit of AND and XOR gates computing f on 0/1 inputs is exactly a size-s arithmetic circuit over F₂ computing some polynomial that agrees with f on 0/1 inputs.
   - Lemma: the m^(c (log m)^(1/3)) bound holds for every polynomial agreeing with hc\_m on 0/1 inputs, with no degree limit.
   - Would give: parity of Hamiltonian cycles outside P/poly, hence P ≠ ⊕P and P ≠ PSPACE.
   - Still missing: P ≠ ⊕P is not known to imply P ≠ NP; that needs a hard function inside the polynomial hierarchy. Natural proofs applies head-on, since a functional bound over F₂ is a Boolean bound.
4. **The CGGM win–win with an arithmetic side that can be made false.**
   - Start: CGGM Theorem 3: if degree-d identity testing is in nondeterministic time s^a t^b with a + b < d, then NE needs circuits of size 2^n/(2n), or an explicit polynomial family has arithmetic size above N^κ infinitely often.
   - Lemma: the identity-testing speedup together with an arithmetic upper bound N^κ for that family.
   - Would give: the Boolean alternative, and by padding NP outside SIZE\[n^k\] for each fixed k.
   - Still missing: fixed-polynomial bounds for NP do not give P ≠ NP. Theorem 1 itself is no help if VP ≠ VNP is true: from "A or B" and B nothing follows about A.
5. **Hardness magnification for MCSP-type problems.**
   - Start: magnification theorems (Oliveira–Santhanam and follow-ups, from memory) and the 4n gate-elimination record.
   - Lemma: an n^(1+ε) bound for a magnifiable gap problem in the exact model the theorem needs.
   - Would give: NP outside P/poly, hence P ≠ NP.
   - Still missing: the locality barrier of Chen–Hirahara–Oliveira–Pich–Rajgopal–Santhanam shows known techniques also prove bounds in models where the magnified problem is easy. No specific next lemma is on the table, so this ranks last.

Direction 1 was chosen because its next step is finite linear algebra that can be checked today, and because your attached brief names the ETH seed as the first experiment.

## Reconstruction of the ETH seed

The README seed is a sound argument for the claim it makes (3-SAT in O(2^(δn)) for every δ > 0), and its central rank bound is proved below. It is a simpler route than the paper's, and it cannot by itself give the √log n rate.

**The argument, as reconstructed**

1. Reduction. Group the clauses of a k-CNF into K nodes and carry each shared variable on edges between nodes. The number of satisfying assignments is the contraction of a tensor network on the complete graph on K nodes with λ bits per edge, where K²λ is proportional to km. Write the contraction time as 2^(e(K)·K²λ); the direct method gives e about 1/4.
2. Grid. Put g² nodes on a g × g grid. Two nodes in different rows and columns are opposite corners of a rectangle, and the rectangle's two diagonals, read from the upper row to the lower row, are the swap of two λ-bit registers.
3. Per-bit identity. With a, b the legs on the upper row and c, d those on the lower row:

```math
\delta_{ad}\,\delta_{bc} \;=\; \delta_{ac}\,\delta_{bd} \;-\; \varepsilon_{ab}\,\varepsilon_{cd}
\qquad\text{i.e.}\qquad \mathrm{SWAP} = I - 2P,\quad P=\tfrac12\,\varepsilon\otimes\varepsilon .
```

Here I is two vertical wires (rank 4 between the rows, rank 1 between the columns). P, the singlet projector, is two horizontal wires (rank 1 between the rows, rank 4 between the columns).

4. Grouping. Let O\_j be the sum over the ways of placing P on j of the λ bit positions and I on the rest. Then SWAP on λ bits is the sum of (−2)^j O\_j for j = 0..λ, which is λ + 1 terms instead of 2^λ.
5. Lemma A (proved here).

```math
\mathrm{rowrank}(O_j)=\sum_{s\le \lambda-j}\binom{\lambda}{s}3^{s},\qquad
\mathrm{colrank}(O_j)=\sum_{t\le j}\binom{\lambda}{t}3^{t},\qquad
\mathrm{rowrank}(O_j)\cdot\mathrm{colrank}(O_j)\le 12^{\lambda}.
```

Proof of Lemma A. Row side: per bit, I = P + Q with Q the rank-3 triplet projector, and P, Q are orthogonal projectors. On the subspace with t singlet bits, of dimension C(λ,t)·3^(λ−t), O\_j acts as the scalar C(t,j), which is nonzero exactly when t ≥ j. Column side: after regrouping legs, I becomes twice a rank-1 projector onto a vector Φ, and P becomes half an involution that fixes Φ; these commute, and O\_j is nonzero exactly on basis vectors with at most j bits off Φ. The bound: for α = j/λ between 1/4 and 3/4 a Chernoff estimate gives the product at most (3·4^H(α))^λ ≤ 12^λ; outside that range one factor is at most 4^λ and the other at most 2.31^λ.

6. Merge. Fix one O\_j per rectangle; there are (λ+1)^(g⁴/4) such choices, polynomial in λ for fixed g. Merging each row into one node leaves a network on g nodes whose bits are the logs of the row ranks; merging columns uses the column ranks. The cheaper of the two is at most their average, so the bits shrink by the factor log₂(12)/4 = 0.896.
7. Regroup the g merged nodes into K balanced classes and recurse, giving e(g²) ≤ (0.896 + O(1/K))·e(K) + O(1/K). The balancing step (the paper's Lemma 8) and the choice g = 3K⁸ were not re-derived here.

**What was checked by computation**

- Step 3 on all 16 index values; step 4 and both rank formulas on dense matrices for λ = 1..5 (up to 1024 × 1024).
- The 12^λ bound in exact integers for every j and every λ ≤ 1500.
- Steps 2–4 together: full contraction equals the signed sum over all choices, on a 2×2 grid with λ = 2, a 2×3 grid with λ = 2 (27 terms) and a 3×3 grid with λ = 1 (512 terms), with random integer node tensors.

**Mechanism and limiting step**

Each level multiplies the exponent by ρ, the largest value over pieces of (row bits + column bits)/(4λ). The rate is e = Θ((log K)^(−α)), with α = ¼·log₂(1/ρ) when K grows to 9K¹⁶ per level and α = log₂(1/ρ) under the paper's schedule in which log K doubles per level.

| Pieces | ρ | α, sixteenth-power schedule | α, doubling schedule |
| --- | --- | --- | --- |
| Paper Lemma 2 (eight-square identity, 3-bit blocks) | 0.917 | 0.031 | 0.126 |
| README seed (singlet count), Lemma A | 0.896 | 0.040 | 0.158 |
| Optimised inside the seed's algebra (this journal, conjectured limit) | 0.869 | 0.051 | 0.202 |
| Paper Theorem B (operators on a polynomial ring) | 0.707 | 0.125 | 0.5 |
| Floor | 0.5 | 0.25 | 1 |

The limiting quantity is ρ. The floor holds because pieces must sum to the swap, whose row rank is 4^λ: with polynomially many pieces, one of them has nearly 2λ row bits. The seed alone therefore tops out near 2^(m/(log m)^0.16); the √log m rate in Theorem 1 needs the Theorem B pieces. The README says the same in its own words: the seed rederives only the every-δ statement.

**Against OpenAI's approach**

Both papers state deterministic #k-SAT with a √log n saving in the exponent. As restated by Dias–Lima, OpenAI's main body uses a one-parameter deformation of the clauses, Hermite interpolation and expander-code parity checks, with a recursive tensor contraction in an appendix for the headline bound; it also claims polynomial space, which Anthropic's paper does not. A step-level comparison of the two contraction arguments was not possible without OpenAI's PDF.

## Target lemma: the least crossing-piece exponent

The open quantity is the least ρ for which pieces exist; before and after this session it is known only that 1/2 ≤ ρ ≤ 1/√2. Nothing below moves either end. What was added is a rank formulation, an exact solution of the problem inside the seed's algebra, a two-piece reduction with small-case data, and one refuted guess.

**1. Rank form.** A family of pieces with parameter ρ is the same thing as a way to write the swap of two 2^λ-dimensional registers as a sum of polynomially many four-leg tensors, each with (row rank)·(column rank) at most 2^(4ρλ) up to polynomial factors. Bits in the paper's Definition 7 are logs of these ranks.

**2. The seed pieces are not optimal inside their own algebra.** Every combination X of the O\_j is diagonal on both sides, with eigenvalues

```math
f(t)=\sum_j x_j\binom{t}{j}\ \text{(rows)},\qquad
h(a)=\sum_j x_j\,2^{\lambda-2j}\binom{a}{\lambda-j}\ \text{(columns)},\qquad
\text{each with multiplicity } m(t)=\binom{\lambda}{t}3^{\lambda-t}.
```

The row rank of X is the sum of m(t) over the support of f, and likewise for columns. Zeros of f and of h can be prescribed on any two sets of total size λ, so a piece can avoid the heavy middle of m on both sides at once. The seed's O\_j only cut from one end.

- Exact optimum over all in-algebra decompositions, by brute force over supports: the seed is optimal for λ = 2, 3, 4 (49, 370, 4489). At λ = 5 the optimum is 31,759 against the seed's 39,856.
- The λ = 5 decomposition (6 terms) was confirmed on dense 1024 × 1024 matrices: every rank matches and the terms sum to the swap exactly. The λ = 16 decomposition (17 terms) was confirmed in exact rational arithmetic.
- Larger λ, two-prime modular arithmetic; entries are log₂(largest rank product)/λ:

| λ | Seed | Optimised (explicit decomposition) | Lower bound for any in-algebra decomposition |
| --- | --- | --- | --- |
| 16 | 3.350 | 3.270 | 3.182 |
| 64 | 3.498 | 3.398 | 3.376 |
| 128 | 3.534 | 3.431 | 3.421 |
| 256 | 3.556 | 3.451 | 3.447 |
| limit | 3.585 (proved) | 3.477 (proved, Theorem C1) | 3.477 (proved, Theorem C1) |

**Theorem C1 (proved 28 Nov 2026; stated as a conjecture on 27 Nov).** Sort the multiplicities as μ(1) ≥ μ(2) ≥ … ≥ μ(λ+1), and let M(λ) be the largest μ(w₁)·μ(w₂) over w₁ + w₂ = λ + 2. Write OPT(λ) for the least cost of a decomposition of the swap inside the algebra, with any number of pieces. Then

```math
M(\lambda)\;\le\;\mathrm{OPT}(\lambda)\;\le\;\tfrac{(\lambda+2)^{2}}{4}\,M(\lambda),
\qquad
\lim_{\lambda\to\infty}\tfrac{1}{\lambda}\log_2 \mathrm{OPT}(\lambda)\;=\;2L^{*}\;=\;3.4774\ldots
```

Here L\* is the level at which the set where H(τ) + (1−τ)·log₂ 3 exceeds it has width 1/2, so ρ = 0.8694 inside the seed's algebra. The last two columns of the table above match, to three decimals, the cost of the decomposition in step 3 and log₂ M(λ)/λ, and both bounds are now proved for every λ. This result is new relative to the README seed and is dominated by the paper's Theorem B.

Proof.

1. Model. Send a combination X to the linear functional L on polynomials in y of degree at most λ with L(y^t) = f(t). Then h(a) = 2^(−λ)·L((y+3)^a (y−1)^(λ−a)), and the swap is evaluation at y = −1. It is enough to check this on x\_j = α^(λ−j) β^j, where both sides equal 2^(−λ)(4α+β)^a β^(λ−a). So the transform from f to h is 2^(−λ) times the Krawtchouk eigenmatrix of the Hamming scheme H(λ, 4), with both index orders reversed.
2. Lemma 1, no rank drop on intervals. Let f vanish on an interval I = \[r₁, r₂\] and h on an interval J = \[s₁, s₂\]. Then L kills the degree-λ forms with order at least r₁ at 0 and λ − r₂ at ∞, and those with order at least s₁ at −3 and λ − s₂ at 1. A nonzero form of degree λ has exactly λ zeros, so the two spaces of forms meet only in 0 when |I| + |J| ≤ λ + 1, and together span everything when |I| + |J| ≥ λ + 1. The pieces with these zeros therefore form a space of dimension exactly max(0, λ + 1 − |I| − |J|).
3. Upper bound. m is unimodal, so its w heaviest indices form an interval W(w). By Lemma 1 exactly one piece L\_w, up to scale, has f = 0 on W(w) and h = 0 on W(λ − w). By Lemma 1 again its f is nonzero at the next heaviest index, so L\_0, …, L\_λ are triangular in that order and form a basis. The swap is a combination of them, and L\_w costs at most (λ+1−w)(w+1)·μ(w+1)·μ(λ−w+1).
4. Lower bound. Let I and J be intervals as in step 2 with |I| + |J| ≥ λ + 2. The form q = y^(r₁) (y+3)^(s₁) (y−1)^(λ−s₂) has degree at most r₂, and its cofactor y^(r₁) has degree at most s₂ − s₁, so q lies in both spaces of forms from step 2. Every piece with f = 0 on I kills q, and so does every piece with h = 0 on J, but q(−1) ≠ 0. So every decomposition of the swap has a piece with f nonzero somewhere on I and h nonzero somewhere on J. With I and J the w₁ and w₂ heaviest indices, that piece costs at least μ(w₁)·μ(w₂).
5. Limit. log₂ μ(ωλ)/λ tends to ℓ(ω), the level whose superlevel set has width ω. ℓ is concave because H(τ) + (1−τ)·log₂ 3 is, so ℓ(ω) + ℓ(1−ω) is largest at ω = 1/2.

The lower bound covers every decomposition and makes no assumption about rank coincidences. The statement named on 27 Nov as the gap, no rank drop in interval submatrices, is Lemma 1.

Checked by computer (`c1_proof_check.py`, 3 minutes): Lemma 1 on every pair of intervals for λ ≤ 12; step 4 on every pair for λ ≤ 10; the decomposition of step 3 in exact rationals for λ ≤ 16, 20 and 24, where its cost equals the brute-force optimum for λ = 2 to 10; both table columns at λ = 16, 64, 128 and 256. Status: proved on paper by the second session. Not reviewed by anyone else and not formalized in Lean.

**Independent re-check, 28 Nov 2026.** A second session recomputed this item with its own code and none of the first session's scripts (`recheck_2026-11-28.py`, about 2 minutes). Everything it covered matched:

- Lemma A's rank formulas for every O\_j on dense matrices for λ ≤ 5, the 12^λ bound for λ ≤ 300, and the seed column of the table above.
- The λ = 5 optimum of 31,759, by exact rational brute force over all support pairs. A 6-piece decomposition built from scratch has the predicted ranks on dense 1024 × 1024 matrices and sums to the swap exactly.
- The C1 constant 3.4774 and ρ = 0.8694.

Two additions came from the same brute force extended to λ = 10. First, the seed is optimal again at λ = 6 and λ = 8:

| λ | Seed | In-algebra optimum |
| --- | --- | --- |
| 5 | 39,856 | 31,759 |
| 6 | 481,636 | 481,636 |
| 7 | 4,613,596 | 3,864,508 |
| 8 | 55,636,681 | 55,636,681 |
| 9 | 557,212,744 | 416,960,434 |
| 10 | 6,711,214,084 | 6,357,670,225 |

Second, the λ = 5 optimum rests on a rank coincidence. Its top piece has f-support {0, 3, 4, 5} and h-support {3, 5}: six prescribed zeros, one more than the total of λ = 5 stated above. Without such coincidences the λ = 5 optimum is 36,994. None is used for λ = 6 to 10.

The proof of Theorem C1 above does not assume the generic zero count, so coincidences of this kind do not affect it. Both λ ≥ 16 columns of the table were reproduced as well. Not covered by this re-check: items 3 to 5, the source register and the Lean file.

**3. Two pieces and the swap number b(d).** Let b(d) be the least b such that the swap on two d-dimensional registers is X + Y with column rank of X at most b and row rank of Y at most b. Equivalently, the transpose map on d × d matrices agrees with some b-term map M ↦ Σ U\_k M V\_kᵀ on a subspace of codimension at most b. Two short arguments, both proved here:

```math
\rho^{*}\;\le\;\tfrac12+\tfrac14\log_d b(d)\quad(\text{use } X, Y \text{ as two pieces}),\qquad
b(2^{\lambda})\;\le\;\mathrm{poly}(\lambda)\,2^{2\rho\lambda}\quad(\text{split any pieces by which cost is smaller}).
```

Numerical values, from zeros of a smooth loss found by L-BFGS (upper bounds are solid to 10⁻¹⁸; "smaller b not found" is evidence only):

| d | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| b(d) found | 1 | 3 | 4 | 6 | 7 | 8 | 8 | 14 (13 unresolved) |

For d = 4 the value is explained by hand: X = (swap of the first qubits) ⊗ identity. For d = 8 the value 8 is exactly what the paper's eight-square identity gives, so a single 3-bit block already has ρ = 3/4 and the loss to 11/12 in Lemma 2 is purely the entropy of grouping blocks. The values sit at or below the classical sizes of sums-of-squares composition formulas (2, 4, 4, 8, 8, 8, 8, 16, from memory), the Hurwitz problem the paper's appendices point to. Question C2: does b(d) grow like d^(1+ε)? If so, no two-piece family can match Theorem B; if instead b(d) ≤ d^0.82 for large d, two pieces would beat it. The jump at d = 9 leans toward the first.

**4. A refuted guess.** "The seed is optimal for λ = 2 with three terms" is false among arbitrary tensors: keep the identity term and split swap − identity (rank 6) into two rank-3 halves, giving largest product at most 48, and 30 for the split I computed, against the seed's 49. Splitting terms always trades count for cost, so only the exponent with polynomially many pieces is a meaningful target.

**5. Theorem B's exponent is tight for its own family (new, negative; 28 Nov).** This was next experiment 1, done from the Lean statement file `AppHalfPiecesStatement.lean` in the cloned repository. The paper's pieces are Q\_s = Σ\_i (−1)^i a⟨i⟩\[s−h+i\] b\[h−s−i\]; rows factor through the weight w = s+i and columns through 2h − w. A combination Σ\_s x\_s Q\_s carries, on the term of weight w and component h′ of a, the coefficient

```math
\alpha(w,h') \;=\; (\Delta^{\,h+h'}x)(w), \qquad (\Delta x)(w)=x_w-x_{w-1}.
```

- Put y = Δ^h x. It has h vanishing moments, so at least h+1 support points. If a piece's columns reach weight 2h − a, its rows reach at least a + 2h.
- The crossing is the sum over |s| ≤ 2h. Its y is a block of h values at the far left and another at the far right, with zeros between. Pieces starting left of 0 and pieces starting right of 0 overlap on fewer than h points, and a polynomial of degree exactly h−1 that vanishes on the overlap separates the two groups. So some piece starts at a = 0, with row and column weights both 2h. That is the paper's 2√2·λ.
- Checked in exact arithmetic for h = 2..8: no decomposition avoids the a = 0 piece, and one exists once it is allowed.

The two-sided trick of item 2 fails here for a clear reason: partition counts grow monotonically with weight, so a piece's cost is set by the two ends of its weight range, and the moment condition forces that range to be 2h wide. The result is under the paper's own accounting, which bounds ranks by counting intermediate partitions. It says nothing about the true ranks of the pieces.

**Located gap.** The interval 1/2 < ρ ≤ 1/√2 is still open, and item 5 closes the route I had planned: regrouping the Appendix B operators cannot beat 1/√2 under weight counting. Two specific openings remain. First, the true ranks of the Appendix B pieces, which the paper's Appendix H says are below the partition counts; they can be measured for small h. Second, a graded structure whose dimension grows slower than partition numbers: the paper notes ρ = 2^(α−1) when the bit count grows like weight^α, and partitions give α = 1/2.

## Failed approaches and obstructions

Eight things tried or assumed so far did not hold; each is recorded with the reason.

| Attempt | Outcome | Obstruction |
| --- | --- | --- |
| Higher-dimensional grids: resolve the four body diagonals of a cube into axis-parallel pairings, as the square's two diagonals resolve in the plane | Fails | The diagonal tensor is not in the span of the 144 products of δ or ε along cube-edge matchings (span dimension 62 of 256; residual 2.83 against norm 4). Applying the planar identity twice leaves cross terms that pair parallel face diagonals, which no crossing identity touches |
| Assume the seed's singlet-count pieces are optimal | False | Inside its algebra at λ = 5, 7, 9 and 10, but not at λ = 6 or 8 (item 2 of the target lemma); among arbitrary tensors already at λ = 2 by splitting a term |
| Treat the in-algebra improvement as an improvement of the paper | False | The paper's Theorem B has ρ = 0.707 against my 0.869. I found this only after locating the Hexagon copy; the claim was never written into this journal as new |
| Derive the √log m rate from the README seed | Impossible | With ρ = 0.896 the seed gives at most exponent 0.158 on log m under the best schedule |
| Use CGGM Theorem 1 together with VP ≠ VNP to get a Boolean lower bound | Invalid inference | The theorem is a disjunction and VP ≠ VNP is its second branch |
| Read numerical non-findings as lower bounds | Unsafe | For d = 9 the search missed b = 16 although b = 14 is feasible, so a miss only means the optimiser stalled |
| Carry the two-sided window trick over to the paper's Appendix B pieces to get below 1/√2 | Fails | Partition counts are monotone in weight and every piece's weights must span 2h (h vanishing moments), so some piece has row and column weight 2h. Proved under the paper's accounting and checked exactly for h = 2..8 |
| Direction 3: carry Anthropic's VP ≠ VNP proof over to circuits that only have to be correct on 0/1 inputs (AND/XOR circuits over F₂) | Blocked, as the paper itself says in its Section 2.5 | Each of the proof's two cases has one step that looks inside the circuit, and both fail. The flat case (lem\_balanced) uses the part of each gate's polynomial that is linear in every block of variables; the contracting case (lem\_lowdeg) uses its part of low degree. Neither part is fixed by the values on 0/1 inputs. For any block-linear p, write p as a sum of monomials M and pick a variable x of each M: the sum of the terms M − M·x vanishes on all 0/1 inputs and has block-linear part p, so a circuit that is correct on 0/1 inputs can have block-linear part zero. The reductions to HC send 0/1 inputs to 0/1 inputs and are not the obstacle. Read so far: pages 1 to 11 of the 70-page paper and Statement.lean, not the two lemmas' proofs |

## Lean plan

Lean 4.33.1 is installed on your PC, Anthropic's ETH and VP ≠ VNP proofs have both been rebuilt there from source with the expected axioms, and one statement from this project is machine-checked. OpenAI's proofs have not been rebuilt, so their formal status is still as reported.

**Rebuild of Anthropic's ETH proof on your PC (28 Nov 2026)**

The proof builds from source, and both theorems depend only on Lean's three standard axioms, exactly as the README states.

| Item | Result |
| --- | --- |
| Repository | anthropics/formal-math at commit db8472ee0fe3ebea21765160a6e3a04f5eaba4c5 (27 Nov 2026), folder eth/ |
| Pins | Lean 4.33.1; Mathlib commit 0df444a360eaa60ab8c11dca51a86af692955474 |
| Sources | 1,052 Lean files, 129,669 lines |
| Static scan | `sorry` occurs only in Challenge.lean, which by design states the two theorems without proofs. No axiom declarations, native\_decide, unsafe, extern, implemented\_by, opaque, debug options, or macro and elab code |
| `lake exe cache get` | Exit 0 in 484 s: nine dependencies cloned, 8,690 compiled Mathlib files downloaded |
| `lake build` | "Build completed successfully (9768 jobs)", exit 0 in 2,136 s. Warnings: two `declaration uses sorry`, both in Challenge.lean (lines 12 and 16) |
| `lake env lean scripts/PrintAxioms.lean` | 'MainResults.ethIsFalse' depends on axioms: \[propext, Classical.choice, Quot.sound\]; 'MainResults.mainTheorem' depends on axioms: \[propext, Classical.choice, Quot.sound\] |
| Kernel replay of all 1,050 modules | Attempt 1 (17:27 to 19:54 local, 28 Nov) is abandoned. It passed all 1,050 module names to leanchecker. The toolchain's own source (src/lean/LeanChecker.lean, lines 89 to 93) shows that each argument is a module-name prefix and that for each one leanchecker walks every compiled file on the search path, Mathlib and core included, before it replays anything. At 19:54 each of the 8 processes had read 19 KB, made 1.9 × 10⁸ file-metadata calls and replayed nothing, so I stopped them. Attempt 2 started at 19:56 with the 98 top-level name components as arguments, in 2 processes with 2 worker threads each (run-check2.ps1). The axiom index over every declaration (scripts/PrintAxiomsIndex.lean), which the first script was to run after its replay, has not run and is not part of run-check2.ps1; it was run separately at 22:40 (last row of this table). Result of attempt 2: passed. Both processes exited 0 at 22:11 after 8,091 s with empty stderr, and their verbose output names all 1,050 modules (565 and 485), none missing against the module list. This is a re-check by the same Lean 4.33.1 kernel that compiled the files. It is not a second kernel. |
| Statement comparison, Challenge against Solution | Passed on 28 Nov: MainResults.ethIsFalse and MainResults.mainTheorem have identical statements in both modules (same=2, failed=0, exit 0). Done with my own script oab\\scripts\\Compare.lean under Lean 4.33.1, because Comparator needs Linux tools. The script compares statements and any definitions the challenge module declares; it does not re-check proofs and is not a second kernel |
| Axiom index, lake env lean scripts/PrintAxiomsIndex.lean | Run 22:40 local on 28 Nov, 493 entries printed of 493, empty stderr. 441 rest on propext, Classical.choice and Quot.sound; 36 on propext and Quot.sound; 2 on Quot.sound; 1 on propext; 13 on no axioms. No other axiom appears. Output in logs\\eth-axioms-index.txt |

What this establishes: on a second machine, Lean 4.33.1 accepts proofs of the two statements in MainResults.lean from the three standard axioms. What it does not establish:

- Mathlib came precompiled from the cache and was not rebuilt or replayed here.
- No second kernel implementation ran. The repository's fuller check (Comparator with nanoda) is a Linux script and was not run on Windows.
- Nothing mechanical checks that MainResults.lean says what the paper says. I read its 182 lines and the Mathlib definitions it uses (FinTM2, TM2OutputsInTime, EvalsToInTime) at the pinned commit and found no vacuity; that is one reader's audit.

Notes from that reading:

- The machine is Mathlib's multi-stack FinTM2. Mathlib requires only the input stack's alphabet to be finite; the statement adds finiteness of every stack alphabet, which closes the obvious loophole.
- Time is the number of steps to reach the halted configuration with exactly the stated output, every other stack empty and the internal state reset.
- ETH is stated as s₃ > 0, where s₃ is the infimum of δ for which one machine and one constant c decide 3-SAT within ⌊c·2^(δn)⌋ steps for every n, on clause lists with no repeated clause.
- The Main Theorem fixes one machine and one constant C for all k ≥ 1, n ≥ 4, m ≥ 2, with every variable occurring.

Scripts and full logs are in %USERPROFILE%\\pnp-lean\\logs (run-eth.ps1, eth-build.log, run-eth-check.ps1).

**Rebuild of Anthropic's VP ≠ VNP proof on your PC (28 Nov 2026)**

Same commit, same pins, same procedure, same outcome: it builds, and all five theorems rest on the three standard axioms.

| Item | Result |
| --- | --- |
| Sources | Folder vp-vnp/: 324 Lean files, 65,327 lines |
| Static scan | `sorry` only in Challenge.lean; no axiom declarations, native\_decide, unsafe, extern, implemented\_by, opaque, debug options, or macro and elab code |
| `lake exe cache get` | Exit 0 in 467 s |
| `lake build` | "Build completed successfully (9032 jobs)", exit 0 in 2,648 s. 84 warnings, 0 errors: five `declaration uses sorry` in Challenge.lean (lines 17–29), the rest linter notes such as unused variables |
| `lake env lean scripts/PrintAxioms.lean` | Solution.mainTheorem, mainTheoremApprox, separation, separationClosure and permanent\_over\_real each depend on axioms: \[propext, Classical.choice, Quot.sound\] |
| Kernel replay of all 323 modules | Attempt 1 (18:21 to 19:53 local, 28 Nov) ended without a verdict. After about 85 minutes in the per-argument walk described in the ETH table, all 8 processes exited with code 1 and messages of the form "failed to read file …Mathlib…olean" or "object file … does not exist". The four files named in those messages exist. No kernel rejection was reported. My explanation, not a measured fact: every concurrent replay maps its own copy of every imported file, about 5.5 GB of commit charge each (measured in attempt 2), and 8 processes with 20 worker threads each ran past the 211 GB commit limit. Attempt 2 started at 19:56 with the 7 top-level name components (Nc, Paper, NS1, Ov, Statement, Solution, Challenge) in one process with 4 worker threads. Result of attempt 2: passed. Exit 0 at 21:30 after 5,623 s with empty stderr, and the verbose output names all 323 modules, none missing. Same kernel as the build, not a second kernel. |

**OpenAI rebuild record (prepared on 28 Nov 2026, build not started).**

| Item | Result |
| --- | --- |
| Repository | openai/math at commit 3344da59991ed94f9ba711217b29c1d760badfa6, folder lean/; clone took 350 s, 3.6 GB on disk |
| Pins | Lean v4.34.1; Mathlib commit d13f23b723b8a846827a245b89c10fc7d3f11612. Anthropic's two proofs use Lean v4.33.1 |
| Library | One Lake package of 189,310 Lean files with 35 directly required third-party packages. lakefile.lean clones eleven of them and applies compatibility patches with git whenever the configuration is elaborated, and patches sixteen more after `lake update` |
| ETH proof | Target module OAI.Algorithms.SubexponentialSAT.Main, theorem OAI.Algorithms.SubexponentialSAT.SqrtLogSpace.exact\_count\_and\_sat. Its imports close over 3,091 files and 547,460 lines, all in its own folder, and outside it only Mathlib and Lean core |
| VP ≠ VNP proof | Target module OAI.Computability.VPVNP.ClassSeparation, theorem OAI.Computability.VPVNP.Standalone.vp\_ne\_vnp. 3,189 files and 472,948 lines; also imports complexitylib, cslib and ZIB-IOL lemmata, which need three of the patches |
| Hierarchy proof | Target module OAI.Hierarchy.Strict, theorem OAI.Hierarchy.Valiant.strict\_inclusions. 21,408 files and 2,492,880 lines. Not planned for this PC without a decision: at the speed of the Anthropic builds it is half a day or more |
| Static scan of the first two closures | No `axiom`, `sorry`, `native_decide`, `unsafe`, `implemented_by`, `extern`, `bv_decide` or `reduceBool`. Three `opaque` declarations in the ETH proof (queryRecovery, rawRecovery, fixedRecovery under SqrtLog/); read in part on 28 Nov: rawRecovery is a definition with a body, sealed so that later proofs cannot unfold it, and the other two have types of the same form. The axiom printout after the build is the check that counts. The three external libraries were not scanned |
| Comparator | Configurations permit propext, Quot.sound and Classical.choice and set enable\_nanoda to false. Comparator needs Linux tools, so it has not run here |
| Build plan | A separate Lake workspace with the same toolchain and Mathlib commit that reads OpenAI's sources in place and requires only what the target imports. This is not OpenAI's documented `lake update` in lean/, which would also clone the unrelated packages; the difference will be stated with the result |
| Status | ETH proof started 19:56 local on 28 Nov in %USERPROFILE%\\pnp-lean\\oab (script logs\\run-oab.ps1, log logs\\oab-eth.log). Toolchain v4.34.1 installed, exit 0 in 56 s. lake update exit 0 in 458 s; Mathlib checkout at d13f23b723b8a846827a245b89c10fc7d3f11612 with its own lean-toolchain v4.34.1. lake exe cache get exit 0. lake build +OAI.Algorithms.SubexponentialSAT.Main started 20:06 with 12 worker threads and 11,246 jobs; result: "Build completed successfully (12014 jobs)", exit 0 after 12,467 s (finished 23:34), with no errors and no warnings. Axiom printout: 'OAI.Algorithms.SubexponentialSAT.SqrtLogSpace.exact\_count\_and\_sat' depends on axioms: \[propext, Classical.choice, Quot.sound\]. The 20 axiom printouts that OpenAI's own files emit during the build show the same three. Statement comparison against ComparatorChallenges/SubexponentialSAT.lean with scripts\\Compare.lean: same=69, failed=0, exit 0, covering the theorem and every definition, inductive type and constructor the challenge file declares (52, 5 and 6) plus 5 auxiliary theorems. Not done for this proof: OpenAI's documented lake update in lean/, Comparator, a second kernel, a kernel replay. VP ≠ VNP proof: build started 23:44 by logs\\run-oab2.ps1 (log logs\\oab-vpvnp.log) after lake update exit 0 in 302 s, with Mathlib still at d13f23b, complexitylib, cslib and lemmata at OpenAI's pins, and the three patches applied and verified (3, 1 and 21 files changed). Result: "Build completed successfully (12173 jobs)", exit 0 after 7,405 s (finished 01:47 on 29 Nov), with no errors; the only warnings are Lake's three notes that the patched packages have local changes. Axiom printout: 'OAI.Computability.VPVNP.Standalone.vp\_ne\_vnp' depends on axioms: \[propext, Classical.choice, Quot.sound\]. Statement comparison against ComparatorChallenges/VPVNP.lean: same=7, failed=0, exit 0 (the theorem and the six definitions Computes, PolynomiallyBounded, Family, PFamily, IsVP, IsVNP). The build compiled 58 modules of the three patched packages (31 of Lemmata.FockCircuits, 13 of Cslib, 14 of Complexity). The result rests on them and I have read none of them. Kernel replay of both OpenAI proofs, including those 58 modules, started 01:53 with logs\\run-check3.ps1 (two processes, 5 worker threads each, log logs\\oab-check.log). Attempt 1 ended without a verdict: the laptop restarted at 09:20 before either exit code was recorded. Attempt 2, the same script from 14:57 on 29 Nov: VP ≠ VNP exit 0 at 19:49 after 17,516 s, 3,247 modules replayed; ETH exit 0 at 05:12 on 30 Nov after 51,279 s, 3,091 modules replayed. The only stderr output is Lake's three notes that the patched packages have local changes. That script compares the ETH statement with OpenAI's challenge file, adds complexitylib, cslib and lemmata at OpenAI's pins, applies OpenAI's three compatibility patches and builds with 16 threads. The three packages require only Mathlib; upstream they are on Lean v4.36.0-rc2 and v4.35.0, and the patches bring them back to v4.34.1. A dry run in scratch clones applied all three patches cleanly |

The same limits apply as for ETH: precompiled Mathlib, no second kernel, and no mechanical check that Statement.lean matches the paper. The README states that no human mathematician has checked this proof. Disk used: 9.2 GB for eth/.lake and 9.4 GB for vp-vnp/.lake.

**Reproducing the existing artifacts** (commands as given in the READMEs; to be run on a machine with network):

```
# anthropics/formal-math, folder eth/, toolchain pinned to Lean v4.33.1 and matching Mathlib
lake exe cache get
lake build
lake env lean scripts/PrintAxioms.lean
# expected: 'MainResults.ethIsFalse' and 'MainResults.mainTheorem' depend on
#           [propext, Classical.choice, Quot.sound]
bash ../.github/scripts/comparator-check.sh    # Comparator against Challenge.lean, then nanoda
```

- The VP–VNP folder should be pinned at upstream commit 918c8e2 first, then compared with the kim-em fork on Lean v4.37.0-rc1.
- `lake exe cache get` downloads compiled Mathlib, which Lean does not re-check. An independent check needs a from-source build or an export replayed in a second kernel.
- Statement audit of Statement.lean so far: VP bounds variables, total degree and size by n^a + a; circuits count leaves and allow any field constant; VNP is a Boolean sum over a VP family; the permanent is unsigned; hc sums over single-cycle permutations. These match the usual definitions. The paper's Appendix Q mapping was not read.

**Rules for anything new in this project**

- One short statement file, reviewed separately and frozen before proof work; a Challenge copy for Comparator.
- No `sorry`; axioms limited to propext, Classical.choice and Quot.sound, printed for every final theorem.
- Replay in a second kernel; keep commands, versions and outputs in this journal.

**Checked statement for Lemma A's first step (built on your PC, 28 Nov 2026)**

```
namespace Pnp

def eps (a b : Fin 2) : Int :=
  if a = 0 ∧ b = 1 then 1 else if a = 1 ∧ b = 0 then -1 else 0

theorem swap_eq_id_sub_singlet :
    ∀ a b c d : Fin 2,
      (if a = d ∧ b = c then (1 : Int) else 0)
        = (if a = c ∧ b = d then 1 else 0) - eps a b * eps c d := by
  decide

end Pnp
```

This is a 16-case finite identity in core Lean with no Mathlib import. It is the first machine-checked statement of this project and says nothing about P versus NP.

**Environment and exact record (your PC, 28 Nov 2026)**

| Item | Value |
| --- | --- |
| Machine | Windows 11 Home build 26300, i7-13700H (20 threads), 64 GB RAM |
| elan | 4.4.0 (3cc76985a), from the official release file elan-x86\_64-pc-windows-msvc.zip, 2,598,959 bytes. SHA-256 63f50605424284927799702347e2bdbd99d017b9d80ae083c65ee2189c4caf75 matched the release digest. The installer is not code-signed |
| Lean | 4.33.1, commit 819816b2e0a3bf405af45ae5c7af2491d8f5bee6, x86\_64-w64-windows-gnu |
| Lake | 5.0.0-src+819816b |
| Where | Toolchain in %USERPROFILE%\\.elan (3.04 GB); project in %USERPROFILE%\\pnp-lean |
| PATH | elan added %USERPROFILE%\\.elan\\bin to your user PATH |

```
elan-init.exe -y --default-toolchain none
elan default leanprover/lean4:v4.33.1
elan toolchain install leanprover/lean4:v4.33.1      # 51 s
cd $env:USERPROFILE\pnp-lean
lake build
  Built Pnp.SwapSinglet (668ms)
  'Pnp.swap_eq_id_sub_singlet' depends on axioms: [propext]
  Build completed successfully (4 jobs).
lake env leanchecker Pnp.SwapSinglet                 # exit code 0, 2 s
```

- `leanchecker` replays the compiled module through Lean's own kernel. It is not a second kernel implementation; an independent kernel such as nanoda is still to be added.
- The project has no `sorry`. The only axiom used is propext, inside the permitted set.
- Pins read from the repository on 28 Nov: eth/ and vp-vnp/ both use leanprover/lean4:v4.33.1, and eth/ pins Mathlib at commit 0df444a360eaa60ab8c11dca51a86af692955474.

The rank formulas of Lemma A are the first real formalization target: they need the singlet/triplet decomposition of a tensor power and a count of nonzero eigenvalues, both within reach of Mathlib.

## Dependency graph and next experiments

*(The dependency graph is an interactive diagram in the live journal and is not included in this export. It has 5 inputs, 1 open target and 4 consequences; the next paragraph describes how to read it.)*

Read left to right: four results bound the least ρ from above, Theorem A turns any ρ into a running-time exponent, and the chain ends at E^NP with no known step to P versus NP.

**Next experiments, in order**

1. Done on 28 Nov with a negative answer: see item 5 of the target lemma. Follow-up: measure the true ranks of the Appendix B pieces at sizes where the partition bound is below the matrix size (h of about 14 or more), which needs a faster implementation than plain Python.
2. Swap number: turn the numerical solutions for d = 5, 6, 7, 9 into exact rational ones; settle b(9) between 13 and 14; extend to d = 10 through 16 with a stronger optimiser; compare with Hurwitz composition sizes; look for a lower bound of the form d^(1+ε).
3. Done on 28 Nov: C1 is proved (target lemma, item 2). Follow-up: have the proof reviewed by someone else, then formalize Lemma 1 and the lower bound in Lean.
4. Done for both Anthropic folders on 28 Nov. Remaining: collect the kernel replay results, run Comparator with nanoda under Linux or WSL, and decide whether to rebuild OpenAI's repository as well.
5. Direction 3: first pass done on 28 Nov from the paper's Sections 1 and 2. Both cases break at their one step that looks inside the circuit (last row of the failures table). Follow-up: read lem\_balanced (Paper/Flat.lean, line 233) and lem\_lowdeg (Paper/LowDeg.lean) in Lean, then ask whether anything can replace the grading by degree, which F₂\[x\]/(x² − x) does not have.
6. Re-fetch the sources that failed to open and re-check all six named sources for newer revisions.
