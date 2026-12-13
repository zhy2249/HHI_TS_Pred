import TSPred.ParityOrder
open TSPred.FirstPassInterval TSPred.ParityOrder
open TSPred.RankBounds (rank large parity present inverse)

abbrev Counts := Array (Nat × Nat)
def addBin (s : Counts) (g b : Nat) :=
  let (x,y):=s[g]!
  s.set! g (if b=0 then (x+1,y) else (x,y+1))

def price (table : Array (Int × Int)) (s : Counts) (g q : Nat) : Int :=
  let (x,y):=s[g]!
  TSPred.ModeSelection.risk y x table[q]!

def rows (table : Array (Int × Int)) (s : Counts) : Array Nat :=
  s.map fun (x,y)=> best (fun j=>table[j]!) x y

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "parity records"
  let input ← IO.FS.Handle.mk path .read
  let mut table : Array (Int × Int):= #[]
  let empty : Counts:=Array.replicate 5 (0,0)
  let mut dev:=empty
  let mut current:=empty
  let mut fitted : Array Nat:=#[]
  let mut learning:=false
  let mut slots:=Array.replicate 16 (none : Option (Range × Nat))
  let mut idx:=0
  let mut positions:=0
  let mut bins:=0
  let mut bestDelta : Int:=0
  let mut trainDelta : Int:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match t with
    | [0,x,y] => table:=table.push (x,y)
    | [1,flag] =>
      unless table.size=512 && (flag=0 || flag=1) do throw <| IO.userError "inputs"
      current:=empty
      learning:=flag=1
      slots:=Array.replicate 16 none
      idx:=0
    | [2,i,k,left,top,a,b,x,r,s,gt,par,post,j,lw,g] =>
      if i=0 then
        idx:=0
        slots:=Array.replicate 16 none
      unless i=idx && 0≤k && k<16 && slots[k.toNat]!.isNone && 0≤lw && lw≤4 &&
          0≤a && 0≤b && 0≤x && 0≤j && j<512 do throw <| IO.userError "range"
      let p:=max a.toNat b.toNat
      let z:=rank p x.toNat
      unless z=r && large z=gt && parity z=par && inverse p z=x do throw <| IO.userError "rank"
      let mut pred:=point 0
      if x>0 then
        let stride:Int:=2^lw.toNat
        unless left=(if k%stride=0 then -1 else k-1) && top=(if k<stride then -1 else k-stride) do
          throw <| IO.userError "position"
        for (index,v) in [(left,a),(top,b)] do
          if index<0 then pred:=unionMax pred (point v.toNat)
          else
            let some (prior,orig):=slots[index.toNat]! | throw <| IO.userError "unavailable"
            unless v=orig do throw <| IO.userError "neighbor"
            pred:=unionMax pred prior
        unless pred.lo≤min 3 p && min 3 p≤pred.hi do throw <| IO.userError "bad predictor"
      let next:=update pred (present z) (large z) (parity z)
      unless coarse pred=s && coarse next=post && bucket pred=g && next.lo≤min 3 x.toNat &&
          min 3 x.toNat≤next.hi && next.hi≤3 do throw <| IO.userError "bad interval"
      slots:=slots.set! k.toNat (some (next,x.toNat))
      if gt=1 then
        current:=addBin (addBin current g.toNat par.toNat) 4 par.toNat
        if learning then dev:=addBin (addBin dev g.toNat par.toNat) 4 par.toNat
        if !learning then bins:=bins+1
      idx:=idx+1
      if !learning then positions:=positions+1
    | [3] =>
      unless learning && fitted.isEmpty do throw <| IO.userError "freeze"
      fitted:=rows table dev
    | [4,lower,transfer] =>
      unless fitted.size=5 && !learning do throw <| IO.userError "unfrozen"
      let localRows:=rows table current
      let mut oracle:= -price table current 4 localRows[4]!
      let mut real:= -price table current 4 fitted[4]!
      for g in [:4] do
        oracle:=oracle+price table current g localRows[g]!
        real:=real+price table current g fitted[g]!
      unless lower=oracle && transfer=real && lower≤0 do throw <| IO.userError "fee"
      bestDelta:=bestDelta+lower
      trainDelta:=trainDelta+transfer
    | _ => throw <| IO.userError "arity"
  unless bins>0 && fitted.size=5 do throw <| IO.userError "empty"
  IO.println s!"positions={positions} bins={bins} local={bestDelta} frozen={trainDelta}"
