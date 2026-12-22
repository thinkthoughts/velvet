import Velvet
import Velvet.Examples.StateT

/-! S3: the upstream `Velvet.Examples.StateT.countState`, imported and run as published. -/

open Velvet.Testing

#derive_tester_for Velvet.Examples.StateT.countState

namespace RLT.Case

abbrev prog := @Velvet.Examples.StateT.countState
def prog.check := @Velvet.Examples.StateT.countState.check

end RLT.Case
