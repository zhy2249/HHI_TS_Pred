import TSPred.OfferSet
open TSPred.R18.OfferSet

private def number (s : String) : IO Nat := do
  let some n := s.toNat? | throw (IO.userError "invalid bank field")
  return n

def main : IO Unit := do
  let input ← IO.getStdin
  let mut count := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let [scope,mask,p,a,b,c,d,u,v,w,best,gain] ← (line.trimAscii.toString.splitOn " ").mapM number |
      throw (IO.userError "invalid bank width")
    if scope>1 || mask=0 || mask>7 || best>3 || [p,a,b,c,d,gain].any (· ≥ 0x7ff0000000000000) then
      throw (IO.userError "invalid binary64 input")
    let values := #[a,b,c,d]
    let codes := #[0,u,v,w]
    for i in [1:4] do
      let code := codes[i]!
      if code>i || codes[code]! != code || values[code]! != values[i]! then
        throw (IO.userError "identical coefficients gave different prices")
    let pair := observe p.toUInt64 a.toUInt64 b.toUInt64 c.toUInt64 d.toUInt64 mask
    if pair.1 != best || pair.2.toNat != gain then
      throw (IO.userError "offer result mismatch")
    count := count+1
  IO.println s!"PASS {count}"
