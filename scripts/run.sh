#!/usr/bin/env bash
# Install official toolchains first; set PATH and optionally BLOOD_CC.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p results build
rustc src/particles.rs -C opt-level=3 -C target-cpu=native -C lto=thin -o build/particles-rust
(cd src/particle_blood && blood check && blood test --engine native && blood lint && blood build --release --opt 3 -o particles-blood)
# Linux: pin to a logical core permitted by your local CPU affinity. Override CPU as needed.
cpu="${CPU:-$(python3 -c 'import os; print(min(os.sched_getaffinity(0)))')}"
run() {
  local name="$1" round="$2"
  shift 2
  taskset -c "$cpu" "$@" > "results/$name-$round.csv"
}
run rust 1 ./build/particles-rust
run blood 1 ./src/particle_blood/particles-blood
run node 1 node src/particles.mjs
run bun 1 bun src/particles.mjs
run python 1 python3 src/particles.py
run python 2 python3 src/particles.py
run bun 2 bun src/particles.mjs
run node 2 node src/particles.mjs
run blood 2 ./src/particle_blood/particles-blood
run rust 2 ./build/particles-rust
python3 scripts/summarize.py
