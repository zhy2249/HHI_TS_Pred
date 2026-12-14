import TSPred.StrengthLookup
open TSPred.StrongNeighbour TSPred.StrengthLookup

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "R126 live witness required"
  let input ← IO.FS.Handle.mk path .read
  let mut table:=Array.replicate 84 (#[] : Array Int)
  let mut enabled:=Array.replicate 14 false
  let mut prices : Array (Int × Int):=#[]
  let mut n:=0
  let mut updated:=0
  let mut fee : Int:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toNat? | throw <| IO.userError "parse"
    match t with
    | [0,x,y] => prices:=prices.push (x,y)
    | [1,g,i,j,q] =>
      let addr:=6*g+i
      let delta:=(q:Int)-j
      unless g<14 && i<6 && j<512 && q<512 && -127≤delta && delta≤127 &&
          table[addr]!.size=j && (i≠0 || q=j) do throw <| IO.userError "lookup"
      table:=table.set! addr (table[addr]!.push delta)
      if j≠q then enabled:=enabled.set! g true
    | [2] =>
      unless table.all (fun s=>s.size=512) && prices.size=512 do throw <| IO.userError "incomplete"
    | [3,poc,c,seen,g,x,y,w,h,pw,ph,sx,sy,ex,ey,l,t1,s,old,base,bit,row] =>
      let ok:=inside sx sy ex ey
      unless poc≤64 && c≤2 && seen≤1 && g<14 && 0<w && w≤32 && 0<h && h≤32 &&
          sx=clip c x pw && sy=clip c y ph && ex=clip c (x+w) pw && ey=clip c (y+h) ph &&
          l<256 && t1<256 && (ok || (l=0 && t1=0)) && s=position c l t1 && s<6 &&
          (!ok || old=5-2*count active c l t1) && base<512 && bit<2 && row<512 do
        throw <| IO.userError s!"syntax at {n}"
      let offset (slot j : Nat):=table[6*g+slot]![j]!
      unless row=result offset enabled[g]! sx sy ex ey c l t1 base do
        throw <| IO.userError s!"production row at {n}"
      let price (j : Nat):=if bit=1 then prices[j]!.2 else prices[j]!.1
      fee:=fee+price row-price base
      if row≠base then updated:=updated+1
      n:=n+1
    | _ => throw <| IO.userError "arity"
  unless n>0 do throw <| IO.userError "empty"
  IO.println s!"events={n} changed={updated} charges={fee}"
