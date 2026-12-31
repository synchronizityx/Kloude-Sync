#!/usr/bin/env bash
# Compiles the V2 renderer into kloudray-v2/build/. Needs any C++17 compiler.
set -e
cd "$(dirname "$0")"; mkdir -p build
${CXX:-g++} -O3 -march=native -ffast-math -std=c++17 src/render.cpp -o build/render2 -lpthread
echo "built: kloudray-v2/build/render2"
