import TSPred.PairedTerminalRD
open TSPred.PairedTerminalRD
def main (args : List String) : IO Unit := do
  let [f]:=args | throw <| IO.userError "expected encoder or fixed-history R/D comparisons"
  let mut count:=0
  for l in (← IO.FS.readFile f).splitOn "\n" do
    if l.isEmpty then continue
    let some [ra,rb,da,db,n,d,t]:=(l.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad RD pair"
    let a:Local:=⟨ra,da,false,false⟩
    let b:Local:=⟨rb,db,false,false⟩
    let v:=choose a b true 0 0 n d
    unless 0<n && 0<d && (t==0 || t==1) &&
       (objective b 0 0 n d < objective a 0 0 n d)==(t==1) &&
       objective v 0 0 n d == min (objective a 0 0 n d) (objective b 0 0 n d) do throw <| IO.userError s!"exact lambda mismatch {count}"
    count:=count+1
  if count==0 then throw <| IO.userError "empty R/D comparisons"
  IO.println s!"native_exact_RD_pairs={count}"
