import TSPred.VoteIncidence
open TSPred.VoteIncidence

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "missing cases"
  let f ← IO.FS.Handle.mk path .read
  let mut price : Array (Int × Int):=#[]
  let mut model : Array Pair:=#[]
  let mut live:=Array.replicate 2 ({}:Pair)
  let mut dev:=false
  let mut fits:=0
  let mut n:=0
  let mut active:=0
  let mut fees:=Array.replicate 3 (0:Int)
  repeat
    let line ← f.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match t with
    | [0,u,v] =>
      unless price.size<512 && model.size=0 do throw <| IO.userError "price table"
      price:=price.push (u,v)
    | [1,a,b,c,d] =>
      unless price.size=512 && model.size<2 && 0<a && 0<b && 0<c && 0<d do throw <| IO.userError "counts"
      let p : Pair:=⟨⟨a.toNat,b.toNat⟩,⟨c.toNat,d.toNat⟩⟩
      for m in #[p.once,p.twice,inc p,shape p 0,shape p 1] do
        unless 0<m.up && 0<m.down && m.up<2^40 && m.down<2^40 do throw <| IO.userError "mass width"
      model:=model.push p
    | [2,train] =>
      unless model.size=2 && (train=0 || train=1) do throw <| IO.userError "labels"
      dev:=train=1
      if dev then fits:=fits+1
    | [3,l,t,k,j,y,s,i,a,b,c] =>
      unless -1≤l && l≤3 && -1≤t && t≤3 && 0≤k && k≤2 && 0≤j && j<512 &&
             (y=0 || y=1) && model.size=2 do throw <| IO.userError "token"
      n:=n+1
      match key l t k.toNat with
      | none =>
        unless s= -1 && i= -1 && a=j && b=j && c=j do throw <| IO.userError "bypass"
      | some (g,h) =>
        unless s=g && i=h && g≤1 && h≤1 do throw <| IO.userError "key"
        if dev then live:=live.set! g (add live[g]! g h j.toNat (y=1))
        let p:=model[g]!
        let masses:=#[inc p,shape p h,part p h]
        let fee (x : Nat):=if y=0 then price[x]!.1 else price[x]!.2
        for r in [:3] do
          let q:=adjust masses[r]! g j.toNat
          unless q=#[a,b,c][r]! && q<512 do throw <| IO.userError "output"
          fees:=fees.set! r (fees[r]!+fee q-fee j.toNat)
        active:=active+1
    | _ => throw <| IO.userError "arity"
  unless fits=2 && active>0 do throw <| IO.userError "no coverage"
  for s in [:2] do
    for i in [:2] do
      let a:=part live[s]! i
      let b:=part model[s]! i
      unless a.up=b.up && a.down=b.down do throw <| IO.userError "model fit"
  IO.println s!"n={n} selected={active} level={fees[0]!} shape={fees[1]!} both={fees[2]!}"
