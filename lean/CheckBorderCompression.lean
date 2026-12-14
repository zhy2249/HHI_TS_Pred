import TSPred.BorderCompression
open TSPred.BorderCompression
open TSPred.BracketOdds (tilt Mass)
open TSPred.ForcedBreak (parameter)

def main (args : List String) : IO Unit := do
  let [u,v]:=args | throw <| IO.userError "R139 fit"
  let some a:=u.toNat? | throw <| IO.userError "numerator"
  let some b:=v.toNat? | throw <| IO.userError "denominator"
  unless 0<a && a≤b do throw <| IO.userError "fitted range"
  let source : Mass:=⟨a,b⟩
  for m in [1:3] do
    let exact:=parameter source 2 m
    let comp:=small m
    let mut contact : Int:= -1
    unless comp.up*exact.down≤exact.up*comp.down do throw <| IO.userError "upper"
    for j in [:512] do
      let q:=tilt exact j
      let low:=threshold j q
      unless q<512 && low.up*comp.down≤comp.up*low.down && q=tilt comp j do
        throw <| IO.userError "price table"
      if low.up*comp.down=comp.up*low.down then contact:=j
    unless contact≥0 do throw <| IO.userError "not minimal"
    IO.println s!"{m} {comp.up} {comp.down} {contact}"
