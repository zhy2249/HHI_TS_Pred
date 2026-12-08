import TSPred.GroupParents
open TSPred TSPred.R8Minimax TSPred.R8Minimax.GroupParents

private def fail (s : String) : IO α := throw (IO.userError s)

def main : IO Unit := do
  let stream ← IO.getStdin
  let mut seen := 0
  let mut tus := 0
  let mut groups := 0
  let mut ten := 0
  let mut two := 0
  repeat
    let line ← stream.getLine
    if line.isEmpty then break
    let tag :: rest := line.trimAscii.toString.splitOn " " | fail "no tag"
    let some ns := rest.mapM String.toNat? | fail "integer value"
    if tag == "tu" then
      let total :: lower :: upper17 :: upper11 :: n :: entries := ns | fail "short TU sums"
      if n == 0 || entries.length != n*3 then fail "group count"
      let values : List Group := (List.range n).map fun i => ⟨entries[3*i]!, entries[3*i+1]!⟩
      let selected := (List.range n).map fun i => entries[3*i+2]!
      if (choices false values).map Bool.toNat != selected || paid false values != total ||
          oracle values != lower || (values.map (charge false)).sum != upper17 ||
          (values.map (charge true)).sum != upper11 then fail "CG order or causal price"
      tus := tus+1
      groups := groups+n
      continue
    let cut :: rice :: range :: l :: u :: d :: ll :: uu :: a :: b :: c :: e :: f :: g :: h :: i :: j :: k :: m :: n ::
      level :: p17 :: p11 :: code17 :: code11 :: cost17 :: cost11 :: [] := ns | fail "state size"
    if tag != "state" || (cut != 10 && cut != 2) || range != 15 || rice > 8 ||
        [l,u,d,ll,uu,level,code17,code11].any (· > 32768) || [a,b,c,e,f,g,h,i,j,k,m,n].any (· ≥ 2^32) then
      fail "native domain"
    let t : Table := ⟨(a,b),(c,e),(f,g),(h,i),(j,k),(m,n)⟩
    let hood : R16.Hood := ⟨l,u,d,ll,uu⟩
    let cf := cf10 t rice range
    if select cf hood != p17 || reject cf hood != p11 || encodeLevel p17 level != code17 ||
        encodeLevel p11 level != code11 || decodeLevel p17 code17 != level || decodeLevel p11 code11 != level then
      fail "rank or parent"
    let cost := price (cut == 10) t rice range
    if code11 == code17 || cost code11 != cost11 || cost code17 != cost17 then fail "live cutoff price"
    if cut == 10 then ten := ten + 1 else two := two + 1
    seen := seen + 1
  if tus == 0 || seen == 0 then fail "empty native replay"
  IO.println s!"PASS TU={tus} CG={groups} different_ranks={seen} cutoff_2={two} cutoff_10={ten}"
