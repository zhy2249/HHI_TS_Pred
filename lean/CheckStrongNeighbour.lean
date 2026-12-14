import TSPred.StrongNeighbour
open TSPred.StrongNeighbour
open TSPred.BracketOdds (tilt)

def edge (c p w : Nat) : Nat :=
  if c=0 then (min p w+3)/4 else (min p ((w+1)/2)+1)/2

def address (g i y : Nat) := (6*g+i)*2+y

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "neighbour witness required"
  let input ← IO.FS.Handle.mk path .read
  let mut prices : Array (Int × Int):=#[]
  let mut expected : Array Nat:=#[]
  let mut observed:=Array.replicate 168 0
  let mut maps:=Array.replicate 84 (#[]: Array (Nat × Nat × Nat))
  let mut train:=false
  let mut n:=0
  let mut activeCount:=0
  let mut charges:=Array.replicate 3 (0:Int)
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toNat? | throw <| IO.userError "parse"
    match t with
    | [0,x,y] => prices:=prices.push (x,y)
    | [1,g,i,a,b] =>
      unless g<14 && i≤5 && expected.size=address g i 0 && 0<a && 0<b do throw <| IO.userError "masses"
      expected:=(expected.push a).push b
      observed:=(observed.set! (address g i 0) (seed i)).set! (address g i 1) (seed i)
    | [2,g,k,h,j,q,r,u] =>
      let i:=slot k h
      unless g<14 && h≤k && k≤2 && j<512 && q<512 && r<512 && u<512 &&
          expected.size=168 && maps[6*g+i]!.size=j do throw <| IO.userError "grid"
      let pos (s : Nat):=expected[address g s 1]!
      let neg (s : Nat):=expected[address g s 0]!
      let dest (m : Nat):=if k=0 then j else tilt (model m pos neg k h) j
      unless q=dest 0 && r=dest 1 && u=dest 2 do throw <| IO.userError s!"lookup {g} {i} {j}"
      maps:=maps.set! (6*g+i) (maps[6*g+i]!.push (q,r,u))
    | [3,learn] =>
      unless prices.size=512 && learn≤1 && expected.size=168 && maps.all (fun a=>a.size=512) do
        throw <| IO.userError "unready"
      train:=learn=1
    | [4,poc,c,seen,g,x,y,w,h,pw,ph,sx,sy,ex,ey,l,t1,k,b,i,old,j,z,q,r,u] =>
      let interior:=decide (0<sx ∧ 0<sy ∧ sx<ex ∧ sy<ey)
      unless poc≤64 && c≤2 && seen≤1 && g<14 && j<512 && z<2 && 0<w && 0<h && w≤32 && h≤32 &&
             sx=edge c x pw && sy=edge c y ph && ex=edge c (x+w) pw && ey=edge c (y+h) ph &&
             l<256 && t1<256 && (interior || (l=0 && t1=0)) && k=count active c l t1 &&
             b=count strong c l t1 && i=slot k b && (!interior || old=5-2*k) &&
             maps[6*g+i]![j]! = (q,r,u) do throw <| IO.userError s!"state at {n}"
      if k>0 then
        activeCount:=activeCount+1
        if train then
          let slotIndex:=address g i z
          observed:=observed.set! slotIndex (observed[slotIndex]!+weight j z)
      let fee (v : Nat) := if z=1 then prices[v]!.2 else prices[v]!.1
      let choices:=#[q,r,u]
      for m in [:3] do charges:=charges.set! m (charges[m]!+fee choices[m]!-fee j)
      n:=n+1
    | _ => throw <| IO.userError "format"
  unless n>0 && observed=expected do throw <| IO.userError "different training counts"
  IO.println s!"events={n} active={activeCount} charges={String.intercalate " " (charges.toList.map toString)}"
