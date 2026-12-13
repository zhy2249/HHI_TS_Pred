import TSPred.ExposureShift
open TSPred.ExposureShift
open TSPred.BracketOdds (Mass tilt)
open TSPred.CausalGate (advance forecast)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "R122 live records required"
  let input ← IO.FS.Handle.mk path .read
  let mut prices : Array (Nat × Nat) := #[]
  let mut mant : Array Nat := #[]
  let mut models : Array Mass := #[]
  let mut slopes : Array Int := #[]
  let mut scores:=Array.replicate 14 (0:Int)
  let mut states:=Array.replicate 14 ({}:Centroid)
  let mut pic : Int := -1
  let mut n:=0
  let mut level : Int:=0
  let mut delta : Int:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some vals:=(line.trimAscii.toString.splitOn " ").mapM String.toNat? | throw <| IO.userError "parse"
    match vals with
    | [0,v] => mant:=mant.push v
    | [1,u,v] => prices:=prices.push (u,v)
    | [2,u,v] =>
      unless 0<u && 0<v && u<2^40 && v<2^40 do throw <| IO.userError "mass"
      models:=models.push ⟨u,v⟩
    | [3,k] =>
      unless k≤2^24 do throw <| IO.userError "slope"
      slopes:=slopes.push k
    | [4] =>
      unless prices.size=512 && mant.size=128 && models.size=10 && slopes.size=14 do
        throw <| IO.userError "table"
      pic:= -1
    | [5,poc,c,depth,w,h,lim,en,sbt,bd,ip,si,prior,f,k,j,y,b,g,x,child,row,biased,sw,sh] =>
      if pic≠(poc:Int) then
        pic:=poc
        scores:=Array.replicate 14 0
        states:=Array.replicate 14 {}
      let info : TSPred.RootSupport.Input:=⟨c,depth,w,h,lim,en=1,sbt=1,bd=1,ip=1,si=1,prior=1⟩
      let a:=Nat.log2 w + Nat.log2 h
      unless c<3 && en=1 && bd=0 && sbt=0 && ip≤1 && si≤1 && prior≤1 && lim≤5 && w*h=2^a &&
          a≤10 && x=64*a && !TSPred.RootSupport.forcedY info && f=TSPred.RootSupport.family info &&
          k=TSPred.RootSupport.stage info && slot info=some g && g<14 && j<512 && y<2 &&
          scores[g]! + 2^63 = biased do
        throw <| IO.userError s!"bad input at {n}"
      let expected:=if g<10 then tilt models[g]! j else j
      let base:=if expected=j then j else forecast (fun i=>mant[i]!) scores[g]! j expected
      let (updated,choice):=actual states[g]! base x slopes[g]!
      unless expected=child && base=b && b<512 && choice=row && row<512 &&
          updated.w=sw && updated.h=sh && sw≤2^49+2^18 && sh≤640*sw do
        throw <| IO.userError s!"C++ arithmetic at {n}"
      let price (i : Nat) := if y=1 then prices[i]!.2 else prices[i]!.1
      states:=states.set! g updated
      scores:=scores.set! g (advance scores[g]! (price j) (price child))
      level:=level+price b-price j
      delta:=delta+price row-price j
      n:=n+1
    | _ => throw <| IO.userError "arity"
  unless n>0 do throw <| IO.userError "no support events"
  IO.println s!"events={n} level={level} total={delta}"
