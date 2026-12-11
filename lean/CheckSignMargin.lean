import TSPred.SignMargin
open TSPred.SignMargin

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "expected observed margin pairs"
  let mut count:=0
  for l in (← IO.FS.readFile path).splitOn "\n" do
    if l.isEmpty then continue
    let some [first,n,lo,hi,a,b,g,p,bit,price]:=(l.splitOn " ").mapM String.toNat? | throw <| IO.userError "bad cost word"
    unless 2≤n && n≤256 && first+n≤256 && lo%256≥first && lo%256<first+n/2 && hi%256≥first+n/2 && hi%256<first+n &&
      a==lo/256 && b==hi/256 && g==conf a b && p<32768 && bit<2 && 0<price do throw <| IO.userError s!"sign margin mismatch {count}"
    count:=count+1
  unless count>0 do throw <| IO.userError "empty margin stream"
  IO.println s!"native_sign_margins={count}"
