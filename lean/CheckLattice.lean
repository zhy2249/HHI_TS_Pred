import TSPred.Lattice
open TSPred TSPred.R18 TSPred.R8Minimax

private def number (s : String) : IO Int := do
  let some n := s.toInt? | throw (IO.userError "invalid lattice integer")
  return n

private def parents (v : Array Nat) (w p : Nat) :=
  (if p%w = 0 then 0 else v[p-1]!, if p<w then 0 else v[p-w]!)

private def table (xs : Array Int) (k : Nat) : Table :=
  let pair := fun i : Nat => (xs[i]!.toNat,xs[i+1]!.toNat)
  ⟨pair (12+2*k),pair 18,pair 20,pair 22,pair 24,pair 26⟩

private def check (xs : Array Int) : IO (Nat × Nat × Nat) := do
  if xs.size < 28 then throw (IO.userError "truncated lattice header")
  let arm := xs[0]!.toNat
  let w := xs[1]!.toNat
  let h := xs[2]!.toNat
  let rice := xs[3]!.toNat
  let group := xs[4]!.toNat
  let per := xs[5]!.toNat
  let rem := xs[6]!.toNat
  let scale := Float.ofBits xs[7]!.toNat.toUInt64
  let mult := (scale*256+0.5).toUInt64.toNat
  let n := w*h
  if arm<1 || arm>3 || w=0 || h=0 || n>1024 || rice<1 || rice>8 || group=0 || group>16 ||
      n%group != 0 || per>12 || rem>5 || !(scale>0 && scale≤8192) || xs[8]! != (mult : Int) ||
      xs.size != 28+8*n then throw (IO.userError "lattice domain or scale")
  for i in [12:28] do
    if xs[i]!<0 || xs[i]!>524288 then throw (IO.userError "invalid fractional price")
  let field := fun p j : Nat => xs[28+p*8+j]!
  let entry := (Array.range n).map fun p => (field p 3).natAbs
  let mut seen := Array.replicate n false
  let mut budget := R16.initialBudget w h
  for g in [:n/group] do
    let mut ranks := #[]
    for j in [:group] do
      let p := (field (g*group+j) 0).toNat
      if p≥n || seen[p]! || (p%w != 0 && !seen[p-1]!) || (p≥w && !seen[p-w]!) then
        throw (IO.userError "noncausal group traversal")
      seen := seen.set! p true
      let (l,u) := parents entry w p
      ranks := ranks.push (encodeLevel (max l u) entry[p]!)
    let (cuts,next) := R16.groupPlan ranks.toList budget
    for j in [:group] do
      let p := (field (g*group+j) 0).toNat
      if (cuts[j]!.toNat : Int) != field p 1 then throw (IO.userError "frozen cutoff mismatch")
    budget := next
  let site := fun p : Nat =>
    let (l,u) := parents entry w p
    let k := (l != 0).toNat+(u != 0).toNat
    let t : Term := ⟨per,rem,decide (field p 3 < 0),field p 2,mult,(field p 1).toNat,rice,table xs k⟩
    t
  for p in [:n] do
    let a := entry[p]!
    if a>32767 || field p 2 < -32768 || field p 2 > 32767 ||
        (a>0 && (decide (field p 3<0) != decide (field p 2<0))) then
      throw (IO.userError "source range or sign")
    for (move,j) in [(Move.keep,4),(.lower,5),(.raise,6)] do
      if inverse per rem (level a move) (site p).negative != field p j then
        throw (IO.userError "native inverse mismatch")
  -- Price every candidate by recomputing the entire affected terms. This
  -- checker does not use the fast exchange identity of the C++ implementation.
  let own := fun (q : Array Nat) (p a : Nat) =>
    let (l,u) := parents q w p
    cost (site p) a (if arm=1 then 0 else max l u)
  let total := fun q : Array Nat =>
    (List.range n).foldl (fun e p => e + own q p q[p]!) (0 : Int)
  let mut q := entry
  let mut edits := 0
  let mut affected := 0
  for phaseId in [:3] do
    let input := q
    let mut output := input
    for p in [:n] do
      if color (center (p%w,p/w)) != phaseId || entry[p]! = 0 then continue
      let levels := level entry[p]!
      let direct := fun m => own input p (levels m)
      let whole := fun m =>
        let a := levels m
        let right := if p%w+1<w then
            cost (site (p+1)) input[p+1]! (max a (parents input w (p+1)).2)
          else 0
        let below := if p+w<n then
            cost (site (p+w)) input[p+w]! (max a (parents input w (p+w)).1)
          else 0
        direct m + right + below
      let choice := firstMinimum (if arm=3 then whole else direct)
      affected := affected + (choice != firstMinimum direct).toNat
      edits := edits + (choice != .keep).toNat
      output := output.set! p (levels choice)
    if arm != 2 && total output > total input then throw (IO.userError "increasing phase")
    q := output
  for p in [:n] do
    let signed := if (site p).negative then -Int.ofNat q[p]! else Int.ofNat q[p]!
    if signed != field p 7 then throw (IO.userError "lattice winner mismatch")
  if xs[9]! != (edits : Int) || xs[10]! != (affected : Int) || total q - total entry != xs[11]! then
    throw (IO.userError "lattice energy or count mismatch")
  return (n,edits,affected)

def main : IO Unit := do
  let input ← IO.getStdin
  let mut count := 0
  let mut sites := 0
  let mut changes := 0
  let mut affected := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let (n,e,a) ← check (← (line.trimAscii.toString.splitOn " ").toArray.mapM number)
    count := count+1
    sites := sites+n
    changes := changes+e
    affected := affected+a
  IO.println s!"PASS {count} {sites} {changes} {affected}"
