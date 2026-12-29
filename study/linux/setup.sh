#!/bin/sh
set -eu
mkdir -p data src bin
gcc -O2 measure.c -o measure
gcc -O3 -shared -fPIC screen.c -o libscreen.so -l:libSDL2-2.0.so.0
npm ci --no-audit --no-fund
