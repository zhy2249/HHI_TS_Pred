import TSPred.TUScale
open TSPred.TUScale TSPred.LastMagnitude

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected TU scale native states"
  let mut n := 0
  let mut changed := 0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some [f,first,raw,l,h,w,outer,localP,finalP,bit,after,outerAfter] :=
      (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "invalid fields"
    let p:=unit raw
    let pred:=predictions (first==1) w outer raw
    unless f<2 && first<2 && bit<2 && raw<grid &&
      pred==(w,l,h,localP,finalP) && after==updateWeight w l h (bit==1) &&
      outerAfter==updateWeight outer p (unit localP) (bit==1) do
      throw <| IO.userError s!"native TU-scale mismatch at {n}"
    n:=n+1
    if raw != finalP then changed:=changed+1
  unless n>0 do throw <| IO.userError "empty"
  IO.println s!"verified_two_level_states={n} changed={changed}"
