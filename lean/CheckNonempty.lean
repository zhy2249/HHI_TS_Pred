import TSPred.OddsCenter
open TSPred.NonemptySupport

structure Row where
  native : Nat
  test : Nat
  a0 : Nat
  a1 : Nat
  b0 : Nat
  b1 : Nat

def parse : List Nat → Option (List Row)
  | [] => some []
  | a::b::c::d::e::f::xs => (parse xs).map (⟨a,b,c,d,e,f⟩::·)
  | _ => none

def main (args : List String) : IO Unit := do
  let (path,mode) ← match args with
    | [p] => pure (p,"legacy")
    | [p,m] => pure (p,m)
    | _ => throw <| IO.userError "expected native Q15 witnesses and mode"
  unless ["legacy","full","center"].contains mode do throw <| IO.userError "unknown mode"
  let mut count := 0
  let mut changes := 0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some (_::n::hit::a::b::rest) := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "invalid record"
    let (reported,samples) := if mode == "legacy" then (none,rest) else (rest.head?,rest.drop 1)
    let some rows := parse samples | throw <| IO.userError "incomplete state"
    unless rows.length == n && n >= 2 && hit < n do throw <| IO.userError "length or hit outside group"
    let ps := rows.map (fun r => representative (r.native/64))
    let alpha := if mode == "center" then TSPred.OddsCenter.center scale ps.getLast! else ps.getLast!
    unless reported.isNone || reported == some alpha do throw <| IO.userError "wrong terminal tilt"
    let mut ca := 0
    let mut cb := 0
    for (r,i) in rows.zipIdx do
      let e := exclude scale (ps.drop i |>.take (n-i-1)) alpha
      let raw := adjusted scale (representative (r.native/64)) e
      let q := if i+1 == n || raw/64 == r.native/64 then r.native else raw
      unless r.native < scale && q == r.test do throw <| IO.userError s!"bad probability in {count}/{i}"
      if i ≤ hit && i+1 < n then
        ca := ca + if i == hit then r.a1 else r.a0
        cb := cb + if i == hit then r.b1 else r.b0
        if r.test != r.native then changes := changes+1
    unless (ca,cb) == (a,b) do throw <| IO.userError "fractional J mismatch"
    count := count+1
  unless count>0 do throw <| IO.userError "empty witness"
  IO.println s!"exact_groups={count} changed_emitted_bins={changes}"
