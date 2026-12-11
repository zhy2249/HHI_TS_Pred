import TSPred.GridCalibration
open TSPred.GridCalibration

structure Obs where
  sid : Nat
  index : Nat
  zero : Nat
  one : Nat

def charge (table : Array (Nat × Nat)) (obs : Array Obs) (d : Int) (n : Nat) : Array Nat := Id.run do
  let mut cost:=Array.replicate n 0
  for h in obs do
    let (p0,p1):=table[row h.index d]!
    let old:=cost[h.sid]!
    cost:=cost.set! h.sid (old+h.zero*p0+h.one*p1)
  return cost

def compareAt (base c : Array Nat) (multipliers : Array Nat) (parent d : Int) : Score := Id.run do
  let mut worst : Int:=0
  let mut sum : Int:=0
  for i in [:base.size] do
    let delta:=((c[i]! : Int)-base[i]!+(penalty (d-parent) : Int))*(multipliers[i]! : Int)
    if i==0 || delta>worst then worst:=delta
    sum:=sum+delta
  return ⟨worst,sum,(d-parent).natAbs,d⟩

def verify (table : Array (Nat × Nat)) (obs : Array Obs) (bits : Array Nat) (parent target : Int) : Bool := Id.run do
  let den:=bits.foldl (·*·) 1
  let factors:=bits.map (den/·)
  let base:=charge table obs parent bits.size
  let mut bestScore:=compareAt base base factors parent parent
  for j in [:1023] do
    let d:=(j : Int)-511
    let counts:=charge table obs d bits.size
    let score:=compareAt base counts factors parent d
    if better score bestScore then bestScore:=score
  return bestScore.offset==target && bestScore.risk≤0

def main (args : List String) : IO Unit := do
  let [file] := args | throw <| IO.userError "expected raw native histogram certificate"
  let mut table : Array (Nat × Nat):=#[]
  let mut bits : Array Nat:=#[]
  let mut obs : Array Obs:=#[]
  let mut node : Option (Int×Int×Int×Int×Int):=none
  let mut chosen : Std.HashMap (Int×Int×Int) Int:={}
  let mut nodes:=0
  let mut groups:=0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    match line.splitOn " " with
    | "bits"::ns =>
      let some bs:=ns.mapM String.toNat? | throw <| IO.userError "invalid bit denominators"
      unless bs.length==4 && bs.all (·>0) do throw <| IO.userError "unexpected training panel"
      bits:=bs.toArray
    | ["price",j,z,o] =>
      let some [i,a,b]:=[j,z,o].mapM String.toNat? | throw <| IO.userError "bad table"
      unless table.size==i && i<512 do throw <| IO.userError "non-sequential table"
      table:=table.push (a,b)
    | ["node",f,b,k,p,d] =>
      let some [x,y,n,parent,expected]:=[f,b,k,p,d].mapM String.toInt? | throw <| IO.userError "bad node"
      unless table.size==512 && bits.size==4 && node.isNone && !chosen.contains (x,y,n) do throw <| IO.userError "incomplete tree"
      let prior:=(if y < 0 then some 0 else if n < 0 then chosen[(x,-1,-1)]? else chosen[(x,y,-1)]?)
      unless prior==some parent do throw <| IO.userError "parent mismatch"
      node:=some (x,y,n,parent,expected);obs:=#[]
    | ["h",s,j,z,o] =>
      let some [sid,index,nzero,nonevents]:=[s,j,z,o].mapM String.toNat? | throw <| IO.userError "bad count"
      unless node.isSome && sid<bits.size && index<512 && nzero+nonevents>0 do throw <| IO.userError "invalid histogram domain"
      obs:=obs.push ⟨sid,index,nzero,nonevents⟩
    | ["end"] =>
      let some (x,y,n,parent,expected):=node | throw <| IO.userError "missing node"
      unless verify table obs bits parent expected do throw <| IO.userError s!"native objective disagrees at {(x,y,n)}"
      chosen:=chosen.insert (x,y,n) expected
      nodes:=nodes+1;groups:=groups+obs.size;node:=none
    | _ => throw <| IO.userError "unknown certificate field"
  unless node.isNone && nodes==93 do throw <| IO.userError "incomplete certificate"
  IO.println s!"verified_nodes={nodes} offsets_each=1023 native_hist_rows={groups}"
