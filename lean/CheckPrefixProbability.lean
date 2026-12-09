import TSPred.PrefixProbability

open TSPred.R17 TSPred.R17.PrefixProbability

private def numbers (line : String) : IO (List Nat) := do
  (line.trimAscii.toString.splitOn " ").mapM fun w => do
    let some x := w.toNat? | throw (IO.userError "invalid probability record")
    return x

def main : IO Unit := do
  let input ← IO.getStdin
  let rawTable := (← numbers (← input.getLine)).toArray
  if rawTable.size != 1024 then throw (IO.userError "wrong price table")
  let table := (Array.range 512).map fun i => (rawTable[2*i]!,rawTable[2*i+1]!)
  let mut ctx : Std.HashMap Nat (Model × Model × Model) := {}
  let mut count := 0
  let mut resets := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let [id,raw,s0,s1,u0,u1,r,w,b0,b1,t0,t1,v0,v1,tag,init,reset,c0,c1,staticBit,p0,p1,priceBit,a0,a1] ←
      numbers line | throw (IO.userError "bad probability record")
    if raw>1 || staticBit>1 || priceBit>1 || init+reset>1 || w/8≥5 || w%8≥5 ||
        r>255 || b0>255 || b1>255 || [s0,s1,u0,u1].any (· > 32767) then
      throw (IO.userError "outside native CABAC domain")
    let some d := [Bound.small,Bound.unknown,Bound.large][tag]? | throw (IO.userError "bad bound")
    let before : Model := ⟨s0,s1,u0,u1,r,w,b0,b1⟩
    let after := {before with s0 := t0, s1 := t1, u0 := v0, u1 := v1}
    let (base,fixed,adaptive) ← if init+reset>0 then
        pure (before,before,before)
      else do
        let some prior := ctx[id]? | throw (IO.userError "missing probability context")
        pure prior
    if before != base || step base (raw==1) != after then
      throw (IO.userError s!"native probability update {count}")
    if pricesAt base table != (c0,c1) || pricesAt fixed table != (p0,p1) ||
        pricesAt adaptive table != (a0,a1) then throw (IO.userError s!"Q15 trajectory {count}")
    let g := raw==1
    let e := flip d g
    let label := PricePolarity.polarity d (pricesAt adaptive table)
    let f := flip label g
    if e.toNat != staticBit || f.toNat != priceBit then throw (IO.userError "different transmitted flag")
    ctx := ctx.insert id (after,step fixed e,step adaptive f)
    count := count+1
    resets := resets+reset
  IO.println s!"PASS {count} resets={resets}"
