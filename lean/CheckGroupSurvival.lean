import TSPred.GroupSurvival
open TSPred.SuffixPool TSPred.BracketOdds

def main (args : List String) : IO Unit := do
  let [file] := args | throw <| IO.userError "expected common denominator certificate"
  let mut rows : Array Mass := #[]
  let mut stats := Array.replicate 63 seed
  let mut cells : Array Cell := #[]
  let mut d := 0
  let mut events := 0
  let mut charge : Int := 0
  let mut prices : Array (Nat × Nat) := #[]
  let mut fit := false
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some t := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "record"
    match t with
    | [0,den] => d := den
    | [1,a,b,x,u,v] =>
      unless 0<d && 0<u && 0<v && u<2^40 && v<2^40 && x*(u+v)=d*u do
        throw <| IO.userError "invalid coordinates"
      cells := cells.push ⟨a,b,x⟩
      rows := rows.push ⟨u,v⟩
    | [2,j,c₀,c₁] =>
      unless j=prices.size do throw <| IO.userError "price order"
      prices := prices.push (c₀,c₁)
    | [3,learn,k,j,z,o,q] =>
      unless 0<k && k≤63 && j<512 && q<512 && prices.size=512 && rows.size=63 do
        throw <| IO.userError "event domain"
      if learn=1 then
        fit := true
        let old := stats[k-1]!
        stats := stats.set! (k-1) ⟨old.up+o*(1023-2*j),old.down+z*(2*j+1)⟩
      unless tilt rows[k-1]! j = q do throw <| IO.userError "odds projection"
      let (a,b) := prices[j]!
      let (c,e) := prices[q]!
      charge := charge + (z:Int)*((c:Int)-a)+(o:Int)*((e:Int)-b)
      events := events+z+o
    | _ => throw <| IO.userError "record arity"
  unless cells.size=63 && d>0 && certificate d 0 d cells.toList do
    throw <| IO.userError "nonmonotone or missing optimality certificate"
  if fit then
    for i in [:15] do
      unless (stats[i]!.up:Int)=cells[i]!.a && (stats[i]!.down:Int)=cells[i]!.b do
        throw <| IO.userError "sufficient statistics"
  IO.println s!"events={events} delta_q15={charge} certificate=valid"
