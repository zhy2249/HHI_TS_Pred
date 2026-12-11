import TSPred.HurdleTemplate
open TSPred.HurdleTemplate TSPred.LastMagnitude

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected native local template"
  let mut events:=0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some (kind::n::nz::ex::cap::bucket::w::p::c::m::b::wa::ng::xs) := (line.splitOn " ").mapM String.toNat?
      | throw <| IO.userError "invalid template"
    let s:=collect xs
    unless n==xs.length && s==⟨n,nz,ex,cap⟩ && n≤5 && kind<2 && b<2 &&
           (if kind==0 then min 5 ((nz+ex+1)/2) else min (ng-1) ex)==bucket &&
           forecast w p c==m && posterior w p c (b==1)==wa do
      throw <| IO.userError s!"template/price mismatch at event {events}"
    events:=events+1
  unless events>0 do throw <| IO.userError "empty"
  IO.println s!"native_templates_and_updates={events}"
