import TSPred.HistoryProjection
open TSPred.HistoryProjection TSPred.ConditionalOdds

def main (args : List String) : IO Unit := do
  let [file] := args | throw <| IO.userError "expected projected native rows"
  let mut prices : Array (Nat×Nat) := #[]
  let mut n := 0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some v := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "invalid input"
    match v with
    | [0,j,a,b] =>
      unless j==prices.size do throw <| IO.userError "missing native price row"
      prices:=prices.push (a,b)
    | 1::a::b::c::rest =>
      let rows:=rest.toArray
      unless rows.size==1024 && prices.size==512 do throw <| IO.userError "incomplete group"
      let m : Mass := ⟨a,b,c⟩
      for j in [:512] do
        let l:=row j (-30)
        let h:=row j 7
        let near:=projected m l j h
        let choice:=rows[2*j+1]!
        unless near==rows[2*j]! && choice<512 do throw <| IO.userError "rounded projection differs"
        if weight m>0 then
          let one:=ones m l j h
          let zero:=1024*(weight m)-one
          let (x,y):=prices[choice]!
          let best:=zero*x+one*y
          for (p,q) in prices do
            unless best≤zero*p+one*q do throw <| IO.userError "nonminimal expected physical price"
        else
          unless choice==j do throw <| IO.userError "missing group altered a row"
        n:=n+1
    | _ => throw <| IO.userError "unknown record"
  IO.println s!"verified_native_marginal_rows={n} price_rows={prices.size}"
