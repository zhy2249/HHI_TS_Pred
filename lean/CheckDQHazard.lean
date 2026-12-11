import TSPred.DQHazard
import TSPred.LastMagnitude
open TSPred.DQHazard TSPred.LastMagnitude
def main (args:List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected state-conditioned bins"
  let mut n:=0
  for l in (← IO.FS.readFile file).splitOn "\n" do
    if l.isEmpty then continue
    let some [raw,st,k,r,q,w,m,b,after]:=(l.splitOn " ").mapM String.toNat? | throw <| IO.userError "bad row"
    unless raw<32768 && st<8 && k>0 && k≤7 && root raw==r && q==(if k==1 then predict raw st else raw) &&
      forecast w raw q==m && b<2 && after==(if k==1 then posterior w raw q (b==1) else w) do throw <| IO.userError s!"DQ hazard mismatch {n}"
    n:=n+1
  if n==0 then throw <| IO.userError "empty native inputs"
  IO.println s!"verified_native_hazards={n}"
