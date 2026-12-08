import TSPred.Minimax
open TSPred TSPred.R8Minimax

private def fail (s : String) : IO α := throw (IO.userError s)
private def parse (s : String) : IO Nat :=
  match s.toNat? with | some v => pure v | none => fail s

private def quant (fields : List String) : IO Bool := do
  let rice :: range :: l :: u :: d :: ll :: uu :: a :: b :: c :: e :: f :: g :: h :: i ::
      j :: k :: m :: n :: src :: scale :: bits :: pred :: up :: mapped :: count :: levels ← fields.mapM parse
    | fail "invalid minimax quant record"
  let hood : R16.Hood := ⟨l,u,d,ll,uu⟩
  let table : Table := ⟨(a,b),(c,e),(f,g),(h,i),(j,k),(m,n)⟩
  let cost := cf10 table rice range
  if range != 15 || rice > 8 || bits == 0 || [l,u,d,ll,uu,up].any (· > 2^range) ||
      [a,b,c,e,f,g,h,i,j,k,m,n].any (· ≥ 2^32) then fail "quant record outside checked machine configuration"
  if selectSparseMin cost hood != pred || encodeLevel pred up != mapped ||
      count != levels.length || R16.quantCandidates src scale bits range ⟨pred,false⟩ != levels then
    fail "native quant predictor, mapping or ordered candidates differ"
  return pred != select cost hood

def main : IO Unit := do
  let input ← IO.getStdin
  let mut records := 0
  let mut dense := 0
  let mut sparse := 0
  let mut risks := 0
  let mut riceCases := 0
  let mut sparseMinChanges := 0
  let mut quantCases := 0
  let mut quantChanges := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let fields := line.trimAscii.toString.splitOn " "
    if let "quant" :: q := fields then
      if ← quant q then quantChanges := quantChanges + 1
      quantCases := quantCases + 1
      continue
    if let ["rice", v, k, range, expected] := fields then
      if riceLength (← parse v) (← parse k) (← parse range) != (← parse expected) then fail "Rice length mismatch"
      riceCases := riceCases + 1
      continue
    let hybrid := fields.head? == some "hybrid"
    let nums ← (if hybrid then fields.drop 1 else fields).mapM parse
    match nums with
    | rice :: range :: l :: u :: d :: ll :: uu :: a :: b :: c :: e :: f :: g :: h :: i ::
        j :: k :: m :: n :: code :: decoded :: native :: count :: tail =>
      let hood : R16.Hood := ⟨l,u,d,ll,uu⟩
      let table : Table := ⟨(a,b),(c,e),(f,g),(h,i),(j,k),(m,n)⟩
      let cost := cf10 table rice range
      let xs := support hood
      if range != 15 || rice > 8 || [l,u,d,ll,uu,code,decoded].any (· > 2^range) ||
          [a,b,c,e,f,g,h,i,j,k,m,n].any (· ≥ 2^32) then fail "outside checked machine configuration"
      let baseline := select cost hood
      let selected := if hybrid then selectSparseMin cost hood else baseline
      if hybrid && selected != baseline then sparseMinChanges := sparseMinChanges + 1
      if selected != native || decodeLevel selected code != decoded || encodeLevel selected decoded != code then
        fail s!"native predictor or reconstruction mismatch at {records}"
      let ps := if xs.length < 3 then [] else candidates xs
      let expected := ps.flatMap fun p => [p, total cost xs p, regret cost xs p]
      if count != ps.length || expected != tail then fail s!"native score or regret mismatch at {records}"
      if expected.any (· ≥ 2^63) then fail "observed int64 overflow"
      if xs.length < 3 then sparse := sparse + 1 else dense := dense + 1
      risks := risks + count
      records := records + 1
    | _ => fail "invalid native row"
  if records + quantCases == 0 then fail "empty trace"
  let extra := if sparseMinChanges == 0 then "" else s!" sparse_min_changes={sparseMinChanges}"
  let q := if quantCases == 0 then "" else s!" quant={quantCases} changed_quant={quantChanges}"
  IO.println s!"PASS records={records} dense={dense} sparse={sparse} candidate_scores_and_regrets={risks} rice_cases={riceCases}{extra}{q}"
