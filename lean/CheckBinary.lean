import TSPred.BinaryParents
open TSPred TSPred.R8Minimax
open TSPred.R8Minimax.Binary

private def fail (s : String) : IO α := throw (IO.userError s)

def main : IO Unit := do
  let stream ← IO.getStdin
  let mut states := 0
  let mut pairs := 0
  let mut quant := 0
  repeat
    let line ← stream.getLine
    if line.isEmpty then break
    let fields := line.trimAscii.toString.splitOn " "
    let isQuant := fields.head? == some "quant"
    let nums := if isQuant then fields.drop 1 else fields
    let some numbers := nums.mapM String.toNat? | fail "unsigned native input"
    let rice :: range :: l :: u :: d :: ll :: uu :: a :: b :: c :: e :: f :: g :: h :: i :: j :: k :: m :: n :: rest := numbers
      | fail "short case"
    if range != 15 || rice > 8 || [a,b,c,e,f,g,h,i,j,k,m,n].any (· ≥ 2^32) ||
        [l,u,d,ll,uu].any (· > 2^range) then fail "native CF10 domain"
    let tab : Table := ⟨(a,b),(c,e),(f,g),(h,i),(j,k),(m,n)⟩
    let cost := cf10 tab rice range
    let hood : R16.Hood := ⟨l,u,d,ll,uu⟩
    let xs := support hood
    let current := canonical (max l u)
    let shape := scan xs
    if isQuant then
      let parent :: src :: scale :: bits :: pred :: up :: mapped :: num :: levels := rest | fail "short quant case"
      let p := fast (parent == 17) cost hood
      if (parent != 11 && parent != 17) || p != pred || encodeLevel p up != mapped ||
          decodeLevel p mapped != up || levels.length != num ||
          R16.quantCandidates src scale bits range ⟨p,false⟩ != levels then fail "ordered quant trials or rank"
      quant := quant + 1
      continue
    let reject11 :: minimax17 :: count :: raw :: tail := rest | fail "short native parent decision"
    if fast false cost hood != reject11 || reject cost hood != reject11 || fast true cost hood != minimax17 ||
        select cost hood != minimax17 then fail "parent prediction"
    let cand := if xs.length < 3 then [] else candidates xs
    if cand.length != count || (if xs.length < 3 then current else rawWinner cost xs current) != raw ||
        (xs.length ≥ 3 && ((count > 2) != shape.multiple || (count == 1) != (shape.last == 0))) then
      fail "classifier or raw tie selection"
    if count == 2 then
      let v := shape.last
      let diff := cached cost v
      let gain := (xs.map diff).sum
      if cand != [0,v] || gain != gap cost v xs ||
          tail != [(gain - lo diff xs).toNat,(hi diff xs - gain).toNat] ||
          tail != [regret cost xs 0,regret cost xs v] then fail "binary risk"
      pairs := pairs + 1
    else if !tail.isEmpty then fail "unexpected costs"
    states := states + 1
  if states == 0 || pairs == 0 then fail "missing paired states"
  IO.println s!"PASS states={states} pair={pairs} quant={quant}"
