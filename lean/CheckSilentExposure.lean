import TSPred.SilentExposure
open TSPred.SilentExposure
open TSPred.BracketOdds (Mass train seed tilt)
open TSPred.SuffixPool (Cell certificate)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "silent exposure witness"
  let input ← IO.FS.Handle.mk path .read
  let mut prices : Array (Int × Int):=#[]
  let mut bins : Array Mass:=#[]
  let mut common : Array Mass:=#[]
  let mut cells : Array Cell:=#[]
  let mut den : Array Int:=#[]
  let mut learned:=Array.replicate 33 seed
  let mut training:=false
  let mut n:=0
  let mut quiet:=0
  let mut deltas:=Array.replicate 3 (0:Int)
  let mut bracket : Int:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? |
      throw <| IO.userError "parse"
    match t with
    | [0,x,y] => prices:=prices.push (x,y)
    | [1,d,u,v] =>
      unless d>0 && u>0 && v>0 && bins.size=11*den.size do throw <| IO.userError "group"
      den:=den.push d
      common:=common.push ⟨u.toNat,v.toNat⟩
    | [2,a,b,m,u,v] =>
      unless a>0 && b>0 && u>0 && v>0 && m*(u+v)=den.back! * u do throw <| IO.userError "pool"
      cells:=cells.push ⟨a,b,m⟩
      bins:=bins.push ⟨u.toNat,v.toNat⟩
    | [3,fit] =>
      unless prices.size=512 && den.size=3 && bins.size=33 && (fit=0 || fit=1) do throw <| IO.userError "inputs"
      training:=fit=1
    | [4,w,h,dl,dr,l,r,target,b,j,a,finalRow,group,flat,distinct,shared] =>
      unless w>0 && h>0 && w*h≤1024 && 0≤dl && 0≤dr && target≥0 && target≤w*h &&
          (if dl=0 then l= -1 else 0≤l && l≤w*h) && (if dr=0 then r= -1 else 0≤r && r≤w*h) &&
          0≤j && j<512 && 0≤a && a<512 && 0≤finalRow && finalRow<512 &&
          (b=0 || (b=1 && target=0)) do throw <| IO.userError s!"domain at {n}"
      let id:=family dl.toNat dr.toNat l r
      unless id=group do throw <| IO.userError "silent family"
      let z:=prices[j.toNat]!
      let o:=prices[a.toNat]!
      let change:=pay z.1 z.2 o.1 o.2 (b=1)
      let fee:=surcharge z.1 z.2 o.1 o.2
      unless change=base z.2 o.2+(if target>0 then fee else 0)+(if b=0 && target=0 then fee else 0) do
        throw <| IO.userError "exception fee"
      bracket:=bracket+change
      let f:=finalRow.toNat
      if id=0 then
        unless finalRow=flat && flat=distinct && distinct=shared do throw <| IO.userError "bypass"
      else
        let k:=cell (w*h).toNat
        unless k<11 && tilt common[0]! f=flat && tilt bins[id*11+k]! f=distinct &&
            tilt bins[k]! f=shared do throw <| IO.userError s!"correction {n}"
        if training then
          for idx in [k,id*11+k] do learned:=learned.set! idx (train learned[idx]! f (b=1))
        quiet:=quiet+1
      let price (row : Nat):=if b=1 then prices[row]!.2 else prices[row]!.1
      let choices:=#[flat,distinct,shared]
      for i in [:3] do
        unless 0≤choices[i]! && choices[i]!<512 do throw <| IO.userError "row range"
        deltas:=deltas.set! i (deltas[i]!+price choices[i]!.toNat-price f)
      n:=n+1
    | _ => throw <| IO.userError "arity"
  for i in [:3] do
    let cs:=cells.extract (11*i) (11*i+11)
    let d:=den[i]!
    unless cs.size=11 && certificate d 0 d cs.toList do throw <| IO.userError "isotonic certificate"
    let mut a:=0
    let mut b:=0
    for k in [:11] do
      let m:=learned[11*i+k]!
      unless cs[k]!.a=m.up && cs[k]!.b=m.down do throw <| IO.userError "fit"
      a:=a+m.up
      b:=b+m.down
    unless common[i]!.up=a && common[i]!.down=b do throw <| IO.userError "pooled constant"
  IO.println s!"events={n} silent={quiet} bracket={bracket} charges={String.intercalate " " (deltas.toList.map toString)}"
