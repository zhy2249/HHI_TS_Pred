import TSPred.LineSearch
open TSPred TSPred.R18 TSPred.R18.Line TSPred.R8Minimax

private def parse (x : String) : IO Int := do
  let some n := x.toInt? | throw (IO.userError "bad line input")
  return n

-- The R18 lattice checker has already replayed the initial and final levels,
-- the native prices, scan, budgets and three inverse-quantization planes.
private def check (xs : Array Int) : IO (Nat × Int) := do
  if xs.size<28 || xs[0]! != 3 then throw (IO.userError "expected a feedback trial")
  let w := xs[1]!.toNat
  let h := xs[2]!.toNat
  let n := w*h
  if n=0 || n>1024 || xs.size != 28+9*n+w+h then throw (IO.userError "line input shape")
  let field := fun p j : Nat => xs[28+8*p+j]!
  let base := fun p => (field p 3).natAbs
  let q := fun p => xs[28+8*n+p]!.toNat
  let left := fun (p : Nat) => if p%w=0 then 0 else q (p-1)
  let up := fun (p : Nat) => if p<w then 0 else q (p-w)
  let pair := fun i : Nat => (xs[i]!.toNat,xs[i+1]!.toNat)
  let term := fun p =>
    let z := (left p != 0).toNat+(up p != 0).toNat
    let prices : Table := ⟨pair (12+2*z),pair 18,pair 20,pair 22,pair 24,pair 26⟩
    let t : Term := ⟨xs[5]!.toNat,xs[6]!.toNat,decide (field p 3<0),field p 2,xs[8]!.toNat,
                     (field p 1).toNat,xs[3]!.toNat,prices⟩
    t
  for p in [:n] do
    let all := [Move.keep,.lower,.raise].map (level (base p))
    if !(all.contains (q p)) then throw (IO.userError "out-of-set stable level")
    let localCost := fun a =>
      cost (term p) a (max (left p) (up p)) +
      (if p%w+1 < w then cost (term (p+1)) (q (p+1)) (max a (up (p+1))) else 0) +
      (if p+w < n then cost (term (p+w)) (q (p+w)) (max a (left (p+w))) else 0)
    for a in all do
      if localCost a < localCost (q p) then throw (IO.userError "unstable coefficient")
  let mut count := 0
  let mut gain := (0 : Int)
  for (width,height,stride,step) in [(w,h,1,w),(h,w,w,1)] do
    for r in [:height] do
      let mut rows := #[]
      let mut original := (0 : Int)
      for c in [:width] do
        let p := r*step+c*stride
        let fix := if r=0 then 0 else q (p-step)
        let prev := if c=0 then 0 else q (p-stride)
        let down : Child := if r+1=height then ⟨term p,0,0⟩ else
          ⟨term (p+step),q (p+step),if c=0 then 0 else q (p+step-stride)⟩
        let s : Site := ⟨term p,base p,fix,down⟩
        rows := rows.push s
        original := original + cost s.term (q p) (max prev fix) + down.price (q p)
      let result := solve rows.toList 0
      if result.score != pathCost rows.toList 0 result.path || result.path.length != width ||
          original - result.score != xs[28+9*n+count]! || result.score>original then
        throw (IO.userError "line energy mismatch")
      gain := max gain (original-result.score)
      count := count+1
  return (count,gain)

def main : IO Unit := do
  let input ← IO.getStdin
  let mut blocks := 0
  let mut lines := 0
  let mut gain := (0 : Int)
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let (n,d) ← check (← (line.trimAscii.toString.splitOn " ").toArray.mapM parse)
    blocks := blocks+1
    lines := lines+n
    gain := gain+d
  IO.println s!"PASS {blocks} {lines} {gain}"
