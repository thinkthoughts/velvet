import Velvet
import Velvet.Examples.Loops

/-! S2: the upstream `isGreaterInlineAnnotations`, imported and run as published. -/

open Velvet.Testing

#derive_tester_for isGreaterInlineAnnotations

namespace RLT.Case

abbrev prog := @isGreaterInlineAnnotations
def prog.check := @isGreaterInlineAnnotations.check

end RLT.Case
