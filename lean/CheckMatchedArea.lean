import TSPred.MatchedArea
open TSPred.MatchedArea

def main (args : List String) : IO Unit := do
  let [file] := args | throw <| IO.userError "matched area data"
  let mut mass : Array (Nat×Nat) := #[]
  let mut learned := Array.replicate 3 (524288,524288)
  let mut cost : Array (Nat×Nat) := #[]
  let mut maps : Array Nat := #[]
  let mut last : Array (Option Event) := Array.replicate 3 none
  let mut picture := -1
  let mut samples := 0
  let mut d : Int := 0
  let mut training := false
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some fields := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "input"
    match fields with
    | [0,u,v] => mass := mass.push (u,v)
    | [1,u,v] => cost := cost.push (u,v)
    | [2,c,b,j,q] =>
      unless c<3 && b<2 && mass.size=3 && maps.size=1024*c+512*b+j && j<512 do
        throw <| IO.userError "table order"
      let (a,h):=mass[c]!
      let (u,v):=if b=1 then (max a h,h) else (h,max a h)
      unless certified u v j q do throw <| IO.userError "invalid threshold"
      maps:=maps.push q
    | [3] => picture:= -1
    | [4,t,poc,f,n,j,y,q] =>
      unless cost.size=512 && maps.size=3072 && t<2 && f<3 && n>0 && n≤16384 && j<512 && y<2 do
        throw <| IO.userError "bad event domain"
      if picture≠(poc:Int) then
        picture:=poc
        last:=Array.replicate 3 none
      let cur : Event := ⟨n,j,y==1⟩
      let mut alt := j
      if let some prev := last[f]! then
        if t=1 then
          training:=true
          let (a,b):=pair prev cur
          let (s,w):=learned[f]!
          learned:=learned.set! f (s+a,w+b)
        if cur.area≠prev.area then
          alt:=maps[f*1024+(if n>prev.area then 512 else 0)+j]!
      unless q=alt do throw <| IO.userError "wrong causal area row"
      let price:=fun k:Nat=> if y=1 then cost[k]!.2 else cost[k]!.1
      d:=d+(price q:Int)-price j
      last:=last.set! f (some cur)
      samples:=samples+1
    | _=>throw <| IO.userError "unknown record"
  if training then
    unless mass=learned do throw <| IO.userError "masses"
  IO.println s!"rows={samples} delta_q15={d}"
