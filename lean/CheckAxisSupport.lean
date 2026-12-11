import TSPred.AxisSupport
open TSPred.AxisSupport
def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected axis trace"
  let mut masks := #[empty,empty]
  let mut tags:=0
  let mut checks:=0
  let mut width:=0
  let mut height:=0
  for l in (← IO.FS.readFile path).splitOn "\n" do
    if l.isEmpty then continue
    let some v:=(l.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad trace"
    match v with
    | [0,_,c,ts,w,h] =>
      unless 0<w && w≤64 && 0<h && h≤64 && 0≤c && c≤2 && 0≤ts && ts≤1 do throw <| IO.userError "invalid TU"
      width:=w;height:=h;tags:=(if c==0 then 0 else 2)+4*ts;masks:=#[empty,empty]
    | [1,x,y,a] =>
      unless 0≤x && x<width && 0≤y && y<height && 0<a do throw <| IO.userError "invalid mark"
      masks:=masks.modify 0 (fun s => mark s x.toNat y.toNat)
      if a>1 then masks:=masks.modify 1 (fun s=>mark s x.toNat y.toNat)
    | [2,k,x,y,g,f,p,d,q,b] =>
      unless x≥0 && x<width && y≥0 && y<height && k≥0 && k<2 && f==tags+k && 0≤p && p<32768 &&
        g==cell masks[k.toNat]! x.toNat y.toNat && d≥ -64 && d≤64 &&
        q==TSPred.ConditionalOdds.adjust p.toNat d && b≥0 && b≤1 do
        throw <| IO.userError s!"axis mismatch at {checks}"
      checks:=checks+1
    | _ => throw <| IO.userError "unknown record"
  unless checks>0 do throw <| IO.userError "empty axis replay"
  IO.println s!"sequential_axis_bins={checks}"
