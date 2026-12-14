import TSPred.StrengthEnvelope
open TSPred.StrongNeighbour
open TSPred.StrengthEnvelope
open TSPred.ModeSelection (Fee)
open TSPred.BracketOdds (Mass tilt)

def addr (d g i z : Nat) := 168*d+12*g+2*i+z

def estimate (x : Array Nat) (d g z : Nat) : Votes :=
  pool (fun i => x[addr d g i z]!)

def pair (x : Array Nat) (d g k h : Nat) : Mass :=
  law (estimate x d g 1) (estimate x d g 0) k h
def increasing (x : Array Nat) (d g : Nat) : Bool :=
  let p:=estimate x d g 1
  let q:=estimate x d g 0
  decide (p.a*q.b>q.a*p.b)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "exposure witness"
  let input ← IO.FS.Handle.mk path .read
  let mut prices : Array Fee:=#[]
  let mut stated : Array Nat := #[]
  let mut actual : Array Nat := #[]
  let mut maps:=Array.replicate 84 (#[]:Array (Array Nat))
  let mut charges:=Array.replicate 5 (0:Int)
  let mut train:=0
  let mut n:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some vals:=(line.trimAscii.toString.splitOn " ").mapM String.toNat? | throw <| IO.userError "parse"
    match vals with
    | [0,a,b] =>
      if let some f:=prices.back? then
        unless f.1≤a && b≤f.2 do throw <| IO.userError "nonmonotone table"
      prices:=prices.push (a,b)
    | [1,d,g,i,a,b] =>
      unless d≤2 && g<14 && i<6 && stated.size=addr d g i 0 && a>0 && b>0 do
        throw <| IO.userError "training table"
      stated:=(stated.push a).push b
      actual:=(actual.push (seed i)).push (seed i)
    | [2,g,k,h,j,p,q,c,d,e] =>
      let idx:=6*g+slot k h
      unless g<14 && h≤k && k≤2 && idx<84 && j<512 && prices.size=512 &&
         stated.size=504 && maps[idx]!.size=j && prices[rev j]! = prices[j]!.swap do
        throw <| IO.userError "row or fee mirror"
      let fee (s : Nat):=prices[s]!
      let a:=pair stated 0 g k h
      let b:=pair stated 1 g k h
      let z:=pair stated 2 g k h
      let expected:=if k=0 then j else tilt a j
      let monotone:=if k=0 then j else tilt (ordered (estimate stated 0 g 1) (estimate stated 0 g 0) k h) j
      let anchor:=if k=0 then j else robust fee a a j
      let common:=if k=0 then j else robust fee b z j
      let safe:=if increasing stated 1 g && increasing stated 2 g then common else j
      unless p=expected && q=monotone && c=anchor && d=common && e=safe && #[p,q,c,d,e].all (·<512) do
        throw <| IO.userError s!"wrong decision {g} {k} {h} {j}"
      maps:=maps.set! idx (maps[idx]!.push #[p,q,c,d,e])
    | [3,d] =>
      unless d≤2 && maps.all (fun t=>t.size=512) do throw <| IO.userError "incomplete model"
      train:=d
    | [4,g,i,j,z,o] =>
      unless g<14 && 1≤i && i≤5 && j<512 do throw <| IO.userError "input"
      if train>0 then
        for d in [0,train] do
          for b in [:2] do
            let atIndex:=addr d g i b
            actual:=actual.set! atIndex (actual[atIndex]!+weight j b*(if b=0 then z else o))
      let rows:=maps[6*g+i]![j]!
      for m in [:5] do
        let fee:=prices[rows[m]!]!
        charges:=charges.set! m (charges[m]! + (z:Int)*(fee.1-prices[j]!.1)+(o:Int)*(fee.2-prices[j]!.2))
      n:=n+z+o
    | _ => throw <| IO.userError "arity"
  unless n>0 && actual=stated do throw <| IO.userError "fit differs"
  IO.println s!"active={n} charges={String.intercalate " " (charges.toList.map toString)}"
