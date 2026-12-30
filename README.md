# BloodBench

**How does [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25) compare with C, C++, Rust, Python and JavaScript?** This repository contains the source code, measurements and analysis for [*An Empirical Evaluation of Blood 0.0.25*](paper/Blood-0.0.25-Ranasurya-Ghosh.pdf) by **Ranasurya Ghosh**.

**Zenodo DOI** [10.5281/zenodo.25756460](https://doi.org/10.5281/zenodo.25756460) · **Author ORCID** [0009-0002-3733-9545](https://orcid.org/0009-0002-3733-9545)

[Read the paper · 58 pages](paper/Blood-0.0.25-Ranasurya-Ghosh.pdf) · [Download the PDF](https://github.com/NuclearVenom/BloodBench/raw/refs/heads/main/paper/Blood-0.0.25-Ranasurya-Ghosh.pdf) · [Download and run](#run-bloodbench-on-your-machine) · [Customize tasks](tools/release/CUSTOMIZING.md) · [Verify the results](#verify-the-results) · [Cite this work](#citation)

| Languages | Workload families | Primary tasks | Serial controls | Programs per host | Timed launches |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 6 | 10 | 31 | 3 | 204 | 4,488 |

## Run BloodBench on your machine

Download the [v1.1.0 release](https://github.com/NuclearVenom/BloodBench/releases/tag/v1.1.0) for your system and extract the entire ZIP into a writable folder. Each package includes all 204 program sources, dependency checks, a launcher, analysis code and a PDF generator.

| Download | Start a full run |
|---|---|
| [Windows 10/11 x64 ZIP](https://github.com/NuclearVenom/BloodBench/releases/download/v1.1.0/BloodBench-1.1.0-Windows-x64.zip) | Double-click **Run-Benchmarks.cmd** |
| [Linux x86-64 ZIP](https://github.com/NuclearVenom/BloodBench/releases/download/v1.1.0/BloodBench-1.1.0-Linux-x64.zip) | Open a terminal in the extracted folder and run `bash Run-Benchmarks.sh` |

**Open `results/<run>/BloodBench-results.pdf` when the benchmark finishes.** The default 21-page report uses only that run's measurements. It includes timing charts and 95% intervals, resource and build costs, four-worker speedups, workload comparisons, three rendered scenes, three GUI frames and tables for all 204 programs.

Every page credits **Ranasurya Ghosh** as the study author and links to the [GitHub repository](https://github.com/NuclearVenom/BloodBench), [ORCID profile](https://orcid.org/0009-0002-3733-9545) and [Zenodo preprint](https://doi.org/10.5281/zenodo.25756460).

The adjacent `results/<run>.zip` contains the report, raw records, CSV summaries, machine details, verification outputs and checksums. No results are uploaded.

<details>
<summary><strong>Requirements, recovery and verification</strong></summary>

- Use an x86-64-v3 CPU with at least four available logical processors. Allow at least 4 GiB of working space, plus room for any missing system tools. Plug in, close unrelated workloads and keep the same power profile across comparisons.
- First setup needs internet. Windows includes CPython 3.12.10, fetches about 276 MiB of verified packages and offers missing Visual C++ build tools, the Windows SDK and LLVM via WinGet. System tools may need several additional GiB and administrator approval.
- Linux targets Debian 12+ and Ubuntu 24.04+ with cgroup v2, Python 3.11–3.14, Node.js 18+, npm, Rust, GCC/G++, Clang and SDL2. The launcher offers missing system packages through APT, checks the Blood 0.0.25 archive and creates a local Python environment. System tool versions can differ from the published study.
- If setup pauses, restore connectivity and press **Enter** to retry or **S** to exit. Rerun the launcher to reuse the cache. Interrupted timing sessions restart from scratch to keep measurement blocks together.
- Check [SHA256SUMS](https://github.com/NuclearVenom/BloodBench/releases/download/v1.1.0/SHA256SUMS) against `sha256sum <filename>` on Linux or `Get-FileHash <filename> -Algorithm SHA256` in PowerShell. Inspect the scripts before running them.
- The standard suite on each machine produces 2,244 timed launches plus 204 validation launches. The paper’s 4,488 timed launches span **two** machines. Use results only when `status.json` says `full` and `complete`. Review hardware details before sharing and keep local logs private.

</details>

![BloodBench 1.1.0 report pages with timing charts, images, program tables and the study author and links in every footer](docs/figures/report-preview.png)

*Three pages generated from the archived Linux session. Your report uses the measurements and images from your own run.*

### Select, edit or add workloads

**[Read the customization guide](tools/release/CUSTOMIZING.md)** for all 31 task keys, examples and how to calculate the five reference answers. Both ZIPs include the guide. Edit only `tasks.json` beside the launcher. The same plan works on both operating systems. Use only trusted plans because kernels compile and run locally.

- **Select a few tasks** by saving `{"include":["gemm","bfs","torus"]}` in `tasks.json`. Start the usual launcher.
- **Try an edit and an addition** by copying [examples/short.json](tools/release/examples/short.json) over `tasks.json`. This shortens the recurrence and adds a sum of squares. The resulting seven-page PDF covers 36 programs and includes two images. [examples/expanded.json](tools/release/examples/expanded.json) applies the same changes across the full collection.
- **Restore the standard suite** by saving `{}` in `tasks.json` and rerunning.

Custom PDFs are marked **CUSTOM RUN** on every page. The task counts, charts, confidence intervals, serial controls, tables and page count follow the selected tasks. Only unchanged original graphics tasks supply image previews. The results ZIP saves the configuration, expected answers, generated sources for changed tasks and a suite fingerprint. Compare that fingerprint before comparing two runs.

## Key findings

**Timing just the computation and timing a whole command can give different answers.** On the Windows laptop, Blood traversed a graph in 3.36 ms against C’s 3.89 ms. Including startup and exit, the same commands took 21.08 ms and 18.87 ms respectively. [Inspect the graph traversal programs](study/windows-kit/src/bfs) or see page 32 of the paper.

| Blood time ÷ C time | Linux VM · 95% interval | Windows laptop · 95% interval |
|---|---:|---:|
| Workload only | **1.100×** [1.028, 1.276] | **1.012×** [0.999, 1.029] |
| Whole command | **1.159×** [1.066, 1.264] | **1.063×** [1.041, 1.085] |

- **Where Blood led.** Breadth-first search took 13–14% less computation time than C at the median. Parallel Mandelbrot took 31–41% less. Both Linux intervals included parity. Both Windows intervals were below 1.
- **Where Blood lagged.** Recursive Fibonacci, elevator control, token buckets, random walks and ridge regression took at least 10% longer inside the workload on both machines. Median release builds took 11.8× as long as C on Linux and 3.56× as long on Windows.
- **How much the host mattered.** The faster implementation between Blood and C changed on 14 of 31 workloads. Removing the gravity simulation alone reduced the Linux aggregate workload ratio from 1.100 to 1.051.

![Two interval plots comparing Blood, C, C++ and Rust to C on the same host. The Windows Blood computation interval includes 1, while both whole-command intervals lie above 1.](docs/figures/native-ratios.png)

### All six languages

Each entry is the geometric mean of 31 ratios of median elapsed times. The denominator is **C on the same host and clock**. A value of 0.90 means 10% less time, while 1.10 means 10% more. Each workload has equal weight.

| Implementation | Linux workload | Linux command | Windows workload | Windows command |
|---|---:|---:|---:|---:|
| **Blood** | **1.100×** | **1.159×** | **1.012×** | **1.063×** |
| C | 1.000× | 1.000× | 1.000× | 1.000× |
| C++ | 1.021× | 1.285× | 1.014× | 1.012× |
| Rust | 0.937× | 1.132× | 0.972× | 1.049× |
| Python | 67.395× | 42.001× | 65.719× | 11.339× |
| JavaScript | 10.120× | 19.365× | 6.496× | 5.059× |

[Linux ratios and intervals](study/linux/data/ratios.csv) · [Windows ratios and intervals](study/win/data/ratios.csv) · [136 individual Blood/C estimates and intervals](study/case_intervals.csv)

These are short, fresh processes. Python uses scalar loops. JavaScript starts Node.js for each command. The results do not estimate the throughput of a warmed service or software using BLAS, NumPy, GPU kernels or optimized ML frameworks.

<details>
<summary><strong>Explore all 31 workloads on both clocks</strong></summary>

![A heatmap of all 31 Blood/C workload and command ratios on each machine. Linux gravity has the highest workload ratio at 4.356. Windows account transfers have a ratio of 0.509.](docs/figures/workload-ratios.png)

Bold cells mark ratios at or beyond 0.90 and 1.10. These thresholds describe the effect size. They are not statistical significance tests. The full table of estimates with uncertainty is also available as [CSV](study/case_intervals.csv).

</details>

### What four workers changed

Each test partitions the input into four parts. The control runs the same four parts in sequence in the same language. Here **higher is better** because speedup divides serial time by parallel time.

![Blood speedup with four workers. Random walks speed up by 2.08 and 2.68 inside the workload on Linux and Windows. End-to-end speedups fall to 1.90 and 1.41.](docs/figures/parallel-speedup.png)

For Windows random walks, Blood’s median workload time fell from 19.76 to 7.38 ms. C gained less from parallel execution, yet completed the parallel workload in 5.15 ms. Scaling and absolute performance answer different questions.

[Parallel Blood program](study/windows-kit/src/p_paths/main.blood) · [Matched serial control](study/windows-kit/src/s_paths/main.blood) · [All six implementations](study/windows-kit/src/p_paths)

### Memory, processor use and build cost

| Implementation | Linux peak RSS (MiB) | Windows peak job commit (MiB) | Linux CPU | Windows CPU | Linux build/check (ms) | Windows build/check (ms) |
|---|---:|---:|---:|---:|---:|---:|
| **Blood** | **1.07** | **2.36** | **105.8%** | **63.0%** | **2,887.6** | **1,111.4** |
| C | 0.625 | 0.805 | 101.3% | 61.3% | 244.6 | 312.5 |
| C++ | 1.71 | 0.81 | 103.2% | 60.6% | 1,216.1 | 697.0 |
| Rust | 1.19 | 0.86 | 100.0% | 62.0% | 537.2 | 321.5 |
| Python | 7.38 | 6.29 | 99.4% | 94.0% | 105.9 | 93.2 |
| JavaScript | 34.32 | 21.10 | 146.2% | 115.1% | 117.8 | 95.3 |

- **Memory** is the median of the 31 program-level median peaks. Linux counts resident pages. Windows measures committed memory charged to the job and separately records peak process working set. Compare implementations within one column.
- **CPU** is 100 × total user and kernel time divided by total wall time over 341 timed primary launches per language per host. One busy logical processor corresponds to about 100%. Windows reported CPU time in 15.625 ms increments. **551 of 2,244** Windows timed launches, including controls, reported zero despite producing correct results.
- **Build/check** is the median over 31 single observations. Native programs use release builds. Python compiles bytecode and Node checks syntax. Logs also contain source generation time, smoke-run time, the full cycle through first output, source length and executable or script size. These are measurements of automated work. Human programming time was not measured.

## Workloads and sample outputs

The [workload catalog](study/linux/data/workloads.csv) gives input sizes, iteration counts and directory names. A shared [algorithm specification](study/linux/workloads.py) and platform-specific generators produce independent, readable source files. Each task directory contains `main.blood`, `package.blood`, `main.c`, `main.cpp`, `main.rs`, `main.py` and `main.js`.

| IDs | Family | Work performed, in ID order |
|---|---|---|
| W01–03 | Matrix | 128² dense product, tiled 1024² transpose, 192² LU solve |
| W04–06 | Control flow | Two million recurrence steps, recursive Fibonacci, 11-queens backtracking |
| W07–10 | Data structures and algorithms | Heap sort, breadth-first search, edit distance, disjoint sets |
| W11–13 | Stateful objects | Account transfers, elevator controllers, token buckets |
| W14–16 | 3D software rendering | Ray casting, signed-distance sphere tracing, terrain projection |
| W17–19 | Parallel computation | Mandelbrot escape times, random walks, prime testing |
| W20–22 | Graphical interfaces | Dashboard updates, toggle grid, virtual scrolling list |
| W23–25 | Physics | Softened N-body gravity, Gray–Scott reaction–diffusion, damped membrane |
| W26–28 | Neural networks | XOR training, convolution, recurrent inference |
| W29–31 | Machine learning | K-means clustering, ridge regression, linear hinge-loss classification |
| S01–03 | Serial controls | The four parts of W17, W18 and W19 run sequentially |

### Three scenes rendered by Blood

| [W14 · Six spheres](study/windows-kit/src/spheres) | [W15 · Tilted torus](study/windows-kit/src/torus) | [W16 · Terrain](study/windows-kit/src/terrain) |
|:---:|:---:|:---:|
| ![Six ray-cast spheres](study/win/checks/spheres_blood.png) | ![Sphere-traced torus](study/win/checks/torus_blood.png) | ![Projected height field](study/win/checks/terrain_blood.png) |
| 256 × 168 | 192 × 128 | 256 × 168 |

These are actual seed 7 frames from a separate replay. The timed programs exclude image export. The six implementations produced identical grayscale pixels across both systems. Compare the [Linux digests](study/linux/checks/pixels.json) and [Windows digests](study/win/checks/pixels.json).

### GUI and numerical checks

| [W20 · Dashboard](study/linux/src/panel) | [W21 · Toggle grid](study/linux/src/grid) | [W22 · Virtual list](study/linux/src/scroll) |
|:---:|:---:|:---:|
| ![SDL dashboard](study/win/checks/panel.png) | ![SDL grid](study/win/checks/grid.png) | ![SDL list](study/win/checks/scroll.png) |

The clients handle synthetic events, update state, compute layout and draw to a common 480 × 320 SDL2 software surface. The dummy video driver allows headless execution. Binding costs are included. These tests do not measure display latency, accessibility or toolkit usability. The object tasks exercise mutable state and method calls, with no inheritance benchmark.

Separate [training checks](study/win/checks/ml.json) verified lower final loss for XOR, K-means, ridge regression and the linear classifier. Convolution and recurrent inference do not train a model. The [numerical audit](study/linux/audit.py) also checks matrix operations, graph traversal, physical invariants and field boundaries. Agreement on these inputs does not establish general model accuracy or long-term simulation stability.

## Test environments

The measurements were recorded on **28 December 2026 UTC**. The machines differed in hardware, compilers, process launch and memory accounting. The results describe these two configurations. They cannot isolate the effect of the operating system.

| Component | Linux VM | Native Windows laptop |
|---|---|---|
| CPU | AMD EPYC 7763 exposed by KVM | Intel Core i5-13500H |
| System | Debian 13.7, Linux 6.18.64, glibc 2.41 | Windows x64, reported build 26320 |
| Memory | 16 GiB cgroup limit | 13.75 GiB visible to Windows |
| Processor allocation | 5 vCPUs visible, 4 CPU equivalents, affinity 1–4 | 16 logical processors, affinity 12–15, AC power |
| Blood | 0.0.25, store `e480e909`, Clang 19.1.7 | 0.0.25, store `e480e909`, Clang 23.1.7 |
| C and C++ | GCC and G++ 14.2.0, GNU C17 and C++20 | Clang 23.1.7, C17 and C++20 |
| Native Windows tools | — | LLD 23.1.7, MSVC tools 14.51.36231, SDK 10.0.26100.0 |
| Rust | rustc 1.101.0, edition 2021 | rustc 1.101.0, edition 2021 |
| Python | CPython 3.12.14 | Embedded CPython 3.12.10 |
| JavaScript | Node.js 24.22.3 | Node.js 24.22.3 |
| Graphics and bindings | SDL 2.32.4 and Koffi 3.5.1 | SDL 2.32.4 and Koffi 3.5.1 |

Blood ran with `build --release --opt 3`, `BLOOD_THREADS=4` and `BLOOD_JOBS=4`. C and C++ used `-O3 -march=x86-64-v3 -ffp-contract=off`. Rust used `-C opt-level=3 -C target-cpu=x86-64-v3`. The C thread and timer implementations adapt to the native OS. Blood and Rust main sources match byte for byte between hosts.

[Linux inventory](study/linux/data/host.json) · [Linux build commands](study/linux/bench.py) · [Windows environment](study/win/environment.json) · [Windows command log](study/win/data/commands.jsonl)

## Measurement protocol

1. **Generate and build.** Each source goes through generation, compilation or syntax checking and a smoke run at seed 7. The archive preserves [early Linux build diagnostics](study/linux/data/diagnostics.jsonl). Accepted timings use the corrected sources.
2. **Validate.** Block 0 launches all 204 programs per host. Each process runs five inputs, seeds 7 through 11. Matrix, physics, neural and learning tasks allow relative error `1e-8` or absolute error `1e-7`. Other outputs require exact equality. Each parallel result must match its serial control.
3. **Time.** Blocks 1–11 each launch all programs once at seed 7. A deterministic shuffle with seed 59673 permutes workloads and then languages within workloads. Only one benchmark process runs at a time. Caches persist between launches.
4. **Measure two clocks.** The body timer surrounds the workload call, including any allocation or worker creation inside it. The Linux [launcher](study/linux/measure.c) times `posix_spawnp` through `wait4` with `CLOCK_MONOTONIC`. The Windows [launcher](study/windows-kit/suite/measure.c) uses `QueryPerformanceCounter` around process creation, job assignment, execution and exit.
5. **Summarize.** Take the median of 11 observations for each program. For each clock, divide by the matching reference median on that host. Geometrically average the 31 primary ratios. S01–S03 enter the speedup analysis only.
6. **Quantify uncertainty.** Resample 11 complete blocks with replacement 5,000 times using NumPy seed 82761. Recompute the medians and ratios on each draw. The reported bounds are the 2.5th and 97.5th percentiles. They reflect variation within one session on each host. They do not cover new machines, builds or workloads.

Each host has **2,448 launch records**, including 204 verification launches and 2,244 timed launches. Each log contains 3,264 workload calls because verification processes execute five inputs. Smoke runs and image replays are separate. All 3,264 corresponding parsed outputs agreed across hosts.

## Run the benchmarks

For a full run with an automatic PDF, use the [one-command release kits](#run-bloodbench-on-your-machine). The instructions below reproduce the original study using the archived runners. They write raw results separately.

[Download the repository ZIP](https://github.com/NuclearVenom/BloodBench/archive/refs/heads/main.zip) and extract it, or clone the repository.

```sh
git clone https://github.com/NuclearVenom/BloodBench.git
cd BloodBench
```

Use an x86-64-v3 machine with at least four available logical processors. Close unrelated workloads, use AC power and record your power profile. Keep each run in its own directory. Both runners execute local code and compilers. Inspect the scripts before running them.

### Windows 10 or 11 x64

**Double-click [Run-Benchmarks.cmd](study/windows-kit/Run-Benchmarks.cmd) in `study\windows-kit`.** The repository includes Windows runner 3 with the official CPython 3.12.10 embedded ZIP and its [license](study/windows-kit/runtime/PYTHON-LICENSE.txt). No system Python or WSL installation is required.

The launcher checks the 273-file manifest, CPU, RAM, disk space, Visual C++ build tools, SDK, Clang and LLD. Allow 4 GiB for the run plus space for any missing system tools. WinGet may request permission to install them. The first setup fetches about 276 MiB of [pinned packages](study/windows-kit/downloads.json), including Blood, Rust, Node, Koffi, SDL, NumPy 2.3.5 and Pillow 12.1.1.

| Optional command from `study\windows-kit` | Purpose |
|---|---|
| `.\Check-Dependencies.cmd` | Inspect system tools and local cache without installing anything |
| `.\Quick-Test.cmd` | Build and test 24 programs covering matrices, threads, graphics and rendering |
| `.\Run-Benchmarks.cmd` | Run all 204 programs with verification and 11 timing blocks |

If setup pauses, restore the connection and press **Enter** to retry, or **S** to save setup and exit. The next launch reuses verified downloads. Interrupted timing sessions start fresh. Completed runs write a timestamped folder and ZIP under `study\windows-kit\results\`. Only analyze a run with `mode=full` and `status=complete`. Keep the local diagnostic log private because it can contain local paths.

[Windows setup and troubleshooting](study/windows-kit/README.md) · [Output fields](study/windows-kit/RESULTS.md) · [Recorded completion status](study/win/status.json)

### Linux x86-64

The [Linux setup notes](study/linux/README.md) include the official Blood binary URL and digest. Keep Blood’s `std-store` and `share` beside the compiler. Put `blood`, `clang`, `gcc`, `g++`, `rustc`, `node`, `npm` and `python3` on `PATH`. The reference runner assumes Debian-style tools, a readable cgroup v2 CPU counter at `/sys/fs/cgroup/cpu.stat`, SDL2 (`libSDL2-2.0.so.0`), NumPy and Pillow.

```sh
# From the repository root, with the native toolchains installed
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
cd study/linux
sh reproduce.sh
```

The script creates a new `repeat.*` directory, installs Koffi via `npm ci`, builds the measurement and SDL helpers, then runs the full suite. Look for `data/summary.csv`, `data/runs.jsonl`, `data/ratios.csv` and `checks/` inside that new directory. The original measurements remain in place.

### Build the release kits from source

Use Python 3.12 from the repository root. Run `python tools/release/build.py` to create both ZIPs and their `SHA256SUMS` in `dist/` using the standard library. The [builder](tools/release/build.py) verifies the archived source manifests before packaging. It keeps the study data unchanged. ZIP compression can differ by platform, so use the release checksums to verify official downloads.

For the optional PDF tests, install Pillow 12.1.1, PyMuPDF 1.26.6 and pypdf 5–7. Run `python tools/release/build.py --test` to check reports from both archived sessions, or `python tools/release/build.py --native` on a provisioned host to benchmark and check a freshly extracted kit. Add `--example short` or `--example expanded` to `--native` to test the bundled examples. [Report source](tools/release/report.py) · [Release notes](releases/v1.1.0.md)

## Verify the results

The analysis works without installing any benchmark compiler. From the repository root, use **Python 3.12** with NumPy and Pillow. The following commands also install Matplotlib for the README plots. On Windows, use `py -3.12` to create the environment, then `.\.venv\Scripts\Activate.ps1` in PowerShell.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
cd study
python -X utf8 audit_pair.py
python -X utf8 intervals.py
cd ..
python tools/figures.py
python -m unittest discover -s study/windows-kit/tests
```

Leave Python assertions enabled. The [audit](study/audit_pair.py) checks recorded launch order, source digests, numerical agreement, image hashes, CPU accounting, per-program summaries and aggregate bootstrap intervals. The [interval checker](study/intervals.py) independently verifies the 136 task-level estimates. The [plot script](tools/figures.py) regenerates all three README figures from the CSVs. The Windows command-line regression tests exercise setup recovery and linking logic, and do not run the complete Windows benchmark.

### Find the evidence

| Contents | Linux | Windows |
|---|---|---|
| All 204 source programs per host | [Linux sources](study/linux/src) | [Native Windows sources](study/windows-kit/src) |
| Source generators | [emit.py](study/linux/emit.py) | [emit.py](study/windows-kit/suite/emit.py) |
| Per-program medians, quartiles and counters | [summary.csv](study/linux/data/summary.csv) | [summary.csv](study/win/data/summary.csv) |
| Raw launch records | [runs.jsonl](study/linux/data/runs.jsonl) | [runs.jsonl](study/win/data/runs.jsonl) · [raw.csv](study/win/data/raw.csv) |
| Build and first-run records | [development.jsonl](study/linux/data/development.jsonl) | [development.jsonl](study/win/data/development.jsonl) · [builds.csv](study/win/data/builds.csv) |
| Host snapshots | [host.jsonl](study/linux/data/host.jsonl) | [host.jsonl](study/win/data/host.jsonl) |
| Replays, images and checks | [checks](study/linux/checks) | [checks](study/win/checks) |

The [study archive](study/README.md) preserves the files embedded in the original PDF. Git also includes the Windows runtime ZIP referenced by the kit manifest. The smaller PDF attachment omits that runtime and includes a [verified restore script](study/restore_runtime.py). Git attributes preserve original line endings for checksum verification.

<details>
<summary><strong>Rebuild the paper and its embedded evidence</strong></summary>

Follow the [typesetting requirements](study/README.md) for Debian. Install pdfLaTeX with `standalone`, `amsmath`, `lmodern` and `xcolor`, plus Open Sans, Noto Serif and DejaVu Sans Mono in the paths specified by [layout.py](study/layout.py). With the environment active, run from the repository root.

```sh
python -m pip install -r tools/requirements-paper.txt
cd study
sha256sum --quiet -c SHA256SUMS
(cd windows-kit && sha256sum --quiet -c SOURCE_SHA256.txt)
python paper.py
python qa.py manuscript.pdf
python package.py
cd ..
python tools/link_paper.py
```

The report generator targets the archived sessions. Revisit all fixed examples before adapting it to new data. The final command links the repository, author ORCID and Zenodo DOI on page one, writes the identifiers to the PDF metadata and saves the result in `paper/`. It checks that the remaining pages and embedded archive are unchanged. Rebuilding can change PDF timestamps. The older Linux-only report scripts in `study/linux` are retained for provenance.

</details>

## Citation

[Ranasurya Ghosh](https://orcid.org/0009-0002-3733-9545) (2026). *An Empirical Evaluation of Blood 0.0.25* [Preprint]. Zenodo. [https://doi.org/10.5281/zenodo.25756460](https://doi.org/10.5281/zenodo.25756460)

Use GitHub’s **Cite this repository** menu or [CITATION.cff](CITATION.cff). For exact reproduction, also record the commit from `git rev-parse HEAD`.

```bibtex
@misc{ghosh2026bloodbench,
  author    = {Ghosh, Ranasurya},
  title     = {An Empirical Evaluation of {Blood} 0.0.25},
  year      = {2026},
  publisher = {Zenodo},
  note      = {Preprint},
  doi       = {10.5281/zenodo.25756460},
  url       = {https://doi.org/10.5281/zenodo.25756460}
}
```

Ranasurya Ghosh conceived the study, selected the languages and workloads, conducted the Windows experiment and reviewed the results. OpenAI Codex assisted with benchmark implementation, the Linux run, analysis scripts and preparation of the manuscript and repository. This report has not undergone independent peer review.

The [language and platform credits](study/marks/SOURCES.txt) and [GitHub Octicon license](docs/assets/Octicons-LICENSE.txt) identify third-party assets. The GitHub mark is from [Primer Octicons](https://github.com/primer/octicons/blob/main/icons/mark-github-16.svg). Project names and marks identify the implementations studied and imply no endorsement.
