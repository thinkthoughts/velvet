
def main : IO Unit := do
  let stdout ← IO.getStdout
  stdout.putStrLn "started"
  stdout.flush
  stdout.putStrLn s!"returned {RLT.Case.prog}"
