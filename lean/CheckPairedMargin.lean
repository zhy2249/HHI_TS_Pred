import TSPred.PairedMargin
open TSPred.PairedMargin
def main (args : List String) : IO Unit := do
  let [p]:=args | throw <| IO.userError "expected paired sign margins"
  let mut n:=0
  for l in (← IO.FS.readFile p).splitOn "\n" do
    if l.isEmpty then continue
    let some all:=(l.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad paired trace"
    let [a,b,m,g,l1,q,s,t,u,v]:=all.take 10 | throw <| IO.userError "truncated paired row"
    let ds:=all.drop 10
    unless a≥0 && a≤b && m==ds.length && g==ds.sum && g==b-a && l1==(ds.map Int.natAbs).sum &&
      q==power ds && g*g≤m*q && s==TSPred.SignMargin.conf a.toNat b.toNat && t==scaled a.toNat b.toNat m.toNat &&
      u==paired g.toNat q.toNat && v==t/4+4*(u/4) do throw <| IO.userError s!"paired sign statistic mismatch {n}"
    n:=n+1
  if n==0 then throw <| IO.userError "empty paired scope"
  IO.println s!"paired_native_score_vectors={n}"
