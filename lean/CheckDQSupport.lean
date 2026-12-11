import TSPred.DependentSupport
open TSPred.DependentSupport TSPred.NativePartition

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected native DQ witnesses"
  let mut count := 0
  let mut aliases := 0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some xs := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "bad number"
    unless xs.length == 36 do throw <| IO.userError s!"expected 36 fields, got {xs.length}"
    let v := xs.toArray
    if v[1]! >= 3 then throw <| IO.userError "invalid DQ mode"
    let dq : Fin 3 := ⟨v[1]! % 3, Nat.mod_lt _ (by decide)⟩
    let st := v[2]!
    let st0 := transition (table dq) st 0
    let bases := fun (i : Fin 4) => v[14+i.val]!
    let id := ctxId bases st (v[0]! == 1) v[4]! (xs.drop 18 |>.take 5)
    let lastId := ctxId bases st0 (v[0]! == 1) v[5]! (xs.drop 23 |>.take 5)
    let m : Model := ⟨v[28]!,v[29]!,v[30]!,v[31]!,v[32]!,v[33]!,v[34]!,v[35]!⟩
    let terminal := raw (if id==lastId then step m false else m)
    unless v[14]! == v[16]! && st < 8 && st0 == v[3]! && id == v[7]! && lastId == v[8]! && terminal == v[10]! &&
      proposed 1 v[9]! terminal == v[11]! && proposed 2 v[9]! terminal == v[12]! do
      throw <| IO.userError s!"DQ/slot/terminal mismatch at witness {count}"
    count := count+1
    if id==lastId then aliases:=aliases+1
  unless count>0 do throw <| IO.userError "empty DQ trace"
  IO.println s!"DQ_witnesses={count} same_context={aliases}"
