import Velvet

/-! C12: trivial postcondition True on the C03 program. Isolated copy; upstream files are unchanged. -/

open Velvet.Testing

namespace RLT.Case

method prog (n : Int) (a : Array Int)
  returns (result : Bool)
  requires precond: True
  ensures postcond: True
do
  let mut ok := true
  let mut i : Nat := 0
  while loop_cond: i < a.size
    invariant idx_nonneg: 0 ≤ i
    invariant idx_bounded: i ≤ a.size
    decreasing by_size: a.size - i
    done_with loop_done: a.size ≤ i
  do
    if a[i]! ≤ n then
      ok := ok
    else
      ok := false
    i := i + 1
  return ok

#derive_tester_for prog

-- PROOF
prove_correct prog by
  velvet_vcgen [prog] with finish

#print axioms prog.spec

end RLT.Case
