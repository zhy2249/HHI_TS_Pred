import TSPred.ModeSelection
open TSPred.ModeSelection
open TSPred.BracketOdds (Mass seed train)

def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "mode witness required"
  let input ← IO.FS.Handle.mk file .read
  let mut price : Array Fee := #[]
  let mut strata:=Array.replicate 8 seed
  let mut combined:=Array.replicate 2 seed
  let mut rows : Array (Array Nat) := #[#[],#[],#[],#[]]
  let mut certified:=false
  let mut count:=0
  let mut dpool : Int:=0
  let mut dmax : Int:=0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toNat? | throw <| IO.userError "parse"
    match t with
    | [0,x,y] =>
      if let some p:=price.back? then
        unless p.1≤x && y≤p.2 do throw <| IO.userError "nonmonotone Q15"
      price:=price.push (x,y)
    | [1,dev,tid,c,ip,si,j,y] =>
      unless !certified && dev<2 && tid<6 && j<512 && y<2 && c≤2 && ip<2 && si<2 do
        throw <| IO.userError "training event"
      let k:=mode (ip=1) (si=1)
      if c=0 && k>0 then
        let i:=2*(2*dev+min 1 tid)+(k-1)
        strata:=strata.set! i (train strata[i]! j (y=1))
        combined:=combined.set! (k-1) (train combined[k-1]! j (y=1))
    | [2,k,a,b,u,v] =>
      unless k<2 && price.size=512 && rows[k]!.isEmpty do throw <| IO.userError "table index"
      let lim:=upper (upper strata[k]! strata[k+2]!) (upper strata[k+4]! strata[k+6]!)
      let pool:=combined[k]!
      unless pool.up=a && pool.down=b && lim.up=u && lim.down=v do throw <| IO.userError "odds"
      let fee (j : Nat) := price[j]!
      for j in [:512] do
        let ip:=decide (k=0)
        let q:=lookup fee pool 0 ip false j
        let r:=lookup fee lim 0 ip false j
        unless q≤j && r≤j do throw <| IO.userError "projection"
        rows:=rows.set! k (rows[k]!.push q)
        rows:=rows.set! (k+2) (rows[k+2]!.push r)
      certified:=true
    | [3,k,j,q,r] =>
      unless k<2 && j<512 && rows[k]!.size=512 && rows[k]![j]! = q && rows[k+2]![j]! = r do
        throw <| IO.userError "table row"
    | [4,c,joint,w,h,lw,lh,bits,enabled,cbf,sbt,bdpcm,ip,si,j,y,q,r] =>
      unless certified && bits≤5 && lw≤5 && lh≤5 && 2^lw=w && 2^lh=h && c≤2 && joint≤3 &&
          TSPred.TSSelection.explicitBin (cbf=1) (enabled=1) (sbt=1) (bdpcm=1) c joint w h bits &&
          ip<2 && si<2 && j<512 && y<2 && price.size=512 && rows[3]!.size=512 do
        throw <| IO.userError s!"eligibility at {count}"
      let k:=mode (ip=1) (si=1)
      let act:=decide (c=0 ∧ k>0)
      unless (if act then rows[k-1]![j]! else j)=q && (if act then rows[k+1]![j]! else j)=r do
        throw <| IO.userError s!"projection at {count}"
      let cost (i : Nat) := if y=1 then price[i]!.2 else price[i]!.1
      dpool:=dpool+cost q-cost j
      dmax:=dmax+cost r-cost j
      count:=count+1
    | _ => throw <| IO.userError "format"
  unless count>0 do throw <| IO.userError "no events"
  IO.println s!"events={count} pooled={dpool} robust={dmax}"
