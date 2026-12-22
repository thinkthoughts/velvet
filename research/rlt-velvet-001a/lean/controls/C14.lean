import Velvet

/-! C14: program that fails for n >= 3 with `signals True`. Isolated copy; upstream files are unchanged. -/

open Velvet.Testing

namespace RLT.Case

method prog (n : Nat) returns (res : Nat) in StateT Nat Option
  requires (s : Nat) => True
  signals True
  ensures (s : Nat) => res = n ∧ s = n
do
  set 0
  if n ≥ 3 then
    throw ()
  let mut i := 0
  while i < n
    invariant state_tracks : (fun s : Nat => s = i ∧ i ≤ n)
    decreasing by_remaining : n - i
    done_with state_done : (fun s : Nat => i = n ∧ s = n)
  do
    i := i + 1
    set i
  return i

#derive_tester_for prog

-- PROOF
prove_correct prog by
  velvet_vcgen [prog] with finish

#print axioms prog.spec

end RLT.Case
