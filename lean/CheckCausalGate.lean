import TSPred.CausalGate
open TSPred.BracketOdds TSPred.CausalGate TSPred.EdgeSupport

def view (n : Nat) := if n=64 then none else some n

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected gate records"
  let mut tab : Array Mass := #[]
  let mut prices : Array (Nat × Nat) := #[]
  let mut mant : Array Nat := #[]
  let mut scores := Array.replicate 3 (0:Int)
  let mut pic := -1
  let mut n := 0
  let mut charge : Int := 0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some t := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "values"
    match t with
    | [0,a,b] => tab:=tab.push ⟨a,b⟩
    | [1,u,v] => prices:=prices.push (u,v)
    | 2::values => mant:=values.toArray
    | [3,poc,f,l,r,k,base,child,chosen,y] =>
      unless f<3 && l≤64 && r≤64 && k≤5 && base<512 && child<512 && chosen<512 && y≤1 &&
          tab.size=15 && prices.size=512 && mant.size=128 do throw <| IO.userError "range"
      if pic≠(poc:Int) then
        scores:=Array.replicate 3 0
        pic:=poc
      let cls := if l=64 && r=64 then 0 else code (f+1) (view l) (view r)
      let q:=if k=0 then base else tilt tab[f*5+k-1]! base
      let dest:=forecast (fun i=>mant[i]!) scores[f]! base q
      unless k=cls && child=q && chosen=dest do throw <| IO.userError s!"wrong row at {n}"
      let price:=fun j : Nat => if y=0 then prices[j]!.1 else prices[j]!.2
      scores:=scores.set! f (advance scores[f]! (price base) (price q))
      charge:=charge+(price chosen:Int)-price base
      n:=n+1
    | _=>throw <| IO.userError "length"
  IO.println s!"rows={n} Q15={charge}"
