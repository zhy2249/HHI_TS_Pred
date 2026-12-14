import TSPred.BorderRegret
open TSPred.BorderRegret
open TSPred.ForcedBreak
open TSPred.BracketOdds (Mass tilt)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "witness"
  let fp ← IO.FS.Handle.mk path .read
  let mut prices : Array (Int × Int):=#[]
  let mut model : Mass:=⟨0,0⟩
  let mut rows : Array (Nat × Nat):=#[]
  let mut all:=0
  let mut n:=0
  let mut prior : Int:=0
  let mut cost : Int:=0
  let mut worst : Int:=0
  repeat
    let line ← fp.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match t with
    | [0,x,y] =>
      unless prices.size<512 && model.up=0 do throw <| IO.userError "price"
      prices:=prices.push (x,y)
    | [1,u,v] =>
      unless prices.size=512 && model.up=0 && 0<u && u≤v do throw <| IO.userError "model"
      model:=⟨u.toNat,v.toNat⟩
    | [2,m,j,z,r,w] =>
      unless model.up>0 && 1≤m && m≤2 && 0≤j && j<512 && 512*(m-1)+j=rows.size do
        throw <| IO.userError "index"
      let p : Price:=fun i=>prices[i]!
      let b:=tilt (parameter model 2 m.toNat) j.toNat
      let q:=best p j.toNat b
      unless b=z && b≤j && q=r && q<512 && risk p j.toNat b q=w do throw <| IO.userError "not minimax"
      rows:=rows.push (b,q)
    | [3,l,t,k,j,y,z,r] =>
      unless rows.size=1024 && -1≤l && l≤3 && -1≤t && t≤3 && k≥0 && k≤2 &&
        j≥0 && j<512 && (y=0 || y=1) do throw <| IO.userError "domain"
      let m:=((key l t k.toNat).getD (0,0)).2
      let a:=j.toNat
      let (b,q):=if m=0 then (a,a) else rows[512*(m-1)+a]!
      unless z=b && q=r do throw <| IO.userError "row"
      let p : Price:=fun i=>prices[i]!
      let charge (i : Nat):=if y=0 then (p i).1 else (p i).2
      prior:=prior+charge b-charge a
      cost:=cost+charge q-charge a
      worst:=worst+risk p a b q
      all:=all+1
      if m>0 then n:=n+1
    | _ => throw <| IO.userError "format"
  unless n>0 && rows.size=1024 do throw <| IO.userError "coverage"
  IO.println s!"events={all} active={n} old={prior} fee={cost} risk={worst}"
