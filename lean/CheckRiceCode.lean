import TSPred.RiceCode
open TSPred.R16.RiceCode TSPred.R8Minimax

def main : IO Unit := do
  let input ← IO.getStdin
  let mut k := 0
  let mut range := 0
  let mut lastCut := 11
  let mut d : Int := 0
  let mut groups := 0
  let mut count := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let tag::rest := line.trimAscii.toString.splitOn " " | throw (IO.userError "empty code record")
    let ints ← rest.mapM fun s => do
      let some v := s.toInt? | throw (IO.userError "bad code integer")
      pure v
    if tag=="g" then
      let [p,r] := ints | throw (IO.userError "bad group")
      if p<0 || r<1 || r>15 || p>r then throw (IO.userError "bad range")
      k := p.toNat
      range := r.toNat
      lastCut := 11
      groups := groups+1
      continue
    let c::v::orig::diff::fields := ints | throw (IO.userError "bad symbol")
    if tag != "r" || groups==0 || !(c==0 || c==2 || c==10) || v<0 || v.toNat>2^range ||
       fields.length != 15 || fields.any (· < 0) then throw (IO.userError "bad code fields")
    let cut := c.toNat
    let x := v.toNat
    if cut != lastCut then d := 0
    if diff != d || orig != (riceLength x k range : Int) then throw (IO.userError "native rate evidence")
    for (expected,i) in [k,k-1,choose k d,bypassUp k range cut,regularDown k cut].zipIdx do
      let word := encode expected range x
      if [expected,size word,packed word] != ((fields.drop (3*i)).take 3).map Int.toNat ||
         decode expected word != x || word.suffixValue ≥ 2^word.suffixWidth then
        throw (IO.userError s!"native EP word or parameter differs at {count}")
    d := d + (size (encode (k-1) range x) : Int) - orig
    lastCut := cut
    count := count+1
  IO.println s!"PASS words={5*count} groups={groups}"
