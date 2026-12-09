import TSPred.PricePolarity

open TSPred TSPred.R17

private def parse (s : String) : IO Nat := do
  let some x := s.toNat? | throw (IO.userError s!"invalid number {s}")
  return x

private def magnitude (s : String) : IO Nat := do
  let some x := s.toInt? | throw (IO.userError "invalid coefficient")
  if x < -32768 || x > 32767 then throw (IO.userError "signed range")
  return x.natAbs

structure Totals where
  blocks : Nat := 0
  events : Nat := 0
  flips : Nat := 0
  parent : Nat := 0
  alternative : Nat := 0
  frozen : Nat := 0

private def checkTU (values : List String) (events : Array (List Nat)) (start : Totals) (price : Bool) : IO Totals := do
  let [_picture,comp,w,h,gw,gh,final] ← (values.take 7).mapM parse | throw (IO.userError "TU header")
  if w==0 || h==0 || w>32 || h>32 || comp>2 || gw==0 || gh==0 || gw*gh>16 ||
      w%gw != 0 || h%gh != 0 || values.length != 7+2*w*h then throw (IO.userError "geometry")
  let scan := (← ((values.drop 7).take (w*h)).mapM parse).toArray
  let q := (← (values.drop (7+w*h)).mapM magnitude).toArray
  let mut seen := Array.replicate (w*h) false
  let mut remaining := R16.initialBudget w h
  let mut totals := start
  let mut cursor := 0
  let n := gw*gh
  for group in [:w*h/n] do
    let mut ranks := #[]
    let mut high := #[]
    let mut bounds := Array.replicate 16 Bound.small
    let firstPos := scan[group*n]!
    for j in [:n] do
      let k := scan[group*n+j]!
      let x := k%w
      let y := k/w
      if k≥w*h || seen[k]! || (x>0 && !seen[k-1]!) || (y>0 && !seen[k-w]!) ||
          x/gw != firstPos%w/gw || y/gh != firstPos/w/gh then throw (IO.userError "noncausal group")
      let p := max (if x>0 then q[k-1]! else 0) (if y>0 then q[k-w]! else 0)
      high := high.push p
      ranks := ranks.push (encodeLevel p q[k]!)
      seen := seen.set! k true
    let (cuts,after) := R16.groupPlan ranks.toList remaining
    let mut firstLeft := remaining
    let mut nonzero := false
    for j in [:n] do
      let s := group*n+j
      let k := scan[s]!
      let x := k%w
      let y := k/w
      let slot := (y%gh)*gw + x%gw
      let m := ranks[j]!
      let cut := cuts[j]!
      if cut==2 || cut==10 then
        firstLeft := firstLeft-R16.passOneBins m (j+1==n) nonzero
        if m==0 then continue
        nonzero := true
        let left := if x==0 then .small else if x%gw==0 then exactBound q[k-1]! else bounds[slot-1]!
        let up := if y==0 then .small else if y%gh==0 then exactBound q[k-w]! else bounds[slot-gw]!
        let d := merge left up
        let some [pos,_,nativeSlot,tag,raw,par,coded,p0,p1,a0,a1,rem,init,reset] := events[cursor]? |
          throw (IO.userError "missing native event")
        let label := if price then PricePolarity.polarity d (a0,a1) else d
        let frozenLabel := if price then PricePolarity.polarity d (p0,p1) else d
        let word := pack cut.toNat label m
        if pos != s || nativeSlot != slot || d.index != tag || raw != (gt m).toNat ||
            par != word.par.toNat || coded != word.error.toNat || rem != firstLeft ||
            init>1 || reset>1 || (d==.large && high[j]!≤1) || (d==.small && high[j]!>1) then
          throw (IO.userError s!"native magnitude prefix mismatch at TU {start.blocks} scan {s}")
        let g := flip label (coded==1)
        if g != gt m || readRank label word != m || restored cut.toNat high[j]! q[k]! label != q[k]! ||
            cost (prices label (a0,a1)) g != cost (a0,a1) word.error then
          throw (IO.userError "inverse or frozen Q15 price")
        bounds := bounds.set! slot (accept d g word.par)
        cursor := cursor+1
        totals := {totals with
          events := totals.events+1
          flips := totals.flips+(raw != coded).toNat
          parent := totals.parent+cost (p0,p1) g
          alternative := totals.alternative+cost (a0,a1) word.error
          frozen := totals.frozen+cost (prices frozenLabel (p0,p1)) g}
      else if (cut == -1 && q[k]! != 0) || (cut == 0 && restored 0 high[j]! q[k]! .small != q[k]!) then
        throw (IO.userError "inactive coefficient")
    remaining := after
  if cursor != events.size || remaining != final then throw (IO.userError "group budget or event count")
  return {totals with blocks := totals.blocks+1}

def main (args : List String) : IO Unit := do
  if args != [] && args != ["--price"] then throw (IO.userError "unknown replay rule")
  let input ← IO.getStdin
  let mut counts : Totals := {}
  let mut records := #[]
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match line.trimAscii.toString.splitOn " " with
    | "E"::xs => records := records.push (← xs.mapM parse)
    | "TU"::xs =>
      counts ← checkTU xs records counts (!args.isEmpty)
      records := #[]
    | _ => throw (IO.userError "bad tag")
  if !records.isEmpty then throw (IO.userError "truncated TU")
  IO.println s!"PASS {counts.blocks} {counts.events} {counts.flips} {counts.parent} {counts.alternative} {counts.frozen}"
