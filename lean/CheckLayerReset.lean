import TSPred.LayerReset
open TSPred.LayerReset TSPred.BracketBudget

def cell (k : Key) := (((k.layer*7+k.tid)*2+k.leading.toNat)*2+k.up.toNat)

theorem address (a b : Key) (u : a.tid<7) (v : b.tid<7) :
    cell a=cell b → a=b := by
  cases a with
  | mk l t r d =>
    cases b with
    | mk p s w h =>
      cases r <;> cases d <;> cases w <;> cases h <;> simp [cell] at * <;> omega

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "need decoder boundary trace"
  let mut scores:=Array.replicate (64*7*4) initial
  let mut frame:Header:=default
  let mut pictures:=0
  let mut n:=0
  let mut resetsSeen:=0
  let input ← IO.FS.Handle.mk path .read
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some recd := (line.trimAscii.toString.splitOn " ").mapM String.toInt?
      | throw <| IO.userError "input"
    match recd with
    | [0] =>
      scores:=Array.replicate (64*7*4) initial
      frame:=default
    | [1,l,t,r,e,a,s] =>
      unless 0≤l && l<64 && 0≤t && t<7 && [r,e,a,s].all (fun b => b=0 || b=1) do
        throw <| IO.userError "header fields"
      frame:=⟨l.toNat,t.toNat,r=1,e=1,a=1,s=1⟩
      let next:=enter frame (fun k=>scores[cell k]!)
      for tid in [:7] do
        for leading in [false,true] do
          for up in [false,true] do
            let id:Key:=⟨l.toNat,tid,leading,up⟩
            scores:=scores.set! (cell id) (next id)
      pictures:=pictures+1
      if resets frame then resetsSeen:=resetsSeen+1
    | [2,d,previous,b,f,after] =>
      unless frame.active && (d=0 || d=1) && b≥0 && f≥0 do throw <| IO.userError "invalid update"
      let key:=here frame (d=1)
      let w:=cell key
      let new:=emit frame (fun k=>scores[cell k]!) (d=1) b.toNat f.toNat key
      unless scores[w]! = previous && new=after do throw <| IO.userError s!"state at {n}"
      scores:=scores.set! w new
      n:=n+1
    | _ => throw <| IO.userError "shape"
  IO.println s!"pictures={pictures} resets={resetsSeen} events={n}"
