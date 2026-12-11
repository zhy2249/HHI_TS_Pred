import TSPred.PairParity
open TSPred TSPred.PairParity

def check : List Nat → Nat → Nat → Nat → Nat → Option (Nat × Nat × Nat × Nat)
  | [], n, f, all, cap => some (n,f,all,cap)
  | l::u::a::r::bit::cost::changed::tail, n, f, all, cap => do
    let wire := mapRank l u r
    let flip := if wire == r then 0 else 1
    guard (encodeLevel (max l u) a == r && r ≥ 2 && r%2 == bit && changed == flip &&
           magnitude l u wire == a)
    check tail (n+1) (f+flip) (all+cost) (cap+if f+flip>0 then cost else 0)
  | _,_,_,_,_ => none
where
  magnitude (l u wire : Nat) := decodeLevel (max l u) (mapRank l u wire)

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected a TU trace"
  let mut count := 0
  let mut events := 0
  let mut changes := 0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some (n::f::a::c::rest) := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "bad trace"
    unless check rest 0 0 0 0 == some (n,f,a,c) do throw <| IO.userError s!"bad counters or symbols in TU {count}"
    count := count+1
    events := events+n
    changes := changes+f
  if count == 0 then throw <| IO.userError "empty"
  IO.println s!"TUs={count} events={events} flips={changes}"
