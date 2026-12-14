import TSPred.CrossedTime
open TSPred.CrossedTime

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "paired timing data"
  let mut rows:=0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some [a,b,c,d,den,low,high,ok]:=(line.splitOn " ").mapM String.toNat? |
      throw <| IO.userError "expected four integers, unit scale, bounds and comparison"
    unless a>0 && b>0 && c>0 && d>0 && den>0 && low+1=high do throw <| IO.userError "range"
    let s:Pair:=⟨a,b,c,d⟩
    let below (u v : Nat):=decide (v*v*(s.a*s.d) < u*u*(s.b*s.c))
    unless !below low 100000000 && below high 100000000 && (below 101 100).toNat=ok do
      throw <| IO.userError "incorrect geometric ratio interval"
    rows:=rows+1
  unless rows=2 do throw <| IO.userError "expect CPU and elapsed"
  IO.println s!"metrics={rows}"
