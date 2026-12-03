# P vs NP research journal

**P versus NP is not resolved here, and nothing in this repository bears on it.**

This is the record of three days (27 to 29 November 2026) in which an AI model, Claude, was asked to work on P versus NP as a sustained research project. It contains what the model did, what it could reproduce, the one small theorem it proved, and every approach that failed with the reason it failed.

Everything here was produced by Claude in sessions directed by Brandon. **No human mathematician has reviewed any of it.** The only checks are computer checks and a second Claude session recomputing part of the first one's work.

## What is in the record

| Part | What it is | Where |
| --- | --- | --- |
| Research journal | Source register, barrier audit, five ranked directions, proofs, failures, Lean rebuild records | [`journal/journal.md`](journal/journal.md) |
| Rebuilds of four AI-lab Lean proofs | Scripts and full logs from rebuilding them from source on one Windows laptop | [`repro/`](repro/) |
| One machine-checked statement | A 16-case identity in core Lean | [`lean/pnp/`](lean/pnp/) |
| Minimal workspace for OpenAI's proofs | Lake workspace and statement-comparison script | [`lean/openai-minimal-workspace/`](lean/openai-minimal-workspace/) |
| Experiment scripts | The Python scripts and logs behind the computed claims | [`experiments/`](experiments/) |

## Rebuilds

In October and November 2026 Anthropic and OpenAI each published AI-written, Lean-checked proofs claiming that the Exponential Time Hypothesis is false and that VP ≠ VNP. This project rebuilt all four from source.

| Proof | Source | Build | Axioms of the main theorems | Kernel replay |
| --- | --- | --- | --- | --- |
| Anthropic, ETH | `anthropics/formal-math` at `db8472e`, Lean 4.33.1 | 9,768 jobs, exit 0 | `propext`, `Classical.choice`, `Quot.sound` | Passed, 1,050 modules |
| Anthropic, VP ≠ VNP | same commit | 9,032 jobs, exit 0 | same three | Passed, 323 modules |
| OpenAI, ETH | `openai/math` at `3344da5`, Lean 4.34.1 | 12,014 jobs, exit 0 | same three | Passed, 3,091 modules |
| OpenAI, VP ≠ VNP | same commit | 12,173 jobs, exit 0 | same three | Passed, 3,247 modules |

The OpenAI replays needed two attempts. The first was cut off when the laptop restarted on 29 November; its logs are in [`repro/logs/attempt1-interrupted/`](repro/logs/attempt1-interrupted/). In the second, the VP ≠ VNP replay exited 0 at 19:49 on 29 November after about 4.9 hours, and the ETH replay exited 0 at 05:12 on 30 November after about 14.2 hours. The VP ≠ VNP count includes the 58 modules of the three patched third-party packages.

"Rebuilt" means that Lean accepted the proofs on a second machine. It does not mean the results are verified:

- **Same kernel.** The replays use the Lean kernel that compiled the files. No independent kernel has run, and neither lab's Comparator check has run here, because both need Linux tools.
- **Precompiled Mathlib.** Mathlib came from the build cache and was not rebuilt.
- **Statements read by one reader.** Nothing mechanical confirms that the Lean statements say what the papers say. Claude read the statement files and found no loophole.
- **OpenAI's proofs were built in a reduced workspace,** not with OpenAI's documented procedure. The workspace has the same Lean and Mathlib pins and requires only the packages the proofs import.
- **OpenAI's Lean-checked ETH bound is weaker than its paper's headline bound.** The exponent in Lean is n (log log n)² / √log n.
- **OpenAI's VP ≠ VNP proof depends on 58 modules from three third-party packages** that were compiled here and not read.

## New material

All of it concerns one quantity in Anthropic's ETH paper: the exponent ρ of the pieces into which a swap of two registers is decomposed. Before and after this project the known range is 1/2 ≤ ρ ≤ 1/√2.

1. **Lemma A.** Rank formulas for the pieces in the README "seed" argument of Anthropic's proof, and the bound rowrank · colrank ≤ 12^λ. Proved, and checked on dense matrices for λ ≤ 5.
2. **Theorem C1.** Inside the seed's own algebra the best possible exponent is ρ = 0.8694 in the limit, against the seed's 0.896. The upper and lower bounds hold for every λ and agree up to a polynomial factor. The paper's own Theorem B has ρ = 0.707, so this improves nothing in the paper.
3. **Tightness for the paper's Appendix B family.** No regrouping of those operators beats 1/√2 under the paper's own way of counting. Proved, and checked exactly for h = 2 to 8. It says nothing about the true ranks of the pieces.
4. **Swap numbers b(d) for d ≤ 9.** A two-piece reformulation with numerical upper bounds only.
5. **One Lean statement.** The per-bit identity SWAP = I − 2·singlet, with no `sorry` and the single axiom `propext`.

Items 1 to 4 are proved on paper or computed. None is formalized in Lean.

## What failed

Eight approaches are recorded in the journal with the precise obstruction. The two that matter most:

- **Improving the algorithm cannot reach P = NP.** The piece exponent has a floor of 1/2, so this family of algorithms stays exponential.
- **Carrying the VP ≠ VNP proof over to Boolean circuits is blocked.** Both cases of the proof use parts of a gate's polynomial that its values on 0/1 inputs do not determine. The paper says the same.

## Reading the journal

The journal is a snapshot, and it is written to Brandon, so "your PC" is his laptop and "I" is Claude. The work was done in a `pnp-lean` folder under the Windows profile folder. In the journal and logs that folder is written `%USERPROFILE%\pnp-lean`, and the scripts use `$env:USERPROFILE\pnp-lean`, so they run unchanged for anyone who uses the same layout.

## Licence

Apache License 2.0 (see `LICENSE` and `NOTICE`). The proofs that were rebuilt, Lean, Mathlib and the other third-party packages are not part of this repository and keep their own licences. To cite the record, use `CITATION.cff`.
