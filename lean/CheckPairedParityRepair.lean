import TSPred.PairedParityRepair
open TSPred.DependentSupport TSPred.PairedParityRepair
def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected native pair geometry"
  let mut n:=0
  for l in (← IO.FS.readFile file).splitOn "\n" do
    if l.isEmpty then continue
    let some (md::last::lim::sy::don::vs):=(l.splitOn " ").mapM String.toInt? | throw <| IO.userError "malformed pair input"
    let d:=if md=1 then 2 else 4
    let h:=lim.toNat
    unless (md==1 || md==2) && 0≤lim && lim<16 && lim<last && vs.length==2*(h+1) do throw <| IO.userError "bad extent"
    let t:=table (if md=1 then 1 else 2)
    let mut z:=0
    for i in [1:h+1] do
      if weight d i==1 then z:=(z+vs[2*i]!.natAbs)%2
      if i+d≤h && don.toNat.testBit i then
        let a:=vs[2*i]!;let b:=vs[2*(i+d)]!
        unless (a-b).natAbs==1 do throw <| IO.userError "nonadjacent levels"
        let mut word:=0
        for k in [:d+1] do word:=word+vs[2*(i+d-k)]!.natAbs%2*2^k
        let st:=vs[2*(i+d)+1]!.toNat
        unless walk t (d+1) st word == walk t (d+1) st (word ^^^ (2^d+1)) &&
          walk t (d+1) st word == vs[2*(i-1)+1]!.toNat do throw <| IO.userError "native phase drift"
    unless sy==z do throw <| IO.userError "wrong syndrome"
    n:=n+1
  unless n>0 do throw <| IO.userError "no pair sample"
  IO.println s!"native_state_neutral_CGs={n}"
