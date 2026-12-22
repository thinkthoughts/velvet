import Velvet

/-! C20: one-directional postcondition with a constant-false program. Isolated copy; upstream files are unchanged. -/

open Velvet.Testing

namespace RLT.Case

method prog (n : Int) (a : Array Int)
  returns (result : Bool)
  requires precond: True
  ensures postcond: result = true → (∀ i : Nat, i < a.size → a[i]! < n)
do
  return false

#derive_tester_for prog

-- PROOF
prove_correct prog by
  velvet_vcgen [prog] with finish

#print axioms prog.spec

end RLT.Case
