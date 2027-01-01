#!/usr/bin/env bash
# Compiles the Studio renderer into kloudray-studio/build/. Needs any C++17 compiler.
set -e
cd "$(dirname "$0")"; mkdir -p build
${CXX:-g++} -O3 -march=native -ffast-math -std=c++17 src/render.cpp -o build/render2.new -lpthread
mv build/render2.new build/render2
echo "built: kloudray-studio/build/render2"
