import TSPred.OverlapEnvelope
open TSPred.OverlapEnvelope TSPred.PrefixInnovation TSPred.SupportDensity

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "need density overlap witness"
  let mut centres := Array.replicate (7*1025) ((-1:Int),(0:Int),(0:Int))
  let mut prices : Array (Int × Int) := #[]
  let mut k : Int := 0
  let mut u : Int := 0
  let mut v : Int := 0
  let mut sum : Int := 0
  let mut n := 0
  let mut fitting := false
  let handle ← IO.FS.Handle.mk path .read
  repeat
    let l ← handle.getLine
    if l.isEmpty then break
    let some r:=(l.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "input"
    match r with
    | [0,x,y] => prices:=prices.push (x,y)
    | [1,g,a,z] =>
      unless (g=3 || g=6) && a>0 && a≤1024 && 0≤z && z≤1024 do throw <| IO.userError "range"
      let i:=(1025*g+a).toNat
      unless centres[i]!.1<0 do throw <| IO.userError "duplicate"
      centres:=centres.set! i (z,0,0)
    | [2,slope] =>
      unless slope.natAbs≤1073741824 do throw <| IO.userError "slope"
      k:=slope
    | [3,training] => fitting:=training=1
    | [adj,x,y,a,j,b,observed,q] =>
      unless (adj=0 || adj=1) && a>0 && a≤1024 && 0≤x && x≤a && 0≤y && y≤a &&
          (b=0 || b=1) && 0≤j && j<512 && prices.size=512 do throw <| IO.userError "invalid bin"
      let g:=group (adj=1) x.toNat y.toNat
      let i:=1025*g+a.toNat
      let (c,h,w):=centres[i]!
      let s:=if c<0 then 0 else predict a.toNat x.toNat y.toNat c
      unless s=observed && 0≤q && q<512 && target ⟨1,s⟩ j k=q do
        throw <| IO.userError s!"mismatch at {n}"
      if fitting && (g=3 || g=6) then
        unless c≥0 do throw <| IO.userError "missing training centre"
        let z:=independent a.toNat x.toNat y.toNat
        let weight:=variance j
        centres:=centres.set! i (c,h+z*weight,w+weight)
        u:=u+cov ⟨1,s⟩ ⟨j,b=1⟩
        v:=v+norm ⟨1,s⟩ j
      let price (idx : Int) := if b=1 then prices[idx.toNat]!.2 else prices[idx.toNat]!.1
      sum:=sum+price q-price j
      n:=n+1
    | _ => throw <| IO.userError "unknown sample"
  for (c,h,w) in centres do
    if c≥0 then
      unless w>0 && w*(2*c-1)≤2*h && 2*h≤w*(2*c+1) do throw <| IO.userError "intercept"
  unless v>0 && v*(2*k-1)≤2*M*u && 2*M*u≤v*(2*k+1) do throw <| IO.userError "fit"
  IO.println s!"events={n} u={u} v={v} k={k} delta_q15={sum}"
