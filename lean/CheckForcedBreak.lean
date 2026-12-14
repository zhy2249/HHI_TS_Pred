import TSPred.ForcedBreak
open TSPred.ForcedBreak
open TSPred.BracketOdds (Mass tilt)
open TSPred.EdgeSurplus (full)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "missing states"
  let f ← IO.FS.Handle.mk path .read
  let mut price : Array (Int × Int):=#[]
  let mut fit:=false
  let mut dev:=0
  let mut groups:=Array.replicate 2 ({}:Group)
  let mut model:Mass:=⟨0,0⟩
  let mut n:=0
  let mut fees:=Array.replicate 4 (0:Int)
  let mut hits:=0
  let mut crossed:=0
  repeat
    let line ← f.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match t with
    | [0,u,v] =>
      unless price.size<512 && model.up=0 do throw <| IO.userError "cost table"
      price:=price.push (u,v)
    | [1,u,v] =>
      unless price.size=512 && model.up=0 && 0<u && u≤v do throw <| IO.userError "mass domain"
      model:=⟨u.toNat,v.toNat⟩
    | [2,flag] =>
      unless model.up>0 && (flag=0 || flag=1) do throw <| IO.userError "order"
      fit:=flag=1
      if fit then dev:=dev+1
    | [3,l,t,k,j,y,g,h,x,a,b,c,d] =>
      unless -1≤l && l≤3 && -1≤t && t≤3 && 0≤k && k≤2 && 0≤j && j<512 &&
        (y=0 || y=1) && model.up>0 do throw <| IO.userError "bad record"
      n:=n+1
      match key l t k.toNat with
      | none =>
        unless g= -1 && h= -1 && x=0 && a=j && b=j && c=j && d=j do throw <| IO.userError "bypass"
      | some (w,m) =>
        let q:=assign l t k.toNat
        unless g=w && h=m && x=q && q≥m && q≤2 do throw <| IO.userError "count"
        if fit then groups:=groups.set! w (add groups[w]! m j.toNat (y=1))
        if m>0 then hits:=hits+1
        if q>m then crossed:=crossed+1
        let fee (v : Nat):=if y=0 then price[v]!.1 else price[v]!.2
        for i in [:4] do
          let r:Mass:=if i=3 && q>m then ⟨model.up*full.down,model.down*full.up⟩
                      else parameter model i m
          let p:=tilt r j.toNat
          unless p<512 && p=#[a,b,c,d][i]! do throw <| IO.userError "row"
          fees:=fees.set! i (fees[i]!+fee p-fee j.toNat)
    | _ => throw <| IO.userError "format"
  let expected:=plus (matched groups[0]!) (matched groups[1]!)
  unless dev=2 && hits>0 && model.up=expected.up && model.down=expected.down do throw <| IO.userError "calibration"
  IO.println (s!"events={n} forced={hits} cross={crossed} fees=" ++ String.intercalate " " (fees.toList.map toString))
