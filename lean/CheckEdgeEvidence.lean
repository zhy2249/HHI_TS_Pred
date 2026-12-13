import TSPred.EdgeEvidence
open TSPred.BracketOdds TSPred.EdgeEvidence

def border (v : Nat) : Border :=
  if v=4 then .absent else .samples (v%2==1) (v≥2)

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "need paired stream"
  let mut levels : Array Mass := #[]
  let mut actual := Array.replicate 3 seed
  let mut seen := 0
  let mut training := false
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some fields := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "record"
    match fields with
    | [0,u,d] =>
      unless u>0 && d>0 && u<2^40 && d<2^40 do throw <| IO.userError "mass"
      levels := levels.push ⟨u,d⟩
    | [1,fit,l,t,k,j,b,near,both,far] =>
      unless levels.size=3 && l≤4 && t≤4 && k≤possible (border l)+possible (border t) &&
          b<2 && j<512 && fit<2 do throw <| IO.userError "event shape"
      let d := evidence (border l) (border t) k
      let z := innovation (border l) (border t) k
      let deltas := #[d-z,d,z]
      let rows := #[near,both,far]
      for s in [:3] do
        unless corrected levels[s]! deltas[s]! j = rows[s]! do throw <| IO.userError "tilt"
        if fit=1 then
          training := true
          actual := actual.set! s (accumulate actual[s]! deltas[s]! j (b==1))
      seen := seen+1
    | _ => throw <| IO.userError "length"
  unless seen>0 do throw <| IO.userError "empty"
  if training then
    for s in [:3] do
      unless actual[s]!.up=levels[s]!.up && actual[s]!.down=levels[s]!.down do
        throw <| IO.userError "fit"
  IO.println s!"events={seen} alternatives={3*seen}"
