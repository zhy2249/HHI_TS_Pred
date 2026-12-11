import TSPred.SupportSwap
open TSPred.SupportSwap

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "expected TS groups"
  let mut count:=0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some (width::mask::vs):=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad signed group"
    let w:=width.toNat
    unless 0<w && 0≤mask && mask<16 && vs.length>0 && vs.length%3==0 do throw <| IO.userError "bad dimensions"
    let mut prior : List Nat:=[]
    let mut orig : List (Site×Int):=[]
    let mut coded : List (Site×Int):=[]
    for i in [:vs.length/3] do
      let pos:=vs[3*i]!.toNat
      let x:=pos%w;let y:=pos/w
      let index:=fun dx dy=>if x<dx || y<dy then prior.length else prior.idxOf ((y-dy)*w+x-dx)
      let site : Site := ⟨index 1 0,index 0 1,index 1 1,index 2 0,index 0 2⟩
      orig:=orig++[(site,vs[3*i+1]!)];coded:=coded++[(site,vs[3*i+2]!)]
      prior:=prior++[pos]
    unless (encode mask.toNat [] orig).map Prod.snd == coded.map Prod.snd &&
      (decode mask.toNat [] coded).map Prod.snd == orig.map Prod.snd do throw <| IO.userError s!"support mismatch {count}"
    count:=count+1
  IO.println s!"native_support_groups={count}"
