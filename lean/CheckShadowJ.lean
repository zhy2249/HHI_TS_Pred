import TSPred.ShadowJ
open TSPred.R16.InterOwner TSPred.R17.ShadowJ

private def nat (s : String) : IO Nat := do
  let some x := s.toNat? | throw (IO.userError "invalid field")
  return x

private def point (fields : List String) : IO Point := do
  let [r,d,s,j,invalid,cbf] ← fields.mapM nat | throw (IO.userError "truncated score")
  if r≥2^64 || d≥2^64 || s≥0x7ff0000000000000 || j≥0x7ff0000000000000 || invalid>1 || cbf>7 then
    throw (IO.userError "outside native domain")
  let p : Point := ⟨r.toUInt64,d.toUInt64,s.toUInt64,invalid==1⟩
  if (score p).toNat != j then throw (IO.userError "native J mismatch")
  return p

def main : IO Unit := do
  let input ← IO.getStdin
  let mut checked := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let xs := line.trimAscii.toString.splitOn " "
    if xs.length != 28 then throw (IO.userError "bad J witness")
    let prior ← nat xs[12]!
    let a ← point ((xs.drop 13).take 6)
    let b ← point ((xs.drop 19).take 6)
    let ja := Float.ofBits (score a)
    let jb := Float.ofBits (score b)
    let direction := if jb < ja then "1" else if ja < jb then "-1" else "0"
    if prior≥0x7ff0000000000000 || bucket prior.toUInt64 a b != (← nat xs[11]!) ||
        xs[25]! != direction || (beatsBoth a b prior.toUInt64).toNat != (← nat xs[26]!) ||
        (beatsBoth b a prior.toUInt64).toNat != (← nat xs[27]!) then
      throw (IO.userError "prior competitor or ordering mismatch")
    checked := checked+1
  IO.println s!"PASS witnesses={checked}"
