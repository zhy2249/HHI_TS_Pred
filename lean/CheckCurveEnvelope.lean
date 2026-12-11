import TSPred.CurveEnvelope
open TSPred.CurveEnvelope

def curve (x : Array Rat) (b : Array Box) : Option Box := do
  let h:=#[x[1]!-x[0]!,x[2]!-x[1]!,x[3]!-x[2]!]
  if h.any (·≤0) then return ← none
  let d:=(Array.range 3).map fun i=> scale h[i]!⁻¹ (sub b[i+1]! b[i]!)
  if d.any (fun v=>v.lo≤0) then return ← none
  let edgeAt :=fun a b s t=> edge ((2*a+b)/(a+b)) (a/(a+b)) s t
  let inter :=fun a b s t=> harmonicBox (2*b+a) (b+2*a) s t
  let m:=#[edgeAt h[0]! h[1]! d[0]! d[1]!,inter h[0]! h[1]! d[0]! d[1]!,
            inter h[1]! h[2]! d[1]! d[2]!,edgeAt h[2]! h[1]! d[2]! d[1]!]
  let area:=(Array.range 3).foldl (fun (v:Box) i=>add v (segment h[i]! b[i]! b[i+1]! m[i]! m[i+1]!)) (exact 0)
  return scale (x[3]!-x[0]!)⁻¹ area

def parts (v : Box) := #[halfLo (halfLo v),halfHi (halfLo v),halfLo (halfHi v),halfHi (halfHi v)]

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected quality/uncertainty curves"
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some ns:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "invalid exact ratios"
    if ns.length != 26 then throw <| IO.userError "expected x, both log rates and error cap"
    let data:=ns.toArray
    let r:=fun (i:Nat)=>(data[2*i]! : Rat)/(data[2*i+1]! : Rat)
    let x:=(Array.range 4).map r
    let base:=(Array.range 4).map (fun i=>exact (r (i+4)))
    let center:=(Array.range 4).map (fun i=>r (i+8))
    let g:=r 12
    if g<0 then throw <| IO.userError "negative log error"
    let some anchor:=curve x base | throw <| IO.userError "invalid original PCHIP"
    let some point:=curve x (center.map exact) | throw <| IO.userError "invalid nominal PCHIP"
    unless anchor.lo==anchor.hi && point.lo==point.hi do throw <| IO.userError "nondegenerate singleton"
    let mid:=point.lo-anchor.lo
    let boxes:=center.map fun a=>parts ⟨a-g,a+g⟩
    let mut low:=mid
    let mut high:=mid
    let mut n:=0
    for a in boxes[0]! do
      for b in boxes[1]! do
        for c in boxes[2]! do
          for d in boxes[3]! do
            let some v:=curve x #[a,b,c,d] | throw <| IO.userError "nonpositive secant within uncertainty box"
            low:=min low (v.lo-anchor.hi)
            high:=max high (v.hi-anchor.lo)
            n:=n+1
    IO.println s!"{n} {mid.num} {mid.den} {low.num} {low.den} {high.num} {high.den}"
