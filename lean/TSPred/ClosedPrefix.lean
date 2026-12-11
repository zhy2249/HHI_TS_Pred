module
public import TSPred.ContextHistory
@[expose] public section
namespace TSPred.ClosedPrefix

/-- A token has already been delimited by a following Annex-B start code
    (or sealed EOF). A true flag is a validated complete picture hash. -/
def takeClosed {α : Type} (isHash : α→Bool) (k : Nat) (tokens : List α) : Option (List α) :=
  match k,tokens with
  | 0,_=>some []
  | _+1,[]=>none
  | q+1,x::xs=>(takeClosed isHash (if isHash x then q else q+1) xs).map (x::·)
termination_by tokens.length

theorem append_stable {α : Type} (f : α→Bool) (k : Nat) (xs tail captured : List α)
    (got : takeClosed f k xs=some captured) : takeClosed f k (xs++tail)=some captured := by
  induction xs generalizing k captured with
  | nil=>cases k <;> simp_all [takeClosed]
  | cons x xs ih=>
    cases k with
    | zero=>simp_all [takeClosed]
    | succ q=>
      simp only [takeClosed] at got
      cases h : takeClosed f (if f x then q else q+1) xs with
      | none=>simp [h] at got
      | some p=>
        have later:=ih (if f x then q else q+1) p h
        simp only [List.cons_append,takeClosed,later]
        simpa [h] using got

theorem exact_hashes {α : Type} (f : α→Bool) (k : Nat) (xs p : List α)
    (got : takeClosed f k xs=some p) : (p.filter f).length=k := by
  induction xs generalizing k p with
  | nil=>cases k <;> simp_all [takeClosed]
  | cons x xs ih=>
    cases k with
    | zero=>simp_all [takeClosed]
    | succ q=>
      simp only [takeClosed] at got
      cases h : takeClosed f (if f x then q else q+1) xs with
      | none=>simp [h] at got
      | some v=>
        simp only [h,Option.map_some,Option.some.injEq] at got
        subst p
        have cnt:=ih (if f x then q else q+1) v h
        cases hx : f x <;> simp_all

end TSPred.ClosedPrefix
