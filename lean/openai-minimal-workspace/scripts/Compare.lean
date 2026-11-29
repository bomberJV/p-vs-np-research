/-
Statement comparison between a "challenge" module (theorem stated with `sorry`) and a "solution" module.
Written by Claude, 2026-11-28, as a stand-in for the Comparator tool, which needs Linux-only sandboxing.

What it checks: starting from the named theorem, it collects every constant DECLARED IN THE CHALLENGE MODULE
that the theorem's statement depends on (through types, definition bodies, constructors), and checks that the
solution module's environment has a constant of the same name, kind, universe parameters, type and
(for definitions) body. Theorem proofs are not compared; only their statements are.

What it does not do: it does not check axioms (use `#print axioms`), does not re-check proofs in a second
kernel, and does not sandbox anything.

Usage: lake env lean --run scripts/Compare.lean <challengeModule> <solutionModule> <theorem> [<theorem> ...]
-/
import Lean
open Lean

def kindOf : ConstantInfo → String
  | .axiomInfo _ => "axiom"
  | .defnInfo _ => "def"
  | .thmInfo _ => "theorem"
  | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quot"
  | .inductInfo _ => "inductive"
  | .ctorInfo _ => "constructor"
  | .recInfo _ => "recursor"

/-- Constants a statement depends on through `ci`. -/
def depsOf (ci : ConstantInfo) : Array Name :=
  let fromType := ci.type.getUsedConstants
  let fromValue := match ci with
    | .defnInfo v => v.value.getUsedConstants
    | .opaqueInfo v => v.value.getUsedConstants
    | _ => #[]
  let extra := match ci with
    | .inductInfo v => (v.ctors ++ v.all).toArray
    | .ctorInfo v => #[v.induct]
    | .recInfo v => v.all.toArray ++ (v.rules.map (·.rhs.getUsedConstants)).toArray.flatten
    | _ => #[]
  fromType ++ fromValue ++ extra

/-- Agreement of two constants as far as a statement can depend on them. -/
def agree (a b : ConstantInfo) : Bool :=
  kindOf a == kindOf b && a.levelParams == b.levelParams && a.type == b.type &&
  match a, b with
  | .defnInfo x, .defnInfo y => x.value == y.value
  | .opaqueInfo x, .opaqueInfo y => x.value == y.value
  | .inductInfo x, .inductInfo y =>
      x.ctors == y.ctors && x.all == y.all && x.numParams == y.numParams && x.numIndices == y.numIndices
  | .ctorInfo x, .ctorInfo y =>
      x.induct == y.induct && x.cidx == y.cidx && x.numParams == y.numParams && x.numFields == y.numFields
  | .recInfo x, .recInfo y =>
      x.all == y.all && x.numParams == y.numParams && x.numIndices == y.numIndices &&
      x.numMotives == y.numMotives && x.numMinors == y.numMinors &&
      x.rules.map (·.rhs) == y.rules.map (·.rhs)
  | _, _ => true

def main (args : List String) : IO UInt32 := do
  let chal :: sol :: thms := args
    | do IO.eprintln "usage: Compare <challengeModule> <solutionModule> <theorem> ..."; return 2
  if thms.isEmpty then IO.eprintln "no theorem named"; return 2
  initSearchPath (← findSysroot)
  let envC ← importModules #[{ module := chal.toName }] {} 0
  let envS ← importModules #[{ module := sol.toName }] {} 0
  let some idx := envC.getModuleIdx? chal.toName
    | do IO.eprintln s!"challenge module {chal} not loaded"; return 2
  let isLocal (n : Name) : Bool := envC.getModuleIdxFor? n == some idx
  let mut todo : Array Name := (thms.map String.toName).toArray
  let mut seen : NameSet := {}
  let mut bad : Nat := 0
  let mut ok : Nat := 0
  for t in todo do
    unless isLocal t do
      IO.println s!"FAIL {t}: not declared in the challenge module"
      bad := bad + 1
  while !todo.isEmpty do
    let n := todo.back!
    todo := todo.pop
    if seen.contains n then continue
    seen := seen.insert n
    unless isLocal n do continue
    let some a := envC.find? n | continue
    for d in depsOf a do
      unless seen.contains d do todo := todo.push d
    match envS.find? n with
    | none =>
        IO.println s!"FAIL {kindOf a} {n}: missing from the solution module"
        bad := bad + 1
    | some b =>
        if agree a b then
          ok := ok + 1
          IO.println s!"same {kindOf a} {n}"
        else
          IO.println s!"FAIL {kindOf a} {n}: differs (solution has {kindOf b})"
          bad := bad + 1
  IO.println s!"SUMMARY challenge={chal} solution={sol} theorems={thms} same={ok} failed={bad}"
  return (if bad == 0 then 0 else 1)
