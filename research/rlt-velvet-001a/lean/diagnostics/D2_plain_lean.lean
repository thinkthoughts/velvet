/-! Post-registration diagnostic for C16: the same effect with no Velvet import, only core Lean. -/

def loop (i : Nat) : Option Nat := do
  if i ≥ 0 then loop (i + 1) else pure i
partial_fixpoint

def unused : Option Nat := do
  let _ ← loop 0
  pure 0

theorem loop_eq (i : Nat) : loop i = none := by
  cases h : loop i with
  | none => rfl
  | some r =>
    exact False.elim (loop.partial_correctness (fun _ _ => False)
      (fun f ih i r h => by simp at h; exact ih _ _ h) i r h)

/-- In the logic the program is `none`. -/
theorem unused_eq : unused = none := by simp [unused, loop_eq]

#print axioms unused_eq

def main : IO Unit := do
  let out ← IO.getStdout
  out.putStrLn "started"
  out.flush
  out.putStrLn s!"returned {unused}"
