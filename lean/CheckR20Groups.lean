import TSPred.IntervalSyntax
open TSPred.IntervalRank TSPred.IntervalSyntax

structure Site where
  l : Nat
  u : Nat
  a : Nat
  rank : Nat
  prefixLevel : Nat
  remPlusOne : Nat
  cut : Nat

def sites : List Nat → Option (List Site)
  | [] => some []
  | l::u::a::r::p::v::c::tail => (sites tail).map (⟨l,u,a,r,p,v,c⟩ :: ·)
  | _ => none

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected group trace"
  let mut groups := 0
  let mut positions := 0
  let mut c0 := 0
  let mut c2 := 0
  let mut c10 := 0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some (b::exitBudget::n::p1::p2::data) := (line.splitOn " ").mapM String.toNat?
      | throw <| IO.userError "bad group fields"
    let some xs := sites data | throw <| IO.userError "incomplete sites"
    let ranks := xs.map fun s => encode 32767 s.l s.u s.a
    let (first,left) := passOne ranks b false
    let (second,final) := passTwo ranks left
    unless xs.length == n && first == p1 && second == p2 && final == exitBudget do
      throw <| IO.userError s!"budget/path mismatch in group {groups}"
    for (x,i) in xs.zipIdx do
      let cut := if i < second then 10 else if i < first then 2 else 0
      let rank := wireRank x.l x.u x.a cut
      let (prefixLevel,rem) := splitMagnitude rank cut
      unless x.cut == cut && x.rank == rank && x.prefixLevel == prefixLevel &&
             x.remPlusOne == (rem.map (·+1)).getD 0 && restore x.l x.u cut (prefixLevel,rem) == x.a do
        throw <| IO.userError s!"syntax mismatch in group {groups}, site {i}"
      if cut == 0 then c0 := c0+1 else if cut == 2 then c2 := c2+1 else c10 := c10+1
    positions := positions + n
    groups := groups+1
  if groups == 0 then throw <| IO.userError "empty"
  IO.println s!"groups={groups} positions={positions} CF0={c0} CF2={c2} CF10={c10}"
