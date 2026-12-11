import TSPred.SparseDC
open TSPred.SparseDC TSPred.AmplitudeCentroid

def pixelPairs : List Int → Option (List (Int×Int))
  | [] => some []
  | x::o::xs => (pixelPairs xs).map ((x,o)::·)
  | _ => none

def cost (xs : List (Int×Int)) (lo hi d : Int) :=
  (xs.map fun (x,o) => delta o x (clamp lo hi (x+d))).sum

def optimum (xs : List (Int×Int)) (l lo hi : Int) (unit : Bool) : Int×Int := Id.run do
  let maxErr:=(xs.map (fun (x,o) => (x-o).natAbs)).foldl max 1
  let mut win:=(0,(0:Int),(-10^30:Int))
  for m0 in [:if unit then 1 else maxErr] do
    for s in [(-1:Int),1] do
      let m:=m0+1
      let d:=s*(m:Int)
      let change:=cost xs lo hi d
      let gain:= -65536*change-l*(amplitudeBits m : Int)
      if gain>win.2.2 then win:=(d,change,gain)
  return (win.1,win.2.1)

def dynamic (l : Int) (rewards : Array Int) : Int×List Nat := Id.run do
  let mut score : Array Int := #[0]
  let mut prev : Array Nat := #[0]
  let mut last:=0
  for n in [:rewards.size] do
    let i:=n+1
    let mut j0:=0
    let mut peak:=score[0]!-l*(linkBits i : Int)
    for j in [1:i] do
      let gain:=score[j]!-l*(linkBits (i-j) : Int)
      if gain>peak then peak:=gain;j0:=j
    score:=score.push (peak+rewards[n]!)
    prev:=prev.push j0
    if score[i]!>score[last]! then last:=i
  let value:=score[last]!
  let mut used:=[]
  for _ in [:rewards.size] do
    if last==0 then break
    used:=last::used
    last:=prev[last]!
  return (value,used)

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected real offset and path witnesses"
  let mut blocks:=0
  let mut paths:=0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let words:=line.splitOn " "
    let some v:=words.tail!.mapM String.toInt? | throw <| IO.userError "invalid fields"
    match words.head!,v with
    | "D",lo::hi::l::ud::fd::us::fs::n::rest =>
      let some pairs:=pixelPairs rest | throw <| IO.userError "incomplete block"
      unless pairs.length==n.toNat && optimum pairs l lo hi true==(ud,us) && optimum pairs l lo hi false==(fd,fs) do
        throw <| IO.userError s!"signed offset disagrees at block {blocks}"
      blocks:=blocks+1
    | "P",l::n::s::count::rest =>
      let sel:=(rest.take count.toNat).map Int.toNat
      let rewards:=(rest.drop count.toNat).toArray
      unless rewards.size==n.toNat && dynamic l rewards==(s,sel) do throw <| IO.userError "path maximum differs"
      paths:=paths+1
    | _,_ => throw <| IO.userError "unknown witness"
  unless blocks>0 && paths>0 do throw <| IO.userError "empty witness classes"
  IO.println s!"exhaustive_native_blocks={blocks} complete_predecessor_paths={paths}"
