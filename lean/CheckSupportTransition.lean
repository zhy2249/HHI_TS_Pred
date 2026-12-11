import TSPred.SupportTransition
open TSPred.SupportTransition

def main (args : List String) : IO Unit := do
  let [file] := args | throw <| IO.userError "expected actual two-picture support counts"
  let mut events := 0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some row := (line.splitOn " ").mapM String.toInt? | throw <| IO.userError "invalid support transition witness"
    let [z,a,b,o,n,first,older,observed,count] := row | throw <| IO.userError "malformed support counts"
    unless [z,a,b,o].all (fun x=>0≤x) && n>0 && n≤1024 && n==z+a+b+o && count>0 do throw <| IO.userError "uncovered site domain"
    let c : Counts := ⟨z.toNat,a.toNat,b.toNat,o.toNat⟩
    unless now1 c==first && past1 c==older && direction c==observed &&
      sgn (predicted c-pooled c)==observed do throw <| IO.userError "native integer direction disagrees with posterior margins"
    events := events+count.toNat
  IO.println s!"two_reference_native_gate_events={events}"
