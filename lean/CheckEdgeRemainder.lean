import TSPred.EdgeRemainder
open TSPred.EdgeRemainder TSPred.PrefixInnovation

def edge (h mask s : Int) : IO Int := do
  unless 1≤h && h≤32 && -1≤mask && mask≤3 && 0≤s && s≤h do
    throw <| IO.userError "invalid extent"
  if mask<0 then
    unless s=0 do throw <| IO.userError "absent side"
    return 0
  let e:=mask%2+mask/2
  unless (if h=1 then e=2*s else e≤s && s≤e+h-2) do throw <| IO.userError "endpoint"
  return signal h s e

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "need edge data"
  let mut prices : Array (Int × Int) := #[]
  let mut k : Int:=0
  let mut u : Int:=0
  let mut v : Int:=0
  let mut n:=0
  let mut delta : Int:=0
  let mut train:=false
  let input ← IO.FS.Handle.mk file .read
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some a:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match a with
    | [0,x,y] => prices:=prices.push (x,y)
    | [1,slope] => k:=slope
    | [2,label] => train:=label=1
    | [3,w,h,l,t,ls,ts,z,j,b,q] =>
      let s:=(← edge h l ls)+(← edge w t ts)
      unless 0≤j && j<512 && k.natAbs≤1073741824 && s.natAbs≤1024 && s=z && (b=0 || b=1) &&
          target ⟨1,s⟩ j k=q && 0≤q && q<512 && prices.size=512 do
        throw <| IO.userError s!"row at {n}"
      if train then
        u:=u+cov ⟨1,s⟩ ⟨j,b=1⟩
        v:=v+norm ⟨1,s⟩ j
      let price (row : Int) := if b=1 then prices[row.toNat]!.2 else prices[row.toNat]!.1
      delta:=delta+price q-price j
      n:=n+1
    | _ => throw <| IO.userError "shape"
  unless v>0 && v*(2*k-1)≤2*M*u && 2*M*u≤v*(2*k+1) do throw <| IO.userError "fit"
  IO.println s!"events={n} u={u} v={v} k={k} delta_q15={delta}"
