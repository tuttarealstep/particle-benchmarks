# particle-benchmarks

**One physics kernel, five runtimes, one CPU core.** A small, reproducible comparison of [Blood](https://github.com/anomalyco/blood), Rust, Bun, Node.js and CPython running the same particle simulation.

[Results](#results) • [Workload](#workload) • [Getting started](#getting-started) • [Methodology](#methodology) • [Project structure](#project-structure)

Only the simulation step is timed: no server, network, GPU, renderer or framework is involved. Every runtime must also produce the same checksum at every particle count, otherwise the summary script fails.

<p align="center">
  <img src="assets/particle-benchmark-preview.gif" width="540" alt="Particle benchmark at 1 million particles">
</p>

## Results

Median milliseconds per simulation step, lower is better. The fastest median in each row is in bold.

| Particles | Blood 0.0.26 | Rust 1.101.0 | Bun 1.5.0 | Node.js 24.24.0 | CPython 3.12.16 |
| --: | --: | --: | --: | --: | --: |
| 1,000 | **0.0011** | 0.0012 | 0.0022 | 0.0030 | 0.3042 |
| 10,000 | **0.0111** | 0.0121 | 0.0214 | 0.0308 | 3.1291 |
| 50,000 | **0.0591** | 0.0613 | 0.1091 | 0.1495 | 17.4589 |
| 250,000 | **0.2969** | 0.3251 | 0.5553 | 0.6882 | 80.5484 |
| 1,000,000 | 1.3617 | **1.2984** | 2.2701 | 2.9542 | 310.2585 |

- **Blood and Rust are close.** Their medians differ by about 10% or less, and their min/max ranges overlap at every particle count.
- **Bun** takes about 1.7–1.8× as long as Rust, and **Node.js** about 2.1–2.6×, running the same JavaScript file.
- **CPython** takes about 240–285× as long as Rust, using plain lists and no numerical library.

Measured on a Linux x86-64 cloud VM reporting an AMD EPYC 9V74, pinned to logical CPU 0. Min/max values and checksums are in [`results/summary.csv`](results/summary.csv).

> [!IMPORTANT]
> This is a directional microbenchmark from a single virtualized machine, not a ranking of languages. It does not represent NumPy, PyPy or hand-tuned SIMD code, and Blood is an early pre-alpha.

## Workload

Each particle has four double-precision fields: `x`, `y`, `vx` and `vy`. Every step adds gravity (`+0.125`), moves the particle and reflects it off the walls of a 1024×768 box. Particles do not collide with each other.

| Runtime | Data layout | Source |
| --- | --- | --- |
| Blood | Flat `Vec<f64>` | [`main.blood`](src/particle_blood/main.blood) |
| Rust | `Vec<f64>`, mutable four-element chunks | [`particles.rs`](src/particles.rs) |
| Bun and Node.js | `Float64Array`, same file for both | [`particles.mjs`](src/particles.mjs) |
| CPython | Built-in list of floats | [`particles.py`](src/particles.py) |

No implementation uses unsafe code or custom SIMD.

## Getting started

### Prerequisites

The full suite needs Linux (it uses `taskset`) and these tools on your `PATH`. The versions are the ones behind the published results.

- [Blood](https://github.com/anomalyco/blood/releases) 0.0.26, with Clang 16 or later
- [Rust](https://www.rust-lang.org/tools/install) 1.101.0
- [Bun](https://bun.sh) 1.5.0
- [Node.js](https://nodejs.org) 24.24.0
- [CPython](https://www.python.org/downloads/) 3.12.16

### Run the suite

```bash
git clone https://github.com/tuttarealstep/particle-benchmarks.git
cd particle-benchmarks
bash scripts/run.sh
```

To pin the run to a specific logical core:

```bash
CPU=2 bash scripts/run.sh
```

> [!WARNING]
> Running the suite overwrites the published data in `results/`.

### Run a single runtime

These also work outside Linux, without core pinning:

```bash
node src/particles.mjs
bun src/particles.mjs
python3 src/particles.py
```

Each prints CSV rows in the form `n,steps,rep,elapsed_ns,checksum`.

### Validate the published data

This checks the raw samples and checksums, then regenerates the summary files. It only needs Python's standard library:

```bash
python3 scripts/summarize.py
```

## Methodology

- **Batches:** each batch performs 2 million particle updates, with at least two steps. Every count gets one warm-up batch, then five timed batches, with the initial state reset before each.
- **Passes:** the suite runs twice, the second time in reverse runtime order, giving ten samples per runtime and count.
- **Timing:** monotonic high-resolution clocks. Start-up, compilation, allocation, initialization and checksums are excluded.
- **Compiler flags:** Blood uses `--release --opt 3`. Rust uses `-C opt-level=3 -C target-cpu=native -C lto=thin`.
- **Checksum:** a weighted sum of the final state, compared exactly across runtimes. It is a sanity check, not a proof that the states are identical.

## Video replay

`scripts/render.py` turns the summary into an illustrative video, `particle-test.mp4`. It needs Linux with the DejaVu fonts, FFmpeg, Pillow and NumPy:

```bash
pip install pillow numpy
python3 scripts/render.py
```

The animation shows a sample of the particles, and its speed is scaled to the fastest runtime at each count. Relative speeds are preserved, but it is not a live capture or a measure of display FPS.

## Project structure

```text
src/        Simulation kernels, one per language
scripts/    Suite runner, summary and video renderer
assets/     README media
results/    Raw samples (<runtime>-<pass>.csv) and summaries
```
