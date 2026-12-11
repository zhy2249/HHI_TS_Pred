import TSPred.TerminalSign
open TSPred.TerminalSign

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "expected terminal paths"
  let mut n:=0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some (mode::st::s::neg::dc::rank::extent::price::len::levels):=(line.splitOn " ").mapM String.toNat?
      | throw <| IO.userError "bad terminal trace"
    if hm : mode<3 then
      unless 0<mode && len==levels.length && 1<len && levels.getLast?==some dc && 0<dc && levels.head!>0 &&
        st==decodeState ⟨mode,hm⟩ levels && s==bit mode st && neg≤1 && (rank<extent || price==32768) do
        throw <| IO.userError s!"DQ sign syndrome mismatch {n}"
    else throw <| IO.userError "unknown DQ mode"
    n:=n+1
  if n==0 then throw <| IO.userError "no eligible DC signs"
  IO.println s!"native_terminal_signs={n}"
