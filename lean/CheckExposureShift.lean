import TSPred.ExposureShift
open TSPred.ExposureShift
open TSPred.BracketOdds (Mass)
open TSPred.CausalGate (advance forecast)

def flush (m : Array Moments) (sum : Array (Int × Int)) : Array (Int × Int) := Id.run do
  let mut out:=sum
  for g in [:14] do
    let (u,v):=out[g]!
    out:=out.set! g (u+cov m[g]!,v+norm m[g]!)
  return out

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "exposure records required"
  let input ← IO.FS.Handle.mk path .read
  let mut prices : Array (Nat × Nat) := #[]
  let mut mant : Array Nat := #[]
  let mut certs : Array (Int × Int × Int) := #[]
  let mut scores:=Array.replicate 14 (0:Int)
  let mut weights:=Array.replicate 14 ({}:Centroid)
  let mut stats:=Array.replicate 14 ({}:Moments)
  let mut sums:=Array.replicate 14 ((0:Int),(0:Int))
  let mut learn:=false
  let mut pic : Int := -1
  let mut n:=0
  let mut raw : Int:=0
  let mut mix : Int:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some vals:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    if let [2,u,v,k]:=vals then
      unless k≥0 && k≤2^24 &&
        ((k=0 && u≤0 && 0≤v) || (0<v && v*(2*k-1)≤2*4294967296*u && 2*4294967296*u≤v*(2*k+1))) do
        throw <| IO.userError "uncertified slope"
      certs:=certs.push (u,v,k)
      continue
    unless vals.all (·≥0) do throw <| IO.userError "domain"
    match vals.map Int.toNat with
    | [0,v] => mant:=mant.push v
    | [1,u,v] => prices:=prices.push (u,v)
    | [3,dev] =>
      unless certs.size=14 && prices.size=512 && mant.size=128 && dev<2 do throw <| IO.userError "inputs"
      learn:=dev=1
      pic:= -1
    | [4,c,depth,w,h,lim,en,sbt,bd,ip,si,prior,poc,g,j,y,total,height,biased,q,m] =>
      if pic≠(poc:Int) then
        pic:=poc
        sums:=flush stats sums
        stats:=Array.replicate 14 {}
        weights:=Array.replicate 14 {}
        scores:=Array.replicate 14 0
      let x : TSPred.RootSupport.Input:=⟨c,depth,w,h,lim,en=1,sbt=1,bd=1,ip=1,si=1,prior=1⟩
      let a:=Nat.log2 w + Nat.log2 h
      let exposure:=64*a
      unless c<3 && ip<2 && si<2 && prior<2 && en=1 && sbt=0 && bd=0 && lim≤5 && a≤10 &&
          w*h=2^a && g<14 && j<512 && y<2 && slot x=some g && !TSPred.RootSupport.forcedY x do
        throw <| IO.userError s!"stage at {n}"
      let v:=variance j
      let point:=add weights[g]! exposure v
      let z:=signal point exposure
      let dest:=applyShift j certs[g]!.2.2 z
      let predicted:=forecast (fun a=>mant[a]!) scores[g]! j dest
      unless total=point.w && height=point.h && z+640=biased && dest=q && predicted=m &&
          q<512 && m<512 do throw <| IO.userError s!"state at {n}"
      if learn then
        let e:=1024*(y:Int)-(2*(j:Int)+1)
        stats:=stats.set! g (observe stats[g]! exposure v e)
      let price (i : Nat) := if y=1 then prices[i]!.2 else prices[i]!.1
      weights:=weights.set! g point
      scores:=scores.set! g (advance scores[g]! (price j) (price q))
      raw:=raw+price q-price j
      mix:=mix+price m-price j
      n:=n+1
    | _ => throw <| IO.userError "arity"
  sums:=flush stats sums
  for g in [:14] do
    let (u,v,k):=certs[g]!
    unless sums[g]! = (u,v) && k≥0 do throw <| IO.userError s!"training at {g}"
  IO.println s!"events={n} raw={raw} mix={mix}"
