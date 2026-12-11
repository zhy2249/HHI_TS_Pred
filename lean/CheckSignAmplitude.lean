import TSPred.SignAmplitude
open TSPred.SignAmplitude
def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected amplitude records"
  let mut f:=0
  let mut n:=0
  let mut width:=0
  let mut height:=0
  let mut entries : List Entry := []
  let mut checks:=0
  for l in (← IO.FS.readFile path).splitOn "\n" do
    if l.isEmpty then continue
    let some v:=(l.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad trace"
    match v with
    | [0,tag,num,w,h] =>
      unless 0≤tag && tag<4 && 0<num && num≤8 && 0<w && 0<h do throw <| IO.userError "bad TU"
      f:=tag;n:=num.toNat;width:=w;height:=h;entries:=[]
    | [1,a,x,y,i] =>
      unless a>0 && 0≤x && x<width && 0≤y && y<height && 0≤i && i<width*height do throw <| IO.userError "bad coefficient"
      entries:={amp:=a.toNat,x:=x.toNat,y:=y.toNat,scan:=i.toNat}::entries
    | [2,k,g,tag,raw,h,q,b] =>
      let picked:=chosen entries n
      let values:=(state picked).toArray
      unless 0≤k && k<n && values.size==n && g==values[k.toNat]! && tag==f &&
        0≤raw && raw<32768 && -255≤h && h≤255 && q==TSPred.SupportExtent.odds raw.toNat h &&
        (b==0 || b==1) do throw <| IO.userError s!"amplitude/odds mismatch at {checks}"
      checks:=checks+1
    | _=>throw <| IO.userError "unknown native event"
  unless checks>0 do throw <| IO.userError "empty amplitude trace"
  IO.println s!"native_sign_amplitudes={checks}"
