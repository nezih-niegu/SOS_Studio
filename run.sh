#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build results
"${CXX:-c++}" -std=c++17 -O2 -Wall -Wextra src/sos.cpp -o build/sos
build/sos SOS.sas > build/report.csv
python3 verify.py build/report.csv
mv build/report.csv results/report.csv
cat results/report.csv
