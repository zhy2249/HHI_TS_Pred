import TSPred.FixedQuality
open TSPred.FixedQuality

def absR (x : Rat) := if x<0 then -x else x
def edge (a b sa sb : Rat) :=
  let v:=((2*a+b)*sa-a*sb)/(a+b)
  if v*sa≤0 then 0 else if sa*sb<0 && absR v>3*absR sa then 3*sa else v

def interior (a b sa sb : Rat) :=
  let w:=2*b+a
  let v:=b+2*a
  if sa*sb>0 then (w+v)/(w/sa+v/sb) else 0

def slopes (x y : Array Rat) : Array Rat :=
  let a:=x[1]!-x[0]!
  let b:=x[2]!-x[1]!
  let c:=x[3]!-x[2]!
  let s:=(y[1]!-y[0]!)/a
  let t:=(y[2]!-y[1]!)/b
  let u:=(y[3]!-y[2]!)/c
  #[edge a b s t, interior a b s t, interior b c t u, edge c b u t]

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected shared-quality curves"
  let mut checked:=0
  for l in (← IO.FS.readFile file).splitOn "\n" do
    if l.isEmpty then continue
    let some ns:=(l.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad rational data"
    let v:=ns.toArray
    unless v.size==26 do throw <| IO.userError "expected 12 input ratios plus the native residual"
    let get:=(fun (i : Nat) => (v[2*i]! : Rat)/(v[2*i+1]! : Rat))
    let x:=#[get 0,get 1,get 2,get 3]
    let a:=#[get 4,get 5,get 6,get 7]
    let b:=#[get 8,get 9,get 10,get 11]
    let am:=slopes x a
    let bm:=slopes x b
    let mut area:Rat:=0
    for i in [:3] do
      let h:=x[i+1]!-x[i]!
      unless h>0 do throw <| IO.userError "unsorted quality"
      area:=area+(6*h*((b[i]!-a[i]!)+(b[i+1]!-a[i+1]!))+h*h*((bm[i]!-am[i]!)-(bm[i+1]!-am[i+1]!)))/12
    let expected:=get 12
    unless absR (area/(x[3]!-x[0]!)-expected) ≤ 1/10000000000 do throw <| IO.userError "native PCHIP integral mismatch"
    checked:=checked+1
  if checked==0 then throw <| IO.userError "empty"
  IO.println s!"shared_quality_PCHIP_curves={checked}"
