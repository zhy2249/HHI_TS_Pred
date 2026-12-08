import TSPred.RiceTail
open TSPred.R16 TSPred.R16.RiceTail TSPred.R8Minimax

def main : IO Unit := do
  let input ← IO.getStdin
  let mut rice := 0
  let mut bits := 0
  let mut groups := 0
  let mut events := 0
  let mut h : History := {}
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let tag::rest := line.trimAscii.toString.splitOn " " | throw (IO.userError "empty Rice record")
    let ns ← rest.mapM fun s => do
      let some n := s.toNat? | throw (IO.userError "invalid Rice integer")
      pure n
    match tag,ns with
    | "g", [k,range] =>
      if range < 1 || range > 15 || k > range then throw (IO.userError "unsupported native range")
      rice := k
      bits := range
      groups := groups+1
      h := {}
    | "r", [cut,p,v,b,one,b1,two,b2] =>
      if groups == 0 || !(cut==0 || cut==2 || cut==10) ||
         (if cut==0 then p != 0 else !(p==cut || p==cut+1)) || p ≥ 2^bits || v > 2^bits then
        throw (IO.userError "invalid native Rice prefix")
      let cap := limit bits cut p
      for (again,wire,native) in [(false,one,b1),(true,two,b2)] do
        let (sent,next) := encodeStep h again rice cut cap v
        let (original,restored) := decodeStep h again rice cut cap wire
        if sent != wire || original != v || next != restored || riceLength v rice bits != b ||
           riceLength sent rice bits != native ||
           (cut==0 && ((wire == 0) != (v == 0))) || (wire > cap && wire != v) then
          throw (IO.userError s!"native Rice price or inverse differs at {events}")
      h := advance h cut rice v
      events := events+1
    | _,_ => throw (IO.userError "malformed Rice event")
  IO.println s!"PASS events={events} groups={groups}"
