import TSPred.BorderMix
open TSPred.BorderMix
open TSPred.ForcedBreak (key parameter)
open TSPred.BracketOdds (Mass tilt)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "witness"
  let fp ← IO.FS.Handle.mk path .read
  let mut price : Array (Int × Int):=#[]
  let mut mant : Array Nat:=#[]
  let mut model : Mass:=⟨0,0⟩
  let mut bank:=Array.replicate 4 ({}:State)
  let mut table : Array (Nat × Nat):=#[]
  let mut n:=0
  let mut frames:=0
  let mut fees:=Array.replicate 4 (0:Int)
  repeat
    let line ← fp.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match t with
    | [0,a,b] =>
      unless a≥0 && b≥0 && price.size<512 do throw <| IO.userError "price"
      price:=price.push (a,b)
    | 1::values =>
      unless values.length=128 && mant.size=0 do throw <| IO.userError "mantissa"
      mant:=(values.map Int.toNat).toArray
    | [2,a,b] =>
      unless price.size=512 && model.up=0 && 0<a && a≤b do throw <| IO.userError "model"
      model:=⟨a.toNat,b.toNat⟩
    | [3,m,j,q,r] =>
      unless model.up>0 && 1≤m && m≤2 && 0≤j && j<512 && 512*(m-1)+j=table.size do
        throw <| IO.userError "map order"
      let z:=tilt (parameter model 2 m.toNat) j.toNat
      let v:=TSPred.BorderRegret.best (fun k=>price[k]!) j.toNat z
      unless z=q && v=r do throw <| IO.userError "different experts"
      table:=table.push (z,v)
    | [4] =>
      unless table.size=1024 && mant.size=128 do throw <| IO.userError "incomplete"
      bank:=Array.replicate 4 {}
      frames:=frames+1
    | 5::l::t::k::j::y::v =>
      unless frames>0 && -1≤l && l≤3 && -1≤t && t≤3 && 0<k && k≤2 && 0≤j && j<512 &&
         (y=0 || y=1) && v.length=8 do throw <| IO.userError "active token"
      let m:=((key l t k.toNat).getD (0,0)).2
      unless m≥1 && m≤2 do throw <| IO.userError "wrong subset"
      let (b,r):=table[512*(m-1)+j.toNat]!
      let fee (i : Nat):=if y=0 then price[i]!.1 else price[i]!.2
      for arm in [:4] do
        let a:=if arm<2 then j.toNat else r
        let split:=decide (arm%2=1)
        let s:=bank[arm]!
        let q:=forecast s split k.toNat (fun i=>mant[i]!) a b
        unless q<512 && get s split k.toNat=v[arm*2]! && q=v[arm*2+1]! do
          throw <| IO.userError s!"state diverged at {n}"
        bank:=bank.set! arm (step s split k.toNat (fee a).toNat (fee b).toNat)
        fees:=fees.set! arm (fees[arm]!+fee q-fee j.toNat)
      n:=n+1
    | _ => throw <| IO.userError "arity"
  unless n>0 do throw <| IO.userError "empty"
  IO.println (s!"pictures={frames} active={n} fees=" ++ String.intercalate " " (fees.toList.map toString))
