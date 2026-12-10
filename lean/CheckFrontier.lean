import TSPred.Frontier
open TSPred TSPred.R18 TSPred.R18.Frontier TSPred.R8Minimax

private def parse (s : String) : IO Int := do
  let some x := s.toInt? | throw (IO.userError "non-integer state")
  return x

private def prefer (x y : Delta) : Delta :=
  if y.d+y.r < x.d+x.r ∨ (y.d+y.r = x.d+x.r ∧ y.d < x.d) then y else x

-- The frozen @R18T rows have already passed CheckLattice: native scanner,
-- cutoffs, price table, signed levels and inverse-quantizer outputs.
private def check (xs : Array Int) : IO Unit := do
  if xs.size < 32 || xs[0]! != 3 then throw (IO.userError "missing amplitude trial")
  let w := xs[1]!.toNat
  let h := xs[2]!.toNat
  let n := w*h
  let k := xs[xs.size-4]!.toNat
  if n=0 || n>1024 || k>2 || xs.size != 32+8*n then throw (IO.userError "invalid geometry")
  let field := fun p j : Nat => xs[28+8*p+j]!
  let q := fun p => (field p 3).natAbs
  let left := fun p : Nat => if p%w=0 then 0 else q (p-1)
  let up := fun p : Nat => if p<w then 0 else q (p-w)
  let pair := fun i : Nat => (xs[i]!.toNat,xs[i+1]!.toNat)
  let term := fun p =>
    let z := (left p != 0).toNat + (up p != 0).toNat
    let prices : Table := ⟨pair (12+2*z),pair 18,pair 20,pair 22,pair 24,pair 26⟩
    let t : Term := ⟨xs[5]!.toNat,xs[6]!.toNat,decide (field p 3<0),field p 2,xs[8]!.toNat,
                     (field p 1).toNat,xs[3]!.toNat,prices⟩
    t
  let mut choices := []
  for p in [:n] do
    if color (center (p%w,p/w)) != k || q p = 0 then continue
    let r : Child := if p%w+1 < w then ⟨term (p+1),q (p+1),up (p+1)⟩ else ⟨term p,0,0⟩
    let d : Child := if p+w < n then ⟨term (p+w),q (p+w),left (p+w)⟩ else ⟨term p,0,0⟩
    let t := term p
    let a := q p
    let pred := max (left p) (up p)
    let changes := [Move.keep,.lower,.raise].map fun m =>
      let b := level a m
      let changeD := distortion t b - distortion t a
      let changeE := cost t b pred - cost t a pred + r.adjustment a m + d.adjustment a m
      (⟨changeD,changeE-changeD⟩ : Delta)
    choices := changes::choices
  let frontier := solve choices
  let valid := frontier.filter fun v => decide (v.d ≤ 0 ∧ v.r ≤ 0)
  let best := valid.foldl prefer ⟨0,0⟩
  if valid.isEmpty || best.d != xs[xs.size-3]! || best.r != xs[xs.size-2]! ||
      (frontier.length : Int) != xs[xs.size-1]! then
    throw (IO.userError "frontier mismatch")

def main : IO Unit := do
  let input ← IO.getStdin
  let mut count := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    check (← (line.trimAscii.toString.splitOn " ").toArray.mapM parse)
    count := count+1
  IO.println s!"PASS {count}"
