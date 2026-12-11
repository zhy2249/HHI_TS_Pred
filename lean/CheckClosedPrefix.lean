import TSPred.ClosedPrefix
open TSPred.ClosedPrefix
def main (args : List String) : IO Unit := do
  let [p]:=args | throw <| IO.userError "expected closed original NALs"
  let lines:=(← IO.FS.readFile p).splitOn "\n" |>.filter (!·.isEmpty)
  let first::tail:=lines | throw <| IO.userError "empty native stream"
  let some [frames,lead,cut,count]:=(first.splitOn " ").mapM String.toNat? | throw <| IO.userError "wrong boundary"
  let mut tokens:List (Bool×Nat):=[]
  for line in tail do
    let some [flag,size]:=(line.splitOn " ").mapM String.toNat? | throw <| IO.userError "bad NAL"
    if flag>1 || size==0 then throw <| IO.userError "bad NAL domain"
    tokens:=(flag==1,size)::tokens
  let some found:=takeClosed Prod.fst frames tokens.reverse | throw <| IO.userError "unclosed input"
  unless found.length==count && lead+(found.map Prod.snd).sum==cut && (found.filter Prod.fst).length==frames do
    throw <| IO.userError "native byte boundary differs"
  IO.println s!"closed_picture_hashes={frames} native_bytes={cut} NALs={count}"
