import Velvet
import Velvet.Examples.Loops

/-! S1: the upstream `isGreaterWithInvariants`, imported and run as published. -/

open Velvet.Testing

#derive_tester_for isGreaterWithInvariants

namespace RLT.Case

abbrev prog := @isGreaterWithInvariants
def prog.check := @isGreaterWithInvariants.check

end RLT.Case
