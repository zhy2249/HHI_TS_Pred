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

def main : IO Unit := do
  let input ← IO.getStdin
  let mut w := 0
  let mut h := 0
  let mut done := 0
  let mut mode := 0
  let mut active := false
  let mut bdpcm := false
  let mut coeffs : Array Nat := #[]
  let mut seen : Array Bool := #[]
  let mut blocks := 0
  let mut positions := 0
  let mut candidates := 0
  let mut protectedSites := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let fields := line.trimAscii.toString.splitOn " "
    match fields with
    | ["T", width, height, id, bd, off, ts] =>
      if done != w*h then fail "incomplete previous TU"
      w ← nat width
      h ← nat height
      mode ← nat id
      if w == 0 || h == 0 || mode < 1 || mode > 3 then fail "invalid geometry or rule"
      bdpcm := bd != "0"
      active := ts == "1" && off == "0" && !bdpcm
      coeffs := Array.replicate (w*h) 0
      seen := Array.replicate (w*h) false
      done := 0
      blocks := blocks + 1
    | ["C", key, signed, predicted, protect, cut, mapped, restored] =>
      let k ← nat key
      if k ≥ w*h || seen[k]! then fail "invalid native scan"
      let q ← sint signed
      let cutoff := (← sint cut).toNat
      let hood := hoodAt (fun i => coeffs[i]!) w (k%w) (k/w)
      let act := choose (if mode == 2 then .axial else .median) (mode == 3) active hood
      let m := forward act q.natAbs cutoff bdpcm
      let a := inverse act (joinMagnitude (splitMagnitude m cutoff) cutoff) cutoff bdpcm
      if act.p != (← nat predicted) || act.protectOne != (protect == "1") ||
          m != (← nat mapped) || a != (← nat restored) || withSign (q < 0) a != q then
        fail s!"native mismatch at block {blocks} row {fields}; Lean {repr act}, {m}, {a}"
      if act.protectOne then protectedSites := protectedSites + 1
      coeffs := coeffs.set! k a
      seen := seen.set! k true
      done := done + 1
      positions := positions + 1
    | "R16Q2" :: args =>
      quant args
      candidates := candidates + 1
    | "R16Q" :: src :: scale :: bits :: range :: pred :: rest =>
      quant ([src,scale,bits,range,pred,"0"] ++ rest)
      candidates := candidates + 1
    | _ => fail s!"unrecognized record {fields.take 8}"
  if done != w*h || positions + candidates == 0 then fail "incomplete transcript"
  IO.println s!"PASS blocks={blocks} positions={positions} protected={protectedSites} quant_lists={candidates}"
