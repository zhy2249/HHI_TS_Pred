import TSPred.SoftSyndrome
open TSPred.TerminalSign TSPred.SoftSyndrome

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "expected finite terminal prices"
  let mut n:=0
  for l in (← IO.FS.readFile path).splitOn "\n" do
    if l.isEmpty then continue
    let some (md::sg::an::z::o::silence::mask::oldrate::bestval::corrected::same::vs):=(l.splitOn " ").mapM String.toInt?
      | throw <| IO.userError "bad priced survivors"
    let count:=if md==1 then 4 else 8
    unless (md==1 || md==2) && vs.length==count && an≥0 && an<count && sg≥0 && sg≤1 && 0≤z && z≤327680 && 0≤o && o≤327680 do
      throw <| IO.userError "invalid finite problem"
    let cs:=((List.range count).zip vs).map fun pair=>Candidate.mk (pair.1:Int) pair.2 (mask.toNat.testBit pair.1) (bit md.toNat pair.1)
    let v:=low silence (cs.map (adjusted z o sg.toNat))
    let anchor:=cs[an.toNat]!
    unless anchor.j==0 && v==bestval && v-(if anchor.hide then oldrate-32768 else 0)==corrected &&
      same==(if adjusted z o sg.toNat anchor==v then 1 else 0) do throw <| IO.userError s!"soft terminal mismatch {n}"
    n:=n+1
  unless n>0 do throw <| IO.userError "empty soft check"
  IO.println s!"native_soft_grid_witnesses={n}"
