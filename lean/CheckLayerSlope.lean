import TSPred.LayerSlope
open TSPred.LayerSlope TSPred.SequentialDensity TSPred.PrefixInnovation

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "need picture data"
  let mut prices : Array (Int × Int) := #[]
  let mut t : Int := 0
  let mut model : Model:=zero
  let mut active := none
  let mut current : Stats:={}
  let mut k : Int:=0
  let mut frames := 0
  let mut n := 0
  let mut sum : Int := 0
  let handle ← IO.FS.Handle.mk file .read
  repeat
    let line ← handle.getLine
    if line.isEmpty then break
    let some r:=(line.trimAscii.toString.splitOn " ").mapM String.toInt?
      | throw <| IO.userError "invalid record"
    match r with
    | [0,l,r] => prices:=prices.push (l,r)
    | [1,origin,w] =>
      unless w>0 && origin≠0 && w=prior origin do throw <| IO.userError "prior"
      t:=w
    | [2] =>
      active:=none
      model:=zero
      current:={}
    | [3,poc,layer,u,v,slopeVal] =>
      if let some old:=active then model:=write model old current
      let idx:=key poc.toNat layer.toNat
      let x:=model idx
      unless 1≤poc && poc≤64 && 0≤layer && layer<6 && x.u=u && x.v=v &&
          t>0 && coefficient t x=slopeVal && slopeVal.natAbs≤1073741824 do
        throw <| IO.userError "prior picture state"
      k:=slopeVal
      current:={}
      active:=some idx
      frames:=frames+1
    | [j,b,s,q,cost] =>
      unless 0≤j && j<512 && (b=0 || b=1) && active.isSome && prices.size=512 &&
          s.natAbs≤1024 && target ⟨1,s⟩ j k=q && 0≤q && q<512 do throw <| IO.userError "bin"
      let price (x : Int) := if b=1 then prices[x.toNat]!.2 else prices[x.toNat]!.1
      unless price q-price j=cost do throw <| IO.userError "cost"
      sum:=sum+cost
      n:=n+1
      current:=update current s ⟨j,b=1⟩
    | _ => throw <| IO.userError "fields"
  IO.println s!"pictures={frames} events={n} delta_q15={sum}"
