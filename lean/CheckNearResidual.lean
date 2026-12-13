import TSPred.CenteredNear
open TSPred.NearResidual TSPred.SuffixPool
open TSPred.BracketOdds (Mass seed tilt)

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "need skip evidence"
  let mut prices : Array (Int × Int) := #[]
  let mut cells : Array Cell := #[]
  let mut masses : Array Mass := #[]
  let mut fit:=Array.replicate 3 seed
  let mut d:Int:=0
  let mut dev:=false
  let mut n:=0
  let mut cost:Int:=0
  let mut flat:Int:=0
  let mut all:Mass:=⟨0,0⟩
  let mut contrast:=false
  let input ← IO.FS.Handle.mk file .read
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some recd:=(line.trimAscii.toString.splitOn " ").mapM String.toInt?
      | throw <| IO.userError "input"
    match recd with
    | [0,den] => d:=den
    | [1,a,b,x,u,v] =>
      unless d>0 && u>0 && v>0 && u<2^40 && v<2^40 && x*(u+v)=d*u do
        throw <| IO.userError "mass"
      all:=⟨all.up+a.toNat,all.down+b.toNat⟩
      cells:=cells.push ⟨a,b,x⟩
      masses:=masses.push ⟨u.toNat,v.toNat⟩
    | [2,x,y] => prices:=prices.push (x,y)
    | [3,label] => dev:=label=1
    | [5] => contrast:=true
    | [4,l,t,k,j,b,g,q,c] =>
      unless -1≤l && l<4 && -1≤t && t<4 && 0≤k && k≤2 && 0≤j && j<512 &&
          (b=0 || b=1) && masses.size=3 && prices.size=512 do throw <| IO.userError "inputs"
      let z:=group l t k.toNat
      let m:=if z=0 then seed else masses[z-1]!
      let useMass:=if contrast then TSPred.CenteredNear.remove m all else m
      unless useMass.up<2^43 && useMass.down<2^43 do throw <| IO.userError "mass overflow"
      let alt:=if z=0 then j.toNat else tilt useMass j.toNat
      let shared:=if z=0 then j.toNat else tilt all j.toNat
      unless z=g && alt=q && shared=c && alt<512 && shared<512 do throw <| IO.userError "row"
      let price (v : Nat) := if b=0 then prices[v]!.1 else prices[v]!.2
      cost:=cost+price alt-price j.toNat
      flat:=flat+price shared-price j.toNat
      if dev && z>0 then
        let m:=fit[z-1]!
        if b=1 then fit:=fit.set! (z-1) {m with up:=m.up+1023-2*j.toNat}
        else fit:=fit.set! (z-1) {m with down:=m.down+2*j.toNat+1}
      n:=n+1
    | _ => throw <| IO.userError "shape"
  unless cells.size=3 && certificate d 0 d cells.toList do throw <| IO.userError "isotonic fit"
  for i in [:3] do
    unless cells[i]!.a=fit[i]!.up && cells[i]!.b=fit[i]!.down do throw <| IO.userError "counts"
  IO.println s!"events={n} common={flat} ordered={cost}"
