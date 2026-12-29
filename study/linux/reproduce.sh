#!/bin/sh
set -eu
# Run from the extracted blood-study directory. Never mix original and new results.
target=$(mktemp -d ./repeat.XXXXXXXX)
printf 'New experiment in %s\n' "$target"
cp emit.py workloads.py measure.c screen.c bench.py develop.py trials.py analysis.py inventory.py audit.py pixels.py setup.sh package.json package-lock.json "$target/"
mkdir "$target/data"
cp data/marks.jsonl "$target/data/"
cd "$target"
sh setup.sh
python3 inventory.py
python3 develop.py
OPENBLAS_NUM_THREADS=1 python3 audit.py
python3 trials.py
python3 pixels.py
python3 analysis.py
