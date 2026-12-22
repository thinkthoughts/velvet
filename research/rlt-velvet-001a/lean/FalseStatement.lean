import Velvet.Examples.StateT

open Velvet.Examples.StateT

namespace RLT.Velvet001A

/-- H3: false on purpose. Same script as S4, with the final state off by one. -/
theorem H3 (x s : Nat) : (incrementBy x).run s = (⟨⟩, s + x + 1) := by
  have hw := (incrementBy.spec x s).le_wp s
  simp only [Named.mk, Lean.Order.ofProp_prop_eq] at hw
  have hw := hw (by trivial)
  rw [Std.WP.StateT.wp_apply_eq] at hw
  have h : ((incrementBy x).run s).2 = s + x + 1 := hw
  exact Prod.ext rfl h

end RLT.Velvet001A
