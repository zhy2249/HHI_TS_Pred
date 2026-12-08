import TSPred.CertifiedCF2
open TSPred.R16 TSPred.R16.QuantBudget TSPred.R16.CertifiedCF2

def main : IO Unit := do
  let input ← IO.getStdin
  let mut groups := 0
  let mut hits := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let mask :: fields := line.trimAscii.toString.splitOn " " | throw (IO.userError "missing mask")
    let vals ← fields.mapM fun s => do
      let some a := s.toNat? | throw (IO.userError s!"invalid integer {s}")
      pure a
    let e :: b :: bo :: n :: p1 :: p2 :: ms := vals | throw (IO.userError "short group")
    let (cuts, after) := groupPlan ms b
    let sig := !(ms.all (· == 0))
    if ms.length != n || mask.length != n || p1 > n || p2 > n || after != bo then
      throw (IO.userError "native boundary")
    let mut state : Prefix := ⟨b,0⟩
    let mut estimated := e
    let mut seen := false
    for (m,i) in ms.zipIdx do
      let actual : Int := if !sig then -1 else if i<p2 then 10 else if i<p1 then 2 else 0
      if cuts[i]! != actual then throw (IO.userError s!"native cutoff at group {groups} index {i}")
      let useCf2 := sig && correct state estimated
      if (mask.toList[i]! == '1') != useCf2 || (useCf2 && actual != 2) then
        throw (IO.userError s!"CF2 certificate at group {groups} index {i}")
      if useCf2 then hits := hits+1
      let inferred := i+1 == n && !seen
      if estimated ≥ 4 then
        estimated := estimated - (debit m inferred + if 8 ≤ estimated then gt m else 0)
      state := accept state m inferred
      seen := seen || m != 0
    if finish b state sig - 3 != bo - 3 then throw (IO.userError "CG carry")
    groups := groups+1
  IO.println s!"PASS groups={groups} certified={hits}"
