import TSPred.InterOwner
open TSPred.R16.InterOwner

private def nat (s : String) : IO Nat := do
  let some n := s.toNat? | throw (IO.userError s!"invalid numeral {s}")
  return n

private def point : List String → IO (Point × UInt64)
  | [f,d,s,j,inv,cbf,absSum] => do
    let fields ← [f,d,s,j,inv,cbf,absSum].mapM nat
    let [frac,dist,scale,cost,invalid,flag,mag] := fields | throw (IO.userError "invalid point")
    if frac ≥ 2^64 || dist ≥ 2^64 || scale ≥ 0x7ff0000000000000 ||
        cost ≥ 0x7ff0000000000000 || invalid>1 || flag>1 || mag≥2^31 then
      throw (IO.userError "invalid native inter domain")
    let p : Point := ⟨frac.toUInt64,dist.toUInt64,scale.toUInt64,invalid==1⟩
    if score p != cost.toUInt64 then throw (IO.userError "native inter score mismatch")
    return (p,cost.toUInt64)
  | _ => throw (IO.userError "truncated inter point")

def main : IO Unit := do
  let input ← IO.getStdin
  let mut seen := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let v := line.trimAscii.toString.splitOn " "
    if v.length != 17 then throw (IO.userError "bad inter row")
    let (a,ja) ← point (v.take 7)
    let (b,jb) ← point ((v.drop 7).take 7)
    let old ← nat v[14]!
    let ahead ← nat v[16]!
    let fa := Float.ofBits ja
    let fb := Float.ofBits jb
    let direction := if fb < fa then "-1" else if fa < fb then "1" else "0"
    if old ≥ 0x7ff0000000000000 || ahead > 1 || direction != v[15]! ||
        beatsBoth a b old.toUInt64 != (ahead==1) ||
        score (choose a b) != (if fb < fa then jb else ja) then
      throw (IO.userError s!"native inter comparison at {seen}")
    seen := seen+1
  IO.println s!"PASS owner pairs={seen}"
