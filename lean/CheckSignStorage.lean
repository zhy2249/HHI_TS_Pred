import TSPred.SignStorage
open TSPred.SignStorage
def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected compact sign bytes"
  let mut packed:=0
  let mut sizes:=0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let tag::rest:=line.splitOn " " | throw <| IO.userError "invalid storage input"
    let some ns:=rest.mapM String.toNat? | throw <| IO.userError "expected nonnegative storage values"
    if tag=="P" then
      let [c,b,v,f,g]:=ns | throw <| IO.userError "short packed word"
      unless c<16 && b≤1 && v==pack (b==1) c && flag v==f && group v==g && f==b && g==c do
        throw <| IO.userError "compact word mismatch"
      packed:=packed+1
    else
      let [a,w,n]:=ns | throw <| IO.userError "short extent"
      unless tag=="L" && live a w==n do throw <| IO.userError "wrong copy length"
      sizes:=sizes+1
  unless packed==32 && sizes>0 do throw <| IO.userError "incomplete compact alphabet"
  IO.println s!"native_packed_alphabet={packed} native_copy_extents={sizes}"
