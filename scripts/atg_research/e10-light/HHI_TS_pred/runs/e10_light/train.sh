#!/usr/bin/env bash
set -eu
export OMP_NUM_THREADS=5
g++ -O3 -std=c++17 -fopenmp lab/prep.cpp -o prep
./prep > prep.log
g++ -O3 -std=c++17 -fopenmp lab/train.cpp -o train
./train > train.log
