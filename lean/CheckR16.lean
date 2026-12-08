import TSPred.Supported
open TSPred.R16

private def fail (s : String) : IO α := throw (IO.userError s)

private def nat (s : String) : IO Nat :=
  match s.toNat? with | some n => pure n | none => fail s

private def sint (s : String) : IO Int :=
  match s.toInt? with | some n => pure n | none => fail s

private def quant (args : List String) : IO Unit := do
  let src :: scale :: bits :: range :: predictor :: protect :: count :: levels ← args.mapM nat
    | fail "short quant trace"
  let act : Action := ⟨predictor, protect == 1⟩
  if protect > 1 || bits == 0 || count != levels.length ||
      quantCandidates src scale bits range act != levels then
    fail s!"candidate mismatch {args} vs {quantCandidates src scale bits range act}"

def probeList (args : List String) : IO Unit := do
  let pred :: range :: bits :: budget :: last :: size :: values := args | fail "short extra-candidate record"
  let n ← nat size
  let base ← (values.take n).mapM nat
  let m :: tail := values.drop n | fail "missing extended list"
  let actual ← tail.mapM nat
  let expected := extraCandidates base (← nat pred) (← nat range) (← nat bits) (← nat budget) (last == "1") true
  if base.length != n || n == 0 || actual.length != (← nat m) || actual != expected then
    fail s!"extra candidate mismatch {args}"

def getTrial (fields : List String) : IO Trial := do
  let [level,cost,sig,bins] := fields | fail "incomplete trial score"
  return ⟨← nat level, (← nat cost).toUInt64, (← nat sig).toUInt64, ← nat bins⟩

def checkTrial (args : List String) : IO Unit := do
  if args.length != 12 then fail "invalid trial width"
  let old ← getTrial (args.take 4)
  let extra ← getTrial ((args.drop 4).take 4)
  let actual ← getTrial (args.drop 8)
  if chooseTrial old extra != actual then fail s!"binary64 winner/state mismatch {args}"

def main : IO Unit := do
  let input ← IO.getStdin
  let mut w := 0
  let mut h := 0
  let mut done := 0
  let mut profile := Profile.median
  let mut active := false
  let mut bdpcm := false
  let mut luma := true
  let mut cu := CuKind.intra
  let mut ppsDelta : Int := 0
  let mut coeffs : Array Nat := #[]
  let mut seen : Array Bool := #[]
  let mut blocks := 0
  let mut positions := 0
  let mut group := 0
  let mut groupCount := 0
  let mut groupWidth := 0
  let mut previous := 0
  let mut remaining := 0
  let mut hasSyntax := false
  let mut regular : Array Nat := #[]
  let mut cuts : Array Int := #[]
  let mut extras := 0
  let mut trials := 0
  let mut candidates := 0
  let mut protectedSites := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let fields := line.trimAscii.toString.splitOn " "
    match fields with
    | "T" :: width :: height :: id :: bd :: off :: ts :: comp :: cg :: kind =>
      if done != w*h || !cuts.isEmpty then fail "incomplete previous TU"
      w ← nat width
      h ← nat height
      profile ← match id with
        | "1" => pure .median | "2" => pure .axial | "3" => pure .rank2
        | "4" => pure .syntaxOnly | "5" => pure .quantOnly
        | "6" => pure .lumaOnly | "7" => pure .chromaOnly
        | "8" => pure .interOnly | "9" => pure .intraOnly
        | "10" => pure .ibcOnly | "11" => pure .nonIbcOnly | "12" => pure .pps32
        | _ => fail "unknown profile"
      let (kind, delta) ← if profile == .pps32 then
        match kind with
        | [k, value] => do pure ([k], ← sint value)
        | _ => fail "missing CU kind or signed PPS delta"
        else pure (kind, (0 : Int))
      ppsDelta := delta
      cu ← match kind with
        | [] => if (← nat id) >= 8 then fail "missing CU kind" else pure .intra
        | ["0"] => pure .inter | ["1"] => pure .intra
        | ["2"] => pure .ibc | ["3"] => pure .palette | _ => fail "invalid CU kind"
      groupWidth := groupSize w h
      if w == 0 || h == 0 || groupWidth != (← nat cg) then fail "invalid native geometry"
      group := 0
      remaining := initialBudget w h
      hasSyntax := ts == "1" && off == "0"
      if (← nat comp) > 2 then fail "invalid component"
      luma := comp == "0"
      bdpcm := bd != "0"
      active := ts == "1" && off == "0" && !bdpcm
      coeffs := Array.replicate (w*h) 0
      seen := Array.replicate (w*h) false
      done := 0
      blocks := blocks + 1
    | ["C", key, signed, predicted, protect, cut, mapped, restored, quantPred, quantProtect] =>
      let k ← nat key
      if k ≥ w*h || seen[k]! then fail "invalid native scan"
      let (gw, gh) := groupAxes w h
      if gw*gh != groupWidth then fail "native group axis size mismatch"
      if done > 0 && !(decide (scanBefore gw gh (previous%w) (previous/w) (k%w) (k/w))) then
        fail s!"native diagonal order mismatch {w}x{h} {previous} then {k}"
      previous := k
      let q ← sint signed
      let signedCut ← sint cut
      let cutoff := signedCut.toNat
      let hood := hoodAt (fun i => coeffs[i]!) w (k%w) (k/w)
      let act := profileAction profile false active hood luma cu ppsDelta
      let trial := profileAction profile true active hood luma cu ppsDelta
      if trial.p != (← nat quantPred) || trial.protectOne != (quantProtect == "1") then
        fail s!"trial mismatch at block {blocks}, row {fields}"
      let m := forward act q.natAbs cutoff bdpcm
      let a := inverse act (joinMagnitude (splitMagnitude m cutoff) cutoff) cutoff bdpcm
      if act.p != (← nat predicted) || act.protectOne != (protect == "1") ||
          m != (← nat mapped) || a != (← nat restored) || withSign (q < 0) a != q then
        fail s!"native mismatch at block {blocks} row {fields}; Lean {repr act}, {m}, {a}"
      if hasSyntax then
        regular := regular.push (forward act q.natAbs 2 bdpcm)
        cuts := cuts.push signedCut
      if act.protectOne then protectedSites := protectedSites + 1
      coeffs := coeffs.set! k a
      seen := seen.set! k true
      done := done + 1
      positions := positions + 1
    | ["G", idx, endBudget] =>
      if !hasSyntax || (← nat idx) != group || regular.size != groupWidth then fail "group geometry mismatch"
      let (expected, b) := groupPlan regular.toList remaining
      if expected != cuts.toList || b != (← nat endBudget) then
        fail s!"native budget mismatch block {blocks} group {group}: {remaining}, {expected}, {b} vs {cuts}, {endBudget}"
      regular := #[]
      cuts := #[]
      remaining := b
      group := group + 1
      groupCount := groupCount + 1
    | "R16P" :: args =>
      probeList args
      extras := extras + 1
    | "R16J" :: args =>
      checkTrial args
      trials := trials + 1
    | "R16Q2" :: args =>
      quant args
      candidates := candidates + 1
    | "R16Q" :: src :: scale :: bits :: range :: pred :: rest =>
      quant ([src,scale,bits,range,pred,"0"] ++ rest)
      candidates := candidates + 1
    | _ => fail s!"unrecognized record {fields.take 8}"
  if done != w*h || !cuts.isEmpty || positions + candidates + extras + trials == 0 then fail "incomplete transcript"
  IO.println s!"PASS blocks={blocks} positions={positions} protected={protectedSites} groups={groupCount} extra_lists={extras} decisions={trials} quant_lists={candidates}"
