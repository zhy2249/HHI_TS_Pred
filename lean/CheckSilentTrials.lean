import TSPred.BorderMatch
open TSPred.SilentTrials
open TSPred.ExposureShift (Moments norm cov)

def main (args : List String) : IO Unit := do
  let edges := args.drop 1 == ["borders"]
  unless args.length=1 || (args.length=2 && edges) do throw <| IO.userError "state file"
  let path:=args[0]!
  let input ← IO.FS.Handle.mk path .read
  let mut price : Array (Int × Int):=#[]
  let mut model : Array Moments:=#[]
  let mut slopes : Array Int:=#[]
  let mut stats:=Array.replicate 84 ({}:Moments)
  let mut n:=0
  let mut train:=false
  let mut dev:=0
  let mut sums:=Array.replicate 3 (0:Int)
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match t with
    | [0,a,b] =>
      unless model.size=0 && price.size<512 do throw <| IO.userError "cost table"
      price:=price.push (a,b)
    | [1,w,h,x,r,t] =>
      let a : Moments:=⟨w,h,x,r,t⟩
      unless price.size=512 && model.size<84 && w≥0 && h≥0 && h≤128*w && norm a≥0 &&
        0≤center a && center a≤128 do throw <| IO.userError "moment"
      model:=model.push a
    | [2,u,v,k] =>
      let i:=28*slopes.size
      let cells:=(model.extract i (i+28)).toList
      unless slopes.size<3 && model.size=84 && sumU cells=u && sumV cells=v && v>0 &&
        v*(2*k-1)≤2*4294967296*u && 2*4294967296*u≤v*(2*k+1) && k.natAbs≤2^24 do
        throw <| IO.userError "invalid optimality certificate"
      slopes:=slopes.push k
    | [3,fit] =>
      unless slopes.size=3 && (fit=0 || fit=1) do throw <| IO.userError "fit"
      train:=fit=1
      if train then dev:=dev+1
    | [4,l,t,k,j,y,a,b,c] =>
      unless -1≤l && l≤3 && -1≤t && t≤3 && 0≤k && k≤2 && 0≤j && j<512 && (y=0 || y=1)
        && slopes.size=3 do throw <| IO.userError "invalid side or bit"
      let targets:=#[a,b,c]
      let fee (i : Nat) := if y=0 then price[i]!.1 else price[i]!.2
      for arm in [:3] do
        let e:=if edges then TSPred.BorderMatch.feature arm l t else excess l t k.toNat
        let g:=cell (if edges then 2 else arm) l t k.toNat
        let index:=arm*28+g
        let q:=row model[index]! slopes[arm]! e j.toNat
        unless g<28 && e≤2 && q<512 && q=targets[arm]! do throw <| IO.userError s!"wrong row {n}"
        if train && g>0 then
          stats:=stats.set! index (record stats[index]! e j.toNat y.toNat)
        sums:=sums.set! arm (sums[arm]!+fee q-fee j.toNat)
      n:=n+1
    | _ => throw <| IO.userError "arity"
  unless n>0 && dev=2 && slopes.size=3 do throw <| IO.userError "coverage"
  for i in [:84] do
    let a:=stats[i]!
    let b:=model[i]!
    unless a.w=b.w && a.h=b.h && a.xx=b.xx && a.r=b.r && a.t=b.t do throw <| IO.userError "changed training"
  if edges then
    IO.println s!"events={n} along={sums[0]!} swapped={sums[1]!} mean={sums[2]!}"
  else
    IO.println s!"events={n} pool={sums[0]!} trials={sums[1]!} matched={sums[2]!}"
