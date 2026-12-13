import TSPred.PassTwoRank
open TSPred.RankBounds TSPred.PassTwoRank TSPred.SuffixPool
open TSPred.BracketOdds (Mass seed tilt)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "need pass-two witness"
  let mut prices : Array (Int × Int) := #[]
  let mut cells : Array Cell := #[]
  let mut masses : Array Mass := #[]
  let mut weights := Array.replicate 10 seed
  let mut den : Int := 0
  let mut learn:=false
  let mut slots:=Array.replicate 16 (none : Option (Nat × Nat))
  let mut count:=0
  let mut active:=0
  let mut groups:=0
  let mut delta : Int:=0
  let mut idx:=0
  let mut remaining:Int:=0
  let handle ← IO.FS.Handle.mk path .read
  repeat
    let line ← handle.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt?
      | throw <| IO.userError "input"
    match t with
    | [0,d] => den:=d
    | [1,a,b,x,u,v] =>
      unless den>0 && u>0 && v>0 && u<2^40 && v<2^40 && x*(u+v)=den*u do
        throw <| IO.userError "mass domain"
      cells:=cells.push ⟨a,b,x⟩
      masses:=masses.push ⟨u.toNat,v.toNat⟩
    | [2,x,y] => prices:=prices.push (x,y)
    | [3,label] =>
      learn:=label=1
      idx:=0
      slots:=Array.replicate 16 none
    | [4,i,k,left,top,a,b,x,p,first,n,flags,last,out,budget,lw,j,q] =>
      if i=0 then
        idx:=0
        slots:=Array.replicate 16 none
        groups:=groups+1
        remaining:=budget
      unless i=idx && 0≤k && k<16 && slots[k.toNat]!.isNone && 0≤lw && lw≤4 &&
        0≤a && 0≤b && 0≤x && remaining=budget && budget≥4 && masses.size=10 &&
        prices.size=512 && 0≤j && j<512 do throw <| IO.userError s!"shape or budget at {count}"
      let stride:Int:=2^lw.toNat
      unless left=(if k%stride=0 then -1 else k-1) && top=(if k<stride then -1 else k-stride) do
        throw <| IO.userError "position"
      let mut prediction:=0
      for (s,y) in [(left,a),(top,b)] do
        if s<0 then prediction:=max prediction (cap y.toNat)
        else
          let some (actual,known) := slots[s.toNat]! | throw <| IO.userError "noncausal"
          unless actual=y do throw <| IO.userError "neighbour"
          prediction:=max prediction known
      let r:=rank (max a.toNat b.toNat) x.toNat
      let c:=min 4 (r/2)
      let fl:=bit 2 r+2*bit 4 r+4*bit 6 r+8*bit 8 r
      unless prediction=p && p≤9 && start r=first && c=n && fl=flags &&
        second r=last && recover prediction 0 last.toNat=out && cap x.toNat=out do
        throw <| IO.userError s!"rank/partial inverse at {count}"
      slots:=slots.set! k.toNat (some (x.toNat,out.toNat))
      remaining:=budget-n
      idx:=idx+1
      count:=count+1
      if r≥2 then
        let tag:=9-prediction
        let alternative:=tilt masses[tag]! j.toNat
        unless alternative=q && alternative<512 do throw <| IO.userError "row"
        let y:=bit 2 r
        let price (z : Nat) := if y=0 then prices[z]!.1 else prices[z]!.2
        delta:=delta+price alternative-price j.toNat
        active:=active+1
        if learn then
          let m:=weights[tag]!
          if y=0 then weights:=weights.set! tag {m with down:=m.down+2*j.toNat+1}
          else weights:=weights.set! tag {m with up:=m.up+1023-2*j.toNat}
      else
        unless j=0 && q=0 do throw <| IO.userError "unexpected row"
    | _ => throw <| IO.userError "record"
  unless cells.size=10 && certificate den 0 den cells.toList do
    throw <| IO.userError "invalid isotonic fit"
  for i in [:10] do
    unless cells[i]!.a=weights[i]!.up && cells[i]!.b=weights[i]!.down do
      throw <| IO.userError "training counts"
  IO.println s!"groups={groups} positions={count} active={active} delta_q15={delta}"
