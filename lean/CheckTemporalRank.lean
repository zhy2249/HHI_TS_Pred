import TSPred.TemporalRank
open TSPred.TemporalRank

def main (args : List String) : IO Unit := do
  let [file] := args | throw <| IO.userError "expected a native TS rank histogram"
  let mut levels := 0
  let mut bins := 0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some row := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "invalid histogram row"
    match row with
    | [0,n,m,p,a,r] =>
      unless n>0 && m≤1 && syntaxRank (m==1) p a==r do throw <| IO.userError "native decoded level / syntax rank mismatch"
      levels := levels+n
    | [1,n,t,known,raw,rank,actual,b] =>
      unless n>0 && [1,2,4,6,8,10].contains t && known≤1 && raw≤10 && rank≤10 &&
        high t actual==(b==1) && b≤1 do throw <| IO.userError "real TS decision disagrees with the final coded rank"
      if t==1 && known==1 && (high t raw != high t rank) then throw <| IO.userError "collocated significance mismatch"
      bins := bins+n
    | _ => throw <| IO.userError "unexpected rank witness"
  IO.println s!"verified_native_levels={levels} actual_regular_TS_bins={bins}"
