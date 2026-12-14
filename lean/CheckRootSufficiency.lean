import TSPred.RootSufficiency
open TSPred.RootSufficiency
open TSPred.StrengthLookup (position)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "need prefix and neighbour records"
  let input ← IO.FS.Handle.mk path .read
  let mut table:=Array.replicate 84 (#[]:Array Nat)
  let mut prices : Array (Int × Int):= #[]
  let mut n:=0
  let mut affected:=0
  let mut charge : Int:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toNat? | throw <| IO.userError "parse"
    match t with
    | [0,a,b] => prices:=prices.push (a,b)
    | [1,g,k,j,q] =>
      let addr:=6*g+k
      unless g<14 && k<6 && j<512 && q<512 && table[addr]!.size=j &&
          (j=q || g=0 || g=2 || g=3 || g=9 || g=10 || g=12) do
        throw <| IO.userError "table"
      table:=table.set! addr (table[addr]!.push q)
    | [2] =>
      unless prices.size=512 && table.all (fun s=>s.size=512) do throw <| IO.userError "missing rows"
    | [3,c,seen,g,w,h,l,t1,s,j,y,q,z] =>
      let x : TSPred.RootSupport.Input:=⟨c,0,w,h,5,true,false,false,g<5 || g≥10,g≥10,seen=1⟩
      unless c≤2 && seen≤1 && (c≠1 || seen=0) && (g≠10 || c≠0 || seen=0) && g<14 &&
          0<w && w≤32 && 0<h && h≤32 && !TSPred.RootSupport.forcedY x &&
          group x=g && known x=(!keep g) && j<512 && y<2 && l<256 && t1<256 && s<6 && s=position c l t1 do
        throw <| IO.userError s!"position at {n}"
      let lookup (u i v : Nat):=table[6*u+i]![v]!
      unless q=lookup g s j && z=apply g s j lookup && (z=q || (g=9 && z=j)) do
        throw <| IO.userError s!"wrong action at {n}"
      let cost (i : Nat):=if y=0 then prices[i]!.1 else prices[i]!.2
      n:=n+1
      if z≠q then affected:=affected+1
      charge:=charge+cost z-cost q
    | _ => throw <| IO.userError "arity"
  unless n>0 do throw <| IO.userError "empty"
  IO.println s!"events={n} affected={affected} delta={charge}"
