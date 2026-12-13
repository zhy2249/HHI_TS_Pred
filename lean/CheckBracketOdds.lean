import TSPred.BracketOdds
open TSPred.BracketOdds

/-- A compact audit with signed picture deltas reconstructed from the
    independently observed nearest left/right distances. 7 means bypass. -/
def main (args : List String) : IO Unit := do
  let [file] := args | throw <| IO.userError "need an audit file"
  let mut table : Array Mass := #[]
  let mut observed := Array.replicate 7 seed
  let mut prices : Array (Nat × Nat) := #[]
  let mut count := 0
  let mut changed := 0
  let mut diff : Int := 0
  let mut fit := false
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some v := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "bad witness"
    match v with
    | [0,j,lo,hi] =>
      unless j=prices.size do throw <| IO.userError "price order"
      prices := prices.push (lo,hi)
    | [1,i,a,b] =>
      unless i=table.size && a>0 && b>0 && a<2^40 && b<2^40 do
        throw <| IO.userError "invalid masses"
      table := table.push ⟨a,b⟩
    | [2,t,dl,dr,k,l,n,j,bit,c,q,cost,after] =>
      unless table.size=7 && prices.size=512 && j<512 && bit≤1 && n>0 && k≤n && l≤n do
        throw <| IO.userError "domain"
      let left : List View := if dl=0 then [] else [⟨-(dl:Int),k⟩]
      let right : List View := if dr=0 then [] else [⟨dr,l⟩]
      let refs := left ++ right
      let classId := (group (select refs)).getD 7
      let row := predict (fun i => table[i]!) refs j
      unless c=classId && q=row && q<512 do throw <| IO.userError "row or class mismatch"
      let col : Nat × Nat → Nat := if bit=0 then Prod.fst else Prod.snd
      unless col prices[j]! = cost && col prices[q]! = after do
        throw <| IO.userError "wrong integer price"
      if t=1 then
        fit := true
        if c<7 then observed := observed.set! c (train observed[c]! j (bit==1))
      diff := diff + (after:Int) - cost
      if j≠q then changed := changed+1
      count := count+1
    | _ => throw <| IO.userError "bad record"
  if fit then
    for i in [:7] do
      unless observed[i]!.up=table[i]!.up && observed[i]!.down=table[i]!.down do
        throw <| IO.userError "training mismatch"
  unless count>0 do throw <| IO.userError "no events"
  IO.println s!"checked={count} altered={changed} delta_q15={diff}"
