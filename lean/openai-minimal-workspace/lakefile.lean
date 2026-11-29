import Lake
open Lake DSL

/-!
Minimal workspace for rebuilding selected proofs from OpenAI's `openai/math` repository
(clone in ../oam at commit 3344da59991ed94f9ba711217b29c1d760badfa6). Written by Claude, 2026-11-28.

Same toolchain (lean-toolchain: v4.34.1), same Mathlib commit and same `autoImplicit` option as
../oam/lean/lakefile.lean. The Lean sources are read in place from ../oam/lean; nothing is copied.
What differs from OpenAI's own lakefile: only the packages the target modules import are required,
so the 30-odd unrelated third-party packages are not cloned.
-/

package oab where
  fixedToolchain := true
  leanOptions := #[⟨`autoImplicit, false⟩]

-- Phase 2 (added by logs/run-oab2.ps1): packages imported by OAI.Computability.VPVNP, at OpenAI's pins.
-- Their compatibility patches (../oam/lean/patches/*-lean4341.patch) are applied after lake update.
require complexitylib from git
  "https://github.com/cslib-community/complexitylib.git" @ "242879e6913ca3b29005f7c48536896983d2ad2f"
require cslib from git
  "https://github.com/leanprover/cslib" @ "254e30e6d4299c51323aaeaf5f51a4763b375d4a"
require lemmata from git
  "https://github.com/ZIB-IOL/lemmata.git" @ "a2dd430f283febd755a6ee6932d0b0fdabfb330c" / "lean"

require mathlib from git
  "https://github.com/leanprover-community/mathlib4.git" @ "d13f23b723b8a846827a245b89c10fc7d3f11612"

lean_lib OAI where
  srcDir := "../oam/lean"

lean_lib ComparatorChallenges where
  srcDir := "../oam/lean"
