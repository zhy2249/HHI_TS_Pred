import TSPred.PictureSelector
open TSPred.PictureSelector
def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected real slice headers"
  let mut n:=0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some [h,last,drop,b,nativeSize,bytes79,word,post,lenA,lenB,chosenBit]:=(line.splitOn " ").mapM String.toNat? |
      throw <| IO.userError "incorrect header fields"
    unless drop<8 && b≤1 && last%2^drop==0 && last/2^drop%2==1 && nativeSize==alignedBytes h &&
      bytes79==alignedBytes (h+1) && word==marker (last/2^(drop+1)) (b==1) post &&
      chosenBit==(if fast lenA lenB then 1 else 0) do throw <| IO.userError s!"wrong actual slice header {n}"
    n:=n+1
  if n==0 then throw <| IO.userError "no actual selectors"
  IO.println s!"paid_slice_headers={n}"
