import TSPred.TerminalSign
open TSPred.TerminalSign
def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected DQ alternatives"
  let mut tables:=0
  let mut paths:=0
  for l in (← IO.FS.readFile file).splitOn "\n" do
    if l.isEmpty then continue
    let tag::tail:=(l.splitOn " ") | throw <| IO.userError "bad trace"
    let some v:=tail.mapM String.toInt? | throw <| IO.userError "bad signed integer"
    if tag=="A" then
      let mode::s::dc::ac::ls:=v | throw <| IO.userError "bad decoded path"
      if hm : mode.toNat<3 then
        unless 0<mode && s==decodeState ⟨mode.toNat,hm⟩ (ls.map Int.toNat) && ls.getLast?==some dc &&
          ls.head!>0 && ac==(if ls.length>1 then 1 else 0) do throw <| IO.userError "wrong terminal decoder state"
      else throw <| IO.userError "unknown DQ mode"
      paths:=paths+1
    else if tag=="T" then
      let mode::sg::anchor::orig::t::j::xs:=v | throw <| IO.userError "bad terminal score"
      unless xs.length%4==0 && sg≥0 && sg≤1 do throw <| IO.userError "malformed survivors"
      let mut cs : List Candidate:=[]
      -- Native DQ initializes Decision.prevId to -2 for an all-zero winner.
      let mut old : Int:= -2
      let mut oldJ : Int:=0
      for i in [:xs.length/4] do
        let id:=xs[4*i]!;let score:=xs[4*i+1]!
        cs:=cs++[⟨id,score,(xs[4*i+2]!>0 && xs[4*i+3]! == 1),bit mode.toNat id.toNat⟩]
        if score<oldJ then oldJ:=score;old:=id
      let picked:=best sg.toNat cs
      unless old==anchor && oldJ==orig && picked.id==t && cost picked==j do throw <| IO.userError "wrong best feasible path"
      tables:=tables+1
    else throw <| IO.userError "unknown token"
  unless tables>0 && paths>0 do throw <| IO.userError "no terminal certificate"
  IO.println s!"native_terminal_tables={tables} native_survivor_paths={paths}"
