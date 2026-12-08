import TSPred.SuffixPrice
open TSPred TSPred.R16 TSPred.R16.QuantBudget TSPred.R16.CertifiedCF2

def main : IO Unit := do
  let input ← IO.getStdin
  let mut groups := 0
  let mut positions := 0
  let mut certificates := 0
  let mut prices := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let k::ws := line.trimAscii.toString.splitOn " " | throw (IO.userError "empty row")
    let ns ← ws.mapM fun w => do
      let some n := w.toNat? | throw (IO.userError s!"invalid unsigned value {w}")
      return n
    if k=="p" then
      let [pred,level,last,cf2Bins,rank,fullBins] := ns | throw (IO.userError "bad price")
      let mapped := encodeLevel pred level
      if last>1 || rank != mapped || cf2Bins != debit mapped (last==1) ||
          cf2Bins + gt mapped != fullBins then throw (IO.userError "native winning debit")
      prices := prices+1
    else if k=="g" then
      let e::b::bo::n::p1::p2::mask::final::ms := ns | throw (IO.userError "bad group")
      let (cuts,out) := groupPlan ms b
      let sig := SuffixCut.seen ms
      if n<1 || n>64 || n != ms.length || bo != out || p2>p1 || p1>n || mask≥2^n then
        throw (IO.userError "native group domain or exit")
      let mut budget : Prefix := ⟨b,0⟩
      let mut estimated := e
      let mut seen := false
      for (m,i) in ms.zipIdx do
        let on := sig && SuffixPrice.eligible estimated budget (n-i) seen
        let cut := if !sig then (-1 : Int) else if i<p2 then 10 else if i<p1 then 2 else 0
        if cuts[i]! != cut || mask.testBit i != on || (on && cut != 2) then
          throw (IO.userError "native suffix guard or pass cutoff")
        if on then certificates := certificates+1
        let inferred := !seen && i+1==n
        budget := accept budget m inferred
        if estimated≥4 then estimated := estimated-(debit m inferred + if estimated≥8 then gt m else 0)
        seen := seen || m != 0
      if final != (if sig then estimated else e) then throw (IO.userError "native sequential exit")
      groups := groups+1
      positions := positions+n
    else throw (IO.userError "unknown tag")
  IO.println s!"PASS groups={groups} positions={positions} certificates={certificates} prices={prices}"
