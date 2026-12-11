import TSPred.RiceHead
open TSPred.RiceHead

def realLength (k dyn r : Nat) :=
  if r/2^k<5 then nativeLen k r else
  let t:=min (32-dyn-5) (r/2^k-5+1).log2
  5+t+if t=32-dyn-5 then dyn else t+k+1

def main (args : List String) : IO Unit := do
  let [file] := args | throw <| IO.userError "expected Rice samples"
  let mut n:=0
  for l in (← IO.FS.readFile file).splitOn "\n" do
    if l.isEmpty then continue
    let some [kind,k,dyn,r,h,t,len,pos,x] := (l.splitOn " ").mapM String.toNat? | throw <| IO.userError "bad Rice sample"
    unless k≤15 && dyn≥8 && dyn≤26 && h==min (heads k) (head k r) && t==low k r && len==realLength k dyn r &&
      (h==heads k || join k h t==r) && pos==(if kind==2 then 2 else 1)*2^k &&
      (if kind==1 || kind==2 then unzero pos r==x && zeroRank pos x==r else x==r) do
      throw <| IO.userError s!"native Rice mismatch at {n}"
    n:=n+1
  if n==0 then throw <| IO.userError "empty Rice samples"
  IO.println s!"native_rice_states={n}"
