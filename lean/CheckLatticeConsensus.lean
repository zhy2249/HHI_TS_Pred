import TSPred.LatticeConsensus
open TSPred.LatticeConsensus TSPred.AmplitudeCentroid
def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected real lattice observations"
  let mut n:=0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some [l,r,u,d,x,o,lo,hi,a,b,target,support,k,y,dd]:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad row"
    let left:=axis l.toNat r.toNat
    let up:=axis u.toNat d.toNat
    unless (left.map (Int.ofNat ·)).getD (-1) == a do throw <| IO.userError "horizontal mismatch"
    unless (up.map (Int.ofNat ·)).getD (-1) == b && consensus left up == some (target.toNat,support.toNat) &&
      o%4==0 && derived lo hi x target k==y && delta o x y==dd do throw <| IO.userError s!"native lattice witness {n}"
    n:=n+1
  if n==0 then throw <| IO.userError "empty"
  IO.println s!"verified_lattice_sites={n}"
