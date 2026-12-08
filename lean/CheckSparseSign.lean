import TSPred.SparseSign
open TSPred TSPred.R8Minimax TSPred.R8Minimax.SparseSign TSPred.R8Minimax.GroupParents

private def fail (s : String) : IO α := throw (IO.userError s)

def main : IO Unit := do
  let input ← IO.getStdin
  let mut same := 0
  let mut different := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some values := (line.trimAscii.toString.splitOn " ").mapM String.toInt? | fail "noninteger"
    let early :: n0 :: scan0 :: scan :: level :: other :: comp :: left :: cut :: rice :: range :: xs := values |
      fail "incomplete signed source"
    if early != level || other != n0 || scan != scan0 || scan < 0 || scan > 1023 || comp < 0 || comp > 2 ||
        left < 0 || left > 1 || level == 0 || other.natAbs ≤ 1 || level < -32768 || level > 32767 ||
        other < -32768 || other > 32767 || (cut != 2 && cut != 10) || rice < 0 || rice > 8 || range != 15 ||
        xs.any (· < 0) then fail "signed view or native domain"
    let a :: b :: c :: d :: e :: f :: g :: h :: i :: j :: k :: m :: idRank :: alt :: idCost :: altCost :: rank :: chosen :: [] :=
      xs.map Int.toNat | fail "missing native table or price"
    if [a,b,c,d,e,f,g,h,i,j,k,m].any (· ≥ 2^32) then fail "native table width"
    let t : Table := ⟨(a,b),(c,d),(e,f),(g,h),(i,j),(k,m)⟩
    let priceAt := price (cut == 10) t rice.toNat range.toNat
    let pred := select (cf10 t rice.toNat range.toNat) (hood (left == 1) other.natAbs)
    let actual := act (decide (level < 0)) other
    if pred != 0 || encodeLevel pred level.natAbs != idRank ||
        encodeLevel other.natAbs level.natAbs != alt || priceAt idRank != idCost || priceAt alt != altCost ||
        R16.forward actual level.natAbs cut.toNat false != rank || priceAt rank != chosen ||
        R16.withSign (decide (level < 0)) (R16.inverse actual rank cut.toNat false) != level then
      fail "rank, frozen price or recovered sign differs"
    if decide (level < 0) == decide (other < 0) then same := same+1 else different := different+1
  if same+different == 0 then fail "empty native signed screen"
  IO.println s!"PASS same_sign={same} opposite_sign={different}"
