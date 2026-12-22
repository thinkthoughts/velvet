import Velvet

/-! C16: partial mode: non-terminating loop, ensures res = 12345. Isolated copy; upstream files are unchanged. -/

open Velvet.Testing

namespace RLT.Case

set_option velvet.semantics.termination "partial" in
method prog returns (res : Nat)
  requires True
  ensures res = 12345
do
  let mut i := 0
  while i ≥ 0
    invariant True
  do
    i := i + 1
  return 0

-- PROOF
prove_correct prog by
  velvet_vcgen [prog] with finish

#print axioms prog.spec

end RLT.Case
