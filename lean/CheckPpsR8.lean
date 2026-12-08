import TSPred.PpsRegret
open TSPred TSPred.R8Minimax

private def fail (s : String) : IO α := throw (IO.userError s)
private def nat (s : String) : IO Nat := match s.toNat? with | some n => pure n | none => fail s
private def int (s : String) : IO Int := match s.toInt? with | some n => pure n | none => fail s

private def quant (fields : List String) : IO Nat := do
  let ds :: ps :: rest := fields | fail "invalid PPS quant header"
  let delta ← int ds
  let parent ← nat ps
  let rice :: range :: l :: u :: d :: ll :: uu :: a :: b :: c :: e :: f :: g :: h :: i ::
      j :: k :: m :: n :: src :: scale :: bits :: pred :: up :: mapped :: count :: levels ← rest.mapM nat
    | fail "invalid PPS quant observation"
  let hood : R16.Hood := ⟨l,u,d,ll,uu⟩
  let table : Table := ⟨(a,b),(c,e),(f,g),(h,i),(j,k),(m,n)⟩
  if parent != ppsParent delta || range != 15 || rice > 8 || bits == 0 || [l,u,d,ll,uu,up].any (· > 2^range) ||
      [a,b,c,e,f,g,h,i,j,k,m,n].any (· ≥ 2^32) then fail "PPS quant parent or native bounds"
  if ppsSelect delta (cf10 table rice range) hood != pred || encodeLevel pred up != mapped ||
      count != levels.length || R16.quantCandidates src scale bits range ⟨pred,false⟩ != levels then
    fail "native quant predictor, mapping or ordered candidates differ"
  return parent

def main : IO Unit := do
  let stream ← IO.getStdin
  let mut low := 0
  let mut high := 0
  let mut veto := 0
  let mut dense := 0
  let mut quantLow := 0
  let mut quantHigh := 0
  repeat
    let line ← stream.getLine
    if line.isEmpty then break
    let fields := line.trimAscii.toString.splitOn " "
    if let "quant" :: q := fields then
      if (← quant q) == 17 then quantLow := quantLow+1 else quantHigh := quantHigh+1
      continue
    let ds :: ps :: rs :: gs :: ms :: rest := fields | fail "short PPS header"
    let delta ← int ds
    let parent ← nat ps
    let raw ← nat rs
    let gain ← int gs
    let margin ← int ms
    let rice :: range :: l :: u :: d :: ll :: uu :: a :: b :: c :: e :: f :: g :: h :: i ::
        j :: k :: m :: n :: code :: decoded :: native :: count :: tail ← rest.mapM nat | fail "short PPS observation"
    let hood : R16.Hood := ⟨l,u,d,ll,uu⟩
    let table : Table := ⟨(a,b),(c,e),(f,g),(h,i),(j,k),(m,n)⟩
    if parent != ppsParent delta || range != 15 || rice > 8 || [l,u,d,ll,uu,code,decoded].any (· > 32768) ||
        [a,b,c,e,f,g,h,i,j,k,m,n].any (· ≥ 2^32) then fail "PPS parent or native integer bounds"
    let cost := cf10 table rice range
    let xs := support hood
    let cur := canonical (max l u)
    let sparse := xs.length < 3
    let winner := if sparse then cur else rawWinner cost xs cur
    let nativeGain : Int := if sparse then 0 else (total cost xs cur : Int) - (total cost xs winner : Int)
    let nativeMargin := if sparse then (0:Int) else rejectMargin cost xs cur winner
    if winner != raw || nativeGain != gain || nativeMargin != margin then fail "raw winner, signed gain or margin"
    let chosen := ppsSelect delta cost hood
    if chosen != native || encodeLevel chosen decoded != code || decodeLevel chosen code != decoded then
      fail "PPS predictor or native rank mismatch"
    let candidates := if sparse then [] else R8Minimax.candidates xs
    let values := candidates.flatMap fun p => [p,total cost xs p,if parent == 17 then regret cost xs p else 0]
    if candidates.length != count || tail != values then fail "native score or regret mismatch"
    if parent == 17 then low := low+1 else high := high+1
    if !sparse then dense := dense+1
    if parent == 11 && !sparse && raw != cur && margin ≤ 0 && raw != 0 then veto := veto+1
  if low+high == 0 then fail "empty PPS trace"
  IO.println s!"PASS low={low} high={high} dense={dense} nonzero_raw_veto={veto} quant_low={quantLow} quant_high={quantHigh}"
