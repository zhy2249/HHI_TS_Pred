import TSPred.SignedRank
open TSPred.SignedRank TSPred.RankBounds
open TSPred.StrongNeighbour (Votes weight)
open TSPred.BracketOdds (tilt)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "signed rank witness"
  let input ← IO.FS.Handle.mk path .read
  let mut price : Array (Int × Int) := #[]
  let mut votes : Array Votes := #[]
  let mut fit := Array.replicate 6 ({}:Votes)
  let mut seen := Array.replicate 16 ((0:Int),(0:Int),(0:Nat))
  let mut totals:=Array.replicate 3 (0:Int)
  let mut training:=false
  let mut order:=0
  let mut prev : Int:= -1
  let mut events:=0
  let mut selected:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some data:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match data with
    | [0,x,y] => price:=price.push (x,y)
    | [1,a,b] =>
      unless a≥512 && b≥512 do throw <| IO.userError "prior"
      votes:=votes.push ⟨a.toNat,b.toNat⟩
    | [2,train] =>
      unless (train=0 || train=1) && price.size=512 && votes.size=6 do throw <| IO.userError "table"
      training:=train=1
      prev:= -1
      order:=0
    | [3,i,scan,xx,yy,lw,lh,a,b,l,t,x,r,s,neg,par,k,j,y,q] =>
      if i=0 then
        order:=0
        prev:= -1
        seen:=Array.replicate 16 (0,0,0)
      unless i=order && prev<scan && scan<16 && 0≤xx && 0≤yy && 0≤lw && 0≤lh && lw+lh≤4 &&
          x≠0 && 0≤j && j<512 && neg=(if x<0 then 1 else 0) do throw <| IO.userError "sign"
      let width:=2^lw.toNat
      let dx:=xx.toNat%width
      let dy:=yy.toNat%(2^lh.toNat)
      let slot:=dx+width*dy
      unless slot<16 && seen[slot]!.1=0 do throw <| IO.userError "group"
      let mut state:=0
      for (coord,offset,part,real) in [(dx,1,a,l),(dy,width,b,t)] do
        if coord=0 then
          unless part=real do throw <| IO.userError "external neighbour"
          state:=max state (finalClass real.natAbs)
        else
          let (v,m,u):=seen[slot-offset]!
          unless v=real && m=part do throw <| IO.userError "future or incorrect neighbour"
          state:=max state u
      let predicted:=max l.natAbs t.natAbs
      let z:=rank predicted x.natAbs
      let o:=orientation a b (x<0)
      let id:=key state a b (x<0)
      unless (xx≠0 || l=0) && (yy≠0 || t=0) && state=s && state≤2 &&
             (state≠0 || predicted≤1) && (state≠2 || predicted≥2) && z=r &&
             inverse predicted z=x.natAbs && parity z=par && large z=y &&
             o=orientation l t (x<0) && id=k && id<7 do throw <| IO.userError s!"mapping at {events}"
      let next:=step state (present z) (large z) (parity z)
      seen:=seen.set! slot (x,firstPass (x<0) z,next)
      if id>0 then
        let f:=2*state
        let model:=multiplier votes[f+1]! votes[f]! o
        unless tilt model j.toNat=q && q<512 do throw <| IO.userError "tilt"
        let cost (v : Nat):=if y=0 then price[v]!.1 else price[v]!.2
        totals:=totals.set! state (totals[state]!+cost q.toNat-cost j.toNat)
        if training then
          let whereAt:=f+y.toNat
          fit:=fit.set! whereAt (TSPred.StrongNeighbour.add fit[whereAt]! 1 (o-1) (weight j.toNat y.toNat))
        selected:=selected+1
      else
        unless j=q do throw <| IO.userError "ambiguous sign"
      order:=order+1
      prev:=scan
      events:=events+1
    | _ => throw <| IO.userError "arity"
  unless events>0 do throw <| IO.userError "no positions"
  for i in [:6] do
    unless fit[i]!.a=votes[i]!.a && fit[i]!.b=votes[i]!.b do throw <| IO.userError "fit"
  IO.println s!"events={events} oriented={selected} charges={String.intercalate " " (totals.toList.map toString)}"
