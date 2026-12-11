import TSPred.NativeMagnitudeGate
open TSPred.NativeMagnitudeGate
def main (args : List String) : IO Unit := do
  let [p]:=args | throw <| IO.userError "expected actual TS amplitude states"
  let mut n:=0
  for line in (← IO.FS.readFile p).splitOn "\n" do
    if line.isEmpty then continue
    let some row:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "invalid actual TS state"
    let [l,u,r,a,encoded,gate]:=row | throw <| IO.userError "incomplete actual TS state"
    let pred:=native l u
    unless r≥0 && a≥0 && inverse pred r.toNat==a.toNat && rank pred a.toNat==encoded.toNat &&
      gate==(if a.toNat==max 1 pred then 1 else 0) && encoded==r do throw <| IO.userError "native magnitude or nomination gate differs"
    n:=n+1
  if n==0 then throw <| IO.userError "no applicable TS levels"
  IO.println s!"native_TS_rank_gate_witnesses={n}"
