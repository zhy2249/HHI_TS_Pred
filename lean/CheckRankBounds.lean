import TSPred.RankBounds
open TSPred.RankBounds
open TSPred.BracketOdds (seed tilt)

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "need TS ranks"
  let mut prices : Array (Int × Int) := #[]
  let mut seen:=Array.replicate 16 (none : Option (Nat×Nat))
  let mut model:=seed
  let mut learned:=seed
  let mut train:=false
  let mut i:=0
  let mut n:=0
  let mut g:=0
  let mut total:Int:=0
  let mut eligible:=0
  let handle ← IO.FS.Handle.mk file .read
  repeat
    let line ← handle.getLine
    if line.isEmpty then break
    let some fields:=(line.trimAscii.toString.splitOn " ").mapM String.toInt?
        | throw <| IO.userError "input"
    match fields with
    | [0,x,y] => prices:=prices.push (x,y)
    | [1,u,v] =>
      unless 0<u && 0<v && u<2^40 && v<2^40 do throw <| IO.userError "mass range"
      model:=⟨u.toNat,v.toNat⟩
    | [2,t] =>
      train:=t=1
      i:=0
    | [ii,pos,l,t,left,top,x,r,s,b,par,after,j,q,lw,bits,d] =>
      if ii=0 then
        i:=0
        g:=g+1
        seen:=Array.replicate 16 none
      unless i=ii && i<16 && 0≤pos && pos<16 && seen[pos.toNat]!.isNone &&
          0≤lw && lw≤4 && bits>0 && bits≤31 && 0≤left && 0≤top && 0≤x && 0≤r &&
          0≤j && j<512 && 0≤q && q<512 && prices.size=512 do throw <| IO.userError "range"
      let p:=max left.toNat top.toNat
      let a:=x.toNat
      let z:=r.toNat
      let w:=2^bits.toNat
      unless max p a ≤ (w:Nat) && rank p a=z && inverse p z=a && large z=b &&
        parity z=par do throw <| IO.userError s!"inverse or syntax at {n}"
      let mut prior:=0
      if a>0 then
        let stepX:Int:=2^lw.toNat
        unless l=(if pos%stepX=0 then -1 else pos-1) && t=(if pos<stepX then -1 else pos-stepX) do
          throw <| IO.userError "neighbour geometry"
        for (index,actual) in [(l,left),(t,top)] do
          if index<0 then prior:=max prior (finalClass actual.toNat)
          else
            let some (state,value):=seen[index.toNat]! | throw <| IO.userError "unavailable neighbour"
            unless value=actual do throw <| IO.userError "wrong neighbour"
            prior:=max prior state
        unless (prior=0 → p≤1) ∧ (prior=2 → p≥2) do throw <| IO.userError "predictor bound"
      let post:=step prior (present z) (large z) (parity z)
      unless prior=s && post=after && decide (post≤2 ∧ (post=0 → a≤1) ∧ (post=2 → a≥2)) do throw <| IO.userError "bound"
      seen:=seen.set! pos.toNat (some (post,a))
      let active:=a>0 && prior=2
      let offer:=if active && model.up>model.down then tilt model j.toNat else j.toNat
      let price (k : Int) := if b=0 then prices[k.toNat]!.1 else prices[k.toNat]!.2
      unless offer=q && price q-price j=d do throw <| IO.userError "cost"
      if active then
        eligible:=eligible+1
        if train then
          if b=1 then learned:={learned with up:=learned.up+1023-2*j.toNat}
          else learned:={learned with down:=learned.down+2*j.toNat+1}
      total:=total+d
      n:=n+1
      i:=i+1
    | _ => throw <| IO.userError "length"
  unless model.up=learned.up && model.down=learned.down do throw <| IO.userError "fit"
  IO.println s!"groups={g} positions={n} eligible={eligible} delta_q15={total}"
