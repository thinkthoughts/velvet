import Velvet

/-! C09: incrementBy writes back the old state. Isolated copy; upstream files are unchanged. -/

open Velvet.Testing

namespace RLT.Case

method prog (x : Nat) returns (res : PUnit) in StateM Nat
  given (s₀ : Nat)
  requires (s : Nat) => s = s₀
  ensures (s : Nat) => s = s₀ + x
do
  let s ← get
  set s

#derive_tester_for prog

-- PROOF
prove_correct prog by
  velvet_vcgen [prog] with finish

#print axioms prog.spec

end RLT.Case
