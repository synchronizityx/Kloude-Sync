#!/usr/bin/env bash
# Compiles both programs into kloudray/build/. Needs any C++17 compiler.
set -e
cd "$(dirname "$0")"; mkdir -p build
CXX=${CXX:-g++}; FLAGS="-O3 -march=native -ffast-math -std=c++17"
$CXX $FLAGS src/pathtracer.cpp -o build/pathtracer -lpthread
$CXX $FLAGS src/volume.cpp -o build/volume -lpthread
echo "built: kloudray/build/pathtracer kloudray/build/volume"
