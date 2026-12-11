import TSPred.ReferenceTarget
def main (args : List String) : IO Unit := do
  let [f]:=args | throw <| IO.userError "expected two native source objectives"
  let mut count:=0
  for ln in (← IO.FS.readFile f).splitOn "\n" do
    if ln.isEmpty then continue
    let some [r,o,filtered,cross,n,d,g,pick,actual]:=(ln.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad native metrics"
    let base:=decide (r*n+32768*d*o<0)
    let ftest:=decide (r*n+32768*d*filtered<0)
    let robust:=base && filtered≤0
    let pareto:=base && r≤0 && o≤0
    let code : Nat:=base.toNat+2*ftest.toNat+4*robust.toNat+8*pareto.toNat
    let decision:=if pick=1 then ftest else if pick=2 then robust else if pick=3 then pareto else if pick=4 then base && o≤0 else base
    unless n>0 && d>0 && 0≤pick && pick≤4 && filtered-o==cross && g==code && actual==decision.toNat do throw <| IO.userError s!"reference metric mismatch {count}"
    count:=count+1
  unless count>0 do throw <| IO.userError "no reference witnesses"
  IO.println s!"native_dual_source_choices={count}"
