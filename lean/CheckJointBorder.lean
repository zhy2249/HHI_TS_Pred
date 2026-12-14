import TSPred.JointBorder
open TSPred.JointBorder
open TSPred.SilentTrials
open TSPred.ExposureShift (Moments norm)
open TSPred.PrefixInnovation (M)

def near (f a k : Int) : Bool :=
  a>0 && a*(2*k-1)≤2*f && 2*f≤a*(2*k+1)

def same (a b : Moments) : Bool := a.w=b.w && a.h=b.h && a.xx=b.xx && a.r=b.r && a.t=b.t

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "witness"
  let file ← IO.FS.Handle.mk path .read
  let mut price : Array (Int × Int):=#[]
  let mut centers : Array Moments:=#[]
  let mut stats:=Array.replicate 56 ({}:Moments)
  let mut model : Array (Int × Int):=#[]
  let mut s : Gram:={}
  let mut expected : Gram:={}
  let mut mask : Array (Array Int):=#[]
  let mut train:=false
  let mut dev:=0
  let mut n:=0
  let mut sums:=Array.replicate 7 (0:Int)
  repeat
    let line ← file.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match t with
    | [0,x,y] =>
      unless price.size<512 && centers.size=0 do throw <| IO.userError "price"
      price:=price.push (x,y)
    | [1,w,h,x,r,t] =>
      let a : Moments:=⟨w,h,x,r,t⟩
      unless price.size=512 && centers.size<56 && w≥0 && h≥0 && h≤128*w && norm a≥0 &&
        0≤center a && center a≤128 do throw <| IO.userError "moment"
      centers:=centers.push a
    | [2,a,b,c,f,g,i,j,k,l,u,w] =>
      unless centers.size=56 && model.size=0 do throw <| IO.userError "order"
      let e:=(centers.extract 0 28).toList
      let p:=(centers.extract 28 56).toList
      expected:=⟨a,b,c,f,g⟩
      unless near (M*sumU e) (sumV e) i && near (M*sumU p) (sumV p) j &&
             near f a k && near g c l && 0≤b && -(a-b)≤rx expected u w && rx expected u w≤a-b &&
             -(c-b)≤rz expected u w && rz expected u w≤c-b do throw <| IO.userError "fit"
      model:=#[(0,0),(i,0),(0,j),(k,0),(0,l),(k,l),(u,w)]
      for pair in model do
        unless 0≤pair.1 && pair.1≤2^24 && 0≤pair.2 && pair.2≤2^24 do throw <| IO.userError "range"
    | 3::l::t::k::d =>
      unless -1≤l && l≤3 && -1≤t && t≤3 && 0≤k && k≤2 && model.size=7 && d.length=7 &&
        25*k+5*(l+1)+(t+1)=mask.size do throw <| IO.userError "index"
      let (x,z):=input (centers.extract 0 28) (centers.extract 28 56) l t k.toNat
      let table:=model.map fun (u,w) => delta u w x z
      unless table.toList=d && x.natAbs≤128 && z.natAbs≤128 do throw <| IO.userError "map"
      mask:=mask.push table
    | [4,isFit] =>
      unless mask.size=75 && (isFit=0 || isFit=1) do throw <| IO.userError "coverage"
      train:=isFit=1
      if train then dev:=dev+1
    | 5::l::t::k::j::y::qs =>
      unless -1≤l && l≤3 && -1≤t && t≤3 && 0≤k && k≤2 && 0≤j && j<512 && (y=0 || y=1)
        && qs.length=7 && mask.size=75 do throw <| IO.userError "token"
      let i:=(25*k+5*(l+1)+(t+1)).toNat
      if train then
        let e:=cell 1 l t k.toNat
        let p:=cell 2 l t k.toNat
        if e>0 then stats:=stats.set! e (record stats[e]! (excess l t k.toNat) j.toNat y.toNat)
        if p>0 then stats:=stats.set! (28+p) (record stats[28+p]! (TSPred.BorderMatch.along l t) j.toNat y.toNat)
        let (x,z):=input (centers.extract 0 28) (centers.extract 28 56) l t k.toNat
        let m:=2*j+1
        s:=add s x z (m*(1024-m)) (1024*y-m)
      let fee (v : Nat) := if y=0 then price[v]!.1 else price[v]!.2
      for a in [:7] do
        let q:=row j.toNat mask[i]![a]!
        unless q=qs[a]! && q<512 do throw <| IO.userError s!"row {n}"
        sums:=sums.set! a (sums[a]!+fee q-fee j.toNat)
      n:=n+1
    | _ => throw <| IO.userError "arity"
  unless n>0 && dev=2 && s=expected && mask.size=75 do throw <| IO.userError "wrong moments"
  for i in [:56] do
    unless same centers[i]! stats[i]! do throw <| IO.userError "wrong center"
  IO.println (s!"n={n} charges=" ++ String.intercalate " " (sums.toList.map toString))
