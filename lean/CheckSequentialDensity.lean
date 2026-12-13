import TSPred.SequentialDensity
open TSPred.SequentialDensity TSPred.PrefixInnovation

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected ordered C++ trace"
  let mut prices : Array (Int × Int) := #[]
  let mut t : Int := 0
  let mut x : Stats := {}
  let mut n := 0
  let mut groups := 0
  let mut sum : Int := 0
  let handle ← IO.FS.Handle.mk path .read
  repeat
    let line ← handle.getLine
    if line.isEmpty then break
    let some r:=(line.trimAscii.toString.splitOn " ").mapM String.toInt?
      | throw <| IO.userError "invalid line"
    match r with
    | [0,l,r] => prices:=prices.push (l,r)
    | [1,k,w] =>
      unless w>0 && k≠0 && w=prior k do throw <| IO.userError "prior"
      t:=w
    | [2] => x:={};groups:=groups+1
    | [j,b,s,k,q,cost] =>
      unless 0≤j && j<512 && (b=0 || b=1) && 0≤q && q<512 && t>0 && groups>0 &&
          s.natAbs≤1024 && k.natAbs≤1073741824 && prices.size=512 &&
          k=slope t x s j && q=row t x s j do throw <| IO.userError s!"prediction {n}"
      let price (idx : Int) := if b=1 then prices[idx.toNat]!.2 else prices[idx.toNat]!.1
      unless price q-price j=cost do throw <| IO.userError "price mismatch"
      sum:=sum+cost
      x:=update x s ⟨j,b=1⟩
      n:=n+1
    | _ => throw <| IO.userError "fields"
  IO.println s!"segments={groups} events={n} delta_q15={sum}"
