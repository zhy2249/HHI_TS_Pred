import TSPred.EndpointScale
open TSPred.EndpointScale
open TSPred.ExposureShift (Moments Centroid cov norm variance observe)

def weights (g : Nat) : Array Nat :=
  let n:=multiplicity g
  #[if n=2 then 1 else 0,if n=1 then 1 else 0,if n=0 then 1 else 0,n,unseen g]

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "endpoint witness"
  let input ← IO.FS.Handle.mk path .read
  let mut price : Array (Int × Int):=#[]
  let mut cert : Array (Int × Int × Int):=#[]
  let mut s := Array.replicate 7 ({}:Centroid)
  let mut train:=false
  let mut stats:=Array.replicate 7 ({}:Moments)
  let mut u:=Array.replicate 5 (0:Int)
  let mut v:=Array.replicate 5 (0:Int)
  let mut charges:=Array.replicate 5 (0:Int)
  let mut n:=0
  let mut active:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? |
      throw <| IO.userError "parse"
    match t with
    | [0,a,b] => price:=price.push (a,b)
    | [1,a,b,k] =>
      unless b>0 && k≥0 && k≤2^23 && ((k=0 && a≤0) ||
        (b*(2*k-1)≤2*4294967296*a && 2*4294967296*a≤b*(2*k+1))) do
        throw <| IO.userError "slope"
      cert:=cert.push (a,b,k)
    | [2,learning] =>
      unless price.size=512 && cert.size=5 do throw <| IO.userError "inputs"
      for g in [:7] do
        let m:=stats[g]!
        for i in [:5] do
          let weight : Int:=(weights g)[i]!
          u:=u.set! i (u[i]!+weight*cov m)
          v:=v.set! i (v[i]!+weight*weight*norm m)
      train:=learning=1
      s:=Array.replicate 7 {}
      stats:=Array.replicate 7 {}
    | [3,dl,dr,l,r,area,id,b,y,w,h,one,several,effective,fresh] =>
      unless 0≤dl && 0≤dr && area≥1 && area≤1024 && 0≤b && b<512 && (y=0 || y=1) &&
          (if dl=0 then l= -1 else 0≤l && l≤area) && (if dr=0 then r= -1 else 0≤r && r≤area) do
        throw <| IO.userError "reference"
      let g:=label dl.toNat dr.toNat l r
      let j:=b.toNat
      let a:=area.toNat
      unless g=id && g≤7 do throw <| IO.userError "wrong group"
      if g=7 then
        unless w=0 && h=0 && one=b && several=b && effective=b && fresh=b do throw <| IO.userError "bypass"
      else
        let point:=update s[g]! a j
        s:=s.set! g point
        unless point.w=w && point.h=h do throw <| IO.userError "centre"
        if train then stats:=stats.set! g (observe stats[g]! (64*a.log2) (variance j) (1024*y-2*b-1))
        let arm:=2-multiplicity g
        let row (i : Nat) := response point a j ((weights g)[i]! * cert[i]!.2.2)
        unless row arm=several && row 3=effective && row 4=fresh &&
           (if arm=1 then several else b)=one do throw <| IO.userError s!"row {n}"
        let fee (q : Nat):=if y=1 then price[q]!.2 else price[q]!.1
        for i in [arm,3,4] do
          unless row i<512 do throw <| IO.userError "invalid selection"
          charges:=charges.set! i (charges[i]!+fee (row i)-fee j)
        active:=active+1
      n:=n+1
    | _ => throw <| IO.userError "arity"
  for z in [:5] do
    unless cert[z]!.1=u[z]! && cert[z]!.2.1=v[z]! do throw <| IO.userError "training"
  IO.println s!"n={n} active={active} charges={String.intercalate " " (charges.toList.map toString)}"
