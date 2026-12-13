import TSPred.StableMass
open TSPred.HistoryProjection TSPred.StableMass TSPred.ConditionalOdds

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected frozen mass and stable CABAC rows"
  let mut n:=0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some values:=(line.splitOn " ").mapM String.toNat? | throw <| IO.userError "invalid integer"
    let a::b::c::items:=values | throw <| IO.userError "missing masses"
    let rs:=items.toArray
    unless rs.size==512 do throw <| IO.userError "incomplete native probability domain"
    let m : Mass := ⟨a,b,c⟩
    for j in [:512] do
      let l:=row j (-30)
      let h:=row j 7
      unless stable m l j h==Int.ofNat rs[j]! && rs[j]! < 512 do throw <| IO.userError "Python row differs from the finite native minimizer"
      n:=n+1
  IO.println s!"minimum_marginal_error_rows={n}"
