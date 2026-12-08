import TSPred.CF2Price
open TSPred.R16 TSPred.R16.CF2Price

private def nat (s : String) : IO Nat := do
  let some x := s.toNat? | throw (IO.userError s!"bad input {s}")
  return x

private def trialOf : List Nat → IO Trial
  | [a,c,s,b] => pure ⟨a,c.toUInt64,s.toUInt64,b⟩
  | _ => throw (IO.userError "bad native winner")

def main : IO Unit := do
  let input ← IO.getStdin
  let mut seen := 0
  let mut differences := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let v ← (line.trimAscii.toString.splitOn " ").mapM nat
    let src::scale::bits::range::p::rice::limited::last::signPrice::s0::s1::g0::g1::p0::p1::
      lb::eb::vScaled::d0::n::rest := v | throw (IO.userError "short record")
    let s : CF2Price.Site := ⟨src,scale,bits,range,p,rice,limited == 1,last == 1,signPrice,
      (s0,s1),(g0,g1),(p0,p1),lb.toUInt64,eb.toUInt64⟩
    let q := levels s
    if n == 0 || (rest.length != n+8 && rest.length != n+16) || bits < 1 || bits ≥ 31 || range < 1 || range > 15 ||
       rice > range || limited > 1 || last > 1 || q.any (fun a => a*2^bits ≥ 2^31) then
      throw (IO.userError "outside native integer domain")
    if q != rest.take n || scaled s != vScaled || (distortion s 0).toBits.toNat != d0 then
      throw (IO.userError s!"integer candidate or distortion at {seen}")
    let encoded := rest.drop n
    let (full,nativeTrials) : Option GreaterFour × List Nat :=
      if encoded.length == 16 then
        (some ⟨(encoded[0]!,encoded[1]!),(encoded[2]!,encoded[3]!),
               (encoded[4]!,encoded[5]!),(encoded[6]!,encoded[7]!)⟩,encoded.drop 8)
      else (none,encoded)
    let first ← trialOf (nativeTrials.take 4)
    let old ← trialOf (nativeTrials.drop 4)
    for (regular,table,native) in [(true,none,first),(full.isSome,full,old)] do
      let (init,others) := options s regular table
      -- Validate the encoded order against the native Float comparison for all
      -- actual alternatives. Reject NaN, infinities and negative price encodings.
      if (init :: others).any (fun t => t.costBits.toNat ≥ 0x7ff0000000000000) ||
         others.foldl chooseTrial init != winner s regular table || winner s regular table != native then
        throw (IO.userError s!"native score differs at {seen}, regular={regular}: {repr (winner s regular table)} vs {repr native}")
    if first.level != old.level then differences := differences + 1
    seen := seen+1
  IO.println s!"PASS scores={seen} different={differences}"
