import TSPred.SupportDensity
open TSPred.SupportDensity TSPred.PrefixInnovation

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected density trace"
  let handle ← IO.FS.Handle.mk path .read
  let mut rows : Array (Int × Int) := #[]
  let mut slope : Int := 0
  let mut train := false
  let mut cnt := 0
  let mut u : Int := 0
  let mut v : Int := 0
  let mut priceDelta : Int := 0
  let mut table := Array.replicate (7*1025) ((-1:Int),(0:Int),(0:Int))
  repeat
    let line ← handle.getLine
    if line.isEmpty then break
    let some record := (line.trimAscii.toString.splitOn " ").mapM String.toInt?
      | throw <| IO.userError "invalid row"
    match record with
    | [0,x,y] => rows:=rows.push (x,y)
    | [1,k] =>
      unless k.natAbs≤1073741824 do throw <| IO.userError "slope"
      slope:=k
    | [2,g,n,c] =>
      unless 0<g && g<7 && 0<n && n≤1024 && 0≤c && c≤1024 do throw <| IO.userError "centre"
      let i:=(g*1025+n).toNat
      unless table[i]!.1<0 do throw <| IO.userError "duplicate centre"
      table:=table.set! i (c,0,0)
    | [3,t] => train:=t=1
    | [a,l,r,n,j,b,g,z,c,q,cost] =>
      unless (a=0 || a=1) && 0<n && n≤1024 && 0≤l && 0≤r && l≤n && r≤n && 0≤j && j<512 &&
          (b=0 || b=1) && rows.size=512 do throw <| IO.userError "geometry"
      let grp:=group (a=1) l.toNat r.toNat
      let hit:=count (a=1) l.toNat r.toNat
      let d:=exposure grp n.toNat
      let i:=1025*grp+n.toNat
      let (centre,h,w):=table[i]!
      let corrected:=if centre<0 then z else centre
      unless grp=g && density hit d=z && corrected=c && offer j z c slope=q && 0≤q && q<512 do
        throw <| IO.userError s!"support mismatch at {cnt}"
      let price (x : Int) := if b=1 then rows[x.toNat]!.2 else rows[x.toNat]!.1
      unless cost=price q-price j do throw <| IO.userError "charge"
      if train && grp≠0 then
        unless centre≥0 do throw <| IO.userError "missing training centre"
        let a:=variance j
        table:=table.set! i (centre,h+a*z,w+a)
        let state : State := ⟨1,z-c⟩
        u:=u+cov state ⟨j,b=1⟩
        v:=v+norm state j
      priceDelta:=priceDelta+cost
      cnt:=cnt+1
    | _ => throw <| IO.userError "unknown line"
  for (centre,h,w) in table do
    if centre≥0 then
      unless w>0 && w*(2*centre-1)≤2*h && 2*h≤w*(2*centre+1) do throw <| IO.userError "centre not optimal"
  unless v>0 && v*(2*slope-1)≤2*M*u && 2*M*u≤v*(2*slope+1) do throw <| IO.userError "slope not optimal"
  IO.println s!"events={cnt} u={u} v={v} k={slope} delta_q15={priceDelta}"
