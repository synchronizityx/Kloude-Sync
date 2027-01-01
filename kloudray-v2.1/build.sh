#!/usr/bin/env bash
# Compiles the V2.1 renderer into kloudray-v2.1/build/. Needs any C++17 compiler.
set -e
cd "$(dirname "$0")"; mkdir -p build
${CXX:-g++} -O3 -march=native -ffast-math -std=c++17 src/render.cpp -o build/render2 -lpthread
echo "built: kloudray-v2.1/build/render2"
