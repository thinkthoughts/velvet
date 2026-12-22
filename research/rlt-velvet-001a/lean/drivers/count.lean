
def main : IO Unit := do
  let stdin ← IO.getStdin
  let stdout ← IO.getStdout
  for line in (← stdin.readToEnd).splitOn "\n" do
    if line.isEmpty then continue
    let [n, s] := line.splitOn ";" | throw (IO.userError s!"bad case {line}")
    let r := match (RLT.Case.prog n.toNat!).run s.toNat! with
      | some (res, s') => s!"some {res} {s'}"
      | none => "none"
    let v := match RLT.Case.prog.check n.toNat! s.toNat! with
      | .pass => "pass" | .fail => "fail" | .discard => "discard"
    stdout.putStrLn s!"{line}\t{r}\t{v}"
