#!/bin/bash
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLBACKEND=Agg
g++ -O3 -shared -fPIC flow.cpp -o flow.so
for step in calibration weather checkweather loads weeks roof grid report extra stress exports whole rotation weektest verify bound tech limit figures; do
 echo "Running ${step}.py"
 python "${step}.py"
done
python audit.py >audit.txt
cat audit.txt
