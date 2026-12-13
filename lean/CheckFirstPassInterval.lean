import TSPred.FirstPassInterval
open TSPred.FirstPassInterval TSPred.SuffixPool
open TSPred.BracketOdds (Mass seed tilt)
open TSPred.RankBounds (rank inverse large parity present)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "need first-pass trace"
  let mut prices : Array (Int × Int) := #[]
  let mut cells : Array Cell := #[]
  let mut masses : Array Mass := #[]
  let mut weights := Array.replicate 3 seed
  let mut den : Int := 0
  let mut training:=false
  let mut slots:=Array.replicate 16 (none : Option (Range × Nat))
  let mut count:=0
  let mut active:=0
  let mut delta : Int:=0
  let mut idx:=0
  let handle ← IO.FS.Handle.mk path .read
  repeat
    let line ← handle.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt?
      | throw <| IO.userError "numbers"
    match t with
    | [0,d] => den:=d
    | [1,a,b,x,u,v] =>
      unless den>0 && u>0 && v>0 && u<2^40 && v<2^40 && x*(u+v)=den*u do
        throw <| IO.userError "coordinates"
      cells:=cells.push ⟨a,b,x⟩
      masses:=masses.push ⟨u.toNat,v.toNat⟩
    | [2,x,y] => prices:=prices.push (x,y)
    | [3,label] =>
      training:=label=1
      idx:=0
      slots:=Array.replicate 16 none
    | [4,i,k,left,top,a,b,x,r,s,gt,par,post,j,lw,g,q] =>
      if i=0 then
        idx:=0
        slots:=Array.replicate 16 none
      unless i=idx && 0≤k && k<16 && slots[k.toNat]!.isNone && 0≤lw && lw≤4 &&
        0≤a && 0≤b && 0≤x && masses.size=3 && prices.size=512 && 0≤j && j<512 do
        throw <| IO.userError "range"
      let z:=rank (max a.toNat b.toNat) x.toNat
      unless z=r && large z=gt && parity z=par do throw <| IO.userError "syntax"
      let mut pred:=point 0
      if x>0 then
        let stride:Int:=2^lw.toNat
        unless left=(if k%stride=0 then -1 else k-1) && top=(if k<stride then -1 else k-stride) do
          throw <| IO.userError "position"
        for (index,v) in [(left,a),(top,b)] do
          if index<0 then pred:=unionMax pred (point v.toNat)
          else
            let some (prior,value):=slots[index.toNat]! | throw <| IO.userError "availability"
            unless value=v do throw <| IO.userError "neighbour"
            pred:=unionMax prior pred
        unless pred.lo≤min 3 (max a.toNat b.toNat) && min 3 (max a.toNat b.toNat)≤pred.hi do
          throw <| IO.userError "bad predictor"
      let dest:=update pred (present z) (large z) (parity z)
      unless coarse pred=s && coarse dest=post && bucket pred=g && dest.lo≤min 3 x.toNat &&
        min 3 x.toNat≤dest.hi && dest.hi≤3 do throw <| IO.userError "projection"
      slots:=slots.set! k.toNat (some (dest,x.toNat))
      if g>0 then
        let h:=g.toNat-1
        let alt:=tilt masses[h]! j.toNat
        unless alt=q && alt<512 do throw <| IO.userError "row"
        let price (v : Nat) := if gt=0 then prices[v]!.1 else prices[v]!.2
        delta:=delta+price alt-price j.toNat
        active:=active+1
        if training then
          let m:=weights[h]!
          if gt=0 then weights:=weights.set! h {m with down:=m.down+2*j.toNat+1}
          else weights:=weights.set! h {m with up:=m.up+1023-2*j.toNat}
      else
        unless j=q do throw <| IO.userError "unexpected shift"
      idx:=idx+1
      count:=count+1
    | _ => throw <| IO.userError "record"
  unless cells.size=3 && certificate den 0 den cells.toList do throw <| IO.userError "isotonic fit"
  for i in [:3] do
    unless cells[i]!.a=weights[i]!.up && cells[i]!.b=weights[i]!.down do throw <| IO.userError "training"
  IO.println s!"positions={count} active={active} delta_q15={delta}"
