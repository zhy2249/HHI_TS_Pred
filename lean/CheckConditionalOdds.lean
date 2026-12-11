import TSPred.ConditionalOdds
open TSPred.ConditionalOdds TSPred.NativePartition

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected native odds witnesses"
  let mut count := 0
  for l in (← IO.FS.readFile path).splitOn "\n" do
    if l.isEmpty then continue
    let some [fast,slow,w,p,_,r,lp,b,width,j,t,d,out] := (l.splitOn " ").mapM String.toInt?
      | throw <| IO.userError "invalid native odds row"
    let m : Model := ⟨0,0,fast.toNat,slow.toNat,0,w.toNat,0,0⟩
    let q:=raw m
    unless fast≥0 && fast<32768 && slow≥0 && slow<32768 && w≥0 && p==q &&
      j==index m && t==trend m.u0 m.u1 && lp==lps q r.toNat &&
      (b==0 || b==1) && width==(if b==q/16384 then r-lp else lp) &&
      d≥ -64 && d≤64 && out==adjust q d do throw <| IO.userError s!"native odds mismatch at {count}"
    count := count+1
  if count==0 then throw <| IO.userError "empty odds trace"
  IO.println s!"native_odds_rows={count}"
