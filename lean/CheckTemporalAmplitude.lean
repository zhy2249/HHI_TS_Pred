import TSPred.TemporalAmplitude
open TSPred.TemporalAmplitude

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected temporal magnitude witnesses"
  let mut decoded := 0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some row := (line.splitOn " ").mapM String.toInt? | throw <| IO.userError "invalid integer witness"
    let [z,u,v,k,old,x,y,w,h,step,x0,y0,x1,y1] := row.take 14 | throw <| IO.userError "short observation"
    let coeffs := row.drop 14
    unless (row.take 14).all (·≥0) && step>0 && k==median z.toNat u.toNat v.toNat &&
           old==peak coeffs && x0==grid x.toNat step.toNat && y0==grid y.toNat step.toNat &&
           x1==grid (x+w).toNat step.toNat && y1==grid (y+h).toNat step.toNat &&
           z+u+v==(x1-x0)*(y1-y0) do throw <| IO.userError s!"inconsistent native state {decoded}"
    decoded := decoded+1
  if decoded==0 then throw <| IO.userError "no causal previous frame"
  IO.println s!"temporal_amplitude_witnesses={decoded}"
