import TSPred.ArithmeticCost
open TSPred.ArithmeticCost
def main (args : List String) : IO Unit := do
  let [t,e,p]:=args | throw <| IO.userError "expected native potential, range and file records"
  let some table:=(← IO.FS.readFile t).trimAscii.toString.splitOn " " |>.mapM String.toInt? | throw <| IO.userError "bad potential"
  unless table.length==513 do throw <| IO.userError "incomplete native width table"
  let f:=fun (r:Nat)=>table[r]!
  for i in [:513] do
    unless potential f i==f i do throw <| IO.userError s!"bad dyadic potential {i}"
  let mut checked:=0
  for line in (← IO.FS.readFile e).splitOn "\n" do
    if line.isEmpty then continue
    let some [_,r,w,k,post,_,lr,lw,la]:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad arithmetic sample"
    unless r≥64 && r≤510 && w>0 && w≤r && k≥0 && k≤8 && post==w*2^k.toNat && post≥64 && post≤510 &&
      f r.toNat==lr && f w.toNat==lw && f post.toNat==la && lr-lw==32768*k+lr-la do throw <| IO.userError "real native interval mismatch"
    checked:=checked+1
  let mut pics:=0
  for line in (← IO.FS.readFile p).splitOn "\n" do
    if line.isEmpty then continue
    let some vals:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad file account"
    let [delta,flush,escape,header,interval]:=vals.take 5 | throw <| IO.userError "short category record"
    let shift:=(vals.drop 5).sum
    unless vals.length==15 && delta==shift+flush+escape+header && interval==32768*shift do throw <| IO.userError "nonclosing real file"
    pics:=pics+1
  if checked==0 || pics==0 then throw <| IO.userError "empty arithmetic proof"
  IO.println s!"native_width_values=513 native_range_samples={checked} exact_picture_sums={pics}"
