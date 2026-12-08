import TSPred.PpsRegret
open TSPred.R8Minimax
private def fail (s : String) : IO α := throw (IO.userError s)
private def nat (s : String) : IO Nat := match s.toNat? with | some n => pure n | none => fail s
private def int (s : String) : IO Int := match s.toInt? with | some n => pure n | none => fail s

def main : IO Unit := do
  let input ← IO.getStdin
  let mut codes := 0
  let mut streams := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match line.trimAscii.toString.splitOn " " with
    | ["code",v,start,len,payload,dec,used] =>
      let value ← int v
      let p := svlcPayload value
      if (← nat start) ≥ 8 || (← nat len) != 1 + 2*Nat.log2 p || (← nat payload) != p ||
          (← nat used) != (← nat len) || readSvlcPayload p != (← int dec) || (← int dec) != value then
        fail "native signed VLC length, payload or value mismatch"
      codes := codes+1
    | ["stream",q,gop,offset,bd,field,parent] =>
      let stored := storedPpsDelta (← int q) (← nat gop) (← int offset) (← int bd)
      if stored != (← int field) || ppsParent (readSvlcPayload (svlcPayload stored)) != (← nat parent) then
        fail "native PPS or profile differs from encoder derivation"
      streams := streams+1
    | _ => fail "invalid PPS record"
  if codes+streams == 0 then fail "empty PPS check"
  IO.println s!"PASS native_codes={codes} native_streams={streams}"
