# Blood 0.0.25 in practice

This archive accompanies the 34-page manuscript. It contains source and data, with no benchmark executables or installed dependencies. Read and inspect the scripts before use. The study generates local programs and starts compilers, interpreters and threaded workloads.

## Review the original data

- data/summary.csv gives all 204 program medians, source and development measurements and seed 7 reference values. data/ratios.csv reports geometric time ratios and conditional bootstrap limits. To cross-check the published summaries against the raw records, run python3 verify_data.py.
- data/workloads.csv maps the paper IDs to keys used in source directories and logs.
- data/runs.jsonl contains one record per child process. Block 0 has five successive in-process calls with seeds 7 through 11. Blocks 1 through 11 are single calls at seed 7. Order is recorded within block. Start times use UTC.
- Wall, user, sys and kernel fields are in milliseconds. CPU is user plus system CPU as a percentage of wall time, RSS is peak KiB, minor/major are page faults, vol/inv are context switches. Kernel and values are ordered arrays of times and outputs. The run-level CPU and memory fields cover the whole process, including all calls.
- data/development.jsonl contains the accepted one-shot build records and their smoke runs. The cycle time ends after parsing a successful smoke output. It excludes the later agreement check. Generation and cycle are milliseconds. Build and smoke objects use the same units as runs. Sizes are bytes. Source hashes identify the timed main files. The optional data/diagnostics.jsonl preserves initial serial-control type errors. No aborted program was used for runtime aggregation.
- data/marks.jsonl records marker label, realtime and monotonic nanoseconds, starting immediately before drafting the first shared specification. Intervals use the third field and correspond in order to W01 through W31. The automatically abbreviated marker p_ is W17, the escape-time pair. A paired serial control shares its marker. These gaps include tool latency and intervening work. They are contextual records of automated drafting only. They are neither independent development measurements nor human coding times.
- data/host.json and data/host.jsonl record toolchains, observed environment and cgroup snapshots. One extra virtual CPU was outside benchmark affinity, with four CPU equivalents shared by the virtual machine. Background activity including preparation of the report was possible.
- checks/ contains independent computations, training diagnostics, final frames and verification digests. The names ending _blood.png are from instrumented builds of Blood. The grayscale values were compared across all six implementations before saving the verification results.

## Installation and execution

Use a Linux x86-64 environment with x86-64-v3 support. This study used Debian 13.7 with GCC/G++ 14.2.0, Clang 19.1.7, glibc 2.41, Rust 1.101.0, CPython 3.12.14, Node 24.22.3 and npm. Put these tools and blood on PATH. The system SDL 2.32.4 shared library must be linkable as libSDL2-2.0.so.0. The adapter declares the Linux x86-64 SDL2 ABI directly. No external display is used. A four-CPU affinity set is recommended.

Blood was extracted from the official asset at
https://github.com/anomalyco/blood/releases/download/v0.0.25/blood-0.0.25-linux-x86_64.tar.gz
SHA-256 0c5e90877eda2a174500dbe02f37b35b0c5e771a7e60919b3eb42cb517fd7e84
Keep the blood binary, std-store and share directories together. The reference build used the release default x86-64-v3 CPU, BLOOD_THREADS=4 and BLOOD_JOBS=4. The accepted development times used existing caches, including work from pilot runs. Fresh installation times can differ substantially. The analysis and checks require NumPy and Pillow. NumPy 2.3.5 was used in the analysis. Set up a virtual environment if needed.

Run "sh reproduce.sh" in this directory to create a separate local copy and rerun. It uses npm ci to install Koffi 3.5.1 from the lockfile, then builds the launcher, SDL adapter and all workloads. No parallel jobs are run by the Python trial driver. If a failure occurs, inspect its output and the new data directory. Do not reuse a partially run directory for a different experiment. Draft markers are historical and are copied only to preserve the source provenance column. All new data go into a new repeat.* directory. Do not interpret a new run as a human drafting replication.

To recompute the original summary from the stored records, run "python3 analysis.py" in the extracted directory. This writes the three derived CSV files. The raw data remain unchanged. The report can be typeset with report.py and layout.py on Debian with Open Sans, Noto Serif and DejaVu Sans Mono, Python, ReportLab, Matplotlib, NumPy, Pillow and PyMuPDF. It writes to ../tmp/pdfs/pages.pdf. The original report prose and fixed numerical examples refer only to the original data. Do not reuse that prose for an independent run without reviewing it.

## Design notes

workloads.py defines a restricted, typed algorithm subset. emit.py translates it to independent programs with native method, concurrency and timing wrappers. Each src/<key> directory includes six program files plus a Blood package manifest. For GUI cases the adapter is linked by commands() in bench.py. Development order is randomized within each workload. Trials use a separate, deterministic random order for tasks and languages. See trials.py and analysis.py for inclusion checks and formulas. All compiler and runtime commands use argument arrays. No timeout, failed run or missing observation is imputed in the final analysis.

The scalar workloads are synthetic. Avoid comparisons to BLAS, native machine-learning libraries, full UI toolkits, production workloads or human productivity without further evidence. Reference outputs are validation aids, not formal proofs. Adapted code should preserve output checks and report every deviation from these assumptions.
