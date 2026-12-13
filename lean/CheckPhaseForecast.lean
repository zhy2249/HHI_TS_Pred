import TSPred.PhaseForecast
open TSPred.PhaseForecast

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "need phase ledger"
  let mut forecasts:=0
  let mut splits:=0
  let mut verified:=0
  let mut residual:Rat:=0
  let mut n : Int:=0
  let mut m : Int:=0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some v:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "row"
    match v with
    | [0,i,b,u,p,r] =>
      unless p=phase i b u && r=repeatGop i b u do throw <| IO.userError "phase roles"
      forecasts:=forecasts+1
    | [1,a,b,d,e,x,y,z,w] =>
      unless 0≤a && 0≤b && (a>0 || d=0) && (b>0 || e=0) && y>0 && w>0 do
        throw <| IO.userError "empty group"
      let cov:Rat:=(x:Rat)/y
      let resp:Rat:=(z:Rat)/w
      unless cov=coverage a b d e && resp=response a b d e && cov+resp=(d:Rat)-e do
        throw <| IO.userError "exposure identity"
      residual:=residual+cov+resp
      n:=n+d
      m:=m+e
      splits:=splits+1
    | [2,a,b,d,e,h,g,renorm,flush,esc,total,cross] =>
      unless a>0 && b>0 && m=e && n=d && total=renorm+h+flush+esc do
        throw <| IO.userError "packet totals"
      let paid:=32768*total
      let pred:=e+32768*g
      unless cross=paid*b-pred*a && cross=(d-e)*b+
             (32768*renorm-d+32768*(h-g+flush+esc))*b-pred*(a-b) && residual=(d:Rat)-e do
        throw <| IO.userError "signed forecast residual"
      residual:=0
      n:=0
      m:=0
      verified:=verified+1
    | _ => throw <| IO.userError "bad record"
  unless n=0 && m=0 && forecasts>0 do throw <| IO.userError "incomplete ledger"
  IO.println s!"forecasts={forecasts} splits={splits} verified={verified}"
