#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
base="$PWD"
export VITASDK=/usr/local/vitasdk
export PATH="$VITASDK/bin:$PATH"
src="$base/tools/openal-source/openal-soft-openal-soft-1.19.1"
cmake -S "$src" -B "$base/build/openal-native" -DCMAKE_TOOLCHAIN_FILE="$VITASDK/share/vita.toolchain.cmake" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$base/tools/openal-vita" -DCMAKE_C_FLAGS='-std=gnu11 -Wno-error=implicit-function-declaration -Wno-error=int-conversion' -DALSOFT_UTILS=OFF -DALSOFT_EXAMPLES=OFF -DALSOFT_TESTS=OFF
cmake --build "$base/build/openal-native" -j4
cmake --install "$base/build/openal-native"
