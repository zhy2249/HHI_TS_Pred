import TSPred.TSSelection
open TSPred.TSSelection TSPred.SuffixPool
open TSPred.BracketOdds (Mass seed tilt)

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "TS selection witness required"
  let input ← IO.FS.Handle.mk file .read
  let mut prices : Array (Int × Int) := #[]
  let mut cells : Array (Array Cell) := #[#[],#[]]
  let mut models : Array (Array Mass) := #[#[],#[]]
  let mut common : Array Mass := #[⟨0,0⟩,⟨0,0⟩]
  let mut denom : Array Int := #[0,0]
  let mut fit:=Array.replicate 22 seed
  let mut train:=false
  let mut n:=0
  let mut dflat : Int:=0
  let mut darea : Int:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toNat? | throw <| IO.userError "parse"
    match t with
    | [0,x,y] => prices:=prices.push (x,y)
    | [1,f,d] =>
      unless f≤1 && d>0 && denom[f]! = 0 do throw <| IO.userError "denominator"
      denom:=denom.set! f d
    | [2,f,a,b,x,u,v] =>
      unless f≤1 && 0<u && 0<v && u<2^40 && v<2^40 && x*(u+v)=denom[f]!.toNat*u do
        throw <| IO.userError "coordinates"
      cells:=cells.set! f (cells[f]!.push ⟨a,b,x⟩)
      models:=models.set! f (models[f]!.push ⟨u,v⟩)
      let m:=common[f]!
      common:=common.set! f ⟨m.up+a,m.down+b⟩
    | [3,label] => train:=label=1
    | [4,c,joint,w,h,lw,lh,bits,enabled,cbf,sbt,bdpcm,f,j,y,q,flat] =>
      unless bits≤5 && lw≤5 && lh≤5 && 2^lw=w && 2^lh=h && c≤2 && joint≤3 &&
          explicitBin (cbf=1) (enabled=1) (sbt=1) (bdpcm=1) c joint w h bits &&
          family c=f && j<512 && y<2 && prices.size=512 && models[f]!.size=11 do
        throw <| IO.userError s!"eligibility at {n}"
      let k:=cell lw lh
      unless tilt models[f]![k]! j=q && tilt common[f]! j=flat && q<512 && flat<512 do
        throw <| IO.userError s!"projection at {n}"
      if train then
        let i:=11*f+k
        let m:=fit[i]!
        let z:Mass:=if y=1 then ⟨m.up+1023-2*j,m.down⟩ else ⟨m.up,m.down+2*j+1⟩
        fit:=fit.set! i z
      let price (r : Nat) := if y=1 then prices[r]!.2 else prices[r]!.1
      dflat:=dflat+price flat-price j
      darea:=darea+price q-price j
      n:=n+1
    | _ => throw <| IO.userError "format"
  for f in [:2] do
    let d:=denom[f]!
    unless d>0 && cells[f]!.size=11 && certificate d 0 d cells[f]!.toList do
      throw <| IO.userError "ordered least squares certificate"
    for i in [:11] do
      let m:=fit[11*f+i]!
      unless cells[f]![i]!.a=m.up && cells[f]![i]!.b=m.down do throw <| IO.userError "fit"
  IO.println s!"events={n} common={dflat} area={darea}"
