import Velvet
import Velvet.Examples.StateT

/-! S4: the upstream `Velvet.Examples.StateT.incrementBy`, imported and run as published. -/

open Velvet.Testing

#derive_tester_for Velvet.Examples.StateT.incrementBy

namespace RLT.Case

abbrev prog := @Velvet.Examples.StateT.incrementBy
def prog.check := @Velvet.Examples.StateT.incrementBy.check

end RLT.Case
