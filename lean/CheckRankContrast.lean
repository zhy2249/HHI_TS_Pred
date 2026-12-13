import TSPred.RankContrast
open TSPred.RankContrast TSPred.BracketOdds

def add (m : Mass) (j b : Nat) :=
  if b=1 then {m with up:=m.up+1023-2*j}
  else {m with down:=m.down+2*j+1}

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "need paired rank prices"
  let mut prices : Array (Int × Int) := #[]
  let mut lo:=seed
  let mut hi:=seed
  let mut lower:=seed
  let mut higher:=seed
  let mut train:=false
  let mut total:Int:=0
  let mut lowCost:Int:=0
  let mut highCost:Int:=0
  let mut n:=0
  let mut hit:=0
  let handle ← IO.FS.Handle.mk path .read
  repeat
    let line ← handle.getLine
    if line.isEmpty then break
    let some v:=(line.trimAscii.toString.splitOn " ").mapM String.toNat?
      | throw <| IO.userError "input"
    match v with
    | [0,x,y] => prices:=prices.push (x,y)
    | [1,t] => train:=t=1
    | [2,a,b,c,d] =>
      unless [a,b,c,d].all (fun x => 0<x && x<2^40) do throw <| IO.userError "mass"
      lo:=⟨a,b⟩
      hi:=⟨c,d⟩
    | [l,u,s,b,j,ql,qh,q] =>
      unless s≤2 && b<2 && j<512 && prices.size=512 do throw <| IO.userError "range"
      let g:=bucket l u s
      unless ql=offer lo seed g j && qh=offer seed hi g j && q=offer lo hi g j && q<512 do
        throw <| IO.userError s!"rank contrast row {n}"
      if g=1 then hit:=hit+1
      if train && g=1 then lower:=add lower j b
      if train && g=2 then higher:=add higher j b
      let price (x : Nat) := if b=1 then prices[x]!.2 else prices[x]!.1
      lowCost:=lowCost+price ql-price j
      highCost:=highCost+price qh-price j
      total:=total+price q-price j
      n:=n+1
    | _ => throw <| IO.userError "fields"
  unless lower.up=lo.up && lower.down=lo.down && higher.up=hi.up && higher.down=hi.down &&
         total=lowCost+highCost do throw <| IO.userError "fit or additivity"
  IO.println s!"events={n} low={hit} low_q15={lowCost} high_q15={highCost} both_q15={total}"
