import Velvet

/-! C13: explicit Option stack with the `signals` clause omitted. Isolated copy; upstream files are unchanged. -/

open Velvet.Testing

namespace RLT.Case

method prog (n : Nat) returns (res : Nat) in StateT Nat Option
  requires (s : Nat) => True
  ensures (s : Nat) => res = n ∧ s = n
do
  set 0
  let mut i := 0
  while i < n
    invariant state_tracks : (fun s : Nat => s = i ∧ i ≤ n)
    decreasing by_remaining : n - i
    done_with state_done : (fun s : Nat => i = n ∧ s = n)
  do
    i := i + 1
    set i
  return i

end RLT.Case
