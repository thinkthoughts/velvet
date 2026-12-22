
def main : IO Unit := do
  let stdin ← IO.getStdin
  let stdout ← IO.getStdout
  for line in (← stdin.readToEnd).splitOn "\n" do
    if line.isEmpty then continue
    let [n, xs] := line.splitOn ";" | throw (IO.userError s!"bad case {line}")
    let a := if xs.isEmpty then #[] else ((xs.splitOn ",").map String.toInt!).toArray
    let r := match RLT.Case.prog n.toInt! a with
      | some b => s!"some {b}"
      | none => "none"
    let v := match RLT.Case.prog.check n.toInt! a with
      | .pass => "pass" | .fail => "fail" | .discard => "discard"
    stdout.putStrLn s!"{line}\t{r}\t{v}"
