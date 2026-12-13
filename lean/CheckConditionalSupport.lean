import TSPred.ConditionalSupport
open TSPred.RootSupport TSPred.ConditionalSupport
open TSPred.BracketOdds (Mass seed tilt train)
open TSPred.SuffixPool (Cell certificate)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "conditional support witness required"
  let input ← IO.FS.Handle.mk path .read
  let mut prices : Array (Nat × Nat) := #[]
  let mut mant : Array Nat := #[]
  let mut constant : Array Mass := #[]
  let mut bins : Array Mass := #[]
  let mut cells : Array Cell := #[]
  let mut den : Array Int := #[]
  let mut fit:=Array.replicate 110 seed
  let mut learn:=false
  let mut scores:=Array.replicate 20 (0:Int)
  let mut charges:=Array.replicate 4 (0:Int)
  let mut pic : Int := -1
  let mut last:=0
  let mut prior:=0
  let mut order:=0
  let mut n:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toNat? | throw <| IO.userError "parse"
    match t with
    | [0,v] => mant:=mant.push v
    | [1,u,v] => prices:=prices.push (u,v)
    | [2,d,u,v] =>
      unless d>0 && 0<u && 0<v && u<2^40 && v<2^40 && cells.size=den.size*11 do
        throw <| IO.userError "group"
      den:=den.push d
      constant:=constant.push ⟨u,v⟩
    | [3,a,b,x,u,v] =>
      unless 0<u && 0<v && u<2^40 && v<2^40 && x*(u+v)=den.back!.toNat*u do
        throw <| IO.userError "area mass"
      cells:=cells.push ⟨a,b,x⟩
      bins:=bins.push ⟨u,v⟩
    | [4,dev] =>
      unless den.size=10 && cells.size=110 && prices.size=512 && mant.size=128 && dev<2 do
        throw <| IO.userError "inputs"
      learn:=dev=1
      pic:= -1
      last:=0
    | [5,poc,serial,c,depth,w,h,lim,en,sbt,bd,ip,si,seen,prev,ci,tid,merge,f,k,j,y,flat,flatMix,shape,shapeMix] =>
      if pic≠(poc:Int) then
        pic:=poc
        scores:=Array.replicate 20 0
      if last≠serial then
        unless last<serial do throw <| IO.userError "TU order"
        last:=serial
        prior:=0
        order:=0
      let x : Input:=⟨c,depth,w,h,lim,en=1,sbt=1,bd=1,ip=1,si=1,seen=1⟩
      let rank:=if c=0 then 3 else c
      let ctx:=if bd=0 then prev else if c=2 then 2 else 1
      unless c<3 && order<rank && lim≤5 && ip<2 && si<2 && en<2 && sbt<2 && bd<2 && tid<6 &&
          merge<2 && (ip=0 || merge=0) && poc≤64 && prev=(if c=2 then prior else 0) &&
          ci=ctx && seen=prior && !forcedY x && family x=f && stage x=k &&
          (needsHit x == (f=1 && (k=3 || k=4))) && j<512 && y<2 do
        throw <| IO.userError s!"syntax at {n}"
      order:=rank
      if c≠0 then prior:=max prior y
      let price (r v : Nat) := if v=0 then prices[r]!.1 else prices[r]!.2
      if k=0 then
        unless j=flat && j=flatMix && j=shape && j=shapeMix do throw <| IO.userError "bypass"
      else
        let lw:=Nat.log2 w
        let lh:=Nat.log2 h
        let group:=key f k
        let i:=index f k lw lh
        unless lw≤5 && lh≤5 && w=2^lw && h=2^lh && tilt constant[group]! j=flat &&
            tilt bins[i]! j=shape && flat<512 && shape<512 do
          throw <| IO.userError s!"offline row at {n}"
        if learn then fit:=fit.set! i (train fit[i]! j (y=1))
        let (p,s):=step (fun a=>mant[a]!) price scores[group]! j flat y
        let (q,t1):=step (fun a=>mant[a]!) price scores[group+10]! j shape y
        unless flatMix=p && shapeMix=q && p<512 && q<512 do throw <| IO.userError s!"blend at {n}"
        scores:=(scores.set! group s).set! (group+10) t1
      let choices:=#[flat,flatMix,shape,shapeMix]
      for i in [:4] do
        charges:=charges.set! i (charges[i]! + (price choices[i]! y : Int) - price j y)
      n:=n+1
    | _ => throw <| IO.userError "arity"
  unless n>0 do throw <| IO.userError "empty"
  for g in [:10] do
    let d:=den[g]!
    let xs:=cells.extract (g*11) (g*11+11)
    unless xs.size=11 && certificate d 0 d xs.toList do throw <| IO.userError "certificate"
    let mut a:=0
    let mut b:=0
    for i in [:11] do
      let m:=fit[g*11+i]!
      unless (m.up:Int)=xs[i]!.a && (m.down:Int)=xs[i]!.b do throw <| IO.userError "fit masses"
      a:=a+m.up
      b:=b+m.down
    unless constant[g]!.up=a && constant[g]!.down=b do throw <| IO.userError "pooled mass"
  IO.println s!"events={n} charges={String.intercalate " " (charges.toList.map toString)}"
