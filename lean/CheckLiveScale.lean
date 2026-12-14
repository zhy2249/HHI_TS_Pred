import TSPred.EndpointScale
open TSPred.BracketOdds (Mass tilt)
open TSPred.ExposureShift (Centroid actual)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "live scale witness"
  let input ← IO.FS.Handle.mk path .read
  let mut price : Array (Int × Int):=#[]
  let mut pools : Array Mass:=#[]
  let mut slope : Array (Array Int):=#[]
  let mut pic : Int:= -1
  let mut prev:=Array.replicate 56 ({}:Centroid)
  let mut delta:=Array.replicate 8 (0:Int)
  let mut n:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toNat? | throw <| IO.userError "parse"
    match t with
    | [0,a,b] => price:=price.push (a,b)
    | [1,a,b] =>
      unless 0<a && 0<b && a<2^40 && b<2^40 do throw <| IO.userError "masses"
      pools:=pools.push ⟨a,b⟩
    | 2::row =>
      unless row.length=7 && row.all (·≤2^24) do throw <| IO.userError "parameter"
      slope:=slope.push (row.map Int.ofNat).toArray
    | [3] =>
      unless slope.size=8 && pools.size=11 && price.size=512 do throw <| IO.userError "tables"
      pic:= -1
    | 4::poc::w::h::d::l::r::g::logArea::j::y::values =>
      if pic≠(poc:Int) then
        pic:=poc
        prev:=Array.replicate 56 {}
      let grid:=w*h
      let group:=TSPred.EndpointScale.label d d l r
      unless poc≤64 && 1≤grid && grid≤1024 && logArea=grid.log2 && g=group && g≤7 &&
          l≤1 && r≤1 && j<512 && y≤1 && values.length=32 do throw <| IO.userError "syntax"
      let obs:=values.toArray
      let fee (q : Nat) := if y=1 then price[q]!.2 else price[q]!.1
      for i in [:8] do
        let b:=if (g=0 || g=4) && (i=1 || i=3) then tilt pools[10-logArea]! j else j
        let (cent,q):=if g=7 then (({}:Centroid),j) else
          actual prev[7*i+g]! b (64*logArea) slope[i]![g]!
        unless obs[4*i]! = b && obs[4*i+1]! = cent.w && obs[4*i+2]! = cent.h && obs[4*i+3]! = q &&
            b<512 && q<512 && cent.w≤2^49+2^18 && cent.h≤640*cent.w do
          throw <| IO.userError s!"disagreement {n} {i}"
        if g<7 then prev:=prev.set! (7*i+g) cent
        delta:=delta.set! i (delta[i]!+fee q-fee j)
      n:=n+1
    | _ => throw <| IO.userError "arity"
  unless n>0 do throw <| IO.userError "empty"
  IO.println s!"n={n} charges={String.intercalate " " (delta.toList.map toString)}"
