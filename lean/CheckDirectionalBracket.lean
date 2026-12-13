import TSPred.BracketBudget
open TSPred.DirectionalBracket
open TSPred.BracketOdds (Mass tilt)

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "need bracket witness"
  let mut prices : Array (Nat×Nat) := #[]
  let mut table : Array Nat := #[]
  let mut masses : Array Mass := #[]
  let mut spatial : Mass := ⟨0,0⟩
  let mut pictures:=Array.replicate 130 (0:Int)
  let mut layers:=Array.replicate 24 (0:Int)
  let mut initial:Int:=0
  let mut n:=0
  let mut pCost:Int:=0
  let mut lCost:Int:=0
  let mut skipCost:Int:=0
  let input ← IO.FS.Handle.mk file .read
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some v:=(line.trimAscii.toString.splitOn " ").mapM String.toInt?
      | throw <| IO.userError "parse"
    match v with
    | [0,l,r] => prices:=prices.push (l.toNat,r.toNat)
    | [1,a,b] => masses:=masses.push ⟨a.toNat,b.toNat⟩
    | [2,a,b] => spatial:=⟨a.toNat,b.toNat⟩
    | [6,prior] =>
      unless prior=TSPred.BracketBudget.initial && n=0 do throw <| IO.userError "invalid prior"
      initial:=prior
    | [3] =>
      pictures:=Array.replicate 130 0
      layers:=Array.replicate 24 initial
    | [4,poc,tid,g,off,j,y,a,b,c,p,l,ps,ls] =>
      unless 0≤poc && poc≤64 && 0≤tid && tid≤5 && g≥0 && g≤7 && off.natAbs≤2 && j≥0 && j<512 &&
          (y=0 || y=1) && masses.size=7 && prices.size=512 && table.size=128 do throw <| IO.userError "range"
      let bracket:=if g=7 then j.toNat else tilt masses[g.toNat]! j.toNat
      let edge (z : Nat) := if off=0 then z else if off>0 then tilt spatial z
        else tilt ⟨spatial.down,spatial.up⟩ z
      let e : Pair := ⟨edge j.toNat,edge bracket⟩
      unless a=bracket && b=e.b && c=e.q do throw <| IO.userError "expert mismatch"
      let (i,sign):=key false poc.toNat tid.toNat e
      let (k,positive):=key true poc.toNat tid.toNat e
      let ip:=2*i.1+sign.toNat
      let il:=2*(k.1*6+k.2)+positive.toNat
      unless ip<pictures.size && il<layers.size && ps=pictures[ip]! && ls=layers[il]! do
        throw <| IO.userError "state"
      let price (z : Nat) := if y=0 then prices[z]!.1 else prices[z]!.2
      let x:=TSPred.CausalGate.forecast (fun i=>table[i]!) ps e.b e.q
      let z:=TSPred.CausalGate.forecast (fun i=>table[i]!) ls e.b e.q
      unless x=p && z=l && x<512 && z<512 do throw <| IO.userError "row"
      let advance (score : Int) := TSPred.CausalGate.advance score (price e.b) (price e.q)
      pictures:=pictures.set! ip (advance ps)
      layers:=layers.set! il (advance ls)
      pCost:=pCost+price x-price e.q
      lCost:=lCost+price z-price e.q
      skipCost:=skipCost+price e.b-price e.q
      n:=n+1
    | 5::items => table:=(items.map Int.toNat).toArray
    | _ => throw <| IO.userError "fields"
  IO.println s!"events={n} bypass={skipCost} picture={pCost} layer={lCost}"
