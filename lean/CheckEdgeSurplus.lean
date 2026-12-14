import TSPred.EdgeSurplus
open TSPred.EdgeSurplus
open TSPred.BracketOdds (Mass seed)

def certify (s : Mass) : Bool :=
  let c:=clamp s
  let a:=s.up
  let b:=s.down
  let d:=2*(a+b)*(full.up+full.down)*(c.up+c.down)
  let lo:=d/2
  let hi:=d*full.up/(full.up+full.down)
  let z:=d*c.up/(c.up+c.down)
  decide (0<a ∧ 0<b ∧ 0<d ∧ 2*lo=d ∧ hi*(full.up+full.down)=d*full.up ∧
    z*(c.up+c.down)=d*c.up ∧ lo≤z ∧ z≤hi ∧
    ((z=lo ∧ a*d≤(a+b)*lo) ∨ (z=hi ∧ (a+b)*hi≤a*d) ∨ (a+b)*z=a*d))

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "witness"
  let fp ← IO.FS.Handle.mk path .read
  let mut price : Array (Int × Int):=#[]
  let mut model : Array Mass:=#[]
  let mut learn:=Array.replicate 3 seed
  let mut active:=false
  let mut dev:=0
  let mut count:=0
  let mut tested:=0
  let mut cost:=Array.replicate 3 (0:Int)
  repeat
    let line ← fp.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match t with
    | [0,u,v] =>
      unless price.size<512 && model.size=0 do throw <| IO.userError "price"
      price:=price.push (u,v)
    | [1,a,b,x,z] =>
      let s:Mass:=⟨a.toNat,b.toNat⟩
      unless price.size=512 && model.size<3 && certify s && (clamp s).up=x &&
        (clamp s).down=z && x<2^40 && z<2^40 do throw <| IO.userError "constrained fit"
      model:=model.push s
    | [2,flag] =>
      unless model.size=3 && (flag=0 || flag=1) do throw <| IO.userError "model"
      active:=flag=1
      if active then dev:=dev+1
    | [3,l,t,k,j,y,d,a,b,c] =>
      unless -1≤l && l≤3 && -1≤t && t≤3 && 0≤k && k≤2 && 0≤j && j<512 &&
        (y=0 || y=1) && d=extra l t k.toNat && model.size=3 do throw <| IO.userError "domain"
      count:=count+1
      if d≠0 then tested:=tested+1
      let arm:=if d>0 then 1 else 2
      if active then
        for i in #[0,arm] do
          learn:=learn.set! i (update learn[i]! l t k.toNat j.toNat (y=1))
      let heads:=#[full,model[0]!,model[arm]!]
      let fee (v : Nat):=if y=0 then price[v]!.1 else price[v]!.2
      for i in [:3] do
        let q:=row heads[i]! l t k.toNat j.toNat
        unless q<512 && q=#[a,b,c][i]! do throw <| IO.userError "row"
        cost:=cost.set! i (cost[i]!+fee q-fee j.toNat)
    | _ => throw <| IO.userError "arity"
  unless tested>0 && dev=2 do throw <| IO.userError "coverage"
  for i in [:3] do
    unless learn[i]!.up=model[i]!.up && learn[i]!.down=model[i]!.down do throw <| IO.userError "training evidence"
  IO.println s!"events={count} active={tested} raw={cost[0]!} shared={cost[1]!} split={cost[2]!}"
