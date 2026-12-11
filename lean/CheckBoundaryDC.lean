import TSPred.BoundaryDC
open TSPred.BoundaryDC

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected decoded boundary windows"
  let mut n:=0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some [a,b,c,d,lo,hi,l,r,orig,actual]:=(line.splitOn " ").mapM String.toInt?
      | throw <| IO.userError "invalid fields"
    let x:=displacement lo hi a l
    let y:=displacement lo hi b l
    let z:=displacement lo hi c r
    let t:=displacement lo hi d r
    unless orig==jump a b c d && actual==jump (a+x) (b+y) (c+z) (d+t) &&
     2*actual.natAbs≤(orig+6*y-2*x).natAbs+(orig-6*z+2*t).natAbs do throw <| IO.userError s!"edge {n} disagrees"
    n:=n+1
  if n==0 then throw <| IO.userError "no eligible edge"
  IO.println s!"verified_native_edges={n}"
