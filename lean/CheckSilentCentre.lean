import TSPred.SilentCentre
open TSPred.SilentCentre TSPred.SilentExposure
open TSPred.ExposureShift (Moments observe variance cov norm)
open TSPred.BracketOdds (Mass tilt)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "silent-centre witness"
  let input ← IO.FS.Handle.mk path .read
  let mut price : Array (Int × Int):=#[]
  let mut pools : Array Mass:=#[]
  let mut certs : Array (Int × Int × Int):=#[]
  let mut s := Array.replicate 2 ({}:State)
  let mut moments:=Array.replicate 4 ({}:Moments)
  let mut u:=Array.replicate 2 (0:Int)
  let mut v:=Array.replicate 2 (0:Int)
  let mut delta:=Array.replicate 3 (0:Int)
  let mut train:=false
  let mut n:=0
  let mut hits:=0
  let mut expected : Int:=0
  let mut error : Int:=0
  let mut noise : Int:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match t with
    | [0,a,b] => price:=price.push (a,b)
    | [1,a,b] =>
      unless a>0 && b>0 && a<2^40 && b<2^40 do throw <| IO.userError "pool"
      pools:=pools.push ⟨a.toNat,b.toNat⟩
    | [2,a,b,k] =>
      unless b>0 && 0≤k && k≤2^24 && ((k=0 && a≤0) ||
        (b*(2*k-1)≤2*4294967296*a && 2*4294967296*a≤b*(2*k+1))) do
        throw <| IO.userError "slope"
      certs:=certs.push (a,b,k)
    | [3,learning] =>
      unless price.size=512 && certs.size=2 && pools.size=11 do throw <| IO.userError "inputs"
      for i in [:4] do
        let g:=i/2
        u:=u.set! g (u[g]!+cov moments[i]!)
        v:=v.set! g (v[g]!+norm moments[i]!)
      train:=learning=1
      s:=Array.replicate 2 {}
      moments:=Array.replicate 4 {}
    | [4,dl,dr,l,r,area,f,old,b,y,a,q,c] =>
      unless 0≤dl && 0≤dr && area≥1 && area≤1024 && 0≤old && old<512 && 0≤b && b<512 &&
        (y=0 || y=1) && family dl.toNat dr.toNat l r=f do throw <| IO.userError "event"
      let sites:=area.toNat
      let g:=f.toNat
      let prior:=b.toNat
      let index:=cell sites
      let shifted:=if g=0 then prior else tilt pools[index]! prior
      unless shifted=a && shifted<512 do throw <| IO.userError "isotonic row"
      let candidates:=#[prior,shifted]
      let tested:=#[q,c]
      for z in [:2] do
        let j:=candidates[z]!
        let (next,p):=step s[z]! g sites j certs[z]!.2.2
        unless p=tested[z]! && p<512 do throw <| IO.userError s!"transition {n}"
        s:=s.set! z next
        if train && g≠0 then
          let i:=2*z+g-1
          moments:=moments.set! i (observe moments[i]! (64*sites.log2) (variance j) (1024*y-(2*(j:Int)+1)))
      let cost (row : Nat) := if y=1 then price[row]!.2 else price[row]!.1
      let rows:=#[shifted,q.toNat,c.toNat]
      for z in [:3] do delta:=delta.set! z (delta[z]!+cost rows[z]!-cost prior)
      let p:=2*b+1
      let z:=price[prior]!.1-price[old.toNat]!.1
      let o:=price[prior]!.2-price[old.toNat]!.2
      expected:=expected+average p z o
      error:=error+innovation p z o y
      noise:=noise+variation p z o
      n:=n+1
      if g≠0 then hits:=hits+1
    | _ => throw <| IO.userError "arity"
  for z in [:2] do
    unless certs[z]!.1=u[z]! && certs[z]!.2.1=v[z]! do throw <| IO.userError "training mismatch"
  IO.println s!"n={n} hits={hits} delta={String.intercalate " " (delta.toList.map toString)} mean={expected} error={error} variance={noise}"
