import TSPred.ComplementOdds
open TSPred.BracketOdds TSPred.ComplementOdds

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "observed complement counts expected"
  let mut models : Array Mass := #[]
  let mut actual := Array.replicate 2 seed
  let mut events := 0
  let mut fitSeen := false
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some xs := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "record"
    match xs with
    | [0,a,b] =>
      unless 0<a && 0<b && a<2^40 && b<2^40 do throw <| IO.userError "mass"
      models := models.push ⟨a,b⟩
    | [1,f,j,z,o,q,learn] =>
      unless f<2 && j<512 && q≤j && models.size=2 && q=tilt (fit models[f]!) j do
        throw <| IO.userError "invalid projected row"
      if learn=1 then
        fitSeen := true
        let m := actual[f]!
        actual := actual.set! f ⟨m.up+o*(1023-2*j),m.down+z*(2*j+1)⟩
      events := events+z+o
    | _ => throw <| IO.userError "bad record"
  if fitSeen then
    for f in [:2] do
      unless models[f]!.up=actual[f]!.up && models[f]!.down=actual[f]!.down do
        throw <| IO.userError "mass does not match the observed counts"
  IO.println s!"events={events}"
