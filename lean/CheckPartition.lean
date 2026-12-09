import TSPred.PrefixPartition

open TSPred.R17 TSPred.R17.Partition

private abbrev Span := Int × Int
private abbrev Counts := Array (Nat × Nat)
private abbrev Table := Std.HashMap Nat Span

private def series (z : Rat) : Rat × Rat := Id.run do
  let mut power := z
  let mut partialSum : Rat := 0
  for i in [:20] do
    partialSum := partialSum + 2*power/((2*i+1 : Nat) : Rat)
    power := power*z*z
  return (partialSum,partialSum+2*power/(41*(1-z*z)))

private def xlogx (x : Nat) : Span := Id.run do
  if x<2 then return (0,0)
  let k := x.log2
  let a : Nat := 2^k
  let (l,u) := series (((x-a : Nat) : Rat) / ((x+a : Nat) : Rat))
  let (l2,u2) := series (1/3)
  let unit : Rat := ((x*2^80 : Nat) : Rat)
  return ((unit*(k*l2+l)).floor,(unit*(k*u2+u)).ceil)

private def value (table : Table) (cells : Counts) (labels : Array Nat) : IO Span := do
  let mut lo : Int := 0
  let mut hi : Int := 0
  for j in [:3] do
    let mut a := 0
    let mut b := 0
    for i in [:7] do
      if labels[i]! == j then
        a := a+cells[i]!.1
        b := b+cells[i]!.2
    if a==0 || b==0 then continue
    let some x := table[a]? | throw (IO.userError "missing x log x")
    let some y := table[b]? | throw (IO.userError "missing y log y")
    let some n := table[a+b]? | throw (IO.userError "missing n log n")
    lo := lo+n.1-x.2-y.2
    hi := hi+n.2-x.1-y.1
  return (lo,hi)

private def baseline := #[0,1,1,1,2,2,2]
private def selected := #[0,1,2,2,2,2,2]

private def interval (table : Table) (inputs : Array Counts) (labels : Array Nat) : IO (Rat × Rat) := do
  if labels==baseline then return (0,0)
  let mut worst : Option (Rat × Rat) := none
  for seq in [:4] do
    let mut lo : Int := 0
    let mut hi : Int := 0
    let mut n : Nat := 0
    for qp in [:4] do
      let input := inputs[4*seq+qp]!
      let parent ← value table input baseline
      let changed ← value table input labels
      lo := lo+parent.1-changed.2
      hi := hi+parent.2-changed.1
      n := n+input.foldl (fun s cell => s+cell.1+cell.2) 0
    if n==0 then throw (IO.userError "empty design sequence")
    let scale : Int := (n : Int)*2^80
    let a := Rat.divInt lo scale
    let b := Rat.divInt hi scale
    worst := some (match worst with
      | none => (a,b)
      | some (l,u) => (min l a,min u b))
  let some result := worst | throw (IO.userError "no design population")
  return result

private def nat (s : String) : IO Nat := do
  let some n := s.toNat? | throw (IO.userError s!"invalid count {s}")
  return n

private def rational (a b : String) : IO Rat := do
  let some n := a.toInt? | throw (IO.userError "bad numerator")
  let d ← nat b
  if d==0 then throw (IO.userError "undefined ratio")
  return Rat.divInt n d

def main : IO Unit := do
  let input ← IO.getStdin
  let mut table : Table := {}
  let mut cases : Array Counts := #[]
  let mut verified : Array (Array Nat × Rat × Rat) := #[]
  let mut events := 0
  let mut rerouted := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match line.trimAscii.toString.splitOn " " with
    | ["X",v] =>
      let x ← nat v
      table := table.insert x (xlogx x)
    | "C"::ws =>
      let values := (← ws.mapM nat).toArray
      if values.size != 14 then throw (IO.userError "expected seven classes")
      cases := cases.push ((Array.range 7).map fun i => (values[2*i]!,values[2*i+1]!))
    | ["P",key,a,b,c,d] =>
      let labels := (← key.toList.mapM (fun ch => nat (String.singleton ch))).toArray
      if cases.size != 16 || labels.size != 7 then throw (IO.userError "wrong partition input")
      let lower ← rational a b
      let upper ← rational c d
      let result ← interval table cases labels
      if result != (lower,upper) then throw (IO.userError s!"different entropy enclosure: {key}")
      verified := verified.push (labels,lower,upper)
    | ["G",count,tag,g,sent,nativeSlot] =>
      let n ← nat count
      let some bound := [Bound.small,Bound.unknown,Bound.large][← nat tag]? |
        throw (IO.userError "bad context category")
      if n>2 || (n==0 && bound != .small) || slot n bound != (← nat nativeSlot) ||
          (flip bound ((← nat g)==1)).toNat != (← nat sent) then throw (IO.userError "native partition decision")
      events := events+1
      if slot n bound != n then rerouted := rerouted+1
    | _ => throw (IO.userError "bad record")
  -- Enumerate all 3^7 labelings independently of the Python generator.
  let mut candidates := 0
  for code in [:3^7] do
    let labels := (Array.range 7).map fun i => code/3^(6-i)%3
    if labels[0]! != 0 || !labels.contains 2 || labels.toList.idxOf 1 ≥ labels.toList.idxOf 2 then continue
    candidates := candidates+1
    if (verified.filter (fun v => v.1==labels)).size != 1 then throw (IO.userError "incomplete search")
  if candidates != 301 || verified.size != 301 then throw (IO.userError "wrong search size")
  let some (_,best,_) := verified.find? (fun v => v.1==selected) | throw (IO.userError "missing selected assignment")
  if best≤0 || verified.any (fun v => v.1 != selected && v.2.2 ≥ best) then
    throw (IO.userError "non-strict optimum")
  IO.println s!"PASS partitions={candidates} events={events} rerouted={rerouted}"
