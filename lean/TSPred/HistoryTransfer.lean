module
public import TSPred.ProtectedSkip
@[expose] public section
namespace TSPred.HistoryTransfer

def sx (xs : List (Rat×Rat)) := (xs.map Prod.fst).sum
def sy (xs : List (Rat×Rat)) := (xs.map Prod.snd).sum
def xy (xs : List (Rat×Rat)) := (xs.map fun x=>x.1*x.2).sum
def against (a b : Rat) (xs : List (Rat×Rat)) := (xs.map fun x=>(a-x.1)*(b-x.2)).sum

theorem cross_terms (a b : Rat) (xs : List (Rat×Rat)) :
  against a b xs=xs.length*a*b-a*sy xs-b*sx xs+xy xs := by
  induction xs with
  | nil => simp [against,sx,sy,xy];grind
  | cons x xs ih =>
    simp only [against,sx,sy,xy,List.map_cons,List.sum_cons,List.length_cons,Rat.natCast_add] at ih ⊢
    grind

def contrasts : List (Rat×Rat) → Rat
  | []=>0
  | x::tail => against x.1 x.2 tail+contrasts tail

/-- n*sum(a*b)-sum(a)*sum(b) compares the equal-prior likelihood of the
    whole stream against restarting at the boundary. It can have either sign. -/
theorem carry_vs_restart (xs : List (Rat×Rat)) :
    (xs.length:Rat)*xy xs-sx xs*sy xs=contrasts xs := by
  induction xs with
  | nil=>simp [sx,sy,xy,contrasts];grind
  | cons x xs ih=>
    rw [contrasts,cross_terms]
    simp only [sx,sy,xy,List.map_cons,List.sum_cons,List.length_cons,Rat.natCast_add] at ih ⊢
    grind

end TSPred.HistoryTransfer
