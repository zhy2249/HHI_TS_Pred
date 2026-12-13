import TSPred.GeometricContrast
open TSPred.GeometricContrast TSPred.BracketOdds

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected origin contrast witness"
  let mut prices : Array (Nat × Nat) := #[]
  let mut maps : Array (Nat × Nat) := #[]
  let mut learned := Array.replicate 2 seed
  let mut d := 0
  let mut e := 0
  let mut trained := false
  let mut change : Int := 0
  let mut total := 0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some v:=(line.splitOn " ").mapM String.toNat? | throw <| IO.userError "input"
    match v with
    | [0,x,y] => prices := prices.push (x,y)
    | [1,a,b,c,h] =>
      unless 0<a && 0<b && 0<c && 0<h do throw <| IO.userError "invalid masses"
      d := a*h
      e := b*c
    | [2,j,u,v] =>
      unless d>0 && e>0 && j=maps.size && j<512 && check d e true j u && check d e false j v do
        throw <| IO.userError "projection threshold mismatch"
      maps:=maps.push (u,v)
    | [3,t,k,j,z,o] =>
      unless prices.size=512 && maps.size=512 && (k=1 || k=2) && j<512 do throw <| IO.userError "range"
      let q := if k=1 then maps[j]!.1 else maps[j]!.2
      let (p,r):=prices[j]!
      let (s,w):=prices[q]!
      change := change+(z:Int)*((s:Int)-p)+(o:Int)*((w:Int)-r)
      total := total+z+o
      if t=1 then
        trained:=true
        let m:=learned[k-1]!
        learned:=learned.set! (k-1) ⟨m.up+o*(1023-2*j),m.down+z*(2*j+1)⟩
    | _ => throw <| IO.userError "record shape"
  if trained then
    let a:=learned[0]!
    let b:=learned[1]!
    unless d=a.up*b.down && e=a.down*b.up do throw <| IO.userError "fit mismatch"
  IO.println s!"events={total} delta_q15={change}"
