import TSPred.PrefixMixture
open TSPred.PrefixInnovation TSPred.StoppedInnovation TSPred.PrefixMixture

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "need TS mixture events"
  let mut rows : Array (Nat × Nat) := #[]
  let mut mant : Array Nat := #[]
  let mut k : Int := 0
  let mut pos : Int := 0
  let mut st : State := {}
  let mut gate : Evidence := {}
  let mut poc : Int := -1
  let mut cnt := 0
  let mut innerCost : Int := 0
  let mut midCost : Int := 0
  let mut mixCost : Int := 0
  let mut fullCost : Int := 0
  let mut pictures := 0
  let handle ← IO.FS.Handle.mk path .read
  repeat
    let line ← handle.getLine
    if line.isEmpty then break
    let some record := (line.trimAscii.toString.splitOn " ").mapM String.toInt?
      | throw <| IO.userError "bad event"
    match record with
    | [0,x,y] => rows:=rows.push (x.toNat,y.toNat)
    | [1,slope] =>
      unless slope.natAbs≤1073741824 do throw <| IO.userError "invalid slope"
      k:=slope
    | [2] => poc:=-1
    | [pic,i,h,s,j,b,q,c,edge,mix,inner,outer,cost] =>
      if pic≠poc then
        gate:={}
        st:={}
        pictures:=pictures+1
        poc:=pic
        pos:=0
      if i=0 then
        st:={}
        pos:=0
      unless i=pos && i<16 && st.hits=h && st.score=s && j≥0 && j≤511 &&
          (b=0 || b=1) && mant.size=128 && rows.size=512 && pic≥0 &&
          gate.outer=outer && gate.inner=inner do
        throw <| IO.userError s!"invalid prefix at {cnt}"
      let pred:=choose (fun z=>mant[z]!) gate st j.toNat k
      unless pred.full=q && pred.centre=c && pred.edge=edge && pred.row=mix && mix<512 do
        throw <| IO.userError s!"arithmetic row mismatch at {cnt}"
      let price (x : Nat) := if b=1 then rows[x]!.2 else rows[x]!.1
      let delta (x : Nat) := (price x:Int) - price pred.base
      unless cost=delta pred.row do throw <| IO.userError "wrong selected price"
      mixCost:=mixCost+cost
      innerCost:=innerCost+delta pred.edge
      fullCost:=fullCost+delta pred.full
      midCost:=midCost+delta pred.centre
      st:=update st ⟨j,b=1⟩
      gate:=feedback price gate pred
      cnt:=cnt+1
      pos:=pos+1
    | 3::values =>
      unless values.length=128 do throw <| IO.userError "incomplete mantissa"
      mant:=(values.map Int.toNat).toArray
    | _ => throw <| IO.userError "invalid row"
  IO.println s!"pictures={pictures} events={cnt} full={fullCost} mid={midCost} edge={innerCost} mix={mixCost}"
