import TSPred.QuantCentroid
open TSPred.QuantCentroid TSPred.AmplitudeCentroid

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected native inverse witnesses"
  let mut levels:=0
  let mut recon:=0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let f:=line.splitOn " "
    let some v:=f.tail!.mapM String.toInt? | throw <| IO.userError "bad fields"
    match f.head!,v with
    | "Z",[z,q,k,out] =>
      unless tilted (-32768) 32767 z q k==out do throw <| IO.userError "level mismatch"
      levels:=levels+1
    | "V",[p,a,b,lo,hi,x,y,before,after,o,dd] =>
      unless clamp lo hi (p+a)==x && clamp lo hi (p+b)==y && delta o before after==dd do throw <| IO.userError "pixel mismatch"
      recon:=recon+1
    | _,_ => throw <| IO.userError "unknown state"
  unless levels>0 && recon>0 do throw <| IO.userError "empty reconstruction witnesses"
  IO.println s!"native_signed_levels={levels} reconstructed_pixels={recon}"
