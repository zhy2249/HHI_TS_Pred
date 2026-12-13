import TSPred.WindowCharge
open TSPred.WindowCharge

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "charge ledger required"
  let mut pictures := 0
  let mut total : Int := 0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some e := (line.splitOn " ").mapM String.toInt? | throw <| IO.userError "integer charges"
    let [anchor,baseline,actual,fp1,i1,k1,a1,e1,h1,fp2,i2,k2,a2,e2,h2,fp3,i3,k3,a3,e3,h3] := e
      | throw <| IO.userError "expected anchor and all three deltas"
    let x : Charge := ⟨fp1,i1,k1,a1,e1,h1⟩
    let y : Charge := ⟨fp2,i2,k2,a2,e2,h2⟩
    let z : Charge := ⟨fp3,i3,k3,a3,e3,h3⟩
    let predicted := 32768*(baseline-anchor)+fp1+fp2+fp3
    unless predicted+residual x+residual y+residual z=32768*(actual-anchor) do
      throw <| IO.userError "integer cost chain did not close"
    total := total + actual-anchor
    pictures := pictures+1
  IO.println s!"pictures={pictures} total_bits={total}"
