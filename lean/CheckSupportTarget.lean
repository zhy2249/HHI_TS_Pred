import TSPred.SupportTarget
open TSPred.SupportTransition TSPred.SupportTarget

def main (args : List String) : IO Unit := do
  let [file] := args | throw <| IO.userError "expected charged CTU-final targets"
  let mut events := 0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some row := (line.splitOn " ").mapM String.toInt? | throw <| IO.userError "invalid target witness"
    let [z,a,b,o,next,tr,markovWin,avgWin,count] := row | throw <| IO.userError "malformed reference tuple"
    let n:=z+a+b+o
    unless [z,a,b,o,next].all (fun x=>0≤x) && next≤n && 0<n && n≤1024 && count>0 do throw <| IO.userError "unsupported count"
    let c : Counts := ⟨z.toNat,a.toNat,b.toNat,o.toNat⟩
    let d:=denominator c
    let original:=brier n next (pooled c) d
    unless direction c==tr && sgn (original-brier n next (predicted c) d)==markovWin &&
      sgn (original-brier n next (average c) d)==avgWin do throw <| IO.userError "actual target Brier comparison differs"
    events:=events+count.toNat
  IO.println s!"verified_true_CTU_targets={events}"
