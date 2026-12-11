import TSPred.TemporalRank
open TSPred.TemporalRank TSPred.ConditionalOdds

structure Sample where
  raw : Nat
  rank : Nat
  j : Nat
  b : Nat
  n : Nat
  deriving Inhabited

def objective (table : Array (Nat × Nat)) (items : Array Sample) (kind side : Nat) (d : Int) : Nat := Id.run do
  let mut total := leafBits d * 32768
  for x in items do
    if kind==0 || (if kind==1 then x.raw else x.rank)==side then
      let prices := table[row x.j d]!
      total := total + x.n * (if x.b==1 then prices.2 else prices.1)
  return total

def main (args : List String) : IO Unit := do
  let [file] := args | throw <| IO.userError "expected TS threshold fit certificate"
  let mut table : Array (Nat×Nat) := #[]
  let mut samples : Array Sample := #[]
  let mut winners : Array (Nat×Nat×Int×Nat) := #[]
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some v := (line.splitOn " ").mapM String.toInt? | throw <| IO.userError "malformed integer"
    match v with
    | [0,j,c₀,c₁] =>
      unless j==table.size && c₀≥0 && c₁≥0 do throw <| IO.userError "invalid native fractional price table"
      table := table.push (c₀.toNat,c₁.toNat)
    | [1,a,r,j,b,n] =>
      unless [a,r,b].all (fun x=>x==0 || x==1) && 0≤j && j<512 && n>0 do throw <| IO.userError "invalid histogram"
      samples := samples.push ⟨a.toNat,r.toNat,j.toNat,b.toNat,n.toNat⟩
    | [2,k,s,d,v] => winners := winners.push (k.toNat,s.toNat,d,v.toNat)
    | _ => throw <| IO.userError "unknown certificate record"
  unless table.size==512 && winners.size==5 do throw <| IO.userError "incomplete native fit"
  let ds := (List.range 64).flatMap (fun j=>[-(Int.ofNat (j+1)),Int.ofNat (j+1)])
  for (k,s,w,v) in winners do
    let f := objective table samples k s
    unless choose f 0 ds == w && f w == v do throw <| IO.userError "native objective or fitted decision differs"
  IO.println s!"exact_native_regular_price_fits={winners.size} histogram_cells={samples.size} admissible_shifts={ds.length+1}"
