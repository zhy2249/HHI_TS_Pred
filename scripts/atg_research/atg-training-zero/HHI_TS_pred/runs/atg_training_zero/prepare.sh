set -eu
python3 patch.py
cmake -S HHI -B HHI/build/train -DCMAKE_BUILD_TYPE=Release -DNX2_ENABLE_LINK_TIME_OPT=OFF >init.log 2>&1
cmake --build HHI/build/train --target CabacModelTraining -j4 > make.log 2>&1
for i in 1 2 3; do
 HHI/bin/release/CabacModelTraining zero --group "$i" --out zero"$i".inl
done
