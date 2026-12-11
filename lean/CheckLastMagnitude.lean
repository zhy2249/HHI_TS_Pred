import TSPred.LastMagnitude
open TSPred.LastMagnitude TSPred.NativePartition

def model (v : Array Nat) (i : Nat) : Model :=
  ⟨v[i]!,v[i+1]!,v[i+2]!,v[i+3]!,v[i+4]!,v[i+5]!,v[i+6]!,v[i+7]!⟩

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected native last-amplitude witnesses"
  let mut n := 0
  let mut changed := 0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some xs := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "invalid fields"
    unless xs.length == 22 do throw <| IO.userError "incomplete predictor state"
    let v:=xs.toArray
    let bit:=v[4]! == 1
    let before:=model v 6
    unless v[4]! < 2 && raw before == v[2]! && forecast v[0]! v[1]! v[2]! == v[3]! &&
      posterior v[0]! v[1]! v[2]! bit == v[5]! && step before bit == model v 14 do
      throw <| IO.userError s!"posterior or native state mismatch at {n}"
    n:=n+1
    if v[3]! != v[1]! then changed:=changed+1
  unless n>0 do throw <| IO.userError "empty state sample"
  IO.println s!"posterior_and_native_states={n} changed={changed}"
