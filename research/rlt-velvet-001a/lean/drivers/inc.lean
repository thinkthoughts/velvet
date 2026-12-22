
def main : IO Unit := do
  let stdin ← IO.getStdin
  let stdout ← IO.getStdout
  for line in (← stdin.readToEnd).splitOn "\n" do
    if line.isEmpty then continue
    let [x, s0, s] := line.splitOn ";" | throw (IO.userError s!"bad case {line}")
    let ((), s') := (RLT.Case.prog x.toNat!).run s.toNat!
    let v := match RLT.Case.prog.check x.toNat! s0.toNat! s.toNat! with
      | .pass => "pass" | .fail => "fail" | .discard => "discard"
    stdout.putStrLn s!"{line}\t{s'}\t{v}"
