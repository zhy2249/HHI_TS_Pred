import TSPred.BinaryPrice
open TSPred TSPred.R16 TSPred.R16.CF2Price TSPred.R17 TSPred.R17.BinaryPrice

private def nat (s : String) : IO Nat := do
  let some v := s.toNat? | throw (IO.userError s!"invalid unsigned integer {s}")
  return v

def main : IO Unit := do
  let stdin ← IO.getStdin
  let mut count := 0
  let mut exchanges := 0
  repeat
    let line ← stdin.getLine
    if line.isEmpty then break
    let fields ← (line.trimAscii.toString.splitOn " ").mapM nat
    let aware::tag::entry::src::scale::bits::range::pred::rice::limited::last::sign::s0::s1::
        g0::g1::a0::a1::p0::p1::lb::eb::vScaled::d0::n::rest := fields |
      throw (IO.userError "short native quantizer record")
    if tag>2 || aware>1 || entry<4 || entry>1792 || n==0 || n>3 || bits<1 || bits≥31 || range>15 ||
        range==0 || rice>range || limited>1 || last>1 || lb≥2^64 || eb≥2^64 then
      throw (IO.userError "native quantizer domain")
    let some bound := [Bound.small,Bound.unknown,Bound.large][tag]? | throw (IO.userError "bad bound")
    let site : CF2Price.Site := ⟨src,scale,bits,range,pred,rice,limited==1,last==1,sign,
      (s0,s1),(g0,g1),(p0,p1),lb.toUInt64,eb.toUInt64⟩
    let table := orient site (label site bound (aware==1))
    if table.gt1 != (a0,a1) then throw (IO.userError "native Q15 label")
    if table.gt1 != site.gt1 then exchanges := exchanges+1
    let q := levels table
    if q != rest.take n || scaled table != vScaled || (distortion table 0).toBits.toNat != d0 ||
        q.any (fun a => a*2^bits ≥ 2^31) then throw (IO.userError "native clipped levels or zero distortion")
    let [b2,b3,b4,b5,b6,b7,b8,b9,chosen,total,sig,bins] := rest.drop n |
      throw (IO.userError "missing price table or winner")
    let four : GreaterFour := ⟨(b2,b3),(b4,b5),(b6,b7),(b8,b9)⟩
    let full := if entry ≥ 8 then some four else none
    let result := select site bound (aware==1) full
    let (zero,others) := options table true full
    if (zero::others).any (fun t => t.costBits.toNat ≥ 0x7ff0000000000000) ||
        others.foldl chooseTrial zero != result || result.level != chosen || result.costBits.toNat != total ||
        result.sigBits.toNat != sig || result.bins != bins then
      throw (IO.userError s!"binary64 or native bins at {count}")
    count := count+1
  IO.println s!"PASS choices={count} exchanged={exchanges}"
