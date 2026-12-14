import TSPred.EndpointScale
open TSPred.EndpointScale
open TSPred.ExposureShift (Centroid actual)

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "R131 live states missing"
  let input ← IO.FS.Handle.mk path .read
  let mut price : Array (Int × Int):=#[]
  let mut pic : Int:= -1
  let mut centers:=Array.replicate 7 ({}:Centroid)
  let mut n:=0
  let mut changed:=0
  let mut delta : Int:=0
  let mut slope:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match t with
    | [0,a,b] => price:=price.push (a,b)
    | [1,u,v,k] =>
      unless v>0 && 0≤k && k≤2^23 && v*(2*k-1)≤2*4294967296*u &&
          2*4294967296*u≤v*(2*k+1) do throw <| IO.userError "not certified"
      slope:=k
    | [2] =>
      unless price.size=512 && slope=7165 do throw <| IO.userError "model"
      pic:= -1
    | [3,poc,tid,_,_,_,w,h,d,l,r,g,k,b,weight,moment,j,y,q,charge] =>
      if pic≠poc then
        pic:=poc
        centers:=Array.replicate 7 {}
      let sites:=(w*h).toNat
      let id:=label d.toNat d.toNat l r
      unless 0≤poc && poc≤64 && 0≤tid && tid<6 && w>0 && h>0 && 0<sites && sites≤1024 &&
          d≥0 && 0≤l && l≤1 && 0≤r && r≤1 && id=g && id≤7 && k=sites.log2 &&
          j=b && 0≤j && j<512 && (y=0 || y=1) do throw <| IO.userError s!"key at {n}"
      let (c,v):=if id=7 then (({}:Centroid),j.toNat) else
        actual centers[id]! j.toNat (64*sites.log2) (slope*multiplicity id)
      unless c.w=weight && c.h=moment && c.w≤2^49+2^18 && c.h≤640*c.w && v=q && v<512 do
        throw <| IO.userError s!"arithmetic at {n}"
      if id<7 then centers:=centers.set! id c
      let fee (i : Nat):=if y=0 then price[i]!.1 else price[i]!.2
      unless fee v-fee j.toNat=charge do throw <| IO.userError "charge"
      n:=n+1
      if j≠q then changed:=changed+1
      delta:=delta+charge
    | _ => throw <| IO.userError "arity"
  unless n>0 do throw <| IO.userError "empty"
  IO.println s!"n={n} changed={changed} delta={delta}"
