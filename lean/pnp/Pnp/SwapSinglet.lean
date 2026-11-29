/-!
# P vs NP research journal: first machine-checked statement

Lemma A, step 3 (the per-bit crossing identity): SWAP = I - 2 * singlet,
written entrywise over the integers. Legs `a b` sit on the upper row of a
rectangle and `c d` on the lower row.

Core Lean only, no Mathlib. Toolchain: leanprover/lean4:v4.33.1.
This is a small finite identity. It is not a result about P versus NP.
-/

namespace Pnp

/-- The antisymmetric tensor on one bit: eps 0 1 = 1, eps 1 0 = -1, else 0. -/
def eps (a b : Fin 2) : Int :=
  if a = 0 ∧ b = 1 then 1 else if a = 1 ∧ b = 0 then -1 else 0

/-- delta(a,d) * delta(b,c) = delta(a,c) * delta(b,d) - eps(a,b) * eps(c,d),
for all sixteen bit values. The left side is the swap (the two diagonals),
the first term on the right is the identity (two vertical wires), and
`eps a b * eps c d` is twice the singlet projector (two horizontal wires). -/
theorem swap_eq_id_sub_singlet :
    ∀ a b c d : Fin 2,
      (if a = d ∧ b = c then (1 : Int) else 0)
        = (if a = c ∧ b = d then 1 else 0) - eps a b * eps c d := by
  decide

end Pnp

#print axioms Pnp.swap_eq_id_sub_singlet
