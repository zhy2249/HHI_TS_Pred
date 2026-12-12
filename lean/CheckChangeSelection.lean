import TSPred.ChangeSelection
open TSPred.ChangeSelection

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected actual skip price cells"
  let mut n:=0
  for l in (← IO.FS.readFile path).splitOn "\n" do
    if l.isEmpty then continue
    let some v:=(l.splitOn " ").mapM String.toInt? | throw <| IO.userError "invalid cell record"
    let [az,ao,u,v,bz,bo,w,x,cz,co,y,z,s,all,inner,observed,adjust,changed,direct]:=v
      | throw <| IO.userError "incomplete selection allocation"
    let a:Cell:=⟨az,ao,u,v⟩; let b:Cell:=⟨bz,bo,w,x⟩; let c:Cell:=⟨cz,co,y,z⟩
    let t:=count a+count b+count c; let m:=count b+count c
    unless m>0 && t≥m && allCross a b c==all && innerCross a b c==inner && actual a+actual b+actual c==observed &&
      adjust==m*(t*s-all) && changed==m*all-t*inner && direct==t*(inner-m*observed) &&
      adjust+changed+direct==t*m*(s-observed) do throw <| IO.userError "integer two-stage crossing mismatch"
    n:=n+1
  IO.println s!"native_change_selection_cells={n}"
