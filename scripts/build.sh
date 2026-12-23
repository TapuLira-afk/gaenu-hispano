#!/usr/bin/env bash
# Compila Gaeñu desde las fuentes originales (Gaegu + Basic).
# Requiere: python3, fontTools (>= 4.x) y brotli.
#   pip install fonttools brotli
set -euo pipefail
cd "$(dirname "$0")/.."

rm -rf build
mkdir -p build
cp sources/gaegu-latin.woff2 sources/basic-400.woff2 build/

cd build
python3 ../scripts/build_gaegu.py
python3 ../scripts/rename_gaeenu.py

cp Gaeñu.ttf  ../fonts/GaeNu.ttf
cp Gaeñu.woff2 ../fonts/GaeNu.woff2

echo ""
echo "Listo: fonts/GaeNu.ttf y fonts/GaeNu.woff2"