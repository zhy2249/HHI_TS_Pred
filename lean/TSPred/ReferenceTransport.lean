module
public import TSPred.ReferenceTarget
@[expose] public section
namespace TSPred.ReferenceTransport
def sseDelta (src a b : Int) := (b-src)*(b-src)-(a-src)*(a-src)

theorem transferred (current prior a b : Int) :
    sseDelta current a b-sseDelta prior a b=2*(b-a)*(prior-current) := by unfold sseDelta;grind

/-- If the true encoded pair has zero residual and exactly copies the same
    referenced coordinate in both streams, its present SSE delta is exactly
    that of these two observed reference values against the present source. -/
theorem observed (t pa pb a b : Int) (old : pa=a) (new : pb=b) :
    sseDelta t pa pb=sseDelta t a b := by simp [old,new]

theorem prediction_error (future raw filtered a b : Int) :
    (sseDelta future a b-sseDelta raw a b)-(sseDelta future a b-sseDelta filtered a b) =
       2*(b-a)*(raw-filtered) := by unfold sseDelta;grind
end TSPred.ReferenceTransport
