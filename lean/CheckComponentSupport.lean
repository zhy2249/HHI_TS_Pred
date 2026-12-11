import TSPred.ComponentSupport
open TSPred.ComponentSupport

def view (t v l : Int) : View :=
  if t=0 then .absent else if t=1 then .decoded v.toNat else if t=2 then .frontier v.toNat l.toNat else .missing

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "expected reachable chroma/luma observations"
  let mut count:=0
  for l in (← IO.FS.readFile path).splitOn "\n" do
    if l.isEmpty then continue
    let some [n,cb,t,ta,va,la,tb,vb,lb,z,y,f,g]:=(l.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad component row"
    let a:=observation t.toNat (view ta va la)
    let b:=observation t.toNat (view tb vb lb)
    let known0:Int:=(if a=0 then 1 else 0)+(if b=0 then 1 else 0)
    let known1:Int:=(if a=1 then 1 else 0)+(if b=1 then 1 else 0)
    unless 0<n && n≤2 && 0≤cb && cb≤n && 0≤t && t≤1 && 0≤f && f<8 && z==known0 && y==known1 &&
      g==group n.toNat cb.toNat z.toNat y.toNat do throw <| IO.userError s!"component state mismatch {count}"
    count:=count+1
  unless count>0 do throw <| IO.userError "empty component profile"
  IO.println s!"native_component_inputs={count}"
