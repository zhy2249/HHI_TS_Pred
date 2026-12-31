set -eu
cd "$(dirname "$0")"
lean +leanprover/lean4:v4.36.0 --version
for name in TQ8 Shape;do
    lean +leanprover/lean4:v4.36.0 "lab/$name.lean"
done
