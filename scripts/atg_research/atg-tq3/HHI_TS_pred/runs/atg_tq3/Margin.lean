import Std
namespace TQ3

-- If integer candidate d is preferred to zero by the surrogate, a curvature bound
-- plus its optimization error imply the stated gain. All quantities have a common scale.
theorem descent (proxy inner norm error : Int)
    (better : inner + 16*norm ≤ 0)
    (smooth : proxy ≤ inner + error + 9*norm) :
    proxy ≤ error - 7*norm := by omega

-- The first differing reconstructed index cannot be merged by two capped displacements.
theorem separated (x y dx dy gap : Int) (base : x + gap ≤ y)
    (positive : 0 < gap) (left : 4*dx ≤ gap) (right : -gap ≤ 4*dy) :
    x + dx < y + dy := by omega

-- At a decoder cell, cost = target - reference. Positive gain means lower cost.
theorem shared_loss (a b : Int) :
    2 * (max a 0 + max b 0 - max (a+b) 0) =
    (max a (-a)) + (max b (-b)) - max (a+b) (-(a+b)) := by
    omega

theorem rerank (a b c : Int) (best : c ≤ b) :
    (a-c = (a-b)+(b-c)) ∧ (0 ≤ b-c) := by omega
end TQ3
