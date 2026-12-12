module
public import TSPred.SupportTarget
@[expose] public section
namespace TSPred.ChangeSelection
open SupportTarget

/-- Conditional native cost in numerator units. The first class is an
    unchanged support count, the other two are opposite nonzero changes. -/
structure Cell where
  zero : Int
  one : Int
  cost0 : Int
  cost1 : Int
deriving Repr
def count (c : Cell) := c.zero+c.one
def actual (c : Cell) := c.zero*c.cost0+c.one*c.cost1
def priceAt (c : Cell) (z o : Int) := z*c.cost0+o*c.cost1

def allCross (a b c : Cell) :=
  let z:=a.zero+b.zero+c.zero; let o:=a.one+b.one+c.one
  count a*priceAt a z o+count b*priceAt b z o+count c*priceAt c z o

/-- Cross the direction inside the changed class while preserving the joint
    contingency between the fact of a change and the actual skip bit. -/
def innerCross (a b c : Cell) :=
  (count b+count c)*actual a + crossed b.zero b.one c.zero c.one b.cost0 b.cost1 c.cost0 c.cost1

theorem direction_contribution (a b c : Cell) :
    (count b+count c)*(actual a+actual b+actual c)-innerCross a b c =
      (b.zero*c.one-b.one*c.zero)*(b.cost0+c.cost1-b.cost1-c.cost0) := by
  simp only [innerCross,count,actual,crossed]
  grind

/-- All three contrasts are put over the common denominator N·M, where N
    counts all events and M counts changed events inside this exact stratum. -/
theorem allocation (a b c : Cell) (student : Int) :
    let n:=count a+count b+count c
    let m:=count b+count c
    let paid:=actual a+actual b+actual c
    n*m*(student-paid) =
      m*(n*student-allCross a b c) +
      (m*allCross a b c-n*innerCross a b c) +
      n*(innerCross a b c-m*paid) := by dsimp only; grind
end TSPred.ChangeSelection
