import Std
namespace TQ4
-- Removing the origin is useful only when the moving centre has a nonempty
-- intersection with the old winning interval. r2 = 2*r*x, rd = r*d.
theorem exposure (fee r2 rSq rd : Int)
    (wins : rSq + fee ≤ r2) (helps : r2 < 2*rSq - rd) :
    fee < rSq - rd := by omega

-- For a common posterior price the affine upper and lower responses
-- coincide on the tangent subspace.
theorem robustGap (left right tangent optimum : Int)
    (gap : 2*optimum ≤ left+right) (equal : tangent=optimum) :
    tangent ≤ max left right := by omega

-- A two-child subtree never beats its decision envelope.
theorem splitBound (a b ca cb leaf childFee : Int)
    (A : ca ≤ a) (B : cb ≤ b) :
    ca + cb - childFee ≤ max leaf (a+b-childFee) := by omega

-- A terminal perturbation can only reverse an old decision when it beats the old margin.
theorem switch (base rival d0 d1 : Int) :
    rival+d1 < base+d0 ↔ d0-d1 > rival-base := by omega

-- With two choices the layer that is invisible to the decoder cannot beat its common price.
theorem noOracle (a b c d : Int) :
    max (a+b) (c+d) ≤ max a c + max b d := by omega
end TQ4
