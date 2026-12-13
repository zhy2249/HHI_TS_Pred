import TSPred.StoppedInnovation
open TSPred.PrefixInnovation

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "need the TS score witness"
  let mut rows : Array (Int × Int) := #[]
  let mut k : Int := 0
  let mut u : Int := 0
  let mut v : Int := 0
  let mut cnt : Nat := 0
  let mut pos : Int := 0
  let mut delta : Int := 0
  let mut st : State := {}
  let mut train := false
  let mut start := false
  let mut stopped := false
  let mut groups := 0
  let handle ← IO.FS.Handle.mk path .read
  repeat
    let line ← handle.getLine
    if line.isEmpty then break
    let some record := (line.trimAscii.toString.splitOn " ").mapM String.toInt?
      | throw <| IO.userError "parse error"
    match record with
    | [0,x,y] =>
      unless rows.size<512 && !start do throw <| IO.userError "invalid price count"
      rows:=rows.push (x,y)
    | [1,slope] =>
      unless !start && rows.size=512 && slope.natAbs≤1073741824 do throw <| IO.userError "invalid slope"
      k:=slope
      start:=true
    | [1,slope,100] =>
      unless !start && rows.size=512 && slope.natAbs≤1073741824 do throw <| IO.userError "invalid stopped slope"
      k:=slope
      start:=true
      stopped:=true
    | [2,t] =>
      unless start && (t=0 || t=1) do throw <| IO.userError "training designation"
      train:=t=1
      pos:=0
      st:={}
    | [i,h,s,j,b,q,cost] =>
      if i=0 then
        st:={}
        pos:=0
        groups:=groups+1
      unless start && i=pos && i<16 && st.hits=h && st.score=s && j≥0 && j≤511 &&
          (b=0 || b=1) && q=target st j k && q≥0 && q≤511 do
        throw <| IO.userError s!"malformed TS prefix or effective row at {cnt}"
      let e : Event := ⟨j,b=1⟩
      let price (x : Int) := if e.bit then rows[x.toNat]!.2 else rows[x.toNat]!.1
      unless cost=price q-price j do throw <| IO.userError "Q15 mismatch"
      if train then
        u:=u+cov st e
        v:=v+norm st j
      delta:=delta+cost
      st:=if stopped then TSPred.StoppedInnovation.update st e else advance st e
      pos:=pos+1
      cnt:=cnt+1
    | _ => throw <| IO.userError "invalid witness row"
  unless v>0 && v*(2*k-1)≤2*M*u && 2*M*u≤v*(2*k+1) do
    throw <| IO.userError "slope does not minimize the fixed training surrogate"
  IO.println s!"groups={groups} events={cnt} u={u} v={v} k={k} delta_q15={delta}"
