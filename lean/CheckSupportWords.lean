import TSPred.SupportWords
open TSPred.SupportWords
def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected native row masks"
  let mut n:=0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some row:=(line.splitOn " ").mapM String.toNat? | throw <| IO.userError "invalid support mask"
    let [lo,hi,w,m,ones]:=row | throw <| IO.userError "incomplete support mask"
    unless lo≤hi && hi≤64 && w<2^64 && m==rangeMask lo hi &&
      ones==((List.range 64).filter fun i=>w.testBit i && decide (lo≤i ∧ i<hi)).length do
      throw <| IO.userError "wrong C++ support mask or population count"
    n:=n+1
  if n==0 then throw <| IO.userError "no native support words"
  IO.println s!"native_masked_words={n}"
