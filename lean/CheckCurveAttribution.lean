import TSPred.CurveAttribution
open TSPred.CurveAttribution

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "curve inputs"
  let f ← IO.FS.Handle.mk path .read
  let mut points:=0
  let mut curves:=0
  let mut sets:=0
  let mut acc:=Array.replicate 16 (0:Int)
  repeat
    let line ← f.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match t with
    | [0,a,b,k,h,e,s,d,r,x,y] =>
      let z:Ledger:=⟨a,b,k,h,e,s⟩
      unless a+b=d && x>0 && y>0 && (terms z).sum=32768*r && y-x=r do
        throw <| IO.userError "packet equation"
      points:=points+1
    | 1::component::values =>
      unless component=curves%4 && values.length=20 do throw <| IO.userError "component"
      let v:=values.toArray
      let g : Cube:=fun i=>v[i]!
      unless share g 1 2 4 8=v[16]! && share g 2 1 4 8=v[17]! &&
             share g 4 1 2 8=v[18]! && share g 8 1 2 4=v[19]! && total g=12*(v[15]!-v[0]!) do
        throw <| IO.userError "nonlinear share"
      for i in [:16] do
        if component=3 then
          unless acc[i]! = v[i]! do throw <| IO.userError "component order"
          acc:=acc.set! i 0
        else
          acc:=acc.set! i (acc[i]!+(if component=0 then 6 else 1)*v[i]!)
      curves:=curves+1
    | [2,x,y,z,goal,need] =>
      unless x+y+z+need=goal do throw <| IO.userError "threshold"
      sets:=sets+1
    | _ => throw <| IO.userError "format"
  unless curves%4=0 && curves>0 && points>0 do throw <| IO.userError "coverage"
  IO.println s!"points={points} sequences={curves/4} thresholds={sets}"
