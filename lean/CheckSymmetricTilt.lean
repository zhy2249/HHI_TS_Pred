import TSPred.SymmetricTilt
open TSPred.SymmetricTilt

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "missing tilt witness"
  let f ← IO.FS.Handle.mk path .read
  let mut price : Array (Int × Int) := #[]
  let mut model : Array Int := #[]
  let mut counts:=0
  let mut bins:=0
  let mut old:=Array.replicate 2 (0:Int)
  let mut new:=Array.replicate 2 (0:Int)
  repeat
    let line ← f.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match t with
    | [0,a,b] =>
      unless price.size<512 && model.size=0 do throw <| IO.userError "price"
      price:=price.push (a,b)
    | [1,i,d,s] =>
      unless price.size=512 && i=model.size && i<150 && -U≤d && d≤U && -2*U≤s && s≤2*U do
        throw <| IO.userError "delta range"
      let x:=(d.natAbs:Int)
      let mag:=(2*U*x+(2*U-x)/2)/(2*U-x)
      unless s=(if d<0 then -mag else mag) do throw <| IO.userError "incorrect scaled input"
      for j in [:512] do
        let q:=row j d
        unless q<512 && q=TSPred.JointBorder.row j s do throw <| IO.userError "row projection differs"
        bins:=bins+1
      model:=model.push d
    | [2,l,t,k,j,y,a,b] =>
      unless model.size=150 && -1≤l && l≤3 && -1≤t && t≤3 && 0≤k && k≤2 &&
        0≤j && j<512 && (y=0 || y=1) do throw <| IO.userError "invalid event"
      let i:=(25*k+5*(l+1)+(t+1)).toNat
      let fee (p : Nat):=if y=0 then price[p]!.1 else price[p]!.2
      for g in [:2] do
        let d:=model[75*g+i]!
        let q:=row j.toNat d
        unless q=#[a,b][g]! do throw <| IO.userError "tilt row"
        old:=old.set! g (old[g]!+fee (TSPred.JointBorder.row j.toNat d)-fee j.toNat)
        new:=new.set! g (new[g]!+fee q-fee j.toNat)
      counts:=counts+1
    | _ => throw <| IO.userError "arity"
  unless bins=76800 && counts>0 do throw <| IO.userError "missing data"
  IO.println s!"states={bins} events={counts} old={old[0]!},{old[1]!} new={new[0]!},{new[1]!}"
