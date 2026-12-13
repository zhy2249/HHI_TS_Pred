import TSPred.PanelGap
open TSPred.PanelGap

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "need curve ledger"
  let mut l:Rat:=0
  let mut r:Rat:=0
  let mut nl:=0
  let mut nr:=0
  let mut terminal:=false
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    unless !terminal do throw <| IO.userError "unsealed fields"
    let some tokens:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad row"
    match tokens with
    | [1,k,c,x,y,u,v,a,b] =>
      unless (k=0 || k=1) && c≥0 && member (k=1) c.toNat && y>0 && v>0 && b>0 do
        throw <| IO.userError "curve outside acceptance class"
      let value:Rat:=(6*(x:Rat)/y+(u:Rat)/v+(a:Rat)/b)/8
      if k=0 then
        let r0:=addCurve false c.toNat value (l,nl)
        l:=r0.1
        nl:=r0.2
      else
        let r1:=addCurve true c.toNat value (r,nr)
        r:=r1.1
        nr:=r1.2
    | [3,missingL,missingR] =>
      unless (nl=0 || nr=0) && nl+missingL=12 && nr+missingR=15 && missingL≥0 && missingR≥0 do
        throw <| IO.userError "empty panel"
      terminal:=true
    | [2,missingL,missingR,x,y,z,w] =>
      unless nl>0 && nr>0 && nl≤12 && nr≤15 && nl+missingL=12 && nr+missingR=15 &&
        y>0 && w>0 do throw <| IO.userError "missing curve counts"
      let panel:Panel:=⟨l,r,missingL.toNat,missingR.toNat⟩
      let conditional:Rat:=(x:Rat)/y
      unless conditional=l/nl && lb panel conditional=conditional &&
        neededSum panel conditional=(z:Rat)/w do throw <| IO.userError "conditional target"
      if missingR>0 then
        unless gap panel conditional ((z:Rat)/w/missingR)=0 do throw <| IO.userError "equality"
      terminal:=true
    | _=>throw <| IO.userError "shape"
  unless terminal do throw <| IO.userError "missing terminal"
  IO.println s!"completed_lb={nl} completed_ra={nr} conditional={decide (nl>0 ∧ nr>0)}"
