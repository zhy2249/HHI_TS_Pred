set -eu
for j in 'grid.py' 'space.py' 'aggregate.py' 'angles.py build' 'signs.py' 'cells.py' 'checkra.py calc' 'circle.py' 'price.py' 'bound.py' 'implicit.py'; do
 echo "$j"
 python3 $j > "${j%%.*}.check" 2>&1 || { tail -15 "${j%%.*}.check";exit 1; }
done
