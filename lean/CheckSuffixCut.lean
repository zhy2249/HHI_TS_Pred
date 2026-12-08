import TSPred.RankCut
open TSPred.R16 TSPred.R16.CertifiedCF2 TSPred.R16.QuantBudget TSPred.R16.SuffixCut

structure Counts where
  groups : Nat := 0
  positions : Nat := 0
  estimatedTen : Nat := 0
  actualTwo : Nat := 0
  actualTwoAboveOne : Nat := 0
  forced : Nat := 0
  forcedNonzero : Nat := 0
  forcedAboveOne : Nat := 0
  extra : Nat := 0
  extraZero : Nat := 0
  extraOne : Nat := 0
  extraBig : Nat := 0
  extraActualTen : Nat := 0

private def add (p : Bool) := if p then 1 else 0

def main (args : List String) : IO Unit := do
  if !args.isEmpty && args != ["--rank-price"] then throw (IO.userError "unknown scope")
  let rankPrice := !args.isEmpty
  let input ← IO.getStdin
  let mut c : Counts := {}
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let values ← (line.trimAscii.toString.splitOn " ").mapM fun s => do
      let some n := s.toNat? | throw (IO.userError s!"invalid integer {s}")
      pure n
    let e::b::bo::n::p1::p2::ms := values | throw (IO.userError "incomplete group")
    let (cuts,out) := groupPlan ms b
    if n != ms.length || bo != out || p1 > n || p2 > n then throw (IO.userError "native group")
    c := { c with groups := c.groups+1, positions := c.positions+n }
    let sig := seen ms
    let mut prefixBudget : Prefix := ⟨b,0⟩
    let mut estimated := e
    let mut nonzero := false
    for (m,i) in ms.zipIdx do
      let cut : Int := if !sig then -1 else if i<p2 then 10 else if i<p1 then 2 else 0
      if cuts[i]! != cut then throw (IO.userError "native pass endpoint")
      if sig && prefixBudget.firstLeft ≥ 4 then
        let actual := if prefixBudget.greater+4+first (ms.drop i) nonzero ≤ prefixBudget.firstLeft
                      then (10 : Int) else 2
        if actual != cut then throw (IO.userError "suffix actual cutoff")
      if sig && estimated ≥ 8 then
        let forced := forcedTwo prefixBudget (n-i) nonzero
        if forced && cut != 2 then throw (IO.userError "false CF2 certificate")
        c := { c with
          estimatedTen := c.estimatedTen + 1
          actualTwo := c.actualTwo + add (cut == 2)
          actualTwoAboveOne := c.actualTwoAboveOne + add (cut == 2 && m > 1)
          forced := c.forced + add forced
          forcedNonzero := c.forcedNonzero + add (forced && m != 0)
          forcedAboveOne := c.forcedAboveOne + add (forced && m > 1) }
        if rankPrice then
          let price := RankCut.priceTwo prefixBudget (n-i-1) nonzero
          if (forced && !price) || (price && (cut == 0 || (m > 1 && cut != 2))) then
            throw (IO.userError "incorrect rank-conditioned price certificate")
          if price && !forced then
            c := { c with
              extra := c.extra + 1
              extraZero := c.extraZero + add (m == 0)
              extraOne := c.extraOne + add (m == 1)
              extraBig := c.extraBig + add (m > 1)
              extraActualTen := c.extraActualTen + add (cut == 10) }
      let inferred := !nonzero && i+1 == n
      prefixBudget := accept prefixBudget m inferred
      if estimated ≥ 4 then
        estimated := estimated - (debit m inferred + if estimated ≥ 8 then gt m else 0)
      nonzero := nonzero || m != 0
  let totals := s!"PASS {c.groups} {c.positions} {c.estimatedTen} {c.actualTwo} {c.actualTwoAboveOne} {c.forced} {c.forcedNonzero} {c.forcedAboveOne}"
  let extra := if rankPrice then s!" {c.extra} {c.extraZero} {c.extraOne} {c.extraBig} {c.extraActualTen}" else ""
  IO.println (totals ++ extra)
