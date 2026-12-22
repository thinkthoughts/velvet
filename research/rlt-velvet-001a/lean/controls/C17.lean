import Velvet

/-! C17: C16 in total mode without `decreasing`. Isolated copy; upstream files are unchanged. -/

open Velvet.Testing

namespace RLT.Case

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

end RLT.Case
